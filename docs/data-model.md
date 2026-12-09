# Data model

The M2 model is implemented by [001_init.sql](../database/001_init.sql).

```mermaid
erDiagram
    CATEGORIES ||--o{ PRODUCTS : classifies
    USERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in

    CATEGORIES {
        bigint id PK
        text name UK
    }
    PRODUCTS {
        bigint id PK
        bigint category_id FK
        text name
        text description
        numeric price
        numeric rating
        integer inventory
    }
    USERS {
        bigint id PK
        text handle UK
    }
    ORDERS {
        bigint id PK
        bigint user_id FK
        timestamptz created_at
    }
    ORDER_ITEMS {
        bigint order_id PK, FK
        bigint product_id PK, FK
        integer quantity
        numeric unit_price
    }
```

Product IDs come from the simulator. PostgreSQL enforces foreign keys, unique names or handles where appropriate, nonnegative prices and stock, a 0–5 rating, and positive quantities. Price and snapshot price use `numeric(12,2)`. The composite line key identifies each product within an order. Checkout writes one line per order in M2. The baseline uses only indexes supporting primary keys and uniqueness constraints.

## Checkout transaction

1. Decrement inventory with a conditional update where the product ID matches and current inventory is positive. Concurrent updates to the same row serialize, and PostgreSQL rechecks the condition after the preceding update commits.
2. For a successful decrement, insert the order for the fixed synthetic user and a single line with quantity one and the returned product price.
3. Commit before returning an order ID. A write error rolls back both the stock update and order writes. A missing product returns 404 and exhausted stock returns 409.

Repeat purchases are separate orders. Clients should inspect the confirmation before repeating a request after an uncertain response.
