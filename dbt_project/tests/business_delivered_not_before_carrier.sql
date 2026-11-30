{{ config(severity='warn') }}

SELECT
    order_id,
    order_delivered_carrier_date,
    order_delivered_customer_date
FROM {{ ref('stg_orders') }}
WHERE
    order_delivered_carrier_date IS NOT NULL
    AND order_delivered_customer_date IS NOT NULL
    AND order_delivered_customer_date < order_delivered_carrier_date
