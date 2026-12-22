
# NovaMart Data Model

## Business domain
Retail sales and customer analytics.

## Source entities

### customers
Grain: One row per customer.
Primary key: customer_id

### products
Grain: One row per product.
Primary key: product_id

### orders
Grain: One row per order.
Primary key: order_id
Foreign key: customer_id

### order_items
Grain: One row per product line within an order.
Primary key: order_item_id
Foreign keys: order_id, product_id

### payments
Grain: One row per payment transaction.
Primary key: payment_id
Foreign key: order_id

## Initial business metrics
- Total revenue
- Total orders
- Average order value
- Revenue by product category
- Monthly revenue growth
- Customer lifetime value

## Important business rule
Cancelled orders must not contribute to completed sales revenue.
Refund handling will be defined separately.
