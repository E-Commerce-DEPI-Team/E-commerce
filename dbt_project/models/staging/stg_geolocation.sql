SELECT
    NULLIF(TRIM(geolocation_zip_code_prefix), '') AS geolocation_zip_code_prefix,

    CAST(NULLIF(TRIM(geolocation_lat), '') AS NUMERIC(15,12))
        AS geolocation_lat,

    CAST(NULLIF(TRIM(geolocation_lng), '') AS NUMERIC(15,12))
        AS geolocation_lng,

    NULLIF(TRIM(geolocation_city), '') AS geolocation_city,
    NULLIF(TRIM(geolocation_state), '') AS geolocation_state

FROM {{ source('olist_staging', 'geolocation') }}