"""Unit Economics & City Performance Analysis."""

import plotly.express as px
import streamlit as st

from components.layout import init_global_filters, render_kpi_row, render_page_header
from components.theme import PALETTE, inject_theme, style_plotly_fig
from src.analytics import get_hourly_metrics, get_unit_economics_by_city
from src.data_loader import load_cost_sheet

inject_theme()
filters = init_global_filters()

render_page_header(
    "Unit Economics & City Performance",
    f"Full store-night fixed cost allocation (896 store-nights) · {filters['city']} · {filters['period']}",
    badge="Live DuckDB Connected",
)

city_ue = get_unit_economics_by_city(filters)
if city_ue is not None and not city_ue.empty:
    worst_city = city_ue.iloc[0]
    best_city = city_ue.iloc[-1]
    render_kpi_row(
        [
            {"label": "Lowest Margin City", "value": f"{worst_city['city']} (₹{worst_city['cm_per_order']:,.2f})", "delta": "CM / order"},
            {"label": "Highest Margin City", "value": f"{best_city['city']} (₹{best_city['cm_per_order']:,.2f})", "delta": "CM / order"},
            {"label": "Night Store Fixed Cost", "value": "₹2,300.00", "delta": "Per store-night (16 stores × 56 nights)"},
            {"label": "Packaging Cost / Order", "value": "₹7.00", "delta": "From cost_sheet.json"},
        ]
    )
    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(city_ue, x="city", y="cm_per_order", color="city", title="Contribution Margin per Order by City", color_discrete_sequence=PALETTE)
        st.plotly_chart(style_plotly_fig(fig), use_container_width=True)
    with col2:
        hourly_df = get_hourly_metrics(filters)
        if hourly_df is not None and not hourly_df.empty:
            fig2 = px.line(hourly_df, x="hour", y="var_cm_per_order", markers=True, title="Variable CM / Order by Hour (IST)", color_discrete_sequence=[PALETTE[2]])
            st.plotly_chart(style_plotly_fig(fig2), use_container_width=True)
    st.dataframe(city_ue, use_container_width=True, hide_index=True)

cost_sheet = load_cost_sheet()
if cost_sheet:
    with st.expander("Verified Cost Sheet Parameters (`cost_sheet.json`)", expanded=False):
        st.json(cost_sheet)
