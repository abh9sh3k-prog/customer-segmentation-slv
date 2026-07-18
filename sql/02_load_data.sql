-- ============================================================
-- 02_load_data.sql
-- Loads data/*.csv into Oracle using external tables.
-- Assumes the CSVs have been placed in a directory registered
-- as ORACLE_LOAD_DIR (see CREATE DIRECTORY below) and that
-- generate_synthetic_data.py has already been run.
-- ============================================================

CREATE OR REPLACE DIRECTORY ORACLE_LOAD_DIR AS '/path/to/customer-segmentation-clv/data';

CREATE TABLE customers_ext (
    customer_id     NUMBER,
    customer_name   VARCHAR2(100),
    region          VARCHAR2(30),
    signup_date     DATE
)
ORGANIZATION EXTERNAL (
    TYPE ORACLE_LOADER
    DEFAULT DIRECTORY ORACLE_LOAD_DIR
    ACCESS PARAMETERS (
        RECORDS DELIMITED BY NEWLINE
        SKIP 1
        FIELDS TERMINATED BY ','
        OPTIONALLY ENCLOSED BY '"'
        DATE_FORMAT DATE MASK 'YYYY-MM-DD'
    )
    LOCATION ('customers.csv')
)
REJECT LIMIT UNLIMITED;

INSERT INTO customers SELECT * FROM customers_ext;

-- Repeat the same external-table pattern for products.csv -> products
-- and transactions.csv -> transactions, adjusting column lists/types.

COMMIT;
