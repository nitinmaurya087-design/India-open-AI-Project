# Zippto Night Owl – Business Intelligence & Experiment Analysis

A modular, production-grade Business Intelligence & Experiment Analysis platform built with **Python, Pandas, NumPy, DuckDB, SciPy, Statsmodels, Streamlit, and Plotly**.

## Project Architecture

```text
├── app.py                      # Main Streamlit application entrypoint & navigation
├── .streamlit/config.toml      # Dark navy/charcoal fintech theme configuration
├── components/
│   ├── theme.py                # Custom CSS, typography, KPI cards, badges
│   └── layout.py               # Sidebar, global filters, empty/loading/error states
├── pages/
│   ├── 01_Executive_Overview.py
│   ├── 02_Data_Quality.py
│   ├── 03_Night_vs_Day.py
│   ├── 04_Unit_Economics.py
│   ├── 05_Experiment_Analysis.py
│   ├── 06_Customer_Retention.py
│   ├── 07_Forecasting.py
│   ├── 08_AI_Ask_Data.py
│   └── 09_CFO_Decision_Memo.py
├── src/
│   ├── config.py               # Paths, business definitions, dataset inventory
│   ├── data_loader.py          # Raw dataset discovery, DuckDB & ZIP fallback
│   └── metrics_registry.py     # 12-business-question answer table structure
├── data/
│   ├── raw/                    # Untouched official dataset & extracted files
│   └── processed/              # Cleaned tables & DuckDB artifacts
├── sql/                        # Verified analytical SQL queries
├── reports/                    # Exportable CFO memos & analytical reports
├── tests/
│   └── test_smoke.py           # Smoke tests for modules, registry, and app
└── requirements.txt
```

## Setup & Run

```bash
# 1. Activate virtual environment
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run smoke tests
pytest -q

# 4. Launch the Streamlit dashboard
streamlit run app.py
```

## Business Definitions (from `data/raw/extracted/questions.md`)
- **Night**: Orders placed between `00:00` and `04:00` **IST**. Everything else is **Day**.
- **Since Launch**: Orders placed on or after `2026-09-28 00:00 IST` (Week 9).
- **Cleaned Data**: Delivered orders only, duplicates removed, test orders excluded, city spellings standardized, timestamps normalized to IST. Refunds are separate negative rows linked by `order_id`.
