import random
from decimal import Decimal
from typing import Annotated

import psycopg
from pydantic import BaseModel, Field, StringConstraints, TypeAdapter

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
ProductId = Annotated[int, Field(strict=True, gt=0, le=2**63 - 1)]
MAX_PRODUCTS = 100_000
PRODUCT_CLASSES = (
    ("Books", "Notebook"),
    ("Home", "Lantern"),
    ("Outdoors", "Backpack"),
    ("Technology", "Keyboard"),
)


class UpstreamProduct(BaseModel):
    source_id: ProductId
    title: Text
    details: Text
    department: Text
    price_cents: Annotated[int, Field(strict=True, ge=0, le=999_999_999_999)]
    rating_hundredths: Annotated[int, Field(strict=True, ge=0, le=500)]
    stock: Annotated[int, Field(strict=True, ge=0, le=2**31 - 1)]


def synthetic_products(seed: int, count: int) -> list[dict]:
    rng = random.Random(seed)
    products = []
    for product_id in range(1, count + 1):
        category, name = rng.choice(PRODUCT_CLASSES)
        products.append({
            "source_id": product_id,
            "title": f" {name} {product_id:05d} ",
            "details": f"Synthetic {name.lower()} for the catalog lab.",
            "department": f" {category.upper()} ",
            "price_cents": rng.randint(299, 49_999),
            "rating_hundredths": rng.randint(100, 500),
            "stock": rng.randint(5, 30),
        })
    return products


def transform(payload: bytes) -> list[tuple[int, str, str, str, Decimal, Decimal, int]]:
    records = TypeAdapter(list[UpstreamProduct]).validate_json(payload)
    if len({record.source_id for record in records}) != len(records):
        raise ValueError("Upstream response contains duplicate product IDs")
    return [
        (
            record.source_id,
            record.department.title(),
            record.title,
            record.details,
            Decimal(record.price_cents) / 100,
            Decimal(record.rating_hundredths) / 100,
            record.stock,
        )
        for record in records
    ]


def store(products: list[tuple]) -> None:
    categories = sorted({product[1] for product in products})
    with psycopg.connect(connect_timeout=5) as conn, conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO categories (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
            [(category,) for category in categories],
        )
        ids = dict(conn.execute("SELECT name, id FROM categories").fetchall())
        cursor.executemany(
            """
            INSERT INTO products (id, category_id, name, description, price, rating, inventory)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO UPDATE SET
                category_id = EXCLUDED.category_id, name = EXCLUDED.name,
                description = EXCLUDED.description, price = EXCLUDED.price, rating = EXCLUDED.rating
            """,
            [(pid, ids[category], *fields) for pid, category, *fields in products],
        )
