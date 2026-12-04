SELECT
    LOWER({{ clean_text('order_id') }}) AS order_id,
    CAST(payment_sequential AS int) AS payment_sequential,
    LOWER({{ clean_text('payment_type') }}) AS payment_type,
    CAST(payment_installments AS int) AS payment_installments,
    CAST(payment_value AS decimal(18, 2)) AS payment_value
FROM {{ source('olist_staging', 'olist_order_payments_staging') }}
