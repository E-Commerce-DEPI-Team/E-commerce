/* Run after loading the 9 source CSV files into the dbo schema. */

SELECT 'olist_customers_staging' AS table_name, COUNT(*) AS row_count
FROM dbo.olist_customers_staging

UNION ALL SELECT 'olist_orders_staging', COUNT(*) FROM dbo.olist_orders_staging
UNION ALL SELECT 'olist_order_items_staging', COUNT(*) FROM dbo.olist_order_items_staging
UNION ALL SELECT 'olist_order_payments_staging', COUNT(*) FROM dbo.olist_order_payments_staging
UNION ALL SELECT 'olist_order_reviews_staging', COUNT(*) FROM dbo.olist_order_reviews_staging
UNION ALL SELECT 'olist_products_staging', COUNT(*) FROM dbo.olist_products_staging
UNION ALL SELECT 'olist_sellers_staging', COUNT(*) FROM dbo.olist_sellers_staging
UNION ALL SELECT 'olist_geolocation_staging', COUNT(*) FROM dbo.olist_geolocation_staging
UNION ALL SELECT 'olist_category_translation_staging', COUNT(*) FROM dbo.olist_category_translation_staging

ORDER BY table_name;