import duckdb
import streamlit as st

from config import DATASET_PATH

@st.cache_resource
def get_connection():

    conn = duckdb.connect()

    conn.execute(f"""
        CREATE OR REPLACE TABLE sales AS
        SELECT *
        FROM read_csv_auto('{DATASET_PATH}')
    """)

    return conn