"""Night vs Day Operational & Demand Analysis."""

import streamlit as st

from components.layout import (
    init_global_filters,
    render_kpi_row,
    render_page_header,
    render_plotly_placeholder,
)
from components.theme import inject_theme
from src.config import AWAITING_DATA_LABEL

inject_theme()
filters = init_global_filters()

render_page_header(
    "Night vs Day Analysis",
    f"Comparing Night (00:00–04:00 IST) vs Day (04:00–24:00 IST) · {filters['city']}",
)

render_kpi_row(
    [
        {"label": "Night AOV (GMV)", "value": AWAITING_DATA_LABEL, "delta": "Q4 · Since launch"},
        {"label": "Day AOV (GMV)", "value": AWAITING_DATA_LABEL, "delta": "Q4 · Since launch"},
        {"label": "Night On-Time %", "value": AWAITING_DATA_LABEL, "delta": "Q5 · Delivered <= promised"},
        {"label": "Night Refund Rate %", "value": AWAITING_DATA_LABEL, "delta": "Q9 · Refunded GMV / GMV"},
    ]
)

col1, col2 = st.columns(2)
with col1:
    render_plotly_placeholder("Hourly Order Distribution (00:00–23:59 IST)")
with col2:
    render_plotly_placeholder("On-Time % & Refund Rate: Night vs Day")
