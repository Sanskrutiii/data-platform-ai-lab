SELECT
    c.customer_id,
    c.customer_name,
    c.email,
    c.city,
    c.customer_segment,
    COUNT(o.order_id) AS total_orders,
    COUNT(o.order_id) FILTER (
        WHERE o.order_status = 'COMPLETED'
    ) AS completed_orders,
    COALESCE(SUM(o.completed_revenue), 0) AS lifetime_revenue
FROM {{ ref('stg_customers') }} c
LEFT JOIN {{ ref('fct_orders') }} o
    ON c.customer_id = o.customer_id
GROUP BY
    c.customer_id,
    c.customer_name,
    c.email,
    c.city,
    c.customer_segment
