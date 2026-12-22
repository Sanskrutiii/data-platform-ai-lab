WITH item_summary AS (
    SELECT
        order_id,
        SUM(quantity) AS total_items,
        SUM(quantity * unit_price) AS order_revenue
    FROM {{ ref('stg_order_items') }}
    GROUP BY order_id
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
FROM {{ ref('stg_orders') }} o
LEFT JOIN item_summary i ON o.order_id = i.order_id
