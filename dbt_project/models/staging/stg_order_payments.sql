SELECT
    NULLIF(TRIM(order_id), '') AS order_id,

    CAST(NULLIF(TRIM(payment_sequential), '') AS INTEGER)
        AS payment_sequential,

    NULLIF(TRIM(payment_type), '') AS payment_type,

    CAST(NULLIF(TRIM(payment_installments), '') AS INTEGER)
        AS payment_installments,

    CAST(NULLIF(TRIM(payment_value), '') AS NUMERIC(12,2))
        AS payment_value

FROM {{ source('olist_staging', 'order_payments') }}