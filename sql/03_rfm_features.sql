-- ============================================================
-- 03_rfm_features.sql
-- Engineers Recency, Frequency, and Monetary features per customer
-- straight from the TRANSACTIONS fact table using CTEs and
-- analytic (window) functions.
--
-- Recency  : days since each customer's most recent order
-- Frequency: total number of distinct orders placed
-- Monetary : average order value AND lifetime revenue to date
-- ============================================================

WITH order_dates AS (
    SELECT
        customer_id,
        order_id,
        order_date,
        order_amount,
        -- window function: rank each customer's orders by recency
        ROW_NUMBER() OVER (
            PARTITION BY customer_id ORDER BY order_date DESC
        ) AS order_recency_rank,
        -- window function: running lifetime revenue per customer
        SUM(order_amount) OVER (
            PARTITION BY customer_id
            ORDER BY order_date
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS running_revenue
    FROM transactions
),
customer_last_order AS (
    SELECT customer_id, order_date AS last_order_date
    FROM order_dates
    WHERE order_recency_rank = 1
),
customer_agg AS (
    SELECT
        customer_id,
        COUNT(order_id)                    AS frequency,
        SUM(order_amount)                  AS monetary_total,
        ROUND(AVG(order_amount), 2)        AS monetary_avg,
        MIN(order_date)                    AS first_order_date,
        MAX(order_date)                    AS last_order_date
    FROM transactions
    GROUP BY customer_id
)
SELECT
    a.customer_id,
    c.customer_name,
    c.region,
    TRUNC(SYSDATE) - a.last_order_date                    AS recency_days,
    a.frequency,
    a.monetary_total,
    a.monetary_avg,
    a.last_order_date - a.first_order_date                AS customer_tenure_days,
    -- NTILE splits the customer base into RFM quintiles for scoring
    NTILE(5) OVER (ORDER BY TRUNC(SYSDATE) - a.last_order_date DESC) AS r_score,
    NTILE(5) OVER (ORDER BY a.frequency ASC)                          AS f_score,
    NTILE(5) OVER (ORDER BY a.monetary_total ASC)                     AS m_score
FROM customer_agg a
JOIN customers c ON c.customer_id = a.customer_id
ORDER BY a.customer_id;
