CREATE TABLE IF NOT EXISTS products (
    id    int PRIMARY KEY,
    stock int NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id int NOT NULL REFERENCES products (id),
    created_at timestamptz NOT NULL DEFAULT now()
);

INSERT INTO products (id, stock) VALUES (1, 1) ON CONFLICT DO NOTHING;
