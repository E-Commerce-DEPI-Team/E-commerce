CREATE OR REPLACE VIEW analytics.vw_customer_analysis AS

WITH customer_orders AS (
    SELECT
        dc.customer_unique_id,
        COUNT(fo.order_id) AS total_orders

    FROM analytics.fact_orders fo

    INNER JOIN analytics.dim_customer dc
        ON fo.customer_id = dc.customer_id

    GROUP BY dc.customer_unique_id
)

SELECT
    COUNT(DISTINCT customer_unique_id) AS total_customers,

    COUNT(*) AS customers_with_orders,

    COUNT(*) FILTER (
        WHERE total_orders > 1
    ) AS repeat_customers,

    SUM(total_orders) AS total_orders,

    ROUND(
        AVG(total_orders),
        2
    ) AS avg_orders_per_customer

FROM customer_orders;