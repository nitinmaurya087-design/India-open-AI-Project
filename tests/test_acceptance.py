"""Comprehensive acceptance tests covering all 12 questions, reconciliation, security, and exports."""

import io
import json
import zipfile

import pandas as pd
import pytest

from src.config import EXTRACTED_DIR, REPORTS_DIR
from src.data_loader import extract_uploaded_zip
from src.report_pdf import generate_business_report_pdf
from src.sql_guard import validate_readonly_sql


@pytest.mark.parametrize(
    "qid,expected_substr",
    [
        (1, "316,981"),
        (2, "Bengaluru: ₹32,123,771.74"),
        (3, "16.89%"),
        (4, "Night: ₹475.08 | Day: ₹575.30"),
        (5, "Night: 80.31% | Day: 66.58%"),
        (6, "Night: ₹-21.52 | Day: ₹97.17"),
        (7, "Hyderabad (₹-52.14/order)"),
        (8, "85.72%"),
        (9, "Night: 2.72% | Day: 1.81%"),
        (10, "3,685"),
        (11, "102,224"),
        (12, "+14.86%"),
    ],
)
def test_each_of_12_official_questions(qid, expected_substr):
    qa = json.loads((REPORTS_DIR / "questions_answers.json").read_text(encoding="utf-8"))
    row = next(r for r in qa if r["id"] == qid)
    assert expected_substr in row["verified_answer"]


def test_exact_duplicate_reconciliation():
    df = pd.read_csv(EXTRACTED_DIR / "orders.csv", low_memory=False)
    assert len(df) == 340249
    assert df["order_id"].nunique() == 336547
    assert (df["is_test"] == True).sum() == 917  # noqa: E712
    non_test = df[df["is_test"] == False]  # noqa: E712
    assert non_test.duplicated(subset=["order_id", "status"]).sum() == 3685


def test_sql_guard_blocks_all_forbidden_commands():
    for cmd in [
        "DROP TABLE cleaned_orders",
        "DELETE FROM cleaned_orders",
        "UPDATE cleaned_orders SET gmv = 0",
        "INSERT INTO stores VALUES ('S99','Mumbai',true)",
        "ALTER TABLE cleaned_orders ADD COLUMN x INT",
        "CREATE TABLE evil AS SELECT 1",
        "ATTACH 'evil.db'",
        "DETACH evil",
        "COPY cleaned_orders TO 'out.csv'",
        "INSTALL httpfs",
        "LOAD httpfs",
        "SELECT * FROM read_csv('/etc/passwd')",
    ]:
        ok, _ = validate_readonly_sql(cmd)
        assert ok is False, f"Failed to block: {cmd}"


def test_zip_security_malformed_and_member_limit():
    # Malformed ZIP
    ok_bad, _ = extract_uploaded_zip(io.BytesIO(b"not a zip"))
    assert ok_bad is False

    # Excessive members (> 50)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for i in range(55):
            zf.writestr(f"file_{i}.txt", "x")
    buf.seek(0)
    ok_many, _ = extract_uploaded_zip(buf)
    assert ok_many is False


def test_exports_pdf_and_csv_exist_and_nonempty():
    pdf_path = generate_business_report_pdf()
    assert pdf_path.exists() and pdf_path.stat().st_size > 1500
    csv_df = pd.read_csv(REPORTS_DIR / "questions_answers.csv")
    assert len(csv_df) == 12
