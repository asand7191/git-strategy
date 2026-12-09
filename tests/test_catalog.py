import json
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.catalog import synthetic_products, transform


def test_deterministic_transform():
    first = synthetic_products(5250, 20)
    assert first == synthetic_products(5250, 20)
    assert first != synthetic_products(5251, 20)
    assert len(first) == 20
    assert transform(json.dumps([{
        "source_id": 5, "title": " Lantern ", "details": " Synthetic lighting ",
        "department": " HOME ", "price_cents": 1234, "rating_hundredths": 425, "stock": 3,
    }]).encode()) == [(5, "Home", "Lantern", "Synthetic lighting", Decimal("12.34"), Decimal("4.25"), 3)]


def test_invalid_upstream_records_are_rejected():
    record = synthetic_products(5250, 1)[0]
    with pytest.raises(ValidationError):
        transform(json.dumps([record | {"stock": -1}]).encode())
    with pytest.raises(ValueError, match="duplicate"):
        transform(json.dumps([record, record]).encode())
