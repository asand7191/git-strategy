"""Measure the unchanged M4 application in a freshly seeded, disposable Compose project."""

import ast
import inspect
import json
import platform
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from statistics import median
from threading import Barrier, Event
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import psycopg

from backend.app import products

BASE = "http://127.0.0.1:8000"
REQUESTS = 10
WORKLOADS = {
    "search": {"q": "0999", "page": 1, "page_size": 12},
    "filters": {
        "category": "Technology", "min_price": "100.00", "max_price": "200.00",
        "min_rating": "4.00", "page": 4, "page_size": 12,
    },
}


def http(path, purchase=None):
    body = None if purchase is None else json.dumps({"product_id": purchase}).encode()
    request = Request(BASE + path, data=body, headers={"Content-Type": "application/json"})
    start = perf_counter()
    try:
        with urlopen(request, timeout=10) as response:
            status, headers, payload = response.status, response.headers, response.read()
    except HTTPError as error:
        with error:
            status, headers, payload = error.code, error.headers, error.read()
    except (URLError, TimeoutError) as error:
        return {"status": None, "http_ms": (perf_counter() - start) * 1000,
                "app_ms": None, "error": type(error).__name__}, {}
    http_ms = (perf_counter() - start) * 1000
    timing = headers.get("Server-Timing", "").removeprefix("app;dur=")
    try:
        data = json.loads(payload)
    except ValueError:
        data = {}
    return {
        "status": status, "http_ms": http_ms,
        "app_ms": float(timing) if timing else None,
    }, data


def catalog_plans(conn):
    # Reuse the live route's SQL, including its join, bounds and look-ahead row.
    tree = ast.parse(inspect.getsource(products))
    query, = [
        ast.literal_eval(node.args[0])
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and node.func.attr == "execute"
    ]
    evidence = {"sql": inspect.cleandoc(query), "workloads": {}}
    for label, params in WORKLOADS.items():
        bindings = {
            "pattern": f"%{params['q']}%" if "q" in params else None,
            "category": params.get("category"),
            "limit": params["page_size"] + 1,
            "offset": (params["page"] - 1) * params["page_size"],
        }
        for key in ("min_price", "max_price", "min_rating"):
            bindings[key] = Decimal(params[key]) if key in params else None
        path = "/api/products?" + urlencode(params)

        def trial():
            plan = [row[0] for row in conn.execute("EXPLAIN (ANALYZE, BUFFERS) " + query, bindings)]
            timing, page = http(path)
            assert timing["status"] == 200 and page["page"] == params["page"]
            return {"plan": plan, **timing, "returned_ids": [row["id"] for row in page["items"]],
                    "has_more": page["has_more"]}

        trial()
        trials = [trial() for _ in range(3)]
        assert trials[0]["returned_ids"] and all(
            item["returned_ids"] == trials[0]["returned_ids"] for item in trials
        )
        evidence["workloads"][label] = {"params": params, "bindings": bindings, "trials": trials}
    return evidence


def observe(stop, ready):
    samples = 0
    max_active = 0
    evidence = []
    with psycopg.connect(autocommit=True, application_name="m4_observer") as conn:
        while True:
            active, blocked = conn.execute("""
                WITH checkout AS MATERIALIZED (
                    SELECT pid, wait_event_type, wait_event FROM pg_stat_activity
                    WHERE datname = current_database() AND pid <> pg_backend_pid()
                      AND state = 'active' AND query LIKE '%UPDATE products SET inventory = inventory - 1%'
                )
                SELECT (SELECT count(*) FROM checkout), COALESCE(json_agg(json_build_object(
                    'wait_type', c.wait_event_type, 'event', c.wait_event,
                    'lock_type', l.locktype, 'mode', l.mode,
                    'blockers', cardinality(pg_blocking_pids(c.pid))
                )), '[]'::json)
                FROM checkout c LEFT JOIN pg_locks l ON l.pid = c.pid AND NOT l.granted
                WHERE c.wait_event_type = 'Lock' OR l.pid IS NOT NULL
            """).fetchone()
            samples += 1
            max_active = max(max_active, active)
            if blocked:
                evidence.append({"sample": samples, "active_updates": active, "waits": blocked})
            ready.set()
            if stop.wait(0.005):
                break
    return {"samples": samples, "max_active_updates": max_active, "lock_samples": evidence}


def checkout_trial(conn, product_id, clients):
    stop, ready = Event(), Event()

    def buy(_):
        if clients > 1:
            barrier.wait(timeout=10)
        timing, order = http("/api/checkout", product_id)
        return {**timing, "order_id": order.get("order_id"), "remaining": order.get("inventory")}

    with ThreadPoolExecutor(max_workers=1) as observer:
        future = observer.submit(observe, stop, ready)
        barrier = Barrier(clients)
        try:
            if not ready.wait(5):
                future.result()
                raise RuntimeError("PostgreSQL sampler did not initialize")
            with ThreadPoolExecutor(max_workers=clients) as workers:
                start = perf_counter()
                results = list(workers.map(buy, range(REQUESTS)))
                wall_ms = (perf_counter() - start) * 1000
        finally:
            stop.set()
        activity = future.result()

    stock, lines, orders, units, snapshots_match = conn.execute("""
        SELECT p.inventory, count(i.order_id), count(DISTINCT o.id),
               coalesce(sum(i.quantity), 0), bool_and(i.unit_price = p.price)
        FROM products p
        LEFT JOIN order_items i ON i.product_id = p.id
        LEFT JOIN orders o ON o.id = i.order_id
        WHERE p.id = %s GROUP BY p.id
    """, (product_id,)).fetchone()
    successes = [result for result in results if result["status"] == 201]
    return {
        "product_id": product_id, "clients": clients, "requests": results,
        "successes": len(successes), "errors": REQUESTS - len(successes),
        "median_http_ms": median([result["http_ms"] for result in successes]) if successes else None,
        "wall_ms": wall_ms, "activity": activity, "initial_stock": 30, "final_stock": stock,
        "orders": orders, "lines": lines, "units": units, "price_snapshots_match": snapshots_match,
        "consistent": (
            stock == 30 - len(successes) and stock >= 0
            and lines == orders == units == len(successes)
            and (not successes or snapshots_match is True)
            and sorted(result["remaining"] for result in successes) == list(range(stock, 30))
        ),
    }


def main():
    assert http("/api/health")[1] == {"status": "ok"}
    with psycopg.connect(autocommit=True, application_name="m4_baseline") as conn:
        counts, = conn.execute("""
            SELECT (SELECT count(*) FROM products), (SELECT count(*) FROM categories),
                   (SELECT count(*) FROM users), (SELECT count(*) FROM orders),
                   (SELECT count(*) FROM order_items)
        """).fetchall()
        if counts != (10_000, 4, 1, 0, 0):
            raise SystemExit(f"Use a fresh dataset with seed 5250 and no orders. Found {counts}.")

        conn.execute("ANALYZE products, categories")
        settings = dict(conn.execute("""
            SELECT name, current_setting(name) FROM pg_settings
            WHERE name IN ('server_version', 'shared_buffers', 'effective_cache_size',
                           'work_mem', 'max_connections', 'track_io_timing',
                           'shared_preload_libraries')
        """).fetchall())
        evidence = {
            "python": platform.python_version(),
            "platform": platform.machine(),
            "initial_counts": dict(zip(("products", "categories", "users", "orders", "order_items"), counts)),
            "settings": settings,
            "pg_stat_statements_installed": conn.execute(
                "SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'pg_stat_statements')"
            ).fetchone()[0],
            "indexes": [row[0] for row in conn.execute(
                "SELECT indexdef FROM pg_indexes WHERE schemaname = 'public' ORDER BY indexname"
            )],
            "category_counts": dict(conn.execute("""
                SELECT c.name, count(*) FROM categories c JOIN products p ON p.category_id = c.id
                GROUP BY c.name ORDER BY c.name
            """).fetchall()),
        }
        evidence["catalog"] = catalog_plans(conn)
        hot_skus = [row[0] for row in conn.execute("""
            SELECT p.id FROM products p JOIN categories c ON c.id = p.category_id
            WHERE c.name = 'Technology' AND p.inventory = 30 ORDER BY p.id LIMIT 7
        """)]
        assert len(hot_skus) == 7
        warm_sku, *measured_skus = hot_skus
        assert http("/api/checkout", warm_sku)[0]["status"] == 201
        evidence["checkout_warmup_product"] = warm_sku
        evidence["checkout"] = [
            checkout_trial(conn, sku, clients)
            for sku, clients in zip(measured_skus, (1, 10, 10, 1, 1, 10), strict=True)
        ]
        evidence["final_totals"] = conn.execute("""
            SELECT (SELECT count(*) FROM orders), (SELECT count(*) FROM order_items)
        """).fetchone()
    print(json.dumps(evidence, indent=2, default=str))
    assert all(trial["consistent"] for trial in evidence["checkout"])
    successes = 1 + sum(trial["successes"] for trial in evidence["checkout"])
    assert evidence["final_totals"] == (successes, successes)


if __name__ == "__main__":
    main()
