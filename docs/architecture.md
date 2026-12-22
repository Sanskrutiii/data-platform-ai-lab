
# DataPulse + InsightIQ Architecture

## DataPulse
1. Extract data from CSV files and simulated APIs.
2. Validate incoming records.
3. Load records into PostgreSQL raw tables.
4. Transform raw data using dbt.
5. Orchestrate pipeline execution using Airflow.
6. Publish trusted analytics models.

## InsightIQ
1. Accept natural-language business questions.
2. Interpret questions using an LLM.
3. Generate SQL against approved analytics models.
4. Validate SQL before execution.
5. Execute queries using read-only database access.
6. Return explanations and visualizations.

## Shared architecture
InsightIQ consumes trusted analytics data produced by DataPulse.
