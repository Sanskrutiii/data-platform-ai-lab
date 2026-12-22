SELECT order_item_id, order_id, product_id, quantity, unit_price
FROM {{ source('novamart', 'order_items') }}
