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
def get_night_vs_day_metrics(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch Night vs Day operational & financial comparison."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        SELECT
            CASE WHEN is_night THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS segment,
            COUNT(*) AS orders,
            ROUND(SUM(net_gmv), 2) AS net_gmv,
            ROUND(AVG(gmv), 2) AS aov,
            ROUND(AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) * 100, 2) AS on_time_pct,
            ROUND(ABS(SUM(refund_gmv)) / NULLIF(SUM(gmv), 0) * 100, 2) AS refund_rate_pct
        FROM v_order_economics
        WHERE {where}
        GROUP BY 1
        ORDER BY 1 DESC
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_hourly_metrics(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch hourly order volume, AOV, on-time %, and variable CM."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        SELECT
            order_hour_ist AS hour,
            COUNT(*) AS orders,
            ROUND(SUM(net_gmv), 2) AS net_gmv,
            ROUND(AVG(gmv), 2) AS aov,
            ROUND(AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) * 100, 2) AS on_time_pct,
            ROUND(AVG(net_revenue - rider_cost_per_order - packaging_cost_per_order), 2) AS var_cm_per_order
        FROM v_order_economics
        WHERE {where}
        GROUP BY 1
        ORDER BY 1
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_unit_economics_by_city(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch city-level unit economics including full store-night fixed cost allocation."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        WITH city_orders AS (
            SELECT
                city,
                COUNT(*) AS orders,
                SUM(net_revenue) AS net_revenue,
                SUM(rider_cost_per_order) AS rider_cost,
                SUM(packaging_cost_per_order) AS packaging_cost
            FROM v_order_economics
            WHERE {where}
            GROUP BY 1
        ),
        city_stores AS (
            SELECT
                city,
                COUNT(*) * 56 * 2300.0 AS night_store_cost
            FROM stores
            WHERE night_enabled = TRUE
            GROUP BY 1
        )
        SELECT
            o.city,
            o.orders,
            ROUND(o.net_revenue / o.orders, 2) AS net_rev_per_order,
            ROUND(o.rider_cost / o.orders, 2) AS rider_cost_per_order,
            ROUND(o.packaging_cost / o.orders, 2) AS pkg_cost_per_order,
            ROUND(COALESCE(s.night_store_cost, 0.0) / o.orders, 2) AS store_cost_per_order,
            ROUND((o.net_revenue - o.rider_cost - o.packaging_cost - COALESCE(s.night_store_cost, 0.0)) / o.orders, 2) AS cm_per_order
        FROM city_orders o
        LEFT JOIN city_stores s ON o.city = s.city
        ORDER BY cm_per_order ASC
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_retention_metrics(filters: dict[str, str]) -> dict[str, object] | None:
    """Fetch customer repeat rate and daytime-ordering comparison."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    night_cust = con.execute(
        f"""
        WITH c AS (
            SELECT customer_id, COUNT(*) AS cnt
            FROM v_order_economics
            WHERE {where} AND is_night = TRUE
            GROUP BY 1
        )
        SELECT
            COUNT(*) AS night_customers,
            SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
            ROUND(AVG(CASE WHEN cnt >= 2 THEN 1.0 ELSE 0.0 END) * 100, 2) AS repeat_rate_pct
        FROM c
        """
    ).fetchone()
    day_comp = con.execute(
        """
        WITH night_users AS (
            SELECT DISTINCT customer_id
            FROM cleaned_orders
            WHERE is_since_launch = TRUE AND is_night = TRUE
        )
        SELECT
            CASE WHEN n.customer_id IS NOT NULL THEN 'Night-Active User' ELSE 'Day-Only User' END AS segment,
            COUNT(DISTINCT o.customer_id) AS users,
            ROUND(COUNT(CASE WHEN NOT o.is_night THEN 1 END) * 1.0 / COUNT(DISTINCT o.customer_id), 2) AS day_orders_per_user
        FROM cleaned_orders o
        LEFT JOIN night_users n ON o.customer_id = n.customer_id
        WHERE o.is_since_launch = TRUE
        GROUP BY 1
        """
    ).df()
    con.close()
    return {
        "night_customers": int(night_cust[0] or 0),
        "repeat_customers": int(night_cust[1] or 0),
        "repeat_rate_pct": float(night_cust[2] or 0.0),
        "day_comparison": day_comp,
    }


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
def get_night_vs_day_metrics(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch Night vs Day operational & financial comparison."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        SELECT
            CASE WHEN is_night THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS segment,
            COUNT(*) AS orders,
            ROUND(SUM(net_gmv), 2) AS net_gmv,
            ROUND(AVG(gmv), 2) AS aov,
            ROUND(AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) * 100, 2) AS on_time_pct,
            ROUND(ABS(SUM(refund_gmv)) / NULLIF(SUM(gmv), 0) * 100, 2) AS refund_rate_pct
        FROM v_order_economics
        WHERE {where}
        GROUP BY 1
        ORDER BY 1 DESC
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_hourly_metrics(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch hourly order volume, AOV, on-time %, and variable CM."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        SELECT
            order_hour_ist AS hour,
            COUNT(*) AS orders,
            ROUND(SUM(net_gmv), 2) AS net_gmv,
            ROUND(AVG(gmv), 2) AS aov,
            ROUND(AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) * 100, 2) AS on_time_pct,
            ROUND(AVG(net_revenue - rider_cost_per_order - packaging_cost_per_order), 2) AS var_cm_per_order
        FROM v_order_economics
        WHERE {where}
        GROUP BY 1
        ORDER BY 1
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_unit_economics_by_city(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch city-level unit economics including full store-night fixed cost allocation."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        WITH city_orders AS (
            SELECT
                city,
                COUNT(*) AS orders,
                SUM(net_revenue) AS net_revenue,
                SUM(rider_cost_per_order) AS rider_cost,
                SUM(packaging_cost_per_order) AS packaging_cost
            FROM v_order_economics
            WHERE {where}
            GROUP BY 1
        ),
        city_stores AS (
            SELECT
                city,
                COUNT(*) * 56 * 2300.0 AS night_store_cost
            FROM stores
            WHERE night_enabled = TRUE
            GROUP BY 1
        )
        SELECT
            o.city,
            o.orders,
            ROUND(o.net_revenue / o.orders, 2) AS net_rev_per_order,
            ROUND(o.rider_cost / o.orders, 2) AS rider_cost_per_order,
            ROUND(o.packaging_cost / o.orders, 2) AS pkg_cost_per_order,
            ROUND(COALESCE(s.night_store_cost, 0.0) / o.orders, 2) AS store_cost_per_order,
            ROUND((o.net_revenue - o.rider_cost - o.packaging_cost - COALESCE(s.night_store_cost, 0.0)) / o.orders, 2) AS cm_per_order
        FROM city_orders o
        LEFT JOIN city_stores s ON o.city = s.city
        ORDER BY cm_per_order ASC
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_retention_metrics(filters: dict[str, str]) -> dict[str, object] | None:
    """Fetch customer repeat rate and daytime-ordering comparison."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    night_cust = con.execute(
        f"""
        WITH c AS (
            SELECT customer_id, COUNT(*) AS cnt
            FROM v_order_economics
            WHERE {where} AND is_night = TRUE
            GROUP BY 1
        )
        SELECT
            COUNT(*) AS night_customers,
            SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
            ROUND(AVG(CASE WHEN cnt >= 2 THEN 1.0 ELSE 0.0 END) * 100, 2) AS repeat_rate_pct
        FROM c
        """
    ).fetchone()
    day_comp = con.execute(
        """
        WITH night_users AS (
            SELECT DISTINCT customer_id
            FROM cleaned_orders
            WHERE is_since_launch = TRUE AND is_night = TRUE
        )
        SELECT
            CASE WHEN n.customer_id IS NOT NULL THEN 'Night-Active User' ELSE 'Day-Only User' END AS segment,
            COUNT(DISTINCT o.customer_id) AS users,
            ROUND(COUNT(CASE WHEN NOT o.is_night THEN 1 END) * 1.0 / COUNT(DISTINCT o.customer_id), 2) AS day_orders_per_user
        FROM cleaned_orders o
        LEFT JOIN night_users n ON o.customer_id = n.customer_id
        WHERE o.is_since_launch = TRUE
        GROUP BY 1
        """
    ).df()
    con.close()
    return {
        "night_customers": int(night_cust[0] or 0),
        "repeat_customers": int(night_cust[1] or 0),
        "repeat_rate_pct": float(night_cust[2] or 0.0),
        "day_comparison": day_comp,
    }


@st.cache_data(ttl=300)
def get_audit_report() -> pd.DataFrame | None:
    """Fetch the auditable data quality report from DuckDB."""
    if not warehouse_exists():
        return None
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute("SELECT * FROM data_quality_audit").df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_night_vs_day_metrics(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch Night vs Day operational & financial comparison."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        SELECT
            CASE WHEN is_night THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS segment,
            COUNT(*) AS orders,
            ROUND(SUM(net_gmv), 2) AS net_gmv,
            ROUND(AVG(gmv), 2) AS aov,
            ROUND(AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) * 100, 2) AS on_time_pct,
            ROUND(ABS(SUM(refund_gmv)) / NULLIF(SUM(gmv), 0) * 100, 2) AS refund_rate_pct
        FROM v_order_economics
        WHERE {where}
        GROUP BY 1
        ORDER BY 1 DESC
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_hourly_metrics(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch hourly order volume, AOV, on-time %, and variable CM."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        SELECT
            order_hour_ist AS hour,
            COUNT(*) AS orders,
            ROUND(SUM(net_gmv), 2) AS net_gmv,
            ROUND(AVG(gmv), 2) AS aov,
            ROUND(AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) * 100, 2) AS on_time_pct,
            ROUND(AVG(net_revenue - rider_cost_per_order - packaging_cost_per_order), 2) AS var_cm_per_order
        FROM v_order_economics
        WHERE {where}
        GROUP BY 1
        ORDER BY 1
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_unit_economics_by_city(filters: dict[str, str]) -> pd.DataFrame | None:
    """Fetch city-level unit economics including full store-night fixed cost allocation."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    df = con.execute(
        f"""
        WITH city_orders AS (
            SELECT
                city,
                COUNT(*) AS orders,
                SUM(net_revenue) AS net_revenue,
                SUM(rider_cost_per_order) AS rider_cost,
                SUM(packaging_cost_per_order) AS packaging_cost
            FROM v_order_economics
            WHERE {where}
            GROUP BY 1
        ),
        city_stores AS (
            SELECT
                city,
                COUNT(*) * 56 * 2300.0 AS night_store_cost
            FROM stores
            WHERE night_enabled = TRUE
            GROUP BY 1
        )
        SELECT
            o.city,
            o.orders,
            ROUND(o.net_revenue / o.orders, 2) AS net_rev_per_order,
            ROUND(o.rider_cost / o.orders, 2) AS rider_cost_per_order,
            ROUND(o.packaging_cost / o.orders, 2) AS pkg_cost_per_order,
            ROUND(COALESCE(s.night_store_cost, 0.0) / o.orders, 2) AS store_cost_per_order,
            ROUND((o.net_revenue - o.rider_cost - o.packaging_cost - COALESCE(s.night_store_cost, 0.0)) / o.orders, 2) AS cm_per_order
        FROM city_orders o
        LEFT JOIN city_stores s ON o.city = s.city
        ORDER BY cm_per_order ASC
        """
    ).df()
    con.close()
    return df


@st.cache_data(ttl=300)
def get_retention_metrics(filters: dict[str, str]) -> dict[str, object] | None:
    """Fetch customer repeat rate and daytime-ordering comparison."""
    if not warehouse_exists():
        return None
    where = _build_where_clause(filters)
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    night_cust = con.execute(
        f"""
        WITH c AS (
            SELECT customer_id, COUNT(*) AS cnt
            FROM v_order_economics
            WHERE {where} AND is_night = TRUE
            GROUP BY 1
        )
        SELECT
            COUNT(*) AS night_customers,
            SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
            ROUND(AVG(CASE WHEN cnt >= 2 THEN 1.0 ELSE 0.0 END) * 100, 2) AS repeat_rate_pct
        FROM c
        """
    ).fetchone()
    day_comp = con.execute(
        """
        WITH night_users AS (
            SELECT DISTINCT customer_id
            FROM cleaned_orders
            WHERE is_since_launch = TRUE AND is_night = TRUE
        )
        SELECT
            CASE WHEN n.customer_id IS NOT NULL THEN 'Night-Active User' ELSE 'Day-Only User' END AS segment,
            COUNT(DISTINCT o.customer_id) AS users,
            ROUND(COUNT(CASE WHEN NOT o.is_night THEN 1 END) * 1.0 / COUNT(DISTINCT o.customer_id), 2) AS day_orders_per_user
        FROM cleaned_orders o
        LEFT JOIN night_users n ON o.customer_id = n.customer_id
        WHERE o.is_since_launch = TRUE
        GROUP BY 1
        """
    ).df()
    con.close()
    return {
        "night_customers": int(night_cust[0] or 0),
        "repeat_customers": int(night_cust[1] or 0),
        "repeat_rate_pct": float(night_cust[2] or 0.0),
        "day_comparison": day_comp,
    }
