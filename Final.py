import streamlit as st
from openai import OpenAI
import duckdb
import os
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
conn = duckdb.connect()
query=f"CREATE TABLE sales AS SELECT * FROM read_csv_auto('{dataset_path}')"

conn.execute(query)

# -----------------------------
# SQL GENERATION
# -----------------------------
def generate_sql(question):
    prompt = f"""
You are a SQL expert.

Return ONLY SQL.

Table: sales

Columns:
Order_ID, Customer_ID, Date, Age, Gender, City,
Product_Category, Unit_Price, Quantity, Discount_Amount,
Total_Amount, Payment_Method, Device_Type,
Session_Duration_Minutes, Pages_Viewed,
Is_Returning_Customer, Delivery_Time_Days, Customer_Rating

Question:
{question}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    sql = response.choices[0].message.content
    sql = sql.replace("```sql", "").replace("```", "").strip()

    return sql

# -----------------------------
# SQL VALIDATION
# -----------------------------
def validate_sql(sql):
    bad = ["delete", "drop", "update", "insert", "alter", "create"]
    return sql.lower().startswith("select") and not any(b in sql.lower() for b in bad)

# -----------------------------
# RUN QUERY
# -----------------------------
def run_sql(sql):
    return conn.execute(sql).df()

# -----------------------------
# STREAMLIT UI
# -----------------------------
st.title("📊 LLM Data Analyst Agent")

question = st.text_input("Ask a business question:")

if st.button("Run Analysis") and question:

    st.write("### 🧠 Generating SQL...")

    sql = generate_sql(question)
    st.code(sql, language="sql")

    if not validate_sql(sql):
        st.error("Unsafe SQL blocked")
        st.stop()

    try:
        df = run_sql(sql)

        st.write("### 📊 Results")
        st.dataframe(df)

        st.write("### 📌 Quick Insight")

        st.write(f"""
        - Rows returned: {len(df)}
        - Columns: {len(df.columns)}
        """)

    except Exception as e:
        st.error(f"SQL Error: {e}")