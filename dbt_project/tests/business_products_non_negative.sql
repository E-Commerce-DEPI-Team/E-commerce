SELECT
    product_id,
    product_name_lenght,
    product_description_lenght,
    product_photos_qty,
    product_weight_g,
    product_length_cm,
    product_height_cm,
    product_width_cm
FROM {{ ref('stg_products') }}
WHERE
    (product_name_lenght IS NOT NULL AND product_name_lenght < 0)
    OR (product_description_lenght IS NOT NULL AND product_description_lenght < 0)
    OR (product_photos_qty IS NOT NULL AND product_photos_qty < 0)
    OR (product_weight_g IS NOT NULL AND product_weight_g < 0)
    OR (product_length_cm IS NOT NULL AND product_length_cm < 0)
    OR (product_height_cm IS NOT NULL AND product_height_cm < 0)
    OR (product_width_cm IS NOT NULL AND product_width_cm < 0)
