"""Tests for financial reconciliation, store-night allocation, and experiment denominators."""

import duckdb

from src.config import PROCESSED_DIR, REPORTS_DIR
from src.report_pdf import generate_business_report_pdf
from src.verified_analytics import compute_12_questions, get_experiment_stats, get_night_demand_forecast


def test_store_night_allocation_includes_zero_order_nights():
    con = duckdb.connect(str(PROCESSED_DIR / "zippto.duckdb"), read_only=True)
    stores = con.execute("SELECT COUNT(*) FROM stores WHERE night_enabled = TRUE").fetchone()[0]
    nights = con.execute(
        "SELECT DATEDIFF('day', DATE '2026-09-28', MAX(order_date_ist)) + 1 FROM cleaned_orders"
    ).fetchone()[0]
    con.close()
    assert stores == 16
    assert nights == 56
    assert stores * nights * 2300.0 == 2060800.0


def test_experiment_denominator_uses_all_assigned_users():
    exp = get_experiment_stats()
    assert exp["n_treatment"] + exp["n_control"] == 42000
    assert exp["p_value"] < 0.001
    assert exp["lift_pct"] > 0


def test_12_questions_and_forecast():
    res = compute_12_questions()
    assert len(res) == 12
    assert all(r["verified_answer"] != "Awaiting verified data" for r in res)
    fc = get_night_demand_forecast(horizon=4)
    assert len(fc) == 4
    assert (fc["upper_95"] >= fc["forecast_orders"]).all()


def test_pdf_report_generated():
    pdf_path = generate_business_report_pdf()
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 1000
