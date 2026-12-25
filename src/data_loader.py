"""Dataset discovery, local ZIP fallback extraction, and DuckDB helpers."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from src.config import EXPECTED_DATASET_FILES, EXTRACTED_DIR, PROCESSED_DIR


def get_dataset_status() -> dict[str, Any]:
    """Check which official dataset files are present in data/raw/extracted/."""
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    present = []
    missing = []
    for fname in EXPECTED_DATASET_FILES:
        fpath = EXTRACTED_DIR / fname
        if fpath.exists() and fpath.is_file():
            present.append(fname)
        else:
            missing.append(fname)
    return {
        "ready": len(missing) == 0,
        "extracted_dir": str(EXTRACTED_DIR),
        "present_files": present,
        "missing_files": missing,
    }


def extract_uploaded_zip(uploaded_file: Any) -> tuple[bool, str]:
    """Extract a user-supplied dataset ZIP into data/raw/extracted/."""
    try:
        EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(uploaded_file, "r") as zf:
            zf.extractall(EXTRACTED_DIR)
        status = get_dataset_status()
        if status["ready"]:
            return True, "Dataset extracted and all expected files verified."
        return (
            False,
            f"Extracted ZIP, but missing expected files: {', '.join(status['missing_files'])}",
        )
    except Exception as exc:
        return False, f"Failed to extract ZIP: {exc}"


def load_cost_sheet() -> dict[str, Any] | None:
    """Load cost_sheet.json if present."""
    path = EXTRACTED_DIR / "cost_sheet.json"
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_raw_csv_preview(filename: str, nrows: int = 100) -> pd.DataFrame | None:
    """Load a bounded preview of a raw CSV without modifying raw files."""
    path = EXTRACTED_DIR / filename
    if not path.exists():
        return None
    return pd.read_csv(path, nrows=nrows, low_memory=False)


def get_duckdb_connection(read_only: bool = False) -> duckdb.DuckDBPyConnection:
    """Return a DuckDB connection backed by data/processed/zippto.duckdb."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    db_path = PROCESSED_DIR / "zippto.duckdb"
    return duckdb.connect(str(db_path), read_only=read_only)
