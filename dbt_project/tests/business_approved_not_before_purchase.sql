SELECT
    order_id,
    order_purchase_timestamp,
    order_approved_at
FROM {{ ref('stg_orders') }}
WHERE
    order_purchase_timestamp IS NOT NULL
    AND order_approved_at IS NOT NULL
    AND order_approved_at < order_purchase_timestamp
