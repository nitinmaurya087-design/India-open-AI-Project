"""AI Ask Data — Verified & SQL-Guarded DuckDB Query Interface."""

import duckdb
import streamlit as st

from components.layout import init_global_filters, render_page_header
from components.theme import inject_theme
from src.config import PROCESSED_DIR
from src.sql_guard import validate_readonly_sql

inject_theme()
init_global_filters()

render_page_header(
    "AI Ask Data",
    "Strict SELECT-only DuckDB interface over approved analytical tables; rejects unsafe SQL.",
    badge="SQL-Guarded & Grounded",
)

PRESET_QUERIES = {
    "Net GMV by City (Since Launch)": "SELECT city, COUNT(*) AS orders, ROUND(SUM(net_gmv), 2) AS net_gmv FROM v_order_economics WHERE is_since_launch = TRUE GROUP BY 1 ORDER BY 3 DESC;",
    "Night vs Day AOV & On-Time %": "SELECT is_night, COUNT(*) AS orders, ROUND(AVG(gmv), 2) AS aov, ROUND(AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END)*100, 2) AS on_time_pct FROM cleaned_orders WHERE is_since_launch = TRUE GROUP BY 1;",
    "Do Night Users Order More During Daytime?": "WITH night_users AS (SELECT DISTINCT customer_id FROM cleaned_orders WHERE is_since_launch = TRUE AND is_night = TRUE) SELECT CASE WHEN n.customer_id IS NOT NULL THEN 'Night-Active User' ELSE 'Day-Only User' END AS segment, COUNT(DISTINCT o.customer_id) AS users, ROUND(COUNT(CASE WHEN NOT o.is_night THEN 1 END) * 1.0 / COUNT(DISTINCT o.customer_id), 2) AS day_orders_per_user FROM cleaned_orders o LEFT JOIN night_users n ON o.customer_id = n.customer_id WHERE o.is_since_launch = TRUE GROUP BY 1;",
}

choice = st.selectbox("Select a Verified Analytical Question", list(PRESET_QUERIES.keys()))
sql = st.text_area("Executable DuckDB SQL (SELECT-only, allowlisted tables)", value=PRESET_QUERIES[choice], height=100)

if st.button("Run Verified Query", type="primary"):
    ok, reason = validate_readonly_sql(sql)
    if not ok:
        st.error(f"Query rejected by SQL security guard: {reason}")
    else:
        db_path = PROCESSED_DIR / "zippto.duckdb"
        if not db_path.exists():
            st.error("DuckDB warehouse not found.")
        else:
            try:
                con = duckdb.connect(str(db_path), read_only=True)
                df_res = con.execute(sql).df()
                con.close()
                st.dataframe(df_res, use_container_width=True, hide_index=True)
            except Exception as exc:
                st.error(f"SQL Execution Error: {exc}")
