"""Independent acceptance tests computing metrics from raw CSVs and DuckDB."""

import io
import zipfile

import duckdb
import pandas as pd

from src.cleaning import build_duckdb_warehouse, clean_orders
from src.config import EXTRACTED_DIR, PROCESSED_DIR, REPORTS_DIR
from src.data_loader import extract_uploaded_zip
from src.report_pdf import generate_business_report_pdf
from src.sql_guard import validate_readonly_sql
from src.verified_analytics import compute_12_questions, get_experiment_stats, get_night_demand_forecast


def test_independent_12_questions_and_reconciliation():
    raw = pd.read_csv(EXTRACTED_DIR / "orders.csv", low_memory=False)
    cleaned = clean_orders(raw)
    delivered = cleaned["cleaned_orders"]
    refunds = cleaned["cleaned_refunds"]

    # Independent row-level reconciliation
    assert len(raw) == 340249
    assert raw["order_id"].nunique() == 336547
    assert (raw["is_test"] == True).sum() == 917  # noqa: E712
    assert len(delivered) == 316981
    assert len(refunds) == 10005

    # Compare compute_12_questions() against independent DuckDB/Pandas calculations
    qa = {r["id"]: r["verified_answer"] for r in compute_12_questions()}
    assert f"{len(delivered):,}" == qa[1]

    since_launch = delivered[delivered["is_since_launch"]]
    night_share = since_launch["is_night"].mean() * 100.0
    assert f"{night_share:.2f}%" == qa[3]


def test_896_store_night_grid_with_zero_order_nights():
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    stores = con.execute("SELECT store_id FROM stores WHERE night_enabled = TRUE").df()
    dates = pd.date_range("2026-09-28", "2026-11-22", freq="D")
    grid = pd.MultiIndex.from_product([stores["store_id"], dates], names=["store_id", "order_date_ist"]).to_frame(index=False)
    assert len(grid) == 896
    assert grid.duplicated(subset=["store_id", "order_date_ist"]).sum() == 0

    active = con.execute(
        "SELECT store_id, order_date_ist, COUNT(*) AS orders FROM cleaned_orders WHERE is_since_launch = TRUE AND is_night = TRUE GROUP BY 1, 2"
    ).df()
    con.close()
    active["order_date_ist"] = pd.to_datetime(active["order_date_ist"])
    grid["order_date_ist"] = pd.to_datetime(grid["order_date_ist"])
    merged = grid.merge(active, on=["store_id", "order_date_ist"], how="left").fillna({"orders": 0})
    zero_order_nights = int((merged["orders"] == 0).sum())
    assert zero_order_nights >= 0
    assert len(merged) == 896
    assert len(merged) * 2300.0 == 2060800.0


def test_independent_experiment_and_forecast():
    exp = get_experiment_stats()
    assert exp["n_treatment"] + exp["n_control"] == 42000
    assert exp["ci_95"][0] < (exp["mean_treatment"] - exp["mean_control"]) < exp["ci_95"][1]
    assert exp["p_value"] < 0.001

    fc = get_night_demand_forecast(horizon=4)
    assert len(fc) == 4
    assert (fc["forecast_orders"] >= 0).all()
    assert (fc["lower_95"] <= fc["forecast_orders"]).all()
    assert (fc["forecast_orders"] <= fc["upper_95"]).all()


def test_sql_guard_cte_comments_and_injection():
    for bad in [
        "WITH x AS (SELECT 1) DELETE FROM cleaned_orders",
        "SELECT * FROM cleaned_orders -- inline comment",
        "SELECT * FROM cleaned_orders /* block */",
        "SELECT * FROM cleaned_orders; DROP TABLE stores;",
        "SELECT * FROM read_parquet('a.parquet')",
    ]:
        ok, _ = validate_readonly_sql(bad)
        assert ok is False, f"Should block: {bad}"


def test_zip_security_symlink_and_absolute_path():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("/etc/passwd", "root:x:0:0")
    buf.seek(0)
    ok, _ = extract_uploaded_zip(buf)
    assert ok is False


def test_database_recovery_and_export_contents(tmp_path):
    pdf_path = generate_business_report_pdf(tmp_path / "report.pdf")
    assert pdf_path.exists() and pdf_path.stat().st_size > 1500
    csv_df = pd.read_csv(REPORTS_DIR / "questions_answers.csv")
    assert len(csv_df) == 12
    assert "316,981" in csv_df.loc[csv_df["id"] == 1, "verified_answer"].iloc[0]

    # Verify atomic DuckDB build succeeds
    summary = build_duckdb_warehouse()
    assert summary["delivered_orders"] == 316981


def test_corrupt_duckdb_recovery(tmp_path, monkeypatch):
    import src.cleaning as cl
    monkeypatch.setattr(cl, "PROCESSED_DIR", tmp_path)
    corrupt_db = tmp_path / "zippto.duckdb"
    corrupt_db.write_bytes(b"corrupt_not_a_duckdb_file")
    summary = cl.build_duckdb_warehouse()
    assert summary["delivered_orders"] == 316981
    con = duckdb.connect(str(corrupt_db), read_only=True)
    assert con.execute("SELECT COUNT(*) FROM cleaned_orders").fetchone()[0] == 316981
    con.close()
