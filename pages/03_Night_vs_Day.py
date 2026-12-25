"""Night vs Day Operational & Demand Analysis."""

import plotly.express as px
import streamlit as st

from components.layout import init_global_filters, render_kpi_row, render_page_header
from components.theme import PALETTE, inject_theme, style_plotly_fig
from src.analytics import get_hourly_metrics, get_night_vs_day_metrics

inject_theme()
filters = init_global_filters()

render_page_header(
    "Night vs Day Economics",
    f"Comparing Night (00:00–04:00 IST) vs Day (04:00–24:00 IST) · {filters['city']} · {filters['period']}",
    badge="Live DuckDB Connected",
)

nd_df = get_night_vs_day_metrics(filters)
if nd_df is not None and not nd_df.empty:
    night_row = nd_df[nd_df["segment"].str.startswith("Night")]
    day_row = nd_df[nd_df["segment"].str.startswith("Day")]
    n_aov = f"₹{night_row['aov'].iloc[0]:,.2f}" if not night_row.empty else "N/A"
    d_aov = f"₹{day_row['aov'].iloc[0]:,.2f}" if not day_row.empty else "N/A"
    n_ot = f"{night_row['on_time_pct'].iloc[0]:.2f}%" if not night_row.empty else "N/A"
    n_ref = f"{night_row['refund_rate_pct'].iloc[0]:.2f}%" if not night_row.empty else "N/A"
    render_kpi_row(
        [
            {"label": "Night AOV (GMV)", "value": n_aov, "delta": "00:00–04:00 IST"},
            {"label": "Day AOV (GMV)", "value": d_aov, "delta": "04:00–24:00 IST"},
            {"label": "Night On-Time %", "value": n_ot, "delta": "Delivered <= promised"},
            {"label": "Night Refund Rate %", "value": n_ref, "delta": "Refunded GMV / GMV"},
        ]
    )
    st.dataframe(nd_df, use_container_width=True, hide_index=True)

hourly_df = get_hourly_metrics(filters)
if hourly_df is not None and not hourly_df.empty:
    col1, col2 = st.columns(2)
    with col1:
        fig1 = px.bar(hourly_df, x="hour", y="orders", title="Hourly Order Volume (IST)", color_discrete_sequence=[PALETTE[0]])
        st.plotly_chart(style_plotly_fig(fig1), use_container_width=True)
    with col2:
        fig2 = px.line(hourly_df, x="hour", y="on_time_pct", markers=True, title="Hourly On-Time Delivery %", color_discrete_sequence=[PALETTE[1]])
        st.plotly_chart(style_plotly_fig(fig2), use_container_width=True)
