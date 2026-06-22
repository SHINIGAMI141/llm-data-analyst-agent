# LLM Data Analyst Agent — Software Requirements Specification

## 1. Introduction

### 1.1 Purpose

This document describes the architecture, behavior, components, and requirements of the `llm-data-analyst-agent` project. It is intended to provide a complete reference for developers, maintainers, and stakeholders who need to understand how the system works and how it is structured.

### 1.2 Scope

The system is a Streamlit-based AI data analyst that:
- accepts natural language business questions,
- generates DuckDB-compatible SQL using an OpenAI-compatible LLM,
- executes the SQL against a local CSV dataset in DuckDB,
- displays results in a browser UI,
- generates business insights from query results.

### 1.3 Definitions, Acronyms, and Abbreviations

- LLM: Large Language Model
- UI: User Interface
- SQL: Structured Query Language
- CSV: Comma-Separated Values
- SRS: Software Requirements Specification
- `sales`: DuckDB table created from the CSV dataset

## 2. System Overview

The application is built in Python and uses Streamlit for the front end. It relies on an external LLM API for SQL generation and insight generation.

High-level flow:
1. User enters a business question in Streamlit.
2. The app generates a SQL query using the LLM.
3. The app validates the SQL for safety.
4. If safe, the app executes the query against DuckDB.
5. If execution fails, the app repairs the SQL using the LLM and retries.
6. The app displays the query results and generates business insights.

## 3. Functional Requirements

### 3.1 User Interaction

- The system must expose a Streamlit UI via `app.py`.
- Users must be able to type natural language questions.
- Users must trigger analysis via a `Run Analysis` button.
- The system must display generated SQL, query results, execution time metrics, and generated insights.

### 3.2 SQL Generation

- The system must generate SQL from natural language using an LLM.
- The generated SQL must use DuckDB syntax.
- The generated SQL must reference only the `sales` table and its existing columns.
- The generated SQL must be a single `SELECT` statement.
- The system must block non-`SELECT` queries.

### 3.3 SQL Execution

- The system must load the dataset into a DuckDB connection.
- The system must execute generated SQL using DuckDB.
- If the SQL execution fails, the system must attempt automatic repair and retry.

### 3.4 Insight Generation

- The system must generate business insights from the returned result set.
- The insights must include direct answers, key findings, and business implications.

### 3.5 Safety and Validation

- The system must validate that the SQL contains exactly one statement.
- The system must validate that the statement is of type `SELECT`.
- The system must prevent execution of unsafe SQL if validation fails.

## 4. Non-Functional Requirements

### 4.1 Performance

- SQL generation and insight generation should use temperature 0 for deterministic output.
- Query execution should reuse a cached DuckDB connection in Streamlit.

### 4.2 Maintainability

- The system must separate responsibilities into modules: UI, SQL generation, LLM access, database handling, validation, and insights.

### 4.3 Portability

- The system must run on Python 3.11 or newer.
- The system must use environment variables for LLM configuration.

### 4.4 Logging

- The system must log application events and errors to `logs/app.log`.

## 5. System Architecture

### 5.1 File and Module Structure

Root files:
- `app.py` — Streamlit application entrypoint and orchestration logic.
- `config.py` — Application configuration and environment variable loading.
- `downloadDataset.py` — Standalone dataset download helper using Kagglehub.
- `fullTest.py` — Standalone script for running example agent queries.
- `test_agent.py` — CLI-style agent pipeline tester.
- `README.md` — User-facing project overview and setup instructions.
- `requirements.txt` — Python package dependencies.
- `SRS.md` — This project specification document.

Package folders:
- `agent/`
  - `llm.py` — OpenAI-compatible LLM client wrapper.
  - `sql_generator.py` — SQL prompt construction, generation, and repair.
  - `insights.py` — Business insight prompt construction and generation.
- `database/`
  - `connection.py` — DuckDB connection creation and dataset loading.
  - `queries.py` — Schema inspection and SQL execution functions.
- `utils/`
  - `logger.py` — Logger configuration for file logging.
  - `validator.py` — SQL validation logic.
- `dataset/2/`
  - `ecommerce_customer_behavior_dataset_v2.csv` — Primary CSV dataset used in the app.
  - `ecommerce_customer_behavior_dataset.csv` — Original dataset version.
  - `DATASET_README.md` — Dataset metadata and description.
  - `ecommerce_dataset_readme_v_2.md` — Download helper and dataset notes.

### 5.2 Component Responsibilities

- `app.py`: User interaction, orchestration, error handling, metrics display.
- `config.py`: Loads `.env` and defines `MODEL`, `LLM_BASE_URL`, `LLM_API_KEY`, `DATASET_PATH`.
- `agent/llm.py`: Sends prompts to the OpenAI API and returns raw LLM responses.
- `agent/sql_generator.py`: Builds SQL generation and repair prompts, strips Markdown code fences, logs SQL.
- `agent/insights.py`: Builds business analyst prompts from query results and returns text insights.
- `database/connection.py`: Connects to DuckDB and loads the CSV dataset into the `sales` table.
- `database/queries.py`: Retrieves schema information and executes SQL queries.
- `utils/validator.py`: Uses `sqlparse` to confirm each query is a single `SELECT` statement.
- `utils/logger.py`: Configures logging to `logs/app.log`.

## 6. Data Requirements

### 6.1 Dataset Source

- Primary dataset file: `dataset/2/ecommerce_customer_behavior_dataset_v2.csv`
- This file is loaded into DuckDB as the table `sales`.

### 6.2 Dataset Schema

The dataset contains the following columns:

- `Order_ID` — Unique order identifier
- `Customer_ID` — Unique customer identifier
- `Date` — Transaction date
- `Age` — Customer age
- `Gender` — Customer gender
- `City` — Customer city
- `Product_Category` — Product category
- `Unit_Price` — Price per unit
- `Quantity` — Units purchased
- `Discount_Amount` — Discount applied
- `Total_Amount` — Final transaction amount after discount
- `Payment_Method` — Payment method used
- `Device_Type` — Device used for purchase
- `Session_Duration_Minutes` — Time spent on site
- `Pages_Viewed` — Number of pages viewed
- `Is_Returning_Customer` — Whether customer previously purchased
- `Delivery_Time_Days` — Delivery duration in days
- `Customer_Rating` — Customer satisfaction rating

### 6.3 Dataset Notes

- The dataset is a simulated Turkish e-commerce retail dataset spanning January 2023 to March 2024.
- `ecommerce_customer_behavior_dataset_v2.csv` is a multi-order version suitable for repeat-customer and behavioral analysis.
- `downloadDataset.py` provides a helper script for downloading the dataset from a Kaggle-like source.

## 7. External Interfaces

### 7.1 LLM API

- The system uses the `openai` Python SDK.
- The model is set to `qwen3-vl-8b-instruct` in `config.py`.
- The base URL and API key are loaded from environment variables:
  - `LLM_BASE_URL`
  - `LLM_API_KEY`

### 7.2 DuckDB

- The system uses `duckdb` to load the CSV dataset and execute SQL queries.
- The DuckDB table is created using `read_csv_auto` against the dataset path.

### 7.3 Streamlit

- The system uses Streamlit for the web UI.
- `app.py` is the entrypoint executed with `streamlit run app.py`.

## 8. Application Behavior

### 8.1 Streamlit Request Cycle

1. `app.py` renders the page title and text input.
2. User enters a question and presses `Run Analysis`.
3. The question is logged.
4. `generate_sql` is called with the question.
5. The generated SQL is displayed in the UI.
6. `validate_sql` confirms the SQL is safe.
7. `run_sql` executes the query.
8. If execution fails, `repair_sql` is called and the repaired query is retried.
9. Results are displayed with a dataframe view.
10. `generate_insights` is called using the first 20 rows of the result set.
11. Insights text is displayed in the UI.
12. Execution metrics are displayed using Streamlit metrics.

### 8.2 LLM Prompting Rules

#### SQL Generation Prompt
- Instructs the model to act as an expert DuckDB SQL analyst.
- Requires single `SELECT` statement output only.
- Prohibits `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`.
- Includes the current `sales` schema fetched from DuckDB.
- Asks the model to use aliases when appropriate.

#### SQL Repair Prompt
- Provides the original question, generated SQL, and execution error.
- Requests the model to fix the query.
- Requests only SQL output.

#### Insight Generation Prompt
- Provides the question and the first 20 rows of result data.
- Requests:
  1. Direct answer
  2. Key findings
  3. Business implications

## 9. Validation and Error Handling

### 9.1 SQL Validation

- Implemented in `utils/validator.py`.
- Uses `sqlparse.parse`.
- Returns `False` if query count is not exactly one.
- Returns `False` if parsed type is not `SELECT`.

### 9.2 Query Execution Errors

- Exceptions during `run_sql` are caught in `app.py`.
- On failure, `repair_sql` attempts to fix the query and rerun it.
- If repair fails, the UI shows an error and the exception is logged.

### 9.3 Logging

- Implemented in `utils/logger.py`.
- Logs are written to `logs/app.log`.
- The app logs SQL generation, query execution, insight generation, and fatal errors.

## 10. Non-Functional Constraints

- The system is currently limited to a single dataset and table (`sales`).
- The app does not support user authentication or access control.
- The system assumes the OpenAI-compatible API endpoint is available and authenticated.
- The SQL safety check is limited to statement count and type, not semantic analysis.
- The application assumes the dataset CSV file exists at `dataset/2/ecommerce_customer_behavior_dataset_v2.csv`.

## 11. Deployment and Installation

### 11.1 Required Environment

- Python 3.11+
- `.env` file containing:
  - `LLM_BASE_URL`
  - `LLM_API_KEY`

### 11.2 Dependencies

Listed in `requirements.txt`:
- `streamlit>=1.58.0`
- `openai>=2.41.0`
- `dotenv>=0.9.9`
- `duckdb>=1.5.3`
- `sqlparse>=0.5.5`

### 11.3 Running the App

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create `.env` in the repository root.
3. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

### 11.4 Optional Dataset Download

- `downloadDataset.py` can download the dataset via `kagglehub` if configured.
- It is not required by the app if the CSV is already present.

## 12. Test and Verification

### 12.1 Manual Test Scripts

- `test_agent.py` runs a small set of example questions through the pipeline and prints results.
- `fullTest.py` provides a similar manual test flow with query generation and execution.

### 12.2 Verification Criteria

- Successful SQL generation for natural language questions.
- Successful execution of generated SQL on the `sales` table.
- Proper blocking of non-`SELECT` SQL.
- Successful insight generation from returned results.
- Streamlit UI displays SQL, results, metrics, and insights.

## 13. Known Limitations and Future Improvements

### 13.1 Current Limitations

- No unit test suite or coverage enforcement.
- SQL validation is basic and may not block every unsafe query.
- The system expects the entire result dataset to fit in memory for `DataFrame` display.
- The `generate_insights` prompt uses only the first 20 rows, which may limit insight completeness.
- The dataset schema is fixed and not dynamically extensible to other tables.

### 13.2 Suggested Enhancements

- Add unit tests for validator, SQL generation, repair, database layer, and insights.
- Introduce stronger SQL sanitization and a whitelist-based parser.
- Support additional dataset files and dynamic table selection.
- Add caching for LLM responses and query results.
- Add user authentication and query history.

## 14. File Reference Summary

- `SRS.md` — Project requirements and design specification.
- `README.md` — User-facing setup instructions and overview.
- `app.py` — Main Streamlit application.
- `config.py` — Environment and constants.
- `downloadDataset.py` — Dataset download helper.
- `fullTest.py` — Manual pipeline tester.
- `test_agent.py` — Example question runner.
- `database/connection.py` — DuckDB connection and table creation.
- `database/queries.py` — Schema retrieval and SQL execution.
- `agent/llm.py` — LLM request wrapper.
- `agent/sql_generator.py` — SQL prompt generation and repair.
- `agent/insights.py` — Business insight generation.
- `utils/validator.py` — SQL safety validator.
- `utils/logger.py` — File-based logging setup.
- `dataset/2/` — Dataset files and metadata.
- `requirements.txt` — Dependency list.

## 15. Function Reference

### `config.py`
- `MODEL` — String constant for the LLM model name.
- `LLM_BASE_URL` — String loaded from `.env` for the LLM service base URL.
- `LLM_API_KEY` — String loaded from `.env` for the LLM API key.
- `DATASET_PATH` — String path to the CSV dataset file used by DuckDB.

### `agent/llm.py`
- `run_prompt(prompt)`
  - Input: `prompt` (string) — a full LLM instruction/message.
  - Behavior: calls the OpenAI-compatible client `client.chat.completions.create` with `temperature=0`.
  - Output: raw text string returned by the LLM from `response.choices[0].message.content`.

### `agent/sql_generator.py`
- `generate_sql(question)`
  - Input: `question` (string) — user-provided business question.
  - Behavior: fetches the dataset schema, constructs a SQL generation prompt with rules, calls `run_prompt`, strips Markdown fences, and logs the SQL.
  - Output: SQL string expected to be a single DuckDB `SELECT` statement.

- `repair_sql(question, bad_sql, error)`
  - Input: `question` (string), `bad_sql` (string), `error` (string).
  - Behavior: builds a repair prompt containing the original question, the failed SQL, and the execution error; calls `run_prompt`; strips Markdown fences; logs the repaired SQL.
  - Output: repaired SQL string.

### `agent/insights.py`
- `generate_insights(question, df)`
  - Input: `question` (string), `df` (pandas `DataFrame`) containing query results.
  - Behavior: converts the first 20 rows of `df` to text, prompts the LLM for a direct answer, key findings, and business implications.
  - Output: text string containing business insights.

### `database/connection.py`
- `get_connection()`
  - Input: none.
  - Behavior: initializes or reuses a cached Streamlit-backed DuckDB connection; creates or replaces the `sales` table by reading the CSV dataset via `read_csv_auto`.
  - Output: active DuckDB connection object.

### `database/queries.py`
- `get_schema()`
  - Input: none.
  - Behavior: executes `DESCRIBE sales` against the DuckDB connection and formats the schema rows as a newline-separated string.
  - Output: schema description string.

- `run_sql(sql)`
  - Input: `sql` (string) — validated SQL query.
  - Behavior: executes the SQL query using the DuckDB connection and converts the result to a pandas `DataFrame`.
  - Output: pandas `DataFrame` containing query results.

### `utils/validator.py`
- `validate_sql(sql)`
  - Input: `sql` (string).
  - Behavior: parses the SQL with `sqlparse`; verifies exactly one statement and that the statement type is `SELECT`.
  - Output: boolean `True` if the SQL is valid and safe; otherwise `False`.

### `utils/logger.py`
- `logger` — configured `logging.Logger` instance.
  - Behavior: writes INFO and ERROR logs to `logs/app.log` with timestamped formatting.

### `app.py`
- Top-level Streamlit workflow.
  - Inputs: user-provided question text via the Streamlit input widget.
  - Behavior: orchestrates SQL generation, validation, execution, automatic repair on failure, result display, insight generation, time metrics, and error reporting.
  - Outputs: Streamlit UI display of generated SQL, query results, metrics, and business insights.

### `test_agent.py`
- `ask(question)`
  - Input: `question` (string).
  - Behavior: generates SQL, validates it, executes it, prints the first results, and prints generated insights.
  - Output: console output of SQL, results, and insights.

### `fullTest.py`
- `ask(question)`
  - Input: `question` (string).
  - Behavior: generates and prints SQL, validates and executes it, and prints the query results.
  - Output: console output of SQL and query results.

### `downloadDataset.py`
- Script-level dataset download helper.
  - Behavior: uses `kagglehub.dataset_download` to fetch dataset files, moves them into `dataset/`, and prints the saved path.
  - Output: downloaded dataset saved locally and a console success message.

---

_End of Specification._
