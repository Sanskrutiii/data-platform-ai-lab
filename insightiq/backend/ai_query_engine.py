
from insightiq.llm.sql_generator import generate_sql
from insightiq.llm.chart_generator import generate_chart_config

from insightiq.backend.sql_validator import validate_sql
from insightiq.backend.database import fetch_all
from insightiq.backend.sql_intent_validator import validate_query_intent


def answer_question(question: str) -> dict:
    """
    Generate SQL, validate it, execute it,
    and generate chart configuration.
    """

    generated_sql = generate_sql(question)

    if generated_sql.strip().upper() == "UNSUPPORTED":
        return {
            "status": "unsupported",
            "question": question,
            "message": (
                "This question cannot be answered "
                "using the available database schema."
            )
        }

    validated_sql = validate_sql(generated_sql)

    validate_query_intent(
        question=question,
        sql=validated_sql,
 )

    rows = fetch_all(validated_sql)

    columns = list(rows[0].keys()) if rows else []

    if rows:
        chart_config = generate_chart_config(
            question=question,
            columns=columns,
            row_count=len(rows)
        )
    else:
        chart_config = {
            "chart_type": "table",
            "title": "No Results Found",
            "x_key": None,
            "y_key": None,
            "label_key": None,
            "value_key": None,
            "explanation": "The query returned no records."
        }

    return {
        "status": "success",
        "question": question,
        "generated_sql": validated_sql,
        "row_count": len(rows),
        "columns": columns,
        "rows": rows,
        "chart_config": chart_config
    }
