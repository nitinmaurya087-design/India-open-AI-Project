"""Data Quality & Raw Schema Audit Page."""

import streamlit as st

from components.layout import (
    init_global_filters,
    render_dataset_fallback_uploader,
    render_empty_state,
    render_kpi_row,
    render_page_header,
)
from components.theme import inject_theme
from src.analytics import get_audit_report
from src.config import AWAITING_DATA_LABEL, EXPECTED_DATASET_FILES
from src.data_loader import get_dataset_status, load_raw_csv_preview

inject_theme()
init_global_filters()

render_page_header(
    "Data Quality & Raw Audit",
    "Auditable cleaning pipeline: raw counts, affected rows, rules, and before/after reconciliation.",
    badge="Audited Pipeline",
)
render_dataset_fallback_uploader()

audit_df = get_audit_report()
if audit_df is not None and not audit_df.empty:
    utc_rows = int(audit_df.loc[audit_df["step"].str.contains("Timezone"), "rows_affected"].iloc[0])
    city_rows = int(audit_df.loc[audit_df["step"].str.contains("City"), "rows_affected"].iloc[0])
    test_rows = int(audit_df.loc[audit_df["step"].str.contains("Test"), "rows_affected"].iloc[0])
    dup_rows = int(audit_df.loc[audit_df["step"].str.contains("Deduplication"), "rows_affected"].iloc[0])
    render_kpi_row(
        [
            {"label": "Duplicate Order Rows Removed", "value": f"{dup_rows:,}", "delta": "Q10 · (order_id, status)"},
            {"label": "Raw Rows Stamped in UTC", "value": f"{utc_rows:,}", "delta": "Q11 · legacy_pos -> IST"},
            {"label": "Test Orders Excluded", "value": f"{test_rows:,}", "delta": "is_test == True"},
            {"label": "City Spellings Standardized", "value": f"{city_rows:,}", "delta": "13 raw -> 4 canonical"},
        ]
    )
    st.markdown("### Auditable Data Quality Report")
    st.dataframe(audit_df, use_container_width=True, hide_index=True)
    st.download_button(
        "Download Audit Report (CSV)",
        data=audit_df.to_csv(index=False),
        file_name="zippto_data_quality_audit.csv",
        mime="text/csv",
    )
else:
    render_kpi_row(
        [
            {"label": "Duplicate Order Rows Removed", "value": AWAITING_DATA_LABEL, "delta": "Q10 · Pending cleaning"},
            {"label": "Raw Rows Stamped in UTC", "value": AWAITING_DATA_LABEL, "delta": "Q11 · source_system audit"},
            {"label": "Test Orders Excluded", "value": AWAITING_DATA_LABEL, "delta": "is_test == True"},
            {"label": "City Spellings Standardized", "value": AWAITING_DATA_LABEL, "delta": "13 raw -> 4 canonical"},
        ]
    )

status = get_dataset_status()
st.markdown("### Raw Dataset File Inventory")
st.write(f"Extracted directory: `{status['extracted_dir']}`")

csv_files = [f for f in EXPECTED_DATASET_FILES if f.endswith(".csv") and f in status["present_files"]]
if csv_files:
    selected_file = st.selectbox("Inspect Raw CSV Preview (Top 50 rows, read-only)", csv_files)
    df_preview = load_raw_csv_preview(selected_file, nrows=50)
    if df_preview is not None:
        st.caption(f"Columns ({len(df_preview.columns)}): {', '.join(df_preview.columns)}")
        st.dataframe(df_preview, use_container_width=True, hide_index=True)
else:
    render_empty_state("No Raw CSVs Found", "Upload the official dataset ZIP to inspect raw schemas.")
