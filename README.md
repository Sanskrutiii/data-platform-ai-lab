# Data Platform & AI Lab

An end-to-end data engineering and AI-powered analytics portfolio project built around a simulated retail business, **NovaMart**.

This repository contains two connected projects:

- **DataPulse:** A retail data engineering platform for ingestion, incremental processing, analytics transformations, data quality, orchestration, and CI.
- **InsightIQ:** An AI-powered business intelligence assistant that converts natural-language questions into validated SQL queries, executes them against approved database tables, and generates visualizations.

The objective is to demonstrate how reliable data pipelines can power intelligent, self-service analytics applications.

---

## 1. Solution Architecture

```mermaid
flowchart TB
    subgraph DP["DATAPULSE - DATA ENGINEERING"]
        A["Retail CSV Files<br/>Customers, Products, Orders<br/>Order Items, Payments"]
        B["Python Ingestion<br/>SHA-256 and Batch Tracking<br/>Insert and Update Handling"]
        C[("PostgreSQL<br/>Source Tables")]
        D["dbt Transformations<br/>Staging Models"]
        E["Analytics Marts<br/>fct_orders<br/>dim_customers<br/>fct_revenue_by_category"]
        F["dbt Data Quality Tests"]

        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end

    subgraph ORCH["ORCHESTRATION AND CI"]
        G["Local Pipeline Runner"]
        H["Apache Airflow DAG<br/>Runtime Deployment Pending"]
        I["GitHub Actions CI"]
    end

    G -.-> B
    G -.-> D
    H -.-> B
    H -.-> D
    I -.-> B
    I -.-> D
    I -.-> F

    subgraph IQ["INSIGHTIQ - AI-POWERED BUSINESS INTELLIGENCE"]
        J["Streamlit Dashboard<br/>Natural Language Questions"]
        K["FastAPI Backend"]
        L["AI Query Engine"]
        M["Gemini SQL Generator"]
        N["SQLGlot Validator<br/>Query Intent Validation"]
        O["Read-only Database Layer"]
        P["Query Results"]
        Q["Gemini Chart Generator"]
        R["Plotly Visualizations<br/>Tables and CSV Export"]

        J --> K
        K --> L
        L --> M
        M --> N
        N --> O
        O --> P
        P --> Q
        Q --> R
        R --> J
    end

    E --> O
    O --> C

    classDef source fill:#243447,stroke:#60a5fa,color:#ffffff
    classDef processing fill:#243b35,stroke:#34d399,color:#ffffff
    classDef ai fill:#3b3154,stroke:#c4b5fd,color:#ffffff
    classDef security fill:#49352b,stroke:#fb923c,color:#ffffff

    class A,C source
    class B,D,E,F,G,H,I processing
    class J,K,L,M,Q,R ai
    class N,O security
```

### Project relationship

DataPulse creates and maintains the analytics layer. InsightIQ consumes approved data to answer business questions through a natural-language interface.

---

## 2. Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python 3.12 |
| Database | PostgreSQL |
| Data ingestion | Python, psycopg |
| Transformation | dbt Core, dbt-postgres |
| Orchestration | Apache Airflow DAG |
| CI | GitHub Actions |
| AI / LLM | Google Gemini API |
| Backend | FastAPI |
| Frontend | Streamlit |
| SQL validation | SQLGlot |
| Visualization | Plotly |
| Testing | pytest, dbt tests |
| Version control | Git, GitHub |

---

# Part A - DataPulse

## 3. Overview

DataPulse is an end-to-end batch data engineering pipeline built around a simulated retail business.

It demonstrates:

- Batch ingestion from CSV files.
- PostgreSQL source data storage.
- File hashing and ingestion batch tracking.
- Incremental data generation and processing.
- dbt staging and analytics models.
- Data quality testing.
- Pipeline execution and orchestration design.
- Automated validation using GitHub Actions.

## 4. Business Domain

NovaMart represents a retail/e-commerce business.

### Source entities

| Table | Grain | Primary Key |
|---|---|---|
| customers | One row per customer | customer_id |
| products | One row per product | product_id |
| orders | One row per order | order_id |
| order_items | One row per product line | order_item_id |
| payments | One row per payment transaction | payment_id |

### Analytics models

**Staging models**

- stg_customers
- stg_products
- stg_orders
- stg_order_items
- stg_payments

**Analytics marts**

- dim_customers
- fct_orders
- fct_revenue_by_category

### Business metrics

- Order status breakdown.
- Completed-order revenue.
- Revenue by product category.
- Monthly revenue.
- Customer lifetime order and revenue aggregates.

### Revenue definition

The project distinguishes between order-level revenue and category-level revenue.

- Order-level completed revenue uses the recorded order revenue for orders with `COMPLETED` status.
- Category revenue is calculated using `SUM(quantity * unit_price)` for completed orders.
- The recorded order-item price is used rather than the current product price.
- Refunds are not yet modelled as net revenue adjustments.

## 5. Data Engineering Pipeline

### 5.1 Python ingestion

Python loads five CSV source files into PostgreSQL.

The ingestion process includes:

- SHA-256 file hashing.
- Batch tracking using `ingestion_batches`.
- Detection of unchanged source files.
- Insert and update handling.
- Error tracking and batch status.
- Identity sequence synchronization.

### 5.2 Incremental data generation

`incremental_data.py` appends new synthetic orders, order items, and payments to existing CSV files.

Generated records use new IDs and reference existing customers and products.

`generate_data.py` creates the initial synthetic dataset and overwrites existing CSV files. It should only be used when intentionally rebuilding the initial dataset.

### 5.3 dbt transformations

dbt separates raw source data from analytics-ready models.

- Staging models standardize source data.
- Mart models implement business logic.
- `fct_orders` uses incremental materialization with `order_id` as its unique key.
- Customer and category aggregates are rebuilt as tables.

**Incremental processing limitation**

The current `fct_orders` watermark uses the maximum existing `order_id`. It handles newly arriving orders but does not automatically capture corrections or late-arriving changes to older orders.

A future improvement is to introduce a lookback window or ingestion-based change tracking.

### 5.4 Data quality

PostgreSQL constraints and dbt tests validate the data.

Examples include:

- Primary key uniqueness.
- Required field validation.
- Relationship validation.
- Accepted business values.
- Referential integrity.

### 5.5 Pipeline runner

The local pipeline runner executes ingestion, dbt transformations, and dbt tests sequentially.

```powershell
python .\datapulse\orchestration\pipeline_runner.py
```

The runner records execution information in pipeline logs and stops when a pipeline stage fails.

### 5.6 Airflow orchestration

DAG location:

`datapulse/orchestration/dags/datapulse_dag.py`

The DAG defines three dependent tasks:

1. `ingest_data`
2. `dbt_run`
3. `dbt_test`

It is configured for daily execution with retries and sequential task dependencies.

The DAG definition is implemented; an Airflow runtime has not yet been deployed.

### 5.7 Continuous integration

GitHub Actions workflow:

`.github/workflows/datapulse-ci.yml`

The workflow provisions a temporary PostgreSQL service and:

1. Installs Python dependencies.
2. Checks Python syntax.
3. Configures a CI-specific dbt profile.
4. Creates the PostgreSQL source schema.
5. Loads sample CSV data.
6. Executes dbt models.
7. Runs dbt tests.

CI uses temporary credentials and does not require access to the developer's local database.

---

# Part B - InsightIQ

## 6. Overview

InsightIQ is an AI-powered business intelligence assistant that allows users to query retail data using natural language.

Instead of manually writing SQL, users can ask questions such as:

- Show monthly completed revenue for 2026.
- Which category had the highest revenue in May 2026?
- How many completed orders were received each month?

InsightIQ uses Gemini to interpret questions and generate SQL, validates the generated query, executes it against PostgreSQL, and displays the results as charts or tables.

### Dashboard Preview

![InsightIQ Dashboard](docs/screenshots/insightiq-dashboard.png)

### Monthly Revenue Analysis

![Monthly Revenue](docs/screenshots/insightiq-monthly-revenue.png)

### Category Analysis

![Category Analysis](docs/screenshots/insightiq-category-analysis.png)

### Generated SQL and Results

![SQL Results](docs/screenshots/insightiq-sql-results.png)

## 7. InsightIQ Architecture

```mermaid
flowchart TD
    A["User"] --> B["Streamlit Frontend"]
    B --> C["FastAPI Backend"]
    C --> D["AI Query Engine"]
    D --> E["Gemini SQL Generator"]
    E --> F["Generated SQL"]
    F --> G["SQLGlot Validator"]
    G --> H["Query Intent Validator"]
    H --> I["Read-only Database Layer"]
    I --> J[("PostgreSQL")]
    J --> K["Query Results"]
    K --> L["Gemini Chart Generator"]
    L --> M["Chart Configuration"]
    M --> B
    B --> N["Plotly Charts"]
    B --> O["Results Table and CSV Export"]
```

## 8. Natural Language to SQL Workflow

The query execution flow consists of the following stages:

1. **Question input:** The user enters a business question in the Streamlit dashboard.
2. **API request:** The frontend sends the question to the FastAPI backend.
3. **SQL generation:** Gemini interprets the question using an approved schema and business rules.
4. **SQL validation:** SQLGlot parses and validates the generated SQL.
5. **Intent validation:** The query is checked against the original question to catch certain semantic mismatches.
6. **Database execution:** The validated query is executed using a restricted, read-only PostgreSQL account.
7. **Chart generation:** Gemini recommends a visualization based on the question and returned columns.
8. **Results presentation:** Streamlit displays the chart, underlying data, generated SQL, and CSV export.

## 9. SQL Validation and Database Security

AI-generated SQL should never be trusted simply because it was generated by an LLM.

InsightIQ implements multiple safeguards:

- SQL parsing and validation using SQLGlot.
- Single-statement SELECT-only query policy.
- Approved-table allowlist.
- Wildcard column selection restrictions.
- Customer email access restriction.
- SQL function allowlist.
- Automatic result limit of 500 rows.
- Read-only database account.
- PostgreSQL read-only transaction enforcement.
- Database statement timeout.

The application connects using a dedicated `insightiq_reader` account rather than the PostgreSQL administrator account.

The database account has SELECT access only to the approved tables.

**Security limitation:** These controls form a portfolio-level security baseline, not a complete production-grade SQL security framework. Additional schema-aware validation, resource controls, and adversarial testing would be required before production deployment.

## 10. InsightIQ Frontend

The Streamlit dashboard provides:

- Natural-language question input.
- Example business questions.
- AI-generated SQL.
- Dynamic metric, bar, line, and pie visualizations.
- Tabular query results.
- CSV export.
- Dark-themed interface.

The frontend communicates with the FastAPI backend rather than directly accessing the database.

## 11. Testing

InsightIQ includes automated tests for:

- SQL validation.
- Query intent validation.
- Chart configuration.
- AI query orchestration.

Gemini-dependent components are mocked during automated tests to avoid unnecessary API calls and make tests repeatable.

Run:

```powershell
pytest -v
```

The current automated test suite contains 16 tests.

---

## 12. Repository Structure

```text
data-platform-ai-lab/
│
├── .github/
│   └── workflows/
│       └── datapulse-ci.yml
│
├── datapulse/
│   ├── data/
│   │   └── sample/
│   ├── ingestion/
│   │   ├── batch_tracker.py
│   │   ├── generate_data.py
│   │   ├── incremental_data.py
│   │   └── load_data.py
│   ├── orchestration/
│   │   ├── pipeline_runner.py
│   │   └── dags/
│   │       └── datapulse_dag.py
│   ├── tests/
│   └── schema.sql
│
├── novamart_dbt/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   └── dbt_project.yml
│
├── insightiq/
│   ├── api/
│   ├── app/
│   ├── backend/
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── metrics.py
│   │   ├── sql_engine.py
│   │   ├── sql_validator.py
│   │   ├── sql_intent_validator.py
│   │   └── ai_query_engine.py
│   ├── frontend/
│   │   └── app.py
│   ├── llm/
│   │   ├── gemini_client.py
│   │   ├── sql_generator.py
│   │   └── chart_generator.py
│   └── tests/
│
├── docs/
│   └── screenshots/
│       ├── insightiq-dashboard.png
│       ├── insightiq-monthly-revenue.png
│       ├── insightiq-category-analysis.png
│       └── insightiq-sql-results.png
│
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── .env.example
└── README.md
```

---

## 13. Local Setup

### Prerequisites

- Python 3.12
- PostgreSQL
- Git
- Google Gemini API key for InsightIQ

### Step 1: Clone the repository

```powershell
git clone https://github.com/Sanskrutiii/data-platform-ai-lab.git
cd data-platform-ai-lab
```

### Step 2: Create a virtual environment

```powershell
python -m venv venv-new
.\venv-new\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=novamart
DB_USER=your_database_user
DB_PASSWORD=your_database_password

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_available_gemini_model
```

Never commit `.env` or database credentials.

For InsightIQ, configure a dedicated read-only database user with access only to approved tables. Do not use the PostgreSQL administrator account for application execution.

### Step 5: Create the database and source schema

Create a PostgreSQL database named `novamart`, then execute:

```powershell
psql -U postgres -d novamart -f .\datapulse\schema.sql
```

### Step 6: Configure dbt

Configure the `novamart_dbt` profile in:

`%USERPROFILE%\.dbt\profiles.yml`

Use your local PostgreSQL credentials and the `analytics` target schema.

### Step 7: Load source data

```powershell
python .\datapulse\ingestion\load_data.py
```

### Step 8: Run DataPulse

```powershell
python .\datapulse\orchestration\pipeline_runner.py
```

### Step 9: Start InsightIQ backend

Open a terminal from the repository root:

```powershell
uvicorn insightiq.backend.main:app --reload
```

The API runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### Step 10: Start InsightIQ frontend

Open another terminal, activate the virtual environment, and run:

```powershell
streamlit run insightiq/frontend/app.py
```

The Streamlit dashboard will open in your browser.

---

## 14. Project Status

| Capability | Status |
|---|---|
| Synthetic retail dataset | Implemented |
| PostgreSQL source schema | Implemented |
| Python batch ingestion | Implemented |
| File hashing and batch tracking | Implemented |
| Incremental data generation | Implemented |
| dbt staging models | Implemented |
| dbt analytics marts | Implemented |
| Incremental fact model | Implemented |
| dbt data quality tests | Implemented |
| Local pipeline runner | Implemented |
| Airflow DAG definition | Implemented; runtime deployment pending |
| GitHub Actions CI workflow | Configured |
| Gemini natural-language SQL generation | Implemented |
| SQL validation | Implemented |
| Read-only database access | Implemented |
| FastAPI backend | Implemented |
| Streamlit dashboard | Implemented |
| Dynamic chart generation | Implemented |
| Automated InsightIQ tests | Implemented |

---

## 15. Future Enhancements

### DataPulse

- Deploy the Airflow orchestration runtime.
- Add ingestion-based change tracking for late-arriving updates.
- Improve refund and net revenue modelling.
- Add API-based source ingestion.
- Introduce pipeline monitoring and alerting.

### InsightIQ

- Improve schema-aware SQL validation.
- Add richer business metric definitions and semantic context.
- Add query execution observability.
- Introduce conversation context for follow-up questions.
- Improve error recovery and query explanation.
- Add authentication and deployment configuration.

---

## 16. Project Objective

This repository demonstrates the connection between data engineering and AI-powered analytics.

DataPulse focuses on building reliable, tested, and analytics-ready data pipelines.

InsightIQ builds on that foundation by making business data accessible through natural-language questions and dynamically generated visualizations.

Together, they demonstrate practical experience across data ingestion, transformation, database design, orchestration, CI, backend development, LLM integration, SQL validation, and business intelligence.

**Repository:** [data-platform-ai-lab](https://github.com/Sanskrutiii/data-platform-ai-lab)
