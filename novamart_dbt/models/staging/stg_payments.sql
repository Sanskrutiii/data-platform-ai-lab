SELECT payment_id, order_id, payment_date, amount,
UPPER(TRIM(payment_status)) AS payment_status, created_at
FROM {{ source('novamart', 'payments') }}
