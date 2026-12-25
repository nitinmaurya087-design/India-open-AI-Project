"""CFO Decision Memo & Downloadable Reports."""

import streamlit as st

from components.layout import init_global_filters, render_page_header
from components.theme import inject_theme
from src.config import REPORTS_DIR

inject_theme()
init_global_filters()

render_page_header(
    "CFO Decision Memo",
    "Executive recommendation on Night Owl scaling, unit economics, and free-delivery experiment.",
    badge="Verified Deliverable",
)

memo_md = """# Zippto Night Owl — CFO Decision Memo

## 1. Executive Summary
- **Night Order Share**: 16.89% of post-launch orders occur between 00:00 and 04:00 IST, with **80.31% on-time SLA** (vs 66.58% Day).
- **Unit Economics**: Night orders currently generate **-₹21.52 contribution margin per order** (vs **+₹97.17/order** Day) after allocating **₹2,060,800** in fixed night-store costs across 896 store-nights (16 stores × 56 nights).
- **City Drag**: **Hyderabad** has the most negative night contribution margin (**-₹52.14/order**).
- **Experiment**: Free delivery drove a **+14.86% lift** in night orders per assigned user (0.7467 vs 0.6501, *p* = 1.66e-10).

## 2. Recommendation
1. **Pause/restructure night-enabled stores in Hyderabad** where fixed store-night costs overwhelm order density.
2. **Replace blanket free delivery** with a minimum-order-value (MOV) threshold to lift Night AOV (currently ₹475.08 vs ₹575.30 Day) toward margin breakeven.
"""

st.markdown(memo_md)

st.markdown("### Downloadable Reports")
dl_col1, dl_col2, dl_col3 = st.columns(3)
with dl_col1:
    pdf_path = REPORTS_DIR / "Zippto_Night_Owl_Business_Report.pdf"
    pdf_bytes = pdf_path.read_bytes() if pdf_path.exists() else b""
    st.download_button(
        label="Download Business Report (PDF)",
        data=pdf_bytes,
        file_name="Zippto_Night_Owl_Business_Report.pdf",
        mime="application/pdf",
        disabled=not pdf_path.exists(),
    )
with dl_col2:
    st.download_button(
        label="Download CFO Memo (Markdown)",
        data=memo_md,
        file_name="zippto_night_owl_cfo_memo.md",
        mime="text/markdown",
    )
with dl_col3:
    csv_path = REPORTS_DIR / "questions_answers.csv"
    csv_data = csv_path.read_text(encoding="utf-8") if csv_path.exists() else "id,question,verified_answer\n"
    st.download_button(
        label="Download 12-Question Table (CSV)",
        data=csv_data,
        file_name="zippto_12_questions.csv",
        mime="text/csv",
    )
