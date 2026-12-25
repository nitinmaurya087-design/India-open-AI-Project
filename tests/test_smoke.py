"""Smoke tests for Zippto Night Owl BI & Experiment Analysis."""

from pathlib import Path

from src.config import AWAITING_DATA_LABEL, EXPECTED_DATASET_FILES
from src.data_loader import get_dataset_status, load_cost_sheet
from src.metrics_registry import get_questions_dataframe


def test_dataset_files_present():
    status = get_dataset_status()
    assert status["ready"] is True, f"Missing files: {status['missing_files']}"
    assert len(status["present_files"]) == len(EXPECTED_DATASET_FILES)


def test_cost_sheet_loads():
    cost_sheet = load_cost_sheet()
    assert cost_sheet is not None
    assert "gross_margin_on_goods" in cost_sheet
    assert "night_store_cost_per_store_per_night_inr" in cost_sheet


def test_questions_registry_has_12_questions():
    df = get_questions_dataframe()
    assert len(df) == 12
    assert list(df.columns) == ["id", "question", "verified_answer", "sql_query", "interpretation"]
    assert df["verified_answer"].notna().all()


def test_app_and_pages_compile():
    root = Path(__file__).resolve().parent.parent
    py_files = [root / "app.py"] + sorted((root / "pages").glob("*.py"))
    assert len(py_files) == 10
    for f in py_files:
        compile(f.read_text(encoding="utf-8"), str(f), "exec")
