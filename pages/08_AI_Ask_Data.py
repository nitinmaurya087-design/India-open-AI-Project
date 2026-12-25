"""AI Ask Data — Verified & SQL-Guarded DuckDB Query Interface."""

import duckdb
import streamlit as st

from components.layout import init_global_filters, render_page_header
from components.theme import inject_theme
from src.analytics import _build_where_clause
from src.config import PROCESSED_DIR
from src.sql_guard import validate_readonly_sql

inject_theme()
filters = init_global_filters()

render_page_header(
    "AI Ask Data",
    f"Strict SELECT-only DuckDB interface over approved analytical tables · {filters['city']} · {filters['period']}",
    badge="SQL-Guarded & Grounded",
)


def build_preset_queries(active_filters: dict[str, str]) -> dict[str, str]:
    """Return approved preset SQL queries synchronized with global filters."""
    where = _build_where_clause(active_filters)
    return {
        "Net GMV by City (Since Launch)": (
            f"SELECT city, COUNT(*) AS orders, ROUND(SUM(net_gmv), 2) AS net_gmv "
            f"FROM v_order_economics WHERE {where} GROUP BY 1 ORDER BY 3 DESC;"
        ),
        "Night vs Day AOV & On-Time %": (
            f"SELECT is_night, COUNT(*) AS orders, ROUND(AVG(gmv), 2) AS aov, "
            f"ROUND(AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END)*100, 2) AS on_time_pct "
            f"FROM v_order_economics WHERE {where} GROUP BY 1;"
        ),
        "Do Night Users Order More During Daytime?": (
            "WITH night_users AS (SELECT DISTINCT customer_id FROM cleaned_orders "
            "WHERE is_since_launch = TRUE AND is_night = TRUE) "
            "SELECT CASE WHEN n.customer_id IS NOT NULL THEN 'Night-Active User' ELSE 'Day-Only User' END AS segment, "
            "COUNT(DISTINCT o.customer_id) AS users, "
            "ROUND(COUNT(CASE WHEN NOT o.is_night THEN 1 END) * 1.0 / COUNT(DISTINCT o.customer_id), 2) AS day_orders_per_user "
            "FROM cleaned_orders o LEFT JOIN night_users n ON o.customer_id = n.customer_id "
            "WHERE o.is_since_launch = TRUE GROUP BY 1;"
        ),
    }


PRESET_QUERIES = build_preset_queries(filters)
filter_sig = f"{filters['city']}|{filters['period']}|{filters['hour_band']}|{filters['experiment_group']}"


def _on_preset_change() -> None:
    selected = st.session_state["ask_data_preset"]
    st.session_state["ask_data_sql"] = PRESET_QUERIES[selected]
    st.session_state.pop("ask_data_result", None)


if "ask_data_preset" not in st.session_state:
    st.session_state["ask_data_preset"] = list(PRESET_QUERIES.keys())[0]

if "ask_data_sql" not in st.session_state or st.session_state.get("ask_data_filter_sig") != filter_sig:
    st.session_state["ask_data_sql"] = PRESET_QUERIES[st.session_state["ask_data_preset"]]
    st.session_state["ask_data_filter_sig"] = filter_sig
    st.session_state.pop("ask_data_result", None)

st.selectbox(
    "Select a Verified Analytical Question",
    list(PRESET_QUERIES.keys()),
    key="ask_data_preset",
    on_change=_on_preset_change,
)

sql = st.text_area(
    "Executable DuckDB SQL (SELECT-only, allowlisted tables)",
    key="ask_data_sql",
    height=110,
)

if st.button("Run Verified Query", type="primary"):
    ok, reason = validate_readonly_sql(sql)
    if not ok:
        st.session_state.pop("ask_data_result", None)
        st.warning(f"Query blocked by SQL security guard: {reason}")
    else:
        db_path = PROCESSED_DIR / "zippto.duckdb"
        if not db_path.exists():
            st.error("DuckDB warehouse not found.")
        else:
            try:
                con = duckdb.connect(str(db_path), read_only=True)
                df_res = con.execute(sql).df()
                con.close()
                st.session_state["ask_data_result"] = df_res
            except Exception as exc:
                st.session_state.pop("ask_data_result", None)
                st.error(f"SQL Execution Error: {exc}")

if "ask_data_result" in st.session_state:
    df_out = st.session_state["ask_data_result"]
    if df_out.empty:
        st.info("Query executed successfully and returned 0 rows for the active filters.")
    else:
        st.dataframe(df_out, use_container_width=True, hide_index=True)
