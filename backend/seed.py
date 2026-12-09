import argparse
from urllib.parse import urlencode
from urllib.request import urlopen

from backend.catalog import MAX_PRODUCTS, store, transform


def import_catalog(upstream: str, seed: int, count: int) -> int:
    query = urlencode({"seed": seed, "count": count})
    with urlopen(f"{upstream.rstrip('/')}/synthetic/products?{query}", timeout=15) as response:
        products = transform(response.read())
    if len(products) != count:
        raise ValueError(f"Expected {count} products, received {len(products)}")
    store(products)
    return len(products)


def main() -> None:
    parser = argparse.ArgumentParser(description="Import the laboratory's synthetic catalog.")
    parser.add_argument("--upstream", default="http://127.0.0.1:8000")
    parser.add_argument("--seed", type=int, default=5250)
    parser.add_argument("--count", type=int, default=10_000)
    args = parser.parse_args()
    if not 1 <= args.count <= MAX_PRODUCTS:
        parser.error(f"--count must be between 1 and {MAX_PRODUCTS}")
    imported = import_catalog(args.upstream, args.seed, args.count)
    print(f"Imported {imported} synthetic products (seed {args.seed}).")


if __name__ == "__main__":
    main()
