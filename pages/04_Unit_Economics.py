"""Unit Economics & Contribution Margin Analysis."""

import streamlit as st

from components.layout import (
    init_global_filters,
    render_kpi_row,
    render_page_header,
    render_plotly_placeholder,
)
from components.theme import inject_theme
from src.config import AWAITING_DATA_LABEL
from src.data_loader import load_cost_sheet

inject_theme()
filters = init_global_filters()

render_page_header(
    "Unit Economics",
    f"Contribution margin breakdown using cost_sheet.json & cost_rider_by_hour.csv · {filters['city']}",
)

render_kpi_row(
    [
        {"label": "Night Contribution Margin / Order", "value": AWAITING_DATA_LABEL, "delta": "Q6 · Includes store-night cost"},
        {"label": "Day Contribution Margin / Order", "value": AWAITING_DATA_LABEL, "delta": "Q6 · Since launch"},
        {"label": "Lowest Margin City (Night)", "value": AWAITING_DATA_LABEL, "delta": "Q7 · Most negative CM/order"},
        {"label": "Night Store Fixed Cost / Night", "value": "₹2,300.00", "delta": "From cost_sheet.json"},
    ]
)

cost_sheet = load_cost_sheet()
if cost_sheet:
    with st.expander("Verified Cost Sheet Parameters (`cost_sheet.json`)", expanded=False):
        st.json(cost_sheet)

col1, col2 = st.columns(2)
with col1:
    render_plotly_placeholder("Contribution Margin per Order by City (Night vs Day)")
with col2:
    render_plotly_placeholder("Unit Economics Waterfall (Net Revenue vs Costs)")
