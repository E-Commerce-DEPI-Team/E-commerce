SELECT
    NULLIF(TRIM(review_id), '') AS review_id,
    NULLIF(TRIM(order_id), '') AS order_id,

    CAST(NULLIF(TRIM(review_score), '') AS INTEGER)
        AS review_score,

    NULLIF(TRIM(review_comment_title), '') AS review_comment_title,
    NULLIF(TRIM(review_comment_message), '') AS review_comment_message,

    CAST(NULLIF(TRIM(review_creation_date), '') AS TIMESTAMP)
        AS review_creation_date,

    CAST(NULLIF(TRIM(review_answer_timestamp), '') AS TIMESTAMP)
        AS review_answer_timestamp

FROM {{ source('olist_staging', 'order_reviews') }}