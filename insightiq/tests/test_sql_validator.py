
from insightiq.backend.sql_validator import validate_sql


def test_valid_query():
    sql = """
        SELECT category, SUM(revenue) AS revenue
        FROM analytics.fct_revenue_by_category
        GROUP BY category
        ORDER BY revenue DESC
        LIMIT 1
    """

    result = validate_sql(sql)

    assert "fct_revenue_by_category" in result
    print("PASS: Valid query accepted")


def test_unknown_table():
    sql = "SELECT * FROM public.users"

    try:
        validate_sql(sql)
        raise AssertionError("Unknown table was accepted.")
    except ValueError:
        print("PASS: Unknown table rejected")


def test_write_query():
    sql = "DELETE FROM public.orders"

    try:
        validate_sql(sql)
        raise AssertionError("DELETE query was accepted.")
    except ValueError:
        print("PASS: Write query rejected")


def test_multiple_statements():
    sql = """
        SELECT * FROM analytics.fct_orders;
        DROP TABLE public.orders;
    """

    try:
        validate_sql(sql)
        raise AssertionError("Multiple statements were accepted.")
    except ValueError:
        print("PASS: Multiple statements rejected")


def test_email_access():
    sql = "SELECT email FROM analytics.dim_customers"

    try:
        validate_sql(sql)
        raise AssertionError("Email access was accepted.")
    except ValueError:
        print("PASS: Email access rejected")


def test_select_star_is_rejected():
    sql = "SELECT * FROM analytics.dim_customers"

    try:
        validate_sql(sql)
    except ValueError:
        return

    raise AssertionError("Wildcard selection was not rejected.")


def test_cte_is_rejected():
    sql = """
    WITH customer_data AS (
        SELECT customer_id
        FROM analytics.dim_customers
    )
    SELECT customer_id FROM customer_data
    """

    try:
        validate_sql(sql)
    except ValueError:
        return

    raise AssertionError("CTE was not rejected.")


def test_select_into_is_rejected():
    sql = """
    SELECT customer_id
    INTO public.customer_backup
    FROM analytics.dim_customers
    """

    try:
        validate_sql(sql)
    except ValueError:
        return

    raise AssertionError("SELECT INTO was not rejected.")


def test_unapproved_function_is_rejected():
    sql = "SELECT pg_sleep(10)"

    try:
        validate_sql(sql)
    except ValueError:
        return

    raise AssertionError("Unapproved function was not rejected.")


if __name__ == "__main__":
    test_valid_query()
    test_unknown_table()
    test_write_query()
    test_multiple_statements()
    test_email_access()
    test_select_star_is_rejected()
    test_cte_is_rejected()
    test_select_into_is_rejected()
    test_unapproved_function_is_rejected()
