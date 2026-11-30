-- Clean fixture: every inventoried defect fixed.
-- Expected: schema_review.py exits 0 with no findings; harness builds it in memory.

CREATE TABLE customers (
    id             INTEGER PRIMARY KEY,
    email          TEXT NOT NULL,          -- NOT NULL so UNIQUE actually holds
    full_name      TEXT NOT NULL,
    account_status TEXT NOT NULL CHECK (account_status IN ('trial', 'active', 'suspended', 'closed')),
    is_verified    INTEGER NOT NULL DEFAULT 0 CHECK (is_verified IN (0, 1))
);

CREATE UNIQUE INDEX ux_customers_email ON customers (email);
CREATE INDEX ix_customers_account_status ON customers (account_status);

CREATE TABLE orders (
    id             INTEGER PRIMARY KEY,
    customer_id    INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    status         TEXT NOT NULL CHECK (status IN ('pending', 'paid', 'shipped', 'cancelled', 'refunded')),
    created_at     INTEGER NOT NULL CHECK (created_at >= 0),
    is_paid        INTEGER NOT NULL DEFAULT 0 CHECK (is_paid IN (0, 1)),
    payment_status TEXT NOT NULL CHECK (payment_status IN ('unpaid', 'authorized', 'captured', 'refunded')),
    deleted_at     INTEGER NULL
);

CREATE INDEX ix_orders_customer_created ON orders (customer_id, created_at DESC);
CREATE INDEX ix_orders_pending_created ON orders (created_at) WHERE status = 'pending';

CREATE TABLE payments (
    id         INTEGER PRIMARY KEY,
    order_id   INTEGER NOT NULL REFERENCES orders(id) ON DELETE RESTRICT,
    method     TEXT NOT NULL CHECK (method IN ('card', 'bank_transfer', 'wallet'))
);

CREATE INDEX ix_payments_order_id ON payments (order_id);
