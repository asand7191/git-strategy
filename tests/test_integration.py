from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql

from backend.app import app
from backend.catalog import store, transform

INIT = Path(__file__).resolve().parents[1] / "database" / "001_init.sql"


@pytest.fixture
def client(monkeypatch):
    # A fresh schema per test keeps checkout and fault injection off the demo catalog.
    schema = sql.Identifier(f"test_{uuid4().hex}")
    with psycopg.connect(autocommit=True, connect_timeout=5) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(schema))
        with monkeypatch.context() as config:
            config.setenv("PGOPTIONS", f"-c search_path={schema.as_string(admin)}")
            try:
                with psycopg.connect() as conn:
                    conn.execute(INIT.read_text())
                with TestClient(app, raise_server_exceptions=False) as client:
                    response = client.get("/synthetic/products", params={"seed": 5250, "count": 24})
                    assert response.status_code == 200
                    store(transform(response.content))
                    yield client
            finally:
                admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(schema))


def test_health_and_paginated_listing(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["Server-Timing"].startswith("app;dur=")
    first = client.get("/api/products", params={"page_size": 5}).json()
    second = client.get("/api/products", params={"page_size": 5, "page": 2}).json()
    assert first["has_more"] and second["page"] == 2
    assert [item["id"] for item in first["items"]] == list(range(1, 6))
    assert [item["id"] for item in second["items"]] == list(range(6, 11))


def test_search_name_description_and_literal_wildcards(client):
    for term in (" 00001 ", "SYNTHETIC"):
        response = client.get("/api/products", params={"q": term})
        assert response.status_code == 200
        ids = [item["id"] for item in response.json()["items"]]
        assert ids == ([1] if term.strip() == "00001" else list(range(1, 13)))
    for term in ("%_", "' OR 1=1 --"):
        assert client.get("/api/products", params={"q": term}).json()["items"] == []


def test_search_rejects_whitespace_only_query(client):
    default_listing = client.get("/api/products")
    empty_query = client.get("/api/products", params={"q": ""})
    assert default_listing.status_code == empty_query.status_code == 200
    assert default_listing.json() == empty_query.json()

    whitespace_query = client.get("/api/products", params={"q": " \t\n "})
    assert whitespace_query.status_code == 422


def test_inclusive_combined_filters_and_validation(client):
    product = client.get("/api/products").json()["items"][0]
    options = {
        "q": product["name"], "category": product["category"], "min_price": product["price"],
        "max_price": product["price"], "min_rating": product["rating"],
    }
    assert client.get("/api/products", params=options).json()["items"] == [product]
    for changed_filter in (
        {"category": "Unknown"},
        {"min_price": Decimal(product["price"]) + 1, "max_price": 1_000},
        {"min_rating": Decimal(product["rating"]) + Decimal("0.01")},
    ):
        assert client.get("/api/products", params=options | changed_filter).json()["items"] == []
    assert client.get("/api/products", params={"min_price": "20", "max_price": "10"}).status_code == 422
    assert client.get("/api/products", params={"min_rating": "6"}).status_code == 422


def test_checkout_and_reimport_preserves_sold_stock(client):
    original = client.get("/api/products").json()["items"][0]
    response = client.post("/api/checkout", json={"product_id": 1})
    assert response.status_code == 201
    order = response.json()
    assert order["inventory"] == original["inventory"] - 1
    store(transform(client.get("/synthetic/products", params={"count": 24}).content))

    with psycopg.connect() as conn:
        assert conn.execute("SELECT count(*) FROM products").fetchone() == (24,)
        assert conn.execute("SELECT inventory FROM products WHERE id = 1").fetchone() == (order["inventory"],)
        assert conn.execute(
            "SELECT order_id, product_id, quantity, unit_price FROM order_items"
        ).fetchone() == (order["order_id"], 1, 1, Decimal(original["price"]))


def test_checkout_rolls_back_inventory_and_order_when_line_insert_fails(client):
    with psycopg.connect() as conn:
        before, = conn.execute("SELECT inventory FROM products WHERE id = 1").fetchone()
        conn.execute("ALTER TABLE order_items ADD CHECK (quantity > 1)")

    assert client.post("/api/checkout", json={"product_id": 1}).status_code == 500
    with psycopg.connect() as conn:
        assert conn.execute("SELECT inventory FROM products WHERE id = 1").fetchone() == (before,)
        assert conn.execute("SELECT count(*) FROM orders").fetchone() == (0,)
        assert conn.execute("SELECT count(*) FROM order_items").fetchone() == (0,)


def test_competing_checkouts_cannot_oversell(client):
    with psycopg.connect() as conn:
        conn.execute("UPDATE products SET inventory = 1 WHERE id = 1")

    gate = Barrier(2)

    def buy(_):
        gate.wait(timeout=5)
        return client.post("/api/checkout", json={"product_id": 1}).status_code

    with ThreadPoolExecutor(max_workers=2) as workers:
        assert sorted(workers.map(buy, range(2))) == [201, 409]
    with psycopg.connect() as conn:
        assert conn.execute("SELECT inventory FROM products WHERE id = 1").fetchone() == (0,)
        assert conn.execute("SELECT count(*) FROM orders").fetchone() == (1,)
        assert conn.execute("SELECT count(*) FROM order_items").fetchone() == (1,)
