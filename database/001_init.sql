CREATE TABLE categories (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL UNIQUE CHECK (length(trim(name)) > 0)
);

CREATE TABLE products (
    id bigint PRIMARY KEY CHECK (id > 0),
    category_id bigint NOT NULL REFERENCES categories (id),
    name text NOT NULL CHECK (length(trim(name)) > 0),
    description text NOT NULL,
    price numeric(12, 2) NOT NULL CHECK (price >= 0),
    rating numeric(3, 2) NOT NULL CHECK (rating BETWEEN 0 AND 5),
    inventory integer NOT NULL CHECK (inventory >= 0)
);

CREATE TABLE users (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    handle text NOT NULL UNIQUE
);

CREATE TABLE orders (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users (id),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE order_items (
    order_id bigint NOT NULL REFERENCES orders (id),
    product_id bigint NOT NULL REFERENCES products (id),
    quantity integer NOT NULL CHECK (quantity > 0),
    unit_price numeric(12, 2) NOT NULL CHECK (unit_price >= 0),
    PRIMARY KEY (order_id, product_id)
);

INSERT INTO users (handle) VALUES ('demo-shopper');
