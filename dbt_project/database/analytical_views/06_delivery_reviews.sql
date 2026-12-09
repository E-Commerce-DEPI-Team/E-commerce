CREATE OR REPLACE VIEW analytics.vw_delivery_reviews AS

SELECT
    COUNT(*) FILTER (
        WHERE delivery_days IS NOT NULL
    ) AS delivered_orders,

    ROUND(
        AVG(delivery_days)::numeric,
        2
    ) AS avg_delivery_days,

    COUNT(*) FILTER (
        WHERE is_late_delivery = 1
    ) AS late_orders,

    ROUND(
        COUNT(*) FILTER (
            WHERE is_late_delivery = 1
        ) * 100.0 /
        NULLIF(
            COUNT(*) FILTER (
                WHERE is_late_delivery IS NOT NULL
            ),
            0
        ),
        2
    ) AS late_delivery_rate,

    (
        SELECT COUNT(*)
        FROM analytics.fact_reviews
    ) AS total_reviews,

    (
        SELECT ROUND(AVG(review_score)::numeric, 2)
        FROM analytics.fact_reviews
    ) AS avg_review_score

FROM analytics.fact_orders;