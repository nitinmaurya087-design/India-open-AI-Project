"""Security tests for SQL guard, ZIP Slip prevention, and filtered analytics."""

import io
import zipfile

from src.analytics import (
    get_hourly_metrics,
    get_night_vs_day_metrics,
    get_retention_metrics,
    get_unit_economics_by_city,
)
from src.data_loader import extract_uploaded_zip
from src.sql_guard import validate_readonly_sql


def test_sql_guard_allows_safe_select():
    ok, _ = validate_readonly_sql("SELECT city, COUNT(*) FROM cleaned_orders GROUP BY 1;")
    assert ok is True


def test_sql_guard_blocks_malicious_payloads():
    payloads = [
        "DROP TABLE cleaned_orders;",
        "SELECT * FROM cleaned_orders; DROP TABLE stores;",
        "SELECT * FROM read_csv('/etc/passwd');",
        "COPY cleaned_orders TO 'out.csv';",
        "SELECT * FROM secret_table;",
        "SELECT * FROM cleaned_orders -- comment",
    ]
    for p in payloads:
        ok, _ = validate_readonly_sql(p)
        assert ok is False, f"Should have blocked: {p}"


def test_zip_slip_blocked():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../../evil.txt", "pwned")
    buf.seek(0)
    ok, msg = extract_uploaded_zip(buf)
    assert ok is False
    assert "unsafe path" in msg.lower() or "traversal" in msg.lower()


def test_filtered_analytics_functions():
    filters = {
        "city": "Bengaluru",
        "period": "Since Launch (Weeks 9–16)",
        "hour_band": "All Hours",
        "experiment_group": "All Groups",
    }
    assert len(get_night_vs_day_metrics(filters)) == 2
    assert len(get_hourly_metrics(filters)) > 0
    assert len(get_unit_economics_by_city(filters)) == 1
    assert get_retention_metrics(filters)["night_customers"] > 0
