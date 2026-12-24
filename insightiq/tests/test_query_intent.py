
from insightiq.backend.sql_intent_validator import validate_query_intent


monthly_question = "Show monthly completed revenue for 2026."

correct_monthly_sql = """
SELECT
    DATE_TRUNC('month', f.order_date) AS revenue_month,
    SUM(f.completed_revenue) AS revenue
FROM analytics.fct_orders AS f
WHERE f.order_status = 'COMPLETED'
  AND f.order_date >= CAST('2026-01-01' AS DATE)
  AND f.order_date < CAST('2027-01-01' AS DATE)
GROUP BY DATE_TRUNC('month', f.order_date)
ORDER BY revenue_month
LIMIT 500
"""

incorrect_monthly_sql = """
SELECT
    SUM(f.completed_revenue) AS total_revenue
FROM analytics.fct_orders AS f
WHERE f.order_status = 'COMPLETED'
LIMIT 500
"""


def test_correct_monthly_query():
    validate_query_intent(monthly_question, correct_monthly_sql)


def test_monthly_order_count_is_accepted():
    question = "Show monthly order counts for 2026."

    sql = """
    SELECT
        DATE_TRUNC('month', f.order_date) AS order_month,
        COUNT(DISTINCT f.order_id) AS order_count
    FROM analytics.fct_orders AS f
    WHERE f.order_date >= DATE '2026-01-01'
      AND f.order_date < DATE '2027-01-01'
    GROUP BY DATE_TRUNC('month', f.order_date)
    ORDER BY order_month
    """

    validate_query_intent(question, sql)


def test_incorrect_monthly_query():
    try:
        validate_query_intent(monthly_question, incorrect_monthly_sql)
    except ValueError:
        return

    raise AssertionError("Incorrect monthly query was not rejected.")


if __name__ == "__main__":
    test_correct_monthly_query()
    print("PASS: Correct monthly revenue query accepted.")

    test_monthly_order_count_is_accepted()
    print("PASS: Monthly order count query accepted.")

    test_incorrect_monthly_query()
    print("PASS: Incorrect monthly query rejected.")
