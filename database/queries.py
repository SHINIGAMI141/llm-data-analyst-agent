from database.connection import get_connection
from utils.logger import logger

conn = get_connection()


def get_schema():

    schema = conn.execute("""
        DESCRIBE sales
    """).fetchdf()

    return "\n".join(
        f"{row['column_name']} ({row['column_type']})"
        for _, row in schema.iterrows()
    )


def run_sql(sql):

    logger.info("Executing SQL query")

    df = conn.execute(sql).df()

    logger.info(
        f"Query executed successfully. Rows returned: {len(df)}"
    )

    return df