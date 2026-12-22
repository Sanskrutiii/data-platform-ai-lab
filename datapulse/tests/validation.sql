
-- CHECK 1: Every order must have a valid customer
SELECT COUNT(*) AS invalid_orders
FROM orders o
LEFT JOIN customers c
    ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;


-- CHECK 2: Every order item must have a valid order and product
SELECT COUNT(*) AS invalid_order_items
FROM order_items oi
LEFT JOIN orders o ON oi.order_id = o.order_id
LEFT JOIN products p ON oi.product_id = p.product_id
WHERE o.order_id IS NULL
   OR p.product_id IS NULL;


-- CHECK 3: No duplicate product entries per order
SELECT order_id, product_id, COUNT(*)
FROM order_items
GROUP BY order_id, product_id
HAVING COUNT(*) > 1;


-- CHECK 4: No invalid quantities or prices
SELECT COUNT(*) AS invalid_items
FROM order_items
WHERE quantity <= 0
   OR unit_price < 0;
