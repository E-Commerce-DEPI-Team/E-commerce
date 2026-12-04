SELECT
    LOWER({{ clean_text('order_id') }}) AS order_id,
    CAST(order_item_id AS int) AS order_item_id,
    LOWER({{ clean_text('product_id') }}) AS product_id,
    LOWER({{ clean_text('seller_id') }}) AS seller_id,
    CAST(shipping_limit_date AS timestamp(0)) AS shipping_limit_date,
    CAST(price AS decimal(18, 2)) AS item_price,
    CAST(freight_value AS decimal(18, 2)) AS freight_value
FROM {{ source('olist_staging', 'olist_order_items_staging') }}
