-- ============================================================
-- 01_schema.sql
-- Oracle DDL for the Customer Segmentation & CLV project
-- Target: Oracle Database 19c / 21c / 23ai
-- ============================================================

CREATE TABLE customers (
    customer_id     NUMBER          PRIMARY KEY,
    customer_name   VARCHAR2(100)   NOT NULL,
    region          VARCHAR2(30),
    signup_date     DATE            NOT NULL
);

CREATE TABLE products (
    product_id      NUMBER          PRIMARY KEY,
    category        VARCHAR2(50)    NOT NULL,
    product_name    VARCHAR2(100)   NOT NULL,
    unit_price      NUMBER(10,2)    NOT NULL
);

CREATE TABLE transactions (
    order_id        NUMBER          PRIMARY KEY,
    customer_id     NUMBER          NOT NULL REFERENCES customers(customer_id),
    product_id      NUMBER          NOT NULL REFERENCES products(product_id),
    order_date      DATE            NOT NULL,
    quantity        NUMBER(5)       NOT NULL,
    unit_price      NUMBER(10,2)    NOT NULL,
    order_amount     NUMBER(12,2)   NOT NULL
);

CREATE INDEX idx_txn_customer ON transactions(customer_id);
CREATE INDEX idx_txn_date     ON transactions(order_date);

COMMENT ON TABLE customers    IS 'Customer master data with signup/acquisition date';
COMMENT ON TABLE products     IS 'Product catalog with category and unit price';
COMMENT ON TABLE transactions IS 'Order-line level transaction fact table';
