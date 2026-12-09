"""Check the built storefront and its database-backed catalog over HTTP."""

import json
import re
import sys
from urllib.request import urlopen


def main(base: str) -> None:
    def fetch(path: str) -> bytes:
        with urlopen(base + path, timeout=10) as response:
            return response.read()

    assert json.loads(fetch("/api/health")) == {"status": "ok"}
    html = fetch("/").decode()
    entry = re.search(r'<script\b[^>]*\bsrc="(/assets/[^"]+\.js)"', html)
    assert '<div id="root"></div>' in html and entry, "Missing built storefront"
    assert fetch(entry[1]), "The storefront JavaScript was empty"
    page = json.loads(fetch("/api/products?page_size=1"))
    assert len(page["items"]) == 1 and page["page"] == 1, "No imported product"
    product = page["items"][0]
    assert product["id"] == 1 and product["description"].startswith("Synthetic ")
    print(f"Smoke passed: healthy PostgreSQL, built storefront, imported product {product['name']}.")


if __name__ == "__main__":
    main(sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8000")
