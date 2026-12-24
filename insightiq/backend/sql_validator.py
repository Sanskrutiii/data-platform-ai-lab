
import sqlglot
from sqlglot import exp


ALLOWED_TABLES = {
    ("analytics", "fct_orders"),
    ("analytics", "fct_revenue_by_category"),
    ("analytics", "dim_customers"),
    ("public", "order_items"),
    ("public", "products"),
}

# Only permit functions required by our BI queries.
ALLOWED_FUNCTIONS = {
    "sum",
    "count",
    "avg",
    "min",
    "max",
    "date_trunc",
    "coalesce",
    "nullif",
    "round",
    "lower",
    "upper",
    "trim",
    "btrim",
    "concat",
    "greatest",
    "least",
    "abs",
    "row_number",
    "rank",
    "dense_rank",
}

MAX_ROWS = 500


def validate_sql(sql: str) -> str:
    """
    Validate AI-generated SQL before database execution.
    Returns normalized, validated PostgreSQL SQL.
    """

    if not sql or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    try:
        statements = [
            statement
            for statement in sqlglot.parse(sql, read="postgres")
            if statement is not None
        ]
    except sqlglot.errors.ParseError as exc:
        raise ValueError("Generated SQL could not be parsed.") from exc

    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    statement = statements[0]

    if not isinstance(statement, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")

    # Reject CTEs until scope-aware CTE validation is implemented.
    if statement.find(exp.CTE) is not None:
        raise ValueError("Common table expressions (CTEs) are not currently allowed.")

    # SELECT INTO can create a table despite being a SELECT statement.
    if statement.args.get("into") is not None:
        raise ValueError("SELECT INTO is not allowed.")

    # Validate every referenced physical table.
    for table in statement.find_all(exp.Table):
        schema_name = table.db.lower() if table.db else None
        table_name = table.name.lower()

        if table.catalog:
            raise ValueError("Cross-database table access is not allowed.")

        if (schema_name, table_name) not in ALLOWED_TABLES:
            raise ValueError(
                f"Access to table '{table}' is not allowed."
            )

    # Prevent wildcard access to potentially sensitive columns.
    for star in statement.find_all(exp.Star):
        if not isinstance(star.parent, exp.Count):
            raise ValueError("Wildcard column selection is not allowed.")

    # Protect customer email information.
    for column in statement.find_all(exp.Column):
        if column.name.lower() == "email":
            raise ValueError("Access to customer email is not allowed.")

    # Only permit explicitly approved SQL functions.
    for function in statement.find_all(exp.Func):
        if isinstance(function, exp.Anonymous):
            function_name = function.name.lower()
        else:
            function_name = function.sql_name().lower()

        if function_name not in ALLOWED_FUNCTIONS:
            raise ValueError(
                f"SQL function '{function_name}' is not allowed."
            )

    # Enforce a maximum result size.
    limit = statement.args.get("limit")

    if limit is None:
        statement = statement.limit(MAX_ROWS)

    elif isinstance(limit.expression, exp.Literal):
        if not limit.expression.is_int:
            raise ValueError("LIMIT must be an integer.")

        if int(limit.expression.this) > MAX_ROWS:
            statement = statement.limit(MAX_ROWS)

    else:
        raise ValueError("Only a numeric LIMIT is allowed.")

    return statement.sql(dialect="postgres")
