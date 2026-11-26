SELECT
    order_id,
    order_item_id,
    price,
    freight_value
FROM {{ ref('stg_order_items') }}
WHERE
    (price IS NOT NULL AND price < 0)
    OR
    (freight_value IS NOT NULL AND freight_value < 0)
