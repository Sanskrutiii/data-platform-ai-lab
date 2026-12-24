
import numbers

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


# ============================================================
# CONFIGURATION
# ============================================================

API_URL = "http://127.0.0.1:8000"

EXAMPLE_QUESTIONS = [
    "Show monthly completed revenue for 2026.",
    "Which category had the highest revenue in May 2026?",
    "Show the top 5 customers by lifetime revenue.",
    "Show completed orders by month in 2026.",
]

COLORS = {
    "surface": "#1A2638",
    "primary": "#60A5FA",
    "text": "#E2E8F0",
    "muted": "#94A3B8",
    "border": "#2B3A50",
    "grid": "#29384D",
}

st.set_page_config(
    page_title="InsightIQ | Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# MIDNIGHT THEME
# ============================================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #101827;
        color: #E2E8F0;
    }

    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stMain"] {
        background-color: #101827;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1450px;
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child {
        background-color: #0B1220;
        border-right: 1px solid #253247;
    }

    [data-testid="stSidebar"] * {
        color: #CBD5E1;
    }

    h1, h2, h3, h4 {
        color: #E2E8F0 !important;
        letter-spacing: -0.4px;
    }

    p, label {
        color: #CBD5E1;
    }

    .eyebrow {
        color: #60A5FA;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .section-label {
        color: #94A3B8;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.6px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .muted-text {
        color: #94A3B8;
        font-size: 14px;
    }

    div[data-baseweb="input"] {
        background-color: #111D2D !important;
        border: 1px solid #34465F !important;
        border-radius: 9px !important;
    }

    div[data-baseweb="input"] input {
        color: #E2E8F0 !important;
        caret-color: #60A5FA;
    }

    div[data-baseweb="input"] input::placeholder {
        color: #71839B !important;
    }

    div[data-testid="stForm"] {
        background-color: #1A2638;
        border: 1px solid #2B3A50;
        border-radius: 13px;
        padding: 20px;
    }

    .stButton > button {
        background-color: #1A2638;
        color: #CBD5E1;
        border: 1px solid #34465F;
        border-radius: 9px;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background-color: #263B57;
        border-color: #60A5FA;
        color: #F1F5F9;
    }

    .stFormSubmitButton > button {
        background-color: #2563A6;
        color: #FFFFFF;
        border: 1px solid #3B82C4;
        border-radius: 9px;
        font-weight: 600;
    }

    .stFormSubmitButton > button:hover {
        background-color: #347CC0;
        color: #FFFFFF;
    }

    [data-testid="stExpander"] {
        background-color: #172336;
        border: 1px solid #2B3A50;
        border-radius: 10px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #2B3A50;
        border-radius: 10px;
        overflow: hidden;
    }

    hr {
        border-color: #29384D !important;
    }

    .footer {
        color: #71839B;
        text-align: center;
        font-size: 12px;
        padding: 30px 0 10px;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

if "question_input" not in st.session_state:
    st.session_state["question_input"] = ""

if "insightiq_result" not in st.session_state:
    st.session_state["insightiq_result"] = None

if "insightiq_question" not in st.session_state:
    st.session_state["insightiq_question"] = ""

if "insightiq_error" not in st.session_state:
    st.session_state["insightiq_error"] = None


# ============================================================
# API HELPER
# ============================================================

def ask_question(question):
    st.session_state["insightiq_error"] = None
    st.session_state["insightiq_result"] = None

    try:
        with st.spinner(
            "Gemini is understanding your question and analysing data..."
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
        st.session_state["insightiq_error"] = (
            "Cannot connect to InsightIQ API. "
            "Please start the FastAPI backend."
        )

    except requests.exceptions.Timeout:
        st.session_state["insightiq_error"] = (
            "The request took too long. Please try again."
        )

    except requests.exceptions.HTTPError as exc:
        try:
            detail = exc.response.json().get("detail", str(exc))
        except (ValueError, AttributeError):
            detail = str(exc)

        st.session_state["insightiq_error"] = f"API error: {detail}"

    except requests.exceptions.RequestException as exc:
        st.session_state["insightiq_error"] = f"Request failed: {exc}"


# ============================================================
# PLOTLY DARK THEME
# ============================================================

def apply_chart_theme(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=COLORS["surface"],
        plot_bgcolor=COLORS["surface"],
        font=dict(
            family="Arial, sans-serif",
            color=COLORS["text"],
            size=12,
        ),
        title_font=dict(
            size=19,
            color=COLORS["text"],
        ),
        margin=dict(l=25, r=25, t=65, b=30),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=COLORS["muted"]),
        ),
        hoverlabel=dict(
            bgcolor="#223149",
            bordercolor="#405674",
            font_color="#F1F5F9",
        ),
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        color=COLORS["muted"],
        linecolor=COLORS["border"],
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=COLORS["grid"],
        zeroline=False,
        color=COLORS["muted"],
    )

    return fig


# ============================================================
# METRIC RENDERER
# ============================================================

def render_metric(df, config):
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

        st.caption(
            f"{value_key.replace('_', ' ').title()}: "
            f"{value:,.2f}" if isinstance(value, numbers.Number)
            else f"{value_key}: {value}"
        )
    else:
        formatted = (
            f"₹{value:,.2f}"
            if isinstance(value, numbers.Number)
            and any(
                word in value_key.lower()
                for word in ("revenue", "sales", "amount", "price")
            )
            else f"{value:,}" if isinstance(value, numbers.Number)
            and isinstance(value, numbers.Integral)
            else f"{value:,.2f}" if isinstance(value, numbers.Number)
            else str(value)
        )

        st.metric(
            label=config.get("title", "Business Metric"),
            value=formatted,
        )


# ============================================================
# CHART RENDERER
# ============================================================

def render_chart(df, config):
    chart_type = config.get("chart_type")
    title = config.get("title", "Business Analysis")

    x_key = config.get("x_key")
    y_key = config.get("y_key")

    explanation = config.get("explanation")

    if explanation:
        st.caption(explanation)

    if chart_type == "metric":
        render_metric(df, config)
        return

    if chart_type == "table":
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )
        return

    if x_key not in df.columns or y_key not in df.columns:
        st.error("The chart configuration references unavailable columns.")
        st.dataframe(df, use_container_width=True)
        return

    if chart_type == "bar":
        fig = px.bar(
            df,
            x=x_key,
            y=y_key,
            title=title,
            text_auto=".2s",
            color_discrete_sequence=[COLORS["primary"]],
        )

    elif chart_type == "line":
        chart_df = df.copy()

        parsed_dates = pd.to_datetime(
            chart_df[x_key],
            errors="coerce",
        )

        if parsed_dates.notna().all():
            chart_df[x_key] = parsed_dates

        fig = px.line(
            chart_df,
            x=x_key,
            y=y_key,
            title=title,
            markers=True,
            color_discrete_sequence=[COLORS["primary"]],
        )

        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=8),
        )

    elif chart_type == "pie":
        fig = px.pie(
            df,
            names=x_key,
            values=y_key,
            title=title,
            hole=0.48,
            color_discrete_sequence=[
                "#60A5FA",
                "#34D399",
                "#A78BFA",
                "#FBBF24",
                "#F87171",
                "#22D3EE",
            ],
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker=dict(
                line=dict(
                    color=COLORS["surface"],
                    width=2,
                )
            ),
        )

    else:
        st.warning(f"Unsupported chart type: {chart_type}")
        st.dataframe(df, use_container_width=True)
        return

    fig = apply_chart_theme(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "responsive": True,
        },
    )


# ============================================================
# RESULT RENDERER
# ============================================================

def render_result(result):
    if result.get("status") == "unsupported":
        st.warning(
            result.get(
                "message",
                "This question is not supported.",
            )
        )
        return

    rows = result.get("rows", [])

    if not rows:
        st.info("No data was returned for this question.")
        return

    df = pd.DataFrame(rows)
    chart_config = result.get("chart_config", {})

    # Business result first. No technical overview cards.
    st.subheader(
        chart_config.get("title", "Your business insights")
    )

    render_chart(df, chart_config)

    st.divider()

    st.subheader("Explore your results")

    with st.expander("View underlying data"):
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            label="Download results as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="insightiq_report.csv",
            mime="text/csv",
        )

    with st.expander("View generated SQL"):
        st.caption(
            "SQL generated by Gemini, validated and executed by the backend."
        )

        st.code(
            result.get("generated_sql", ""),
            language="sql",
        )

    with st.expander("Technical details"):
        st.write("**AI engine:** Google Gemini")
        st.write("**Backend:** FastAPI")
        st.write("**Database:** PostgreSQL")
        st.write("**Data platform:** DataPulse")
        st.write("**Rows returned:**", result.get("row_count", 0))
        st.write("**Columns:**", result.get("columns", []))


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 10px 0 18px 0;">
            <div style="
                color: #60A5FA;
                font-size: 22px;
                font-weight: 750;">
                ◈ InsightIQ
            </div>
            <div style="
                color: #71839B;
                font-size: 10px;
                letter-spacing: 2px;
                margin-top: 4px;">
                BUSINESS INTELLIGENCE
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown("### Capabilities")

    st.markdown(
        """
        - Natural-language analytics
        - Gemini-powered SQL generation
        - Automatic chart selection
        - Dynamic business reporting
        - Validated read-only queries
        """
    )

    st.divider()

    st.markdown("### Technology")

    st.markdown(
        """
        **AI** · Google Gemini

        **API** · FastAPI

        **Frontend** · Streamlit

        **Database** · PostgreSQL

        **Data platform** · DataPulse
        """
    )

    st.divider()

    if st.button("Check backend connection", use_container_width=True):
        try:
            health_response = requests.get(
                f"{API_URL}/health",
                timeout=5,
            )
            health_response.raise_for_status()
            st.success("Backend is reachable.")

        except requests.exceptions.RequestException:
            st.error("Backend is unavailable.")

    st.markdown(
        """
        <div style="
            color: #64748B;
            font-size: 11px;
            padding-top: 25px;">
            InsightIQ MVP<br>
            Powered by DataPulse
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# MAIN APPLICATION
# ============================================================

st.markdown(
    '<div class="eyebrow">AI-POWERED ANALYTICS PLATFORM</div>',
    unsafe_allow_html=True,
)

st.title("InsightIQ")

st.markdown(
    "Ask business questions in plain English. "
    "Discover patterns, explore your data and generate visual reports."
)

st.divider()


# ============================================================
# QUESTION INPUT
# ============================================================

st.markdown(
    '<div class="section-label">NATURAL LANGUAGE ANALYTICS</div>',
    unsafe_allow_html=True,
)

st.subheader("What would you like to analyse?")

st.markdown(
    '<p class="muted-text">'
    'Ask a question about revenue, orders, products or customers.'
    '</p>',
    unsafe_allow_html=True,
)

st.markdown("**Try an example**")

example_cols = st.columns(2)

for index, example in enumerate(EXAMPLE_QUESTIONS):
    with example_cols[index % 2]:
        if st.button(
            example,
            key=f"example_{index}",
            use_container_width=True,
        ):
            st.session_state["question_input"] = example
            st.rerun()


with st.form("question_form"):
    question = st.text_input(
        "Your business question",
        key="question_input",
        placeholder="e.g. Show monthly completed revenue for 2026",
    )

    submitted = st.form_submit_button(
        "✦  Ask InsightIQ",
        type="primary",
        use_container_width=True,
    )

if submitted:
    if not question.strip():
        st.warning("Please enter a business question.")
    else:
        ask_question(question.strip())


# ============================================================
# DISPLAY RESPONSE
# ============================================================

if st.session_state.get("insightiq_error"):
    st.error(st.session_state["insightiq_error"])

if st.session_state.get("insightiq_result"):
    st.divider()

    st.markdown(
        '<div class="section-label">YOUR ANALYSIS</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"**Question:** {st.session_state['insightiq_question']}"
    )

    render_result(st.session_state["insightiq_result"])


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        InsightIQ · AI-powered business intelligence
        · Powered by DataPulse
    </div>
    """,
    unsafe_allow_html=True,
)
