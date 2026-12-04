/*
  Optional setup script for a fresh PostgreSQL database.
  Creates empty source staging tables under the dbo schema.
  Run only if these tables do not already exist (CREATE ... IF NOT EXISTS makes it safe to re-run).
  This script does not import or load CSV data.
*/

CREATE SCHEMA IF NOT EXISTS dbo;

CREATE TABLE IF NOT EXISTS dbo.olist_orders_staging (
    order_id varchar(32) NOT NULL,
    customer_id varchar(32) NOT NULL,
    order_status varchar(30) NULL,
    order_purchase_timestamp timestamp(0) NULL,
    order_approved_at timestamp(0) NULL,
    order_delivered_carrier_date timestamp(0) NULL,
    order_delivered_customer_date timestamp(0) NULL,
    order_estimated_delivery_date date NULL
);

CREATE TABLE IF NOT EXISTS dbo.olist_order_items_staging (
    order_id varchar(32) NOT NULL,
    order_item_id int NOT NULL,
    product_id varchar(32) NOT NULL,
    seller_id varchar(32) NOT NULL,
    shipping_limit_date timestamp(0) NULL,
    price decimal(18,2) NULL,
    freight_value decimal(18,2) NULL
);

CREATE TABLE IF NOT EXISTS dbo.olist_customers_staging (
    customer_id varchar(32) NOT NULL,
    customer_unique_id varchar(32) NOT NULL,
    customer_zip_code_prefix varchar(5) NULL,
    customer_city varchar(100) NULL,
    customer_state char(2) NULL
);

CREATE TABLE IF NOT EXISTS dbo.olist_products_staging (
    product_id varchar(32) NOT NULL,
    product_category_name varchar(100) NULL,
    product_name_lenght int NULL,
    product_description_lenght int NULL,
    product_photos_qty int NULL,
    product_weight_g decimal(12,2) NULL,
    product_length_cm decimal(12,2) NULL,
    product_height_cm decimal(12,2) NULL,
    product_width_cm decimal(12,2) NULL,
    product_category_name_english varchar(100) NULL
);

CREATE TABLE IF NOT EXISTS dbo.olist_sellers_staging (
    seller_id varchar(32) NOT NULL,
    seller_zip_code_prefix varchar(5) NULL,
    seller_city varchar(100) NULL,
    seller_state char(2) NULL
);

CREATE TABLE IF NOT EXISTS dbo.olist_order_payments_staging (
    order_id varchar(32) NOT NULL,
    payment_sequential int NOT NULL,
    payment_type varchar(30) NULL,
    payment_installments int NULL,
    payment_value decimal(18,2) NULL
);

CREATE TABLE IF NOT EXISTS dbo.olist_order_reviews_staging (
    review_id varchar(32) NOT NULL,
    order_id varchar(32) NOT NULL,
    review_score smallint NULL,
    review_comment_title varchar(500) NULL,
    review_comment_message text NULL,
    review_creation_date timestamp(0) NULL,
    review_answer_timestamp timestamp(0) NULL
);

CREATE TABLE IF NOT EXISTS dbo.olist_category_translation_staging (
    product_category_name varchar(100) NOT NULL,
    product_category_name_english varchar(100) NULL
);

CREATE TABLE IF NOT EXISTS dbo.olist_geolocation_staging (
    geolocation_zip_code_prefix varchar(5) NOT NULL,
    geolocation_lat decimal(18,14) NULL,
    geolocation_lng decimal(18,14) NULL,
    geolocation_city varchar(100) NULL,
    geolocation_state char(2) NULL
);
