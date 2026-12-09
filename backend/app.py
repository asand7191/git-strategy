import logging
from decimal import Decimal
from pathlib import Path
from time import perf_counter
from typing import Annotated

import psycopg
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.staticfiles import StaticFiles
from psycopg.rows import dict_row
from pydantic import BaseModel

from backend.catalog import MAX_PRODUCTS, ProductId, synthetic_products

app = FastAPI(title="Catalog laboratory")
logger = logging.getLogger("uvicorn.error")


class Purchase(BaseModel):
    product_id: ProductId


@app.middleware("http")
async def log_timing(request: Request, call_next):
    start = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["Server-Timing"] = f"app;dur={(perf_counter() - start) * 1000:.2f}"
        return response
    finally:
        logger.info(
            "%s %s status=%s duration_ms=%.2f",
            request.method,
            request.url.path,
            status,
            (perf_counter() - start) * 1000,
        )


@app.get("/api/health")
def health():
    try:
        with psycopg.connect(connect_timeout=5) as conn:
            conn.execute("SELECT 1 FROM products LIMIT 1")
    except psycopg.Error as error:
        raise HTTPException(503, "Database unavailable") from error
    return {"status": "ok"}


@app.get("/synthetic/products")
def upstream_products(
    seed: int = 5250,
    count: Annotated[int, Query(ge=1, le=MAX_PRODUCTS)] = 10_000,
):
    return synthetic_products(seed, count)


@app.get("/api/categories")
def categories():
    with psycopg.connect(connect_timeout=5) as conn:
        return [name for (name,) in conn.execute("SELECT name FROM categories ORDER BY name")]


@app.get("/api/products")
def products(
    q: Annotated[str, Query(max_length=100)] = "",
    category: Annotated[str | None, Query(max_length=100)] = None,
    min_price: Annotated[Decimal | None, Query(ge=0, le=9_999_999_999.99)] = None,
    max_price: Annotated[Decimal | None, Query(ge=0, le=9_999_999_999.99)] = None,
    min_rating: Annotated[Decimal | None, Query(ge=0, le=5)] = None,
    page: Annotated[int, Query(ge=1, le=100_000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 12,
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(422, "Minimum price must not exceed maximum price")

    term = q.strip()
    if q and not term:
        raise HTTPException(422, "Search query must contain a non-whitespace character")

    term = term.replace("!", "!!").replace("%", "!%").replace("_", "!_")
    pattern = f"%{term}%" if term else None
    with psycopg.connect(connect_timeout=5, row_factory=dict_row) as conn:
        rows = conn.execute(
            """
            SELECT p.id, p.name, p.description, c.name AS category,
                   p.price::text AS price, p.rating::text AS rating, p.inventory
            FROM products AS p JOIN categories AS c ON c.id = p.category_id
            WHERE (%(pattern)s::text IS NULL
                   OR p.name ILIKE %(pattern)s ESCAPE '!'
                   OR p.description ILIKE %(pattern)s ESCAPE '!')
              AND (%(category)s::text IS NULL OR c.name = %(category)s)
              AND (%(min_price)s::numeric IS NULL OR p.price >= %(min_price)s)
              AND (%(max_price)s::numeric IS NULL OR p.price <= %(max_price)s)
              AND (%(min_rating)s::numeric IS NULL OR p.rating >= %(min_rating)s)
            ORDER BY p.id
            LIMIT %(limit)s OFFSET %(offset)s
            """,
            {
                "pattern": pattern, "category": category, "min_price": min_price,
                "max_price": max_price, "min_rating": min_rating, "limit": page_size + 1,
                "offset": (page - 1) * page_size,
            },
        ).fetchall()
    return {"items": rows[:page_size], "page": page, "has_more": len(rows) > page_size}


@app.post("/api/checkout", status_code=201)
def checkout(purchase: Purchase):
    with psycopg.connect(connect_timeout=5) as conn:
        # PostgreSQL locks the row and rechecks inventory after a competing update commits.
        product = conn.execute(
            """
            UPDATE products SET inventory = inventory - 1
            WHERE id = %s AND inventory > 0
            RETURNING price, inventory
            """,
            (purchase.product_id,),
        ).fetchone()
        if product is None:
            exists = conn.execute(
                "SELECT 1 FROM products WHERE id = %s", (purchase.product_id,)
            ).fetchone()
            if exists is None:
                raise HTTPException(404, "Product not found")
            raise HTTPException(409, "Product is out of stock")

        price, inventory = product
        order_id, = conn.execute(
            """
            INSERT INTO orders (user_id)
            VALUES ((SELECT id FROM users WHERE handle = 'demo-shopper'))
            RETURNING id
            """
        ).fetchone()
        conn.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (%s, %s, 1, %s)",
            (order_id, purchase.product_id, price),
        )
    return {"order_id": order_id, "unit_price": str(price), "inventory": inventory}


dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="storefront")
