SELECT
    NULLIF(TRIM(product_id), '') AS product_id,
    NULLIF(TRIM(product_category_name), '') AS product_category_name,

    CAST(NULLIF(TRIM(product_name_lenght), '') AS INTEGER)
        AS product_name_lenght,

    CAST(NULLIF(TRIM(product_description_lenght), '') AS INTEGER)
        AS product_description_lenght,

    CAST(NULLIF(TRIM(product_photos_qty), '') AS INTEGER)
        AS product_photos_qty,

    CAST(NULLIF(TRIM(product_weight_g), '') AS NUMERIC(12,2))
        AS product_weight_g,

    CAST(NULLIF(TRIM(product_length_cm), '') AS NUMERIC(12,2))
        AS product_length_cm,

    CAST(NULLIF(TRIM(product_height_cm), '') AS NUMERIC(12,2))
        AS product_height_cm,

    CAST(NULLIF(TRIM(product_width_cm), '') AS NUMERIC(12,2))
        AS product_width_cm

FROM {{ source('olist_staging', 'products') }}