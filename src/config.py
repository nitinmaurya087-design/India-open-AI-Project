"""Project configuration, paths, and verified business definitions."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
EXTRACTED_DIR = RAW_DIR / "extracted"
PROCESSED_DIR = DATA_DIR / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
REPORTS_DIR = PROJECT_ROOT / "reports"
ASSETS_DIR = PROJECT_ROOT / "assets"

RAW_ZIP_PATH = RAW_DIR / "zippto_night_owl_v1.1.zip"

# Business definitions from data/raw/extracted/questions.md
NIGHT_START_HOUR_IST = 0   # Inclusive (00:00 IST)
NIGHT_END_HOUR_IST = 4     # Exclusive upper bound for 00:00-04:00 IST window
LAUNCH_TIMESTAMP_IST = "2026-09-28 00:00:00"

EXPECTED_DATASET_FILES = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv",
    "cost_sheet.json",
    "questions.md",
    "README.md",
]

AWAITING_DATA_LABEL = "Awaiting verified data"
