SELECT
    order_id,
    payment_sequential
FROM {{ ref('stg_order_payments') }}
WHERE
    payment_sequential IS NOT NULL
    AND (
        payment_sequential < 1
        OR payment_sequential <> FLOOR(payment_sequential)
    )
