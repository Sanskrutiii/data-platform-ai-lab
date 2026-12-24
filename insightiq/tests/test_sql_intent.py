
from insightiq.llm.sql_generator import generate_sql


def test_monthly_revenue_preserves_month_grouping():
    sql = generate_sql(
        "Show monthly completed revenue for 2026."
    ).lower()

    assert "date_trunc" in sql
    assert "group by" in sql
    assert "order by" in sql
    assert "completed_revenue" in sql


def test_category_revenue_uses_category_grouping():
    sql = generate_sql(
        "Show revenue by product category in May 2026."
    ).lower()

    assert "group by" in sql
    assert "public.products" in sql
    assert "public.order_items" in sql


if __name__ == "__main__":
    test_monthly_revenue_preserves_month_grouping()
    test_category_revenue_uses_category_grouping()

    print("SQL intent tests passed.")
