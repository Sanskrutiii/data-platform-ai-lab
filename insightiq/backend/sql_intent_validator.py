
import re


def validate_query_intent(question: str, sql: str) -> None:
    q = question.lower()
    query = re.sub(r"\s+", " ", sql.lower())

    monthly_requested = bool(re.search(
        r"\b(monthly|month by month|by month|per month|each month|every month|month-over-month)\b",
        q
    ))

    revenue_requested = bool(re.search(r"\b(revenue|sales|turnover)\b", q))
    order_count_requested = bool(re.search(
        r"\b(order count|number of orders|orders per month|monthly orders)\b",
        q
    ))

    if monthly_requested:
        if not re.search(r"date_trunc\s*\(\s*['\"]month['\"]", query):
            raise ValueError(
                "Question requires monthly grouping, but SQL does not use DATE_TRUNC('month')."
            )

        if "group by" not in query:
            raise ValueError("Question requires monthly grouping, but SQL has no GROUP BY.")

        if revenue_requested and "sum(" not in query:
            raise ValueError("Monthly revenue requires SUM aggregation.")

        if order_count_requested and not re.search(
            r"count\s*\(\s*(distinct\s+)?",
            query
        ):
            raise ValueError("Monthly order counts require COUNT aggregation.")

    category_requested = bool(re.search(
        r"\b(by|per|each|across)\s+(product\s+)?categories?\b"
        r"|\bcategories?\s+(share|breakdown|performance)\b",
        q
    ))

    if category_requested:
        if "public.products" not in query:
            raise ValueError("Category analysis must use the products table.")

        if "group by" not in query or "category" not in query:
            raise ValueError("Category analysis requires grouping by category.")

    ranking_requested = bool(re.search(
        r"\b(highest|lowest|top|bottom|best|worst)\b", q
    ))

    if ranking_requested and "order by" not in query:
        raise ValueError("Ranking questions require ORDER BY.")

    year_match = re.search(r"\b(20\d{2})\b", q)

    if monthly_requested and year_match:
        year = int(year_match.group(1))

        if f"{year}-01-01" not in query or f"{year + 1}-01-01" not in query:
            raise ValueError("Monthly yearly analysis must cover the complete requested year.")
