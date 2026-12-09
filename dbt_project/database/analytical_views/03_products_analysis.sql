CREATE OR REPLACE VIEW analytics.vw_products_analysis AS

SELECT
    COUNT(*) AS total_products_sold,

    COUNT(DISTINCT fs.product_id) AS unique_products_sold,

    COUNT(DISTINCT fs.order_id) AS total_orders,

    SUM(fs.item_price) AS total_item_sales,

    SUM(fs.item_total_amount) AS total_sales_including_freight,

    ROUND(AVG(fs.item_price), 2) AS avg_product_price,

    COUNT(DISTINCT dp.product_category_name_english)
        AS unique_categories

FROM analytics.fact_sales fs

LEFT JOIN analytics.dim_product dp
    ON fs.product_id = dp.product_id;