from openai import OpenAI
import duckdb
import pandas as pd
import os
from dotenv import load_dotenv
load_dotenv()

# -----------------------------
# 1. LM STUDIO CLIENT
# -----------------------------
client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL = "qwen3-vl-8b-instruct"

# -----------------------------
# 2. LOAD DATA INTO DUCKDB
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

print("✅ Data loaded into DuckDB")

# -----------------------------
# 3. SQL GENERATION FUNCTION
# -----------------------------
def generate_sql(question):
    prompt = f"""
You are an expert SQL analyst.

Return ONLY SQL (no explanation).

Table: sales

Columns:
Order_ID, Customer_ID, Date, Age, Gender, City,
Product_Category, Unit_Price, Quantity, Discount_Amount,
Total_Amount, Payment_Method, Device_Type,
Session_Duration_Minutes, Pages_Viewed,
Is_Returning_Customer, Delivery_Time_Days, Customer_Rating

Rules:
- Only SELECT queries
- Use DuckDB syntax

Question:
{question}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    sql = response.choices[0].message.content.strip()

    # basic cleanup (sometimes models add ```sql)
    sql = sql.replace("```sql", "").replace("```", "").strip()

    return sql

# -----------------------------
# 4. VALIDATION (SAFE)
# -----------------------------
def validate_sql(sql):
    banned = ["delete", "drop", "update", "insert", "alter", "create"]
    sql_lower = sql.lower()

    if not sql_lower.strip().startswith("select"):
        return False

    for b in banned:
        if b in sql_lower:
            return False

    return True

# -----------------------------
# 5. EXECUTION
# -----------------------------
def run_sql(sql):
    return conn.execute(sql).df()

# -----------------------------
# 6. FULL AGENT PIPELINE
# -----------------------------
def ask(question):
    print("\n==============================")
    print("QUESTION:", question)

    sql = generate_sql(question)
    print("\nGENERATED SQL:\n", sql)

    if not validate_sql(sql):
        print("\n❌ Blocked unsafe SQL")
        return

    try:
        df = run_sql(sql)
        print("\nRESULT:")
        print(df.head(10))
    except Exception as e:
        print("\n❌ SQL Execution Error:")
        print(e)

# -----------------------------
# 7. TEST CASES
# -----------------------------
if __name__ == "__main__":

    ask("What are the top 5 cities by total revenue?")

    ask("Which product category has the highest average customer rating?")

    ask("Do returning customers spend more than new customers?")