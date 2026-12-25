"""Customer Retention & Night Repeat Rate Analysis."""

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
    "Customer Retention",
    f"Night repeat behavior (>= 2 night orders since launch) · {filters['city']}",
)

render_kpi_row(
    [
        {"label": "Night Repeat Rate (%)", "value": AWAITING_DATA_LABEL, "delta": "Q8 · >= 2 night orders"},
        {"label": "Customers with >=1 Night Order", "value": AWAITING_DATA_LABEL, "delta": "Since launch"},
        {"label": "Repeat Night Customers", "value": AWAITING_DATA_LABEL, "delta": "2+ night orders"},
    ]
)

render_plotly_placeholder("Night Customer Cohort Retention & Order Frequency Distribution")
