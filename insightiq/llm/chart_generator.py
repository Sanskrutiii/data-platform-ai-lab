
import json
import re

from insightiq.llm.gemini_client import generate_response


ALLOWED_CHART_TYPES = {
    "metric",
    "bar",
    "line",
    "pie",
    "table",
}


def clean_json(response: str) -> str:
    result = response.strip()

    result = re.sub(
        r"^```(?:json)?\s*",
        "",
        result,
        flags=re.IGNORECASE
    )

    result = re.sub(r"\s*```$", "", result)

    return result.strip()


def generate_chart_config(
    question: str,
    columns: list[str],
    row_count: int
) -> dict:

    prompt = f"""
You are the visualization engine for InsightIQ,
an AI-powered business intelligence application.

Analyze the user's question and SQL result structure.
Recommend the most appropriate visualization.

USER QUESTION:
{question}

AVAILABLE RESULT COLUMNS:
{columns}

NUMBER OF RESULT ROWS:
{row_count}

SUPPORTED CHART TYPES:
- metric: Highlight one important value.
- bar: Compare categories or groups.
- line: Show trends over time.
- pie: Show proportions or shares.
- table: Display detailed records.

RULES:
1. Choose only one chart type.
2. Use only columns provided above.
3. Never invent column names.
4. For a single-row result containing a descriptive
   category and a numeric value, prefer metric.
5. For multiple categories and numeric values, prefer bar.
6. For time-based trends, prefer line.
7. Use pie only when showing meaningful proportions.
8. If no suitable visualization exists, use table.
9. Return valid JSON only.

REQUIRED JSON FORMAT:
{{
    "chart_type": "metric",
    "title": "Revenue by Category",
    "x_key": null,
    "y_key": null,
    "label_key": "category",
    "value_key": "revenue",
    "explanation": "Highlights the highest revenue category."
}}
"""

    response = generate_response(prompt)

    try:
        config = json.loads(clean_json(response))
    except json.JSONDecodeError as exc:
        raise ValueError(
            "Gemini returned invalid chart configuration JSON."
        ) from exc

    chart_type = config.get("chart_type")

    if chart_type not in ALLOWED_CHART_TYPES:
        raise ValueError("Unsupported chart type returned by Gemini.")

    # Check that all referenced columns actually exist.
    for key in ["x_key", "y_key", "label_key", "value_key"]:
        column = config.get(key)

        if column is not None and column not in columns:
            raise ValueError(
                f"Chart configuration references unknown column: {column}"
            )

    if chart_type == "metric":
        if not config.get("value_key"):
            raise ValueError("Metric chart requires a value_key.")

    # if chart_type in {"bar", "line", "pie"}:
    #     if not config.get("x_key") or not config.get("y_key"):
    #         raise ValueError(
    #             f"{chart_type} chart requires x_key and y_key."
    #         )
    if chart_type in {"bar", "line"}:
        if not config.get("x_key") or not config.get("y_key"):
            raise ValueError(
            f"{chart_type} chart requires x_key and y_key."
        )

    if chart_type == "pie":
        # Pie charts can use label_key/value_key.
        if not config.get("x_key"):
            config["x_key"] = config.get("label_key")

        if not config.get("y_key"):
            config["y_key"] = config.get("value_key")

        if not config.get("x_key") or not config.get("y_key"):
            raise ValueError(
                "Pie chart requires category and numeric value columns."
            )

    return config
