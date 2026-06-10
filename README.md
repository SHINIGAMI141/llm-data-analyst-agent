# LLM Data Analyst Agent

A Streamlit-based AI data analyst that converts natural language business questions into SQL, executes them against a DuckDB dataset, and returns results with generated insights.

## Features

- Natural language question input
- SQL generation using an OpenAI-compatible LLM
- DuckDB backend with a local CSV dataset
- SQL validation to allow only safe `SELECT` queries
- Automatic query repair on execution failure
- Streamlit UI for interactive data exploration

## Requirements

- Python 3.11 or newer
- `streamlit`
- `openai`
- `dotenv`
- `duckdb`
- `sqlparse`

Dependencies are listed in `requirements.txt`.

## Setup

1. Clone the repository.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the repository root with the following values:

```env
LLM_BASE_URL=https://api.your-openai-compatible-host.com
LLM_API_KEY=your_api_key_here
```

4. Confirm the dataset file exists at:

- `dataset/2/ecommerce_customer_behavior_dataset_v2.csv`

This dataset is loaded into a DuckDB table named `sales` when the app starts.

## Run

```bash
streamlit run app.py
```

Then open the local Streamlit URL shown in the terminal.

## Code overview

- `app.py` - Streamlit application entrypoint
- `agent/sql_generator.py` - Builds prompts and generates SQL from user questions
- `agent/llm.py` - Sends prompts to the configured LLM
- `database/connection.py` - Loads the CSV dataset into DuckDB
- `database/queries.py` - Executes SQL queries against DuckDB
- `utils/validator.py` - Ensures only `SELECT` statements are allowed

## Notes

- The app is intentionally restricted to a single `SELECT` statement for safety.
- The model is configured in `config.py` as `qwen3-vl-8b-instruct`.
- If SQL execution fails, the agent attempts an automatic repair and retry.
