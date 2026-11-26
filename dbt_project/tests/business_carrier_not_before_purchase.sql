{{ config(severity='warn') }}

SELECT
    order_id,
    order_purchase_timestamp,
    order_delivered_carrier_date
FROM {{ ref('stg_orders') }}
WHERE
    order_purchase_timestamp IS NOT NULL
    AND order_delivered_carrier_date IS NOT NULL
    AND order_delivered_carrier_date < order_purchase_timestamp
