"""Auditable data ingestion, cleaning engine, and DuckDB warehouse builder."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from src.config import (
    EXTRACTED_DIR,
    LAUNCH_TIMESTAMP_IST,
    NIGHT_END_HOUR_IST,
    NIGHT_START_HOUR_IST,
    PROCESSED_DIR,
    SQL_DIR,
)

CITY_MAPPING: dict[str, str] = {
    "Bengaluru": "Bengaluru",
    "bengaluru": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",
    "Mumbai": "Mumbai",
    "mumbai": "Mumbai",
    "Bombay": "Mumbai",
    "Gurugram": "Gurugram",
    "gurugram": "Gurugram",
    "Gurgaon": "Gurugram",
    "Hyderabad": "Hyderabad",
    "hyderabad": "Hyderabad",
    "Hyd": "Hyderabad",
}


def normalize_timestamps_to_ist(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize mixed UTC (legacy_pos) and IST (app) timestamps to IST."""
    out = df.copy()
    ist_series = pd.Series(pd.NaT, index=out.index, dtype="datetime64[ns]")

    is_utc = out["source_system"] == "legacy_pos"
    is_ist = out["source_system"] == "app"

    if is_utc.any():
        utc_dt = pd.to_datetime(out.loc[is_utc, "created_at"], utc=True, format="ISO8601")
        ist_series.loc[is_utc] = utc_dt.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)

    if is_ist.any():
        ist_dt = pd.to_datetime(out.loc[is_ist, "created_at"], format="mixed")
        ist_series.loc[is_ist] = ist_dt

    out["created_at_ist"] = ist_series
    out["order_hour_ist"] = out["created_at_ist"].dt.hour
    out["order_date_ist"] = out["created_at_ist"].dt.date
    out["is_night"] = (out["order_hour_ist"] >= NIGHT_START_HOUR_IST) & (
        out["order_hour_ist"] < NIGHT_END_HOUR_IST
    )
    launch_dt = pd.Timestamp(LAUNCH_TIMESTAMP_IST)
    out["is_since_launch"] = out["created_at_ist"] >= launch_dt
    return out


def clean_orders(raw_orders: pd.DataFrame) -> dict[str, Any]:
    """Clean raw orders with full audit trail; never silently discard ambiguous rows."""
    audit: list[dict[str, Any]] = []
    df = raw_orders.copy()
    raw_count = len(df)

    # 1. Timezone audit & normalization
    utc_count = int((df["source_system"] == "legacy_pos").sum())
    df = normalize_timestamps_to_ist(df)
    audit.append(
        {
            "step": "1. Timezone Normalization",
            "rule": "legacy_pos (UTC) converted to IST (+05:30); app kept in IST",
            "rows_before": raw_count,
            "rows_affected": utc_count,
            "rows_after": len(df),
            "notes": f"{utc_count:,} UTC rows converted to IST",
        }
    )

    # 2. City standardization
    df["city_raw"] = df["city"]
    df["city"] = df["city_raw"].astype(str).str.strip().map(CITY_MAPPING)
    unmapped_mask = df["city"].isna()
    unmapped_count = int(unmapped_mask.sum())
    spelling_fixed = int((df["city_raw"] != df["city"]).sum())
    audit.append(
        {
            "step": "2. City Standardization",
            "rule": "Map 13 raw city spellings to 4 canonical cities",
            "rows_before": len(df),
            "rows_affected": spelling_fixed,
            "rows_after": len(df),
            "notes": f"{spelling_fixed:,} spellings standardized; {unmapped_count} unmapped",
        }
    )

    # 3. Exclude test orders
    test_mask = df["is_test"] == True  # noqa: E712
    test_count = int(test_mask.sum())
    before_test = len(df)
    df = df[~test_mask].copy()
    audit.append(
        {
            "step": "3. Test Order Exclusion",
            "rule": "Exclude rows where is_test == True",
            "rows_before": before_test,
            "rows_affected": test_count,
            "rows_after": len(df),
            "notes": f"Removed {test_count:,} test orders",
        }
    )

    # 4. Deduplicate on (order_id, status)
    before_dedup = len(df)
    dup_mask = df.duplicated(subset=["order_id", "status"], keep="first")
    dup_count = int(dup_mask.sum())
    df = df[~dup_mask].copy()
    audit.append(
        {
            "step": "4. Deduplication",
            "rule": "Drop duplicate (order_id, status) keeping first occurrence",
            "rows_before": before_dedup,
            "rows_affected": dup_count,
            "rows_after": len(df),
            "notes": f"Removed {dup_count:,} duplicate order rows",
        }
    )

    # 5. Separate DELIVERED, REFUNDED, CANCELLED
    delivered = df[df["status"] == "DELIVERED"].copy()
    refunds = df[df["status"] == "REFUNDED"].copy()
    cancelled = df[df["status"] == "CANCELLED"].copy()

    audit.append(
        {
            "step": "5. Status Partitioning",
            "rule": "Keep DELIVERED as primary orders; link REFUNDED by order_id; exclude CANCELLED",
            "rows_before": len(df),
            "rows_affected": len(cancelled),
            "rows_after": len(delivered),
            "notes": f"Delivered: {len(delivered):,} | Refunds: {len(refunds):,} | Cancelled: {len(cancelled):,}",
        }
    )

    return {
        "cleaned_orders": delivered,
        "cleaned_refunds": refunds,
        "cancelled_orders": cancelled,
        "audit_report": pd.DataFrame(audit),
    }


def build_duckdb_warehouse() -> dict[str, Any]:
    """Ingest raw CSVs, run cleaning, and materialize DuckDB tables & SQL views."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    SQL_DIR.mkdir(parents=True, exist_ok=True)

    raw_orders = pd.read_csv(EXTRACTED_DIR / "orders.csv", low_memory=False)
    cleaned = clean_orders(raw_orders)

    customers = pd.read_csv(EXTRACTED_DIR / "customers.csv", low_memory=False)
    stores = pd.read_csv(EXTRACTED_DIR / "stores.csv", low_memory=False)
    riders = pd.read_csv(EXTRACTED_DIR / "riders.csv", low_memory=False)
    exp = pd.read_csv(EXTRACTED_DIR / "experiment_assignment.csv", low_memory=False)
    rider_costs = pd.read_csv(EXTRACTED_DIR / "cost_rider_by_hour.csv", low_memory=False)

    with (EXTRACTED_DIR / "cost_sheet.json").open("r", encoding="utf-8") as f:
        cost_sheet = json.load(f)

    db_path = PROCESSED_DIR / "zippto.duckdb"
    tmp_path = PROCESSED_DIR / "zippto.duckdb.tmp"
    if tmp_path.exists():
        tmp_path.unlink()
    con = duckdb.connect(str(tmp_path))

    con.register("df_orders", cleaned["cleaned_orders"])
    con.register("df_refunds", cleaned["cleaned_refunds"])
    con.register("df_audit", cleaned["audit_report"])
    con.register("df_customers", customers)
    con.register("df_stores", stores)
    con.register("df_riders", riders)
    con.register("df_exp", exp)
    con.register("df_rider_costs", rider_costs)

    con.execute("CREATE OR REPLACE TABLE cleaned_orders AS SELECT * FROM df_orders")
    con.execute("CREATE OR REPLACE TABLE cleaned_refunds AS SELECT * FROM df_refunds")
    con.execute("CREATE OR REPLACE TABLE data_quality_audit AS SELECT * FROM df_audit")
    con.execute("CREATE OR REPLACE TABLE customers AS SELECT * FROM df_customers")
    con.execute("CREATE OR REPLACE TABLE stores AS SELECT * FROM df_stores")
    con.execute("CREATE OR REPLACE TABLE riders AS SELECT * FROM df_riders")
    con.execute("CREATE OR REPLACE TABLE experiment_assignment AS SELECT * FROM df_exp")
    con.execute("CREATE OR REPLACE TABLE cost_rider_by_hour AS SELECT * FROM df_rider_costs")

    views_sql = f"""
-- Reusable analytical views for Zippto Night Owl
CREATE OR REPLACE VIEW v_order_economics AS
SELECT
    o.*,
    COALESCE(r.gmv, 0.0) AS refund_gmv,
    (o.gmv + COALESCE(r.gmv, 0.0)) AS net_gmv,
    ( {cost_sheet['gross_margin_on_goods']} * (o.gmv - o.discount) + o.delivery_fee ) AS net_revenue,
    rc.rider_cost_per_order,
    {cost_sheet['packaging_cost_per_order']} AS packaging_cost_per_order,
    e.experiment_group
FROM cleaned_orders o
LEFT JOIN cleaned_refunds r ON o.order_id = REPLACE(r.order_id, '-R', '')
LEFT JOIN cost_rider_by_hour rc ON o.order_hour_ist = rc.hour
LEFT JOIN experiment_assignment e ON o.customer_id = e.customer_id;
"""
    (SQL_DIR / "views.sql").write_text(views_sql.strip() + "\n", encoding="utf-8")
    con.execute(views_sql)
    con.close()
    import os
    os.replace(tmp_path, db_path)

    return {
        "db_path": str(db_path),
        "delivered_orders": len(cleaned["cleaned_orders"]),
        "refund_rows": len(cleaned["cleaned_refunds"]),
        "audit_rows": len(cleaned["audit_report"]),
    }


if __name__ == "__main__":
    summary = build_duckdb_warehouse()
    print("DuckDB warehouse built:", summary)
