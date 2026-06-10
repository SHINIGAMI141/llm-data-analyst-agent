from agent.llm import run_prompt
from database.queries import get_schema
from utils.logger import logger


def generate_sql(question):

    logger.info(f"Generating SQL for question: {question}")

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

    sql = run_prompt(prompt)

    sql = (
        sql.replace("```sql", "")
        .replace("```", "")
        .strip()
    )

    logger.info(f"Generated SQL:\n{sql}")

    return sql


def repair_sql(question, bad_sql, error):

    logger.warning(
        f"Repair triggered.\n"
        f"Question: {question}\n"
        f"Error: {error}"
    )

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

    repaired_sql = run_prompt(prompt)

    repaired_sql = (
        repaired_sql.replace("```sql", "")
        .replace("```", "")
        .strip()
    )

    logger.info(
        f"Repaired SQL:\n{repaired_sql}"
    )

    return repaired_sql