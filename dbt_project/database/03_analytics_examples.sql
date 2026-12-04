/* Example analytical queries after dbt build.
   Replace analytics with the target schema configured in profiles.yml if needed.
*/

-- 1) Monthly sales by product category and customer state.
SELECT
    d.calendar_year,
    d.calendar_month,
    p.product_category_name_english,
    c.customer_state,
    COUNT(DISTINCT f.order_id) AS orders_count,
    COUNT(*) AS order_lines_count,
    SUM(f.item_price) AS item_revenue,
    SUM(f.freight_value) AS freight_revenue,
    SUM(f.item_total_amount) AS gross_item_plus_freight
FROM analytics.fact_sales AS f
LEFT JOIN analytics.dim_date AS d
    ON f.purchase_date_key = d.date_key
LEFT JOIN analytics.dim_product AS p
    ON f.product_id = p.product_id
LEFT JOIN analytics.dim_customer AS c
    ON f.customer_id = c.customer_id
GROUP BY
    d.calendar_year,
    d.calendar_month,
    p.product_category_name_english,
    c.customer_state
ORDER BY
    d.calendar_year,
    d.calendar_month,
    gross_item_plus_freight DESC;

-- 2) Payment value by payment type.
SELECT
    payment_type,
    COUNT(*) AS payment_records,
    COUNT(DISTINCT order_id) AS orders_count,
    SUM(payment_value) AS total_payment_value
FROM analytics.fact_payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;

-- 3) Average review score by order status.
SELECT
    order_status,
    COUNT(*) AS review_count,
    AVG(CAST(review_score AS decimal(10,2))) AS average_review_score
FROM analytics.fact_reviews
GROUP BY order_status
ORDER BY review_count DESC;
