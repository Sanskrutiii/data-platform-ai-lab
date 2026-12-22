SELECT customer_id, TRIM(customer_name) AS customer_name,
LOWER(TRIM(email)) AS email, TRIM(city) AS city,
TRIM(customer_segment) AS customer_segment, created_at, updated_at
FROM {{ source('novamart', 'customers') }}
