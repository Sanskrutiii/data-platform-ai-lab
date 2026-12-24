
import pandas as pd
import plotly.express as px
import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="InsightIQ | Business Intelligence",
    page_icon="📊",
    layout="wide",
)


def format_value(value):
    """Format numeric values for business reporting."""

    if isinstance(value, (int, float)):
        return f"INR {value:,.2f}"

    return str(value)


def render_metric(df, config):
    """Render a single KPI or winning category."""

    value_key = config.get("value_key")
    label_key = config.get("label_key")

    if value_key not in df.columns:
        st.error("Metric value column is unavailable.")
        return

    value = df.iloc[0][value_key]

    if label_key and label_key in df.columns:
        label = df.iloc[0][label_key]

        st.metric(
            label=config.get("title", "Business Result"),
            value=str(label),
        )

        st.caption(f"{value_key.replace('_', ' ').title()}: {format_value(value)}")

    else:
        st.metric(
            label=config.get("title", "Business Metric"),
            value=format_value(value),
        )


def render_chart(df, config):
    """Render a chart based on AI-generated configuration."""

    chart_type = config.get("chart_type")
    title = config.get("title", "InsightIQ Report")

    x_key = config.get("x_key")
    y_key = config.get("y_key")

    st.subheader(title)

    if config.get("explanation"):
        st.caption(config["explanation"])

    if chart_type == "metric":
        render_metric(df, config)

    elif chart_type == "bar":
        if x_key not in df.columns or y_key not in df.columns:
            st.error("Invalid columns in bar chart configuration.")
            return

        st.bar_chart(
            df,
            x=x_key,
            y=y_key,
            use_container_width=True,
        )

    elif chart_type == "line":
        if x_key not in df.columns or y_key not in df.columns:
            st.error("Invalid columns in line chart configuration.")
            return

        chart_df = df.copy()
        chart_df[x_key] = pd.to_datetime(
            chart_df[x_key],
            errors="coerce",
        )

        chart_df = chart_df.dropna(subset=[x_key])

        st.line_chart(
            chart_df,
            x=x_key,
            y=y_key,
            use_container_width=True,
        )

    elif chart_type == "pie":
        if x_key not in df.columns or y_key not in df.columns:
            st.error("Invalid columns in pie chart configuration.")
            return

        fig = px.pie(
            df,
            names=x_key,
            values=y_key,
            title=title,
            hole=0.35,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    elif chart_type == "table":
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.warning(
            f"Unsupported visualization type: {chart_type}"
        )
        st.dataframe(df, use_container_width=True)


def render_result(result):

    if result.get("status") == "unsupported":
        st.warning(result.get("message", "Question is unsupported."))
        return

    rows = result.get("rows", [])

    st.divider()

    if not rows:
        st.info("No data was returned for this question.")
        return

    df = pd.DataFrame(rows)

    chart_config = result.get("chart_config", {})

    render_chart(df, chart_config)

    with st.expander("View underlying data"):
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("View generated SQL"):
        st.code(
            result.get("generated_sql", ""),
            language="sql",
        )

    with st.expander("Technical details"):
        st.write("**API endpoint:** POST /ask")
        st.write("**Query engine:** Gemini-powered AI query engine")
        st.write("**Database:** PostgreSQL")
        st.write("**Data platform:** DataPulse")
        st.write("**Rows returned:**", result.get("row_count", 0))
        st.write("**Columns:**", result.get("columns", []))
        st.write("**Visualization:**", chart_config.get("chart_type"))


# --------------------------------------------------
# APPLICATION UI
# --------------------------------------------------

st.title("📊 InsightIQ")

st.caption(
    "AI-powered business intelligence assistant | Powered by DataPulse"
)

with st.sidebar:

    st.subheader("InsightIQ capabilities")

    st.markdown(
        "- Natural-language questions\n"
        "- AI-generated SQL\n"
        "- Dynamic business reporting\n"
        "- Automatic chart selection\n"
        "- PostgreSQL analytics"
    )

    st.divider()

    st.caption("Data source: DataPulse")
    st.caption("LLM: Google Gemini")
    st.caption("Backend: FastAPI")
    st.caption("Frontend: Streamlit")


st.subheader("Ask your business question")

question = st.text_input(
    "Business question",
    placeholder="Example: Which category had the highest revenue in May 2026?",
)

if st.button("Ask InsightIQ", type="primary"):

    if not question.strip():
        st.warning("Please enter a business question.")

    else:

        try:

            with st.spinner(
                "Understanding your question and analysing business data..."
            ):

                response = requests.post(
                    f"{API_URL}/ask",
                    json={"question": question},
                    timeout=120,
                )

                response.raise_for_status()

                result = response.json()

            st.session_state["insightiq_result"] = result
            st.session_state["insightiq_question"] = question

        except requests.exceptions.ConnectionError:
            st.error(
                "Cannot connect to FastAPI. Start the backend first."
            )

        except requests.exceptions.Timeout:
            st.error(
                "The request took too long. Please try again."
            )

        except requests.exceptions.HTTPError as exc:
            try:
                detail = exc.response.json().get("detail", str(exc))
            except Exception:
                detail = str(exc)

            st.error(f"API error: {detail}")

        except requests.exceptions.RequestException as exc:
            st.error(f"Request failed: {exc}")


# Display the latest successful or unsupported response.
if "insightiq_result" in st.session_state:

    result = st.session_state["insightiq_result"]

    st.markdown(
        f"**Your question:** {st.session_state['insightiq_question']}"
    )

    render_result(result)


st.divider()

st.caption(
    "InsightIQ MVP | AI-powered reporting on the DataPulse analytics platform"
)
