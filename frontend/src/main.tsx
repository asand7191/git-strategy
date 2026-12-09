import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

type Product = {
  id: number;
  name: string;
  description: string;
  category: string;
  price: string;
  rating: string;
  inventory: number;
};

type Page = { items: Product[]; page: number; has_more: boolean };
type Order = { order_id: number; inventory: number };

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, options);
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === "string" ? body.detail : "The request failed. Check your inputs and try again.");
  }
  return response.json();
}

function App() {
  const [categories, setCategories] = useState<string[]>([]);
  const [categoryError, setCategoryError] = useState("");
  const [filters, setFilters] = useState("");
  const [page, setPage] = useState(1);
  const [results, setResults] = useState<Page | null>(null);
  const [loading, setLoading] = useState(true);
  const [catalogError, setCatalogError] = useState("");
  const [purchaseError, setPurchaseError] = useState("");
  const [pendingId, setPendingId] = useState<number | null>(null);
  const [confirmation, setConfirmation] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    request<string[]>("/api/categories", { signal: controller.signal })
      .then(setCategories)
      .catch((error: Error) => {
        if (!controller.signal.aborted) setCategoryError(error.message);
      });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    const query = new URLSearchParams(filters);
    query.set("page", String(page));
    setLoading(true);
    setCatalogError("");
    request<Page>(`/api/products?${query}`, { signal: controller.signal })
      .then(setResults)
      .catch((error: Error) => {
        if (!controller.signal.aborted) {
          setResults(null);
          setCatalogError(error.message);
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, [filters, page]);

  function applyFilters(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const next = new URLSearchParams();
    for (const [key, value] of new FormData(event.currentTarget)) {
      const cleaned = String(value).trim();
      if (cleaned) next.set(key, cleaned);
    }
    setFilters(next.toString());
    setPage(1);
  }

  async function buy(product: Product) {
    setPendingId(product.id);
    setPurchaseError("");
    setConfirmation("");
    try {
      const order = await request<Order>("/api/checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ product_id: product.id }),
      });
      setResults((current) => current && {
        ...current,
        items: current.items.map((item) => item.id === product.id
          ? { ...item, inventory: order.inventory }
          : item),
      });
      setConfirmation(`Order ${order.order_id} placed for ${product.name}.`);
    } catch (error) {
      setPurchaseError(error instanceof Error ? error.message : "Purchase failed.");
    } finally {
      setPendingId(null);
    }
  }

  return (
    <main>
      <header>
        <p className="course">MSIT 5250 / Performance Engineering</p>
        <h1>Product catalog</h1>
        <p>Browse synthetic products and simulate a one-item purchase.</p>
      </header>

      <form onSubmit={applyFilters} aria-label="Catalog filters">
        <label className="search">Search<input name="q" type="search" maxLength={100} placeholder="Name or description" /></label>
        <label>Category<select name="category" disabled={!!categoryError}>
          <option value="">All categories</option>
          {categories.map((category) => <option key={category}>{category}</option>)}
        </select></label>
        <label>Min price ($)<input name="min_price" type="number" min="0" step="0.01" placeholder="0.00" /></label>
        <label>Max price ($)<input name="max_price" type="number" min="0" step="0.01" /></label>
        <label>Min rating<select name="min_rating" defaultValue="">
          <option value="">Any rating</option>
          {[1, 2, 3, 4, 5].map((rating) => <option key={rating} value={rating}>{rating}+</option>)}
        </select></label>
        <button type="submit" disabled={pendingId !== null}>Apply filters</button>
      </form>

      {categoryError && <p role="alert">Categories could not load. {categoryError}</p>}
      {catalogError && <p role="alert">{catalogError}</p>}
      {purchaseError && <p role="alert">{purchaseError}</p>}
      {confirmation && <p className="confirmation" role="status">{confirmation}</p>}
      {loading && <p role="status">Loading products…</p>}

      {!loading && results && <>
        {results.items.length ? (
          <div className="table-scroll">
            <table aria-label="Products">
              <thead><tr><th scope="col">Product</th><th scope="col">Category</th>
                <th scope="col">Price</th><th scope="col">Rating</th><th scope="col">Stock</th>
                <th scope="col">Purchase</th></tr></thead>
              <tbody>
                {results.items.map((product) => <tr key={product.id}>
                  <td><strong>{product.name}</strong><small>{product.description}</small></td>
                  <td>{product.category}</td><td>${product.price}</td>
                  <td>{product.rating} / 5</td><td>{product.inventory}</td>
                  <td><button type="button" aria-label={`Buy ${product.name}`}
                    disabled={pendingId !== null || product.inventory === 0} onClick={() => void buy(product)}>
                    {pendingId === product.id ? "Purchasing…" : product.inventory === 0 ? "Sold out" : "Buy one"}
                  </button></td>
                </tr>)}
              </tbody>
            </table>
          </div>
        ) : <p>No products match these filters.</p>}
        <nav aria-label="Catalog pages">
          <button type="button" onClick={() => setPage(page - 1)} disabled={page === 1 || pendingId !== null}>Previous</button>
          <span>Page {results.page}</span>
          <button type="button" onClick={() => setPage(page + 1)} disabled={!results.has_more || pendingId !== null}>Next</button>
        </nav>
      </>}
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
