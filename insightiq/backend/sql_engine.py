from insightiq.backend.database import fetch_all

QUERIES = {
    "total_revenue": """
        SELECT COALESCE(SUM(completed_revenue), 0) AS total_revenue
        FROM analytics.fct_orders
    """,

    "category_performance": """
        SELECT category, revenue, units_sold, completed_orders
        FROM analytics.fct_revenue_by_category
        ORDER BY revenue DESC
    """,

    "top_category": """
        SELECT category, revenue, units_sold, completed_orders
        FROM analytics.fct_revenue_by_category
        ORDER BY revenue DESC
    """,

    "monthly_top_category": """
        WITH monthly_category_revenue AS (
            SELECT
                DATE_TRUNC('month', o.order_date)::date AS revenue_month,
                p.category,
                SUM(oi.quantity * oi.unit_price) AS revenue,
                SUM(oi.quantity) AS units_sold,
                COUNT(DISTINCT o.order_id) AS completed_orders
            FROM analytics.fct_orders o
            JOIN public.order_items oi
                ON o.order_id = oi.order_id
            JOIN public.products p
                ON oi.product_id = p.product_id
            WHERE o.order_status = 'COMPLETED'
            GROUP BY
                DATE_TRUNC('month', o.order_date),
                p.category
        ),
        ranked_categories AS (
            SELECT *,
                ROW_NUMBER() OVER (
                    PARTITION BY revenue_month
                    ORDER BY revenue DESC
                ) AS category_rank
            FROM monthly_category_revenue
        )
        SELECT
            revenue_month,
            category,
            revenue,
            units_sold,
            completed_orders
        FROM ranked_categories
        WHERE category_rank = 1
        ORDER BY revenue_month
    """,

    "top_customers": """
        SELECT
            customer_name,
            city,
            customer_segment,
            total_orders,
            completed_orders,
            lifetime_revenue
        FROM analytics.dim_customers
        ORDER BY lifetime_revenue DESC
        LIMIT 10
    """,

    "monthly_revenue": """
        SELECT
            DATE_TRUNC('month', order_date)::date AS revenue_month,
            ROUND(SUM(completed_revenue), 2) AS revenue
        FROM analytics.fct_orders
        WHERE order_date >= DATE_TRUNC('month', CURRENT_DATE) - INTERVAL '5 months'
          AND order_date < DATE_TRUNC('month', CURRENT_DATE) + INTERVAL '1 month'
        GROUP BY DATE_TRUNC('month', order_date)
        ORDER BY revenue_month
    """,
}


INTENTS = {
    "total_revenue": [
        "total revenue", "overall revenue", "how much revenue",
        "revenue generated", "sales revenue",
    ],
    "category_performance": [
        "revenue by category", "category performance",
        "categories", "product categories",
    ],
    "top_category": [
        "best category", "top category", "highest category",
        "which product category", "best performing category",
        "best-performing category", "which category",
    ],
    "top_customers": [
        "top customers", "best customers", "highest value customers",
        "customer ranking",
    ],
    "monthly_revenue": [
        "monthly revenue", "revenue trend", "revenue over time",
        "last month", "this month", "month wise",
    ],
}


def identify_metric(question: str) -> str | None:
    normalized = question.lower().strip()

    # Detect questions that combine category ranking and monthly analysis.
    monthly_terms = ["by month", "per month", "each month", "monthly"]
    category_terms = ["category", "categories"]
    ranking_terms = ["best", "top", "highest", "perform"]

    has_month = any(term in normalized for term in monthly_terms)
    has_category = any(term in normalized for term in category_terms)
    has_ranking = any(term in normalized for term in ranking_terms)

    if has_month and has_category and has_ranking:
        return "monthly_top_category"

    priority = [
        "top_category",
        "top_customers",
        "category_performance",
        "monthly_revenue",
        "total_revenue",
    ]

    for metric_id in priority:
        for phrase in INTENTS[metric_id]:
            if phrase in normalized:
                return metric_id

    return None


def run_metric(metric_id: str) -> dict:
    if metric_id not in QUERIES:
        raise ValueError("Unsupported metric.")

    rows = fetch_all(QUERIES[metric_id])

    titles = {
        "total_revenue": "Total completed revenue",
        "category_performance": "Revenue by category",
        "top_category": "Best-performing category",
        "monthly_top_category": "Best category by month",
        "top_customers": "Top 10 customers",
        "monthly_revenue": "Monthly revenue trend",
    }

    chart_types = {
        "total_revenue": "metric",
        "category_performance": "bar",
        "top_category": "bar",
        "monthly_top_category": "monthly_category",
        "top_customers": "bar",
        "monthly_revenue": "line",
    }

    return {
        "metric_id": metric_id,
        "title": titles[metric_id],
        "chart_type": chart_types[metric_id],
        "rows": rows,
    }
