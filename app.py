"""Main Streamlit entrypoint for Zippto Night Owl – BI & Experiment Analysis."""

import streamlit as st

from src.analytics import warehouse_exists
from src.cleaning import build_duckdb_warehouse

if not warehouse_exists():
    build_duckdb_warehouse()

st.set_page_config(
    page_title="Zippto Night Owl | BI & Experiment Analysis",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = [
    st.Page("pages/01_Executive_Overview.py", title="Executive Overview", icon="📊", default=True),
    st.Page("pages/02_Data_Quality.py", title="Data Quality & Audit", icon="🛡️"),
    st.Page("pages/03_Night_vs_Day.py", title="Night vs Day Analysis", icon="🌙"),
    st.Page("pages/04_Unit_Economics.py", title="Unit Economics", icon="💹"),
    st.Page("pages/05_Experiment_Analysis.py", title="Experiment Analysis", icon="🧪"),
    st.Page("pages/06_Customer_Retention.py", title="Customer Retention", icon="🔁"),
    st.Page("pages/07_Forecasting.py", title="Forecasting", icon="📈"),
    st.Page("pages/08_AI_Ask_Data.py", title="AI Ask Data", icon="🤖"),
    st.Page("pages/09_CFO_Decision_Memo.py", title="CFO Decision Memo", icon="📑"),
]

pg = st.navigation(pages)
pg.run()
