\# DataPulse — Retail Data Engineering Platform



DataPulse is an end-to-end data engineering project built around a simulated retail business, NovaMart.



It demonstrates batch data ingestion, incremental processing, PostgreSQL storage, dbt transformations, data quality testing, workflow orchestration, and automated CI.



\## 1. Project Objectives



\- Build a reliable batch data ingestion pipeline.

\- Load structured retail data into PostgreSQL.

\- Transform raw data into analytics-ready models using dbt.

\- Support incremental processing of newly arriving records.

\- Implement data quality checks and validation.

\- Define workflow orchestration using Apache Airflow.

\- Automate project validation through GitHub Actions.



\## 2. Architecture



```mermaid

flowchart TD

&#x20;   A\[CSV Source Data] --> B\[Python Ingestion]

&#x20;   B --> C\[PostgreSQL]

&#x20;   C --> D\[dbt Staging Models]

&#x20;   D --> E\[Analytics Marts]

&#x20;   E --> F\[dbt Tests]



&#x20;   G\[Airflow DAG] --> B

&#x20;   G --> D

&#x20;   G --> F



&#x20;   H\[GitHub Actions CI] --> B

&#x20;   H --> D

&#x20;   H --> F



&#x20;   E --> I\[Future: InsightIQ AI Assistant]

```



\## 3. Technology Stack



| Component | Technology |

|---|---|

| Programming language | Python 3.12 |

| Database | PostgreSQL |

| Ingestion | Python, psycopg |

| Transformations | dbt Core |

| dbt adapter | dbt-postgres |

| Orchestration | Apache Airflow |

| CI/CD | GitHub Actions |

| Version control | Git and GitHub |



\## 4. Business Domain



NovaMart represents a retail/e-commerce business.



The source database contains five entities:



| Table | Grain | Primary Key |

|---|---|---|

| customers | One row per customer | customer\_id |

| products | One row per product | product\_id |

| orders | One row per order | order\_id |

| order\_items | One row per product line | order\_item\_id |

| payments | One row per payment transaction | payment\_id |



\### Analytics Models



\*\*Staging models\*\*

\- stg\_customers

\- stg\_products

\- stg\_orders

\- stg\_order\_items

\- stg\_payments



\*\*Analytics marts\*\*

\- dim\_customers

\- fct\_orders

\- fct\_revenue\_by\_category



\### Business Metrics



The project supports:



\- Order status breakdown.

\- Total completed-order revenue.

\- Revenue by product category.

\- Monthly revenue.

\- Customer lifetime order and revenue aggregates.



\### Revenue Definition



Current revenue metrics include only orders with `COMPLETED` status.



Revenue is calculated as:



`Revenue = SUM(quantity × unit\_price)`



The recorded order-item price is used rather than the current product price.



Cancelled and refunded orders are excluded from the initial gross completed-order revenue metric.



Refunds are not yet modelled as net revenue adjustments.



\## 5. Data Engineering Pipeline



\### 5.1 Python Data Ingestion



Python loads the five CSV source files into PostgreSQL.



The ingestion process includes:



\- SHA-256 file hashing.

\- Batch tracking using `ingestion\_batches`.

\- Detection of unchanged source files.

\- Insert and update handling.

\- Error tracking and batch status.

\- Identity sequence synchronization.



\### 5.2 Incremental Data Generation



`incremental\_data.py` appends new synthetic orders, order items, and payments to existing CSV files.



Generated records use new IDs and reference existing customers and products.



The original `generate\_data.py` creates the initial synthetic dataset and overwrites existing CSV files. It should only be used when intentionally rebuilding the initial dataset.



\### 5.3 dbt Transformations



dbt separates raw source data from analytics-ready models.



\- Staging models standardize source data.

\- Mart models implement business logic.

\- `fct\_orders` uses incremental materialization with `order\_id` as its unique key.

\- Customer and category aggregates are rebuilt as tables.



\*\*Incremental processing limitation:\*\* The current `fct\_orders` watermark uses the maximum existing `order\_id`. It handles newly arriving orders but does not automatically capture corrections or late-arriving changes to older orders.



A future improvement is to introduce a lookback window or ingestion-based change tracking.



\### 5.4 Data Quality



The project uses PostgreSQL constraints and dbt tests to validate data.



Examples include:



\- Primary key uniqueness.

\- Required field validation.

\- Relationship validation.

\- Accepted business values.

\- Referential integrity.



\### 5.5 Pipeline Runner



The local pipeline runner executes ingestion, dbt transformations, and dbt tests sequentially.



Run:



```powershell

python .\\datapulse\\orchestration\\pipeline\_runner.py

```



The runner records execution information in the pipeline logs and stops when a pipeline stage fails.



\### 5.6 Airflow Orchestration



The DAG is located at:



`datapulse/orchestration/dags/datapulse\_dag.py`



It defines three dependent tasks:



1\. `ingest\_data`

2\. `dbt\_run`

3\. `dbt\_test`



The DAG is configured for daily execution, with retries and sequential task dependencies.



The DAG definition is implemented, but an Airflow runtime has not yet been deployed.



\### 5.7 Continuous Integration



GitHub Actions is configured in:



`.github/workflows/datapulse-ci.yml`



The workflow provisions a temporary PostgreSQL service and:



1\. Installs Python dependencies.

2\. Checks Python syntax.

3\. Configures a CI-specific dbt profile.

4\. Creates the PostgreSQL source schema.

5\. Loads sample CSV data.

6\. Executes dbt models.

7\. Runs dbt tests.



CI uses temporary credentials and does not require access to the developer's local database.



\## 6. Repository Structure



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

│   │       ├── customers.csv

│   │       ├── products.csv

│   │       ├── orders.csv

│   │       ├── order\_items.csv

│   │       └── payments.csv

│   │

│   ├── ingestion/

│   │   ├── batch\_tracker.py

│   │   ├── generate\_data.py

│   │   ├── incremental\_data.py

│   │   └── load\_data.py

│   │

│   ├── orchestration/

│   │   ├── pipeline\_runner.py

│   │   └── dags/

│   │       └── datapulse\_dag.py

│   │

│   ├── tests/

│   │   └── validation.sql

│   │

│   └── schema.sql

│

├── docs/

│   ├── architecture.md

│   ├── business\_metrics.md

│   └── data-model.md

│

├── novamart\_dbt/

│   ├── models/

│   │   ├── staging/

│   │   └── marts/

│   └── dbt\_project.yml

│

├── insightiq/

├── requirements.txt

└── README.md

```



\## 7. Local Setup



\### Prerequisites



\- Python 3.12

\- PostgreSQL

\- Git

\- A PostgreSQL database named `novamart`



\### Step 1: Clone the Repository



```powershell

git clone https://github.com/Sanskrutiii/data-platform-ai-lab.git

cd data-platform-ai-lab

```



\### Step 2: Create a Virtual Environment



```powershell

python -m venv venv-new

.\\venv-new\\Scripts\\Activate.ps1

```



\### Step 3: Install Dependencies



```powershell

pip install -r requirements.txt

```



\### Step 4: Configure Environment Variables



Create a `.env` file in the project root:



```env

DB\_HOST=localhost

DB\_PORT=5432

DB\_NAME=novamart

DB\_USER=postgres

DB\_PASSWORD=your\_local\_password

```



Never commit `.env` or database credentials.



\### Step 5: Create the Source Schema



Create the `novamart` database in PostgreSQL, then execute:



```powershell

psql -U postgres -d novamart -f .\\datapulse\\schema.sql

```



\### Step 6: Configure dbt



Configure the `novamart\_dbt` profile in:



`%USERPROFILE%\\.dbt\\profiles.yml`



Use your local PostgreSQL credentials and the `analytics` target schema.



\### Step 7: Load Source Data



```powershell

python .\\datapulse\\ingestion\\load\_data.py

```



\### Step 8: Run the Complete Pipeline



```powershell

python .\\datapulse\\orchestration\\pipeline\_runner.py

```



\## 8. Project Status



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

| GitHub Actions CI | Configured; hosted run pending |

| InsightIQ AI assistant | Planned |



\## 9. Future Enhancements



\- Deploy the Airflow orchestration runtime.

\- Add ingestion-based change tracking for late-arriving updates.

\- Improve refund and net revenue modelling.

\- Add API-based source ingestion.

\- Introduce monitoring, alerting, and pipeline observability.

\- Build InsightIQ, an AI-powered reporting assistant that queries approved analytics models using validated, read-only SQL.



\## 10. Project Objective



DataPulse is a hands-on data engineering portfolio project demonstrating practical pipeline design, incremental processing, analytics engineering, data quality, and orchestration.



