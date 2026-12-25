"""Live DuckDB analytics queries respecting global sidebar filters."""

from __future__ import annotations

from typing import Any

import duckdb
import pandas as pd
import streamlit as st

from src.config import PROCESSED_DIR


def warehouse_exists() -> bool:
    """Return True if zippto.duckdb has been materialized."""
    return (PROCESSED_DIR / "zippto.duckdb").exists()


def _build_where_clause(filters: dict[str, str]) -> str:
    clauses = ["1=1"]
    if filters.get("city") and filters["city"] != "All Cities":
        clauses.append(f"city = '{filters['city']}'")
    if filters.get("period") == "Since Launch (Weeks 9–16)":
        clauses.append("is_since_launch = TRUE")
    elif filters.get("period") == "Pre-Launch (Weeks 1–8)":
        clauses.append("is_since_launch = FALSE")
    if filters.get("hour_band") == "Night (00:00–04:00 IST)":
        clauses.append("is_night = TRUE")
    elif filters.get("hour_band") == "Day (04:00–24:00 IST)":
        clauses.append("is_night = FALSE")
    if filters.get("experiment_group") and filters["experiment_group"] != "All Groups":
        clauses.append(f"experiment_group = '{filters['experiment_group']}'")
    return " AND ".join(clauses)


@st.cache_data(ttl=300)
def get_overview_kpis(filters: dict[str, str]) -> dict[str, Any] | None:
    """Fetch live overview KPIs from v_order_economics."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    row = con.execute(
        f"""
        SELECT
            COUNT(*) AS delivered_orders,
            COALESCE(SUM(net_gmv), 0) AS net_gmv,
            COALESCE(AVG(CASE WHEN is_night THEN 1.0 ELSE 0.0 END) * 100.0, 0) AS night_share_pct
        FROM v_order_economics
        WHERE {where}
        """
    ).fetchone()
    con.close()
    return {
        "delivered_orders": int(row[0]),
        "net_gmv": float(row[1]),
        "night_share_pct": float(row[2]),
    }


@st.cache_data(ttl=300)
def get_weekly_trends(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch weekly net GMV and order volume by Night vs Day."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        SELECT
            DATE_TRUNC('week', created_at_ist) AS week_start,
            CASE WHEN is_night THEN 'Night (00-04 IST)' ELSE 'Day (04-24 IST)' END AS segment,
            COUNT(*) AS orders,
            SUM(net_gmv) AS net_gmv
        FROM v_order_economics
        WHERE {where}
        GROUP BY 1, 2
        ORDER BY 1, 2
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_city_net_gmv(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch Net GMV by city."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        SELECT
            city,
            COUNT(*) AS delivered_orders,
            SUM(net_gmv) AS net_gmv
        FROM v_order_economics
        WHERE {where}
        GROUP BY 1
        ORDER BY net_gmv DESC
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_audit_report() -> pd.DataFrame | None:
    """Fetch the auditable data quality report from DuckDB."""
    if not warehouse_exists():
        return None
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute("SELECT * FROM data_quality_audit").df()
    con.close()
    return df
