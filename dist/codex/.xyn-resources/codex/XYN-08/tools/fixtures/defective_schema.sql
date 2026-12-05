-- Defective fixture: planted defects for the schema_review rule set.
-- The file loads in SQLite (so the linter can analyse it) and fails the review:
--   ERROR SR001, SR003, SR004, SR005, SR006, SR007
--   WARN  SR009, SR011, SR012
--   INFO  SR008, SR013

CREATE TABLE customers (
    id             INTEGER PRIMARY KEY,
    email          TEXT,                       -- SR003: unique but nullable
    full_name      TEXT NOT NULL,
    account_status TEXT NOT NULL,              -- SR007: enum-like column, no CHECK
    is_verified    TEXT NOT NULL               -- SR006: boolean stored as text
);

CREATE UNIQUE INDEX ux_customers_email ON customers (email);

-- No PRIMARY KEY declared (SR001).
CREATE TABLE orders (
    order_id       INTEGER NOT NULL,
    customer_id    INTEGER NOT NULL,
    status         TEXT CHECK (status = 'new'),   -- SR008 (info): pins a single value; also low-cardinality
    created_at     TEXT NOT NULL,              -- SR005: timestamp stored as text
    is_paid        TEXT NOT NULL,              -- SR006: boolean stored as text
    payment_status TEXT NOT NULL               -- SR007: enum-like, no CHECK
);

CREATE INDEX ix_orders_status ON orders (status);                         -- SR012: low-cardinality lead
CREATE INDEX ix_orders_status_customer ON orders (status, customer_id);   -- overlaps ix_orders_status (SR013)
CREATE INDEX ix_orders_status2 ON orders (status);                        -- SR009: duplicate index

CREATE TABLE payments (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),  -- SR004: FK not indexed; SR011: no ON DELETE
    method      TEXT NOT NULL
);
