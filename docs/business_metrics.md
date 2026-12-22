# NovaMart — Business Metrics

## 1. Project Overview

**Project:** DataPulse  
**Business domain:** Retail / E-commerce  
**Source database:** PostgreSQL — `novamart`

This document defines the business metrics used for NovaMart analytics.

## 2. Business Metrics

### 2.1 Order Status Breakdown

**Purpose:** Understand the distribution of orders across different statuses.

**SQL logic:**
- Group orders by `order_status`.
- Count the number of orders in each status.

**Query result:**

| Order Status | Total Orders |
|---|---:|
"COMPLETED"	200
"PROCESSING"	86
"PLACED"	72
"REFUNDED"	72
"CANCELLED"	70

### 2.2 Revenue by Product Category

**Purpose:** Identify which product categories generate the most revenue.

**Business definition:** Revenue is calculated using completed orders only.

**Formula:**

`Revenue = SUM(quantity × unit_price)`

**SQL logic:**
- Join orders, order_items and products.
- Filter orders with status `COMPLETED`.
- Group by product category.

**Query result:**

| Category | Revenue |
|---|---:|
"Electronics"	1928505.20
"Grocery"	1475019.18
"Fashion"	1458991.53
"Beauty"	954318.08
"Home"	552629.96

### 2.3 Monthly Revenue

**Purpose:** Track completed-order revenue over time.

**Business definition:** Revenue is aggregated monthly using the order date.

**SQL logic:**
- Join orders with order_items.
- Filter completed orders.
- Group by month of `order_date`.

**Query result:**

| Month | Revenue |
"2026-01-01"	662515.57
"2026-02-01"	339195.48
"2026-03-01"	612300.32
"2026-04-01"	571149.89
"2026-05-01"	706691.40
"2026-06-01"	489518.85
"2026-07-01"	569876.45
"2026-08-01"	587134.89
"2026-09-01"	538320.30
"2026-10-01"	518947.16
"2026-11-01"	457251.31
"2026-12-01"	316562.33

*Continue for all returned months.*

## 3. Important Business Rules

1. Only `COMPLETED` orders contribute to the current revenue metric.
2. Cancelled orders are excluded.
3. Refunded orders are excluded from this initial metric.
4. Revenue uses the order item's recorded `unit_price`, not the current product price.
5. Monthly revenue is based on `order_date`, not payment date.

## 4. Current Limitations

- Refund amounts are not separately modelled at transaction-line level.
- Revenue is a gross completed-order metric, not net revenue after refunds.
- Currency conversion and taxes are not included.
- The dataset is synthetic and generated for project demonstration.

## 5. Future Enhancements

- Net revenue and refund analytics.
- Average Order Value (AOV).
- Customer Lifetime Value (CLV).
- Month-over