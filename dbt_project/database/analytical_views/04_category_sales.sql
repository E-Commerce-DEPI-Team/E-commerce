CREATE OR REPLACE VIEW analytics.vw_category_sales AS

SELECT
    COALESCE(
        dp.product_category_name_english,
        'Unknown'
    ) AS product_category,

    COUNT(*) AS products_sold,

    COUNT(DISTINCT fs.product_id) AS unique_products,

    COUNT(DISTINCT fs.order_id) AS total_orders,

    SUM(fs.item_price) AS total_item_sales,

    SUM(fs.freight_value) AS total_freight,

    SUM(fs.item_total_amount) AS total_sales_including_freight,

    ROUND(AVG(fs.item_price), 2) AS avg_item_price

FROM analytics.fact_sales fs

LEFT JOIN analytics.dim_product dp
    ON fs.product_id = dp.product_id

GROUP BY
    COALESCE(
        dp.product_category_name_english,
        'Unknown'
    );