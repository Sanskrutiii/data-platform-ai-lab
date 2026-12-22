{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='delete+insert'
) }}

WITH item_summary AS (
    SELECT
        order_id,
        SUM(quantity) AS total_items,
        SUM(quantity * unit_price) AS order_revenue
    FROM {{ ref('stg_order_items') }}
    GROUP BY order_id
),

orders AS (
    SELECT *
    FROM {{ ref('stg_orders') }}

    {% if is_incremental() %}
        WHERE order_id > (
            SELECT COALESCE(MAX(order_id), 0)
            FROM {{ this }}
        )
    {% endif %}
)

SELECT
    o.order_id,
    o.customer_id,
    o.order_date,
    o.order_status,
    COALESCE(i.total_items, 0) AS total_items,
    COALESCE(i.order_revenue, 0) AS order_revenue,
    CASE
        WHEN o.order_status = 'COMPLETED'
        THEN COALESCE(i.order_revenue, 0)
        ELSE 0
    END AS completed_revenue
FROM orders o
LEFT JOIN item_summary i
    ON o.order_id = i.order_id