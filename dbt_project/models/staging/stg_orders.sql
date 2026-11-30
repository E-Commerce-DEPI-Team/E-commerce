SELECT
    NULLIF(TRIM(order_id), '') AS order_id,
    NULLIF(TRIM(customer_id), '') AS customer_id,
    NULLIF(TRIM(order_status), '') AS order_status,

    CAST(NULLIF(TRIM(order_purchase_timestamp), '') AS TIMESTAMP)
        AS order_purchase_timestamp,

    CAST(NULLIF(TRIM(order_approved_at), '') AS TIMESTAMP)
        AS order_approved_at,

    CAST(NULLIF(TRIM(order_delivered_carrier_date), '') AS TIMESTAMP)
        AS order_delivered_carrier_date,

    CAST(NULLIF(TRIM(order_delivered_customer_date), '') AS TIMESTAMP)
        AS order_delivered_customer_date,

    CAST(NULLIF(TRIM(order_estimated_delivery_date), '') AS DATE)
        AS order_estimated_delivery_date

FROM {{ source('olist_staging', 'orders') }}