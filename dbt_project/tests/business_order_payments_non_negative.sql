SELECT
    order_id,
    payment_sequential,
    payment_value,
    payment_installments
FROM {{ ref('stg_order_payments') }}
WHERE
    (payment_value IS NOT NULL AND payment_value < 0)
    OR
    (payment_installments IS NOT NULL AND payment_installments < 0)
    OR
    (
        payment_installments IS NOT NULL
        AND payment_installments <> FLOOR(payment_installments)
    )
