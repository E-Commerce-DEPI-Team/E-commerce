SELECT
    {{ clean_text('geolocation_zip_code_prefix') }} AS geolocation_zip_code_prefix,
    CAST(geolocation_lat AS decimal(18, 14)) AS geolocation_lat,
    CAST(geolocation_lng AS decimal(18, 14)) AS geolocation_lng,
    LOWER({{ clean_text('geolocation_city') }}) AS geolocation_city,
    UPPER({{ clean_text('geolocation_state') }}) AS geolocation_state
FROM {{ source('olist_staging', 'olist_geolocation_staging') }}
