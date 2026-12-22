SELECT order_id, customer_id, order_date,
UPPER(TRIM(order_status)) AS order_status, created_at, updated_at
FROM {{ source('novamart', 'orders') }}
