SELECT
    order_id,
    order_item_id
FROM {{ ref('stg_order_items') }}
WHERE
    order_item_id IS NOT NULL
    AND (
        order_item_id < 1
        OR order_item_id <> FLOOR(order_item_id)
    )
