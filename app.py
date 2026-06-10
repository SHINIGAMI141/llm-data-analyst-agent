import streamlit as st
import time
from utils.logger import logger

from agent.sql_generator import (
    generate_sql,
    repair_sql
)

from agent.insights import (
    generate_insights
)

from database.queries import (
    run_sql
)

from utils.validator import (
    validate_sql
)

st.title("📊 LLM Data Analyst Agent")

question = st.text_input(
    "Ask a business question:"
)

if st.button("Run Analysis") and question:

    logger.info(
    "=" * 80
    )

    logger.info(
        f"New Analysis Started\nQuestion: {question}"
    )

    start = time.time()

    sql_start = time.time()

    sql = generate_sql(question)

    sql_time = time.time() - sql_start

    logger.info(
        f"SQL Generation Time: {sql_time:.2f}s"
    )

    st.write("### SQL")
    st.code(sql, language="sql")

    if not validate_sql(sql):
        logger.warning(
        f"Unsafe SQL blocked:\n{sql}"
        )

        st.error("Unsafe SQL blocked")
        st.stop()

    try:

        try:
            query_start = time.time()

            df = run_sql(sql)

            query_time = time.time() - query_start

            logger.info(
                f"Query Execution Time: {query_time:.2f}s"
            )

        except Exception as e:

            repaired_sql = repair_sql(
                question,
                sql,
                str(e)
            )

            query_start = time.time()

            df = run_sql(repaired_sql)

            query_time = time.time() - query_start

            logger.info(
                f"Query Execution Time: {query_time:.2f}s"
            )

            st.warning(
                "Query automatically repaired"
            )

            st.code(
                repaired_sql,
                language="sql"
            )

        elapsed = time.time() - start

        st.metric(
            "Query Time",
            f"{elapsed:.2f}s"
        )

        st.write("### Results")
        st.dataframe(df)

        insight_start = time.time()

        insights = generate_insights(
            question,
            df
        )

        insight_time  = (
            time.time() - insight_start
        )

        logger.info(
            f"Insight Generation Time: {insight_time:.2f}s"
        )

        st.write("### Business Insights")
        st.write(insights)

        st.metric(
            "Insight Time",
            f"{insight_time:.2f}s"
        )

        logger.info(
            f"""
        ANALYSIS COMPLETE

        Question:
        {question}

        Rows Returned:
        {len(df)}

        SQL Time:
        {sql_time:.2f}s

        Query Time:
        {query_time:.2f}s

        Insight Time:
        {insight_time:.2f}s
        """
        )

    except Exception as e:

        logger.exception(
            f"Fatal error occurred: {e}"
        )

        st.error(
            f"SQL Error: {e}"
        )