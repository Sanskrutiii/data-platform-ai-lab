SELECT product_id, TRIM(product_name) AS product_name,
TRIM(category) AS category, unit_price, created_at, updated_at
FROM {{ source('novamart', 'products') }}
