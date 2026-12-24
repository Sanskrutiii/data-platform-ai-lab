
from unittest.mock import patch

from insightiq.llm.chart_generator import generate_chart_config


@patch("insightiq.llm.chart_generator.generate_response")
def test_chart_generator_returns_valid_config(mock_generate_response):

    mock_generate_response.return_value = """
    {
        "chart_type": "metric",
        "title": "Highest Revenue Category",
        "x_key": null,
        "y_key": null,
        "label_key": "category",
        "value_key": "revenue",
        "explanation": "Shows the highest revenue category."
    }
    """

    result = generate_chart_config(
        question="Which category had the highest revenue in May 2026?",
        columns=["category", "revenue"],
        row_count=1
    )

    assert result["chart_type"] == "metric"
    assert result["title"] == "Highest Revenue Category"
    assert result["label_key"] == "category"
    assert result["value_key"] == "revenue"

    mock_generate_response.assert_called_once()
