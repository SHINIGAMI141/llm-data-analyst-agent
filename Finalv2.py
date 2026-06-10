import streamlit as st
from openai import OpenAI
import duckdb
import os
import sqlparse
import time
from dotenv import load_dotenv
load_dotenv()

# -----------------------------
# LM STUDIO CLIENT
# -----------------------------
client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL = "qwen3-vl-8b-instruct"

# -----------------------------
# DATABASE
# -----------------------------
dataset_path = os.path.join(
    os.getcwd(),
    "dataset",
    "2",
    "ecommerce_customer_behavior_dataset_v2.csv"
)

@st.cache_resource
def get_connection():

    conn = duckdb.connect()

    conn.execute(f"""
        CREATE OR REPLACE TABLE sales AS
        SELECT *
        FROM read_csv_auto('{dataset_path}')
    """)

    return conn

conn = get_connection()
# query=f"CREATE TABLE sales AS SELECT * FROM read_csv_auto('{dataset_path}')"

# conn.execute(query)

# -----------------------------
# CALL LLM
# -----------------------------
def run_prompt(prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    return response.choices[0].message.content


# -----------------------------
# SQL GENERATION
# -----------------------------

def get_schema():
    schema = conn.execute("""
        DESCRIBE sales
    """).fetchdf()

    return "\n".join(
        f"{row['column_name']} ({row['column_type']})"
        for _, row in schema.iterrows()
    )

def generate_sql(question):

    schema = get_schema()

    prompt = f"""
You are an expert DuckDB SQL analyst.

Rules:

1. Return only SQL.
2. Use only columns from schema.
3. Never invent columns.
4. Return exactly one SELECT statement.
5. Never use INSERT, UPDATE, DELETE, DROP, ALTER, CREATE.
6. Use DuckDB syntax.
7. Use aliases where appropriate.

Table: sales

Schema:
    {schema}

Question:
{question}
"""

    response = run_prompt(prompt)

    sql = response
    sql = sql.replace("```sql", "").replace("```", "").strip()

    return sql

# -----------------------------
# SQL VALIDATION
# -----------------------------
def validate_sql(sql):

    statements = sqlparse.parse(sql)

    if len(statements) != 1:
        return False

    parsed = statements[0]

    if parsed.get_type() != "SELECT":
        return False

    return True

# -----------------------------
# RUN QUERY
# -----------------------------
def run_sql(sql):
    return conn.execute(sql).df()


# -----------------------------
# REPAIR QUERY
# -----------------------------
def repair_sql(question, bad_sql, error):

    prompt = f"""
Question:
{question}

Generated SQL:
{bad_sql}

Execution Error:
{error}

Fix the query.

Return ONLY SQL.
"""
    
# -----------------------------
# Business INSIGHT
# -----------------------------
def generate_insights(question, df):
    data_preview = df.head(20).to_string()
    prompt = f"""
You are a business analyst.

Question:
{question}

Results:
{data_preview}

Provide:

1. Direct answer
2. Key findings
3. Business implications
"""
    
    response=run_prompt(prompt)
    return response


# -----------------------------
# STREAMLIT UI
# -----------------------------
st.title("📊 LLM Data Analyst Agent")

question = st.text_input("Ask a business question:")

if st.button("Run Analysis") and question:

    st.write("### 🧠 Generating SQL...")

    start = time.time()

    sql = generate_sql(question)
    st.code(sql, language="sql")

    if not validate_sql(sql):
        st.error("Unsafe SQL blocked")
        st.stop()

    try:
        try:
            df = run_sql(sql)

        except Exception as e:

            repaired_sql = repair_sql(
                question,
                sql,
                str(e)
            )

            df = run_sql(repaired_sql)

            st.warning("Query automatically repaired")
            st.code(repaired_sql)

        st.write("### 📊 Results")

        elapsed = time.time() - start
        st.metric(
            "Execution Time",
            f"{elapsed:.2f}s"
        )
        st.dataframe(df)

        start = time.time()
        insights = generate_insights(
            question,
            df
        )
        elapsed = time.time() - start
        st.write("### 📈 Business Insights")
        st.write(insights)

        st.metric(
            "Execution Time",
            f"{elapsed:.2f}s"
        )

    except Exception as e:
        st.error(f"SQL Error: {e}")