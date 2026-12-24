
from unittest.mock import patch

from insightiq.backend.ai_query_engine import answer_question


@patch("insightiq.backend.ai_query_engine.generate_chart_config")
@patch("insightiq.backend.ai_query_engine.fetch_all")
@patch("insightiq.backend.ai_query_engine.generate_sql")
def test_answer_question_returns_successful_result(
    mock_generate_sql,
    mock_fetch_all,
    mock_generate_chart
):
    mock_generate_sql.return_value = """
        SELECT
            SUM(f.completed_revenue) AS revenue
        FROM analytics.fct_orders AS f
    """

    mock_fetch_all.return_value = [{"revenue": 5000}]

    mock_generate_chart.return_value = {
        "chart_type": "metric",
        "title": "Total Revenue",
        "x_key": None,
        "y_key": None,
        "label_key": None,
        "value_key": "revenue",
        "explanation": "Total revenue"
    }

    result = answer_question("Show total completed revenue.")

    assert result["status"] == "success"
    assert result["row_count"] == 1
    assert result["rows"][0]["revenue"] == 5000
    assert result["columns"] == ["revenue"]
    assert result["chart_config"]["chart_type"] == "metric"
