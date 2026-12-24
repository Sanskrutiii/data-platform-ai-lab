
import re

from insightiq.llm.gemini_client import generate_response


DATABASE_SCHEMA = """
DATABASE: PostgreSQL
PURPOSE: Business intelligence for the NovaMart retail dataset.

APPROVED TABLES AND COLUMNS:

1. analytics.fct_orders
   - order_id: bigint
   - customer_id: bigint
   - order_date: timestamp
   - order_status: text
   - total_items: bigint
   - order_revenue: numeric
   - completed_revenue: numeric

   BUSINESS RULES:
   - One row represents an order.
   - Only order_status = 'COMPLETED' counts as completed revenue.
   - completed_revenue is already zero for non-completed orders.

2. analytics.fct_revenue_by_category
   - category: text
   - revenue: numeric
   - units_sold: bigint
   - completed_orders: bigint

   BUSINESS RULES:
   - Pre-aggregated category performance.
   - Contains overall category totals, not monthly breakdowns.
   - Use for questions about overall category performance.

3. analytics.dim_customers
   - customer_id: bigint
   - customer_name: text
   - email: text
   - city: text
   - customer_segment: text
   - total_orders: bigint
   - completed_orders: bigint
   - lifetime_revenue: numeric

   BUSINESS RULES:
   - One row represents a customer.
   - Use lifetime_revenue for customer lifetime value.
   - Do not retrieve or expose email addresses.

4. public.order_items
   - order_item_id: bigint
   - order_id: bigint
   - product_id: bigint
   - quantity: integer
   - unit_price: numeric

5. public.products
   - product_id: bigint
   - product_name: text
   - category: text
   - unit_price: numeric
   - created_at: timestamp
   - updated_at: timestamp

RELATIONSHIPS:
- fct_orders.order_id = order_items.order_id
- order_items.product_id = products.product_id

IMPORTANT BUSINESS RULES:
- For category revenue by a particular month, join fct_orders,
  public.order_items and public.products.
- Filter fct_orders.order_status = 'COMPLETED'.
- Calculate category revenue using SUM(order_items.quantity * order_items.unit_price).
- For month filters, use half-open date ranges:
  order_date >= start_date AND order_date < next_month_start.
- Never use the overall category mart for a month-specific question.
"""


def clean_sql(response: str) -> str:
    """Remove optional Markdown code fences from generated SQL."""

    sql = response.strip()

    sql = re.sub(
        r"^```(?:sql)?\s*",
        "",
        sql,
        flags=re.IGNORECASE,
    )

    sql = re.sub(r"\s*```$", "", sql)

    return sql.strip()


def generate_sql(question: str) -> str:
    """Generate a PostgreSQL query from a business question."""

    prompt = f"""
You are the SQL generation engine for InsightIQ.

Your task is to convert a user's business question into PostgreSQL SQL.

DATABASE SCHEMA:
{DATABASE_SCHEMA}

EXAMPLES OF CORRECT QUERY INTENT:

Question: Show monthly completed revenue for 2026.

Expected SQL pattern:
SELECT
    DATE_TRUNC('month', order_date) AS revenue_month,
    SUM(completed_revenue) AS revenue
FROM analytics.fct_orders
WHERE order_status = 'COMPLETED'
  AND order_date >= DATE '2026-01-01'
  AND order_date < DATE '2027-01-01'
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY revenue_month;

Question: Show revenue by product category in May 2026.

Expected SQL pattern:
Join fct_orders, order_items and products.
Filter completed orders within May 2026.
Group by product category.
Calculate SUM(quantity * unit_price).

Question: Show each category's share of total revenue.

Expected SQL pattern:
Join the detailed order tables.
Group by category.
Calculate category revenue and percentage of total revenue.
Return all categories.

USER QUESTION:
{question}

RULES:
1. Generate exactly one SQL query.
2. Only generate SELECT or WITH ... SELECT queries.
3. Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
   CREATE, TRUNCATE or other write operations.
4. Only use the approved tables and columns listed above.
5. Never query system tables or information_schema.
6. Never retrieve customer email addresses.
7. Use explicit table aliases.
8. Use meaningful column aliases.
9. Do not invent columns, tables or relationships.
10. Apply the business rules described in the schema.
11. For ranking questions, use ORDER BY and LIMIT where appropriate.
12. Do not add a LIMIT if it would change the meaning of an aggregate.
13. Preserve the exact analytical intent of the user's question.
14. If the user asks for monthly revenue, you MUST:
    - Group results by month.
    - Use DATE_TRUNC('month', order_date).
    - Return a month column and a revenue column.
    - ORDER BY month chronologically.
    - Never return one overall revenue total.

15. If the user asks for monthly order counts:
    - Group by month.
    - Use COUNT(DISTINCT order_id).
    - Return month and order_count.

16. If the user asks for revenue by category:
    - Group by product category.
    - Return category and revenue.

17. If the user asks for category share or percentage:
    - Return category, revenue and percentage share.
    - Calculate percentage using a window aggregate or equivalent.
    - Do not return only one category.

18. If the user asks for highest or lowest:
    - Apply the correct descending or ascending ranking.
    - Return the requested winner or number of winners.

19. Do not silently remove requested dimensions such as month,
    category, customer, city or year.

20. For monthly trends, use the detailed tables when required.
    Do not use an all-time pre-aggregated table for monthly
    breakdowns.

21. If a question asks for an unsupported business concept,
    return exactly UNSUPPORTED.
22. Return SQL only, without explanation or Markdown.

If the question cannot be answered using the supplied schema,
return exactly:
UNSUPPORTED
"""

    response = generate_response(prompt)

    return clean_sql(response)
