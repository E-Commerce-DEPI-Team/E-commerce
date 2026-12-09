CREATE OR REPLACE VIEW analytics.vw_sales_performance AS
SELECT
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE order_status = 'delivered'
    ) AS delivered_orders,

    SUM(items_total_price) AS total_item_sales,

    SUM(items_total_price) FILTER (
        WHERE order_status = 'delivered'
    ) AS delivered_item_sales,

    SUM(freight_total) AS total_freight,

    SUM(freight_total) FILTER (
        WHERE order_status = 'delivered'
    ) AS delivered_freight,

    ROUND(AVG(items_total_price)::numeric, 2) AS avg_order_value,

    ROUND(
        AVG(items_total_price) FILTER (
            WHERE order_status = 'delivered'
        )::numeric,
        2
    ) AS avg_delivered_order_value

FROM analytics.fact_orders;
