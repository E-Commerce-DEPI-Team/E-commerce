SELECT
    review_id,
    order_id,
    review_creation_date,
    review_answer_timestamp
FROM {{ ref('stg_order_reviews') }}
WHERE
    review_creation_date IS NOT NULL
    AND review_answer_timestamp IS NOT NULL
    AND review_answer_timestamp < review_creation_date
