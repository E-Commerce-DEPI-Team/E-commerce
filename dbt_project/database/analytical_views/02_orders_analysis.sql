CREATE OR REPLACE VIEW analytics.vw_orders_analysis AS
SELECT
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE order_status = 'delivered'
    ) AS delivered_orders,

    COUNT(*) FILTER (
        WHERE order_status = 'canceled'
    ) AS canceled_orders,

    ROUND(
        COUNT(*) FILTER (
            WHERE order_status = 'delivered'
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS delivery_rate,

    ROUND(
        COUNT(*) FILTER (
            WHERE order_status = 'canceled'
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS cancellation_rate,

   ROUND(
    COUNT(*)::numeric /
    NULLIF(
        COUNT(DISTINCT dc.customer_unique_id),
        0
    ),
    2
) AS avg_orders_per_customer
FROM analytics.fact_orders fo
JOIN analytics.dim_customer dc
    ON fo.customer_id = dc.customer_id;