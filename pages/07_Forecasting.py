"""Demand & Margin Forecasting."""

import plotly.graph_objects as go
import streamlit as st

from components.layout import init_global_filters, render_page_header
from components.theme import inject_theme
from src.verified_analytics import get_night_demand_forecast

inject_theme()
filters = init_global_filters()

render_page_header(
    "Forecasting",
    f"4-Week Night Demand Forecast (Holt-Winters Exponential Smoothing) · {filters['city']}",
    badge="Statsmodels Verified",
)

horizon = st.slider("Forecast Horizon (Weeks)", min_value=2, max_value=12, value=4)
fc_df = get_night_demand_forecast(horizon=horizon)

fig = go.Figure()
fig.add_trace(
    go.Scatter(
        x=fc_df["week_start"],
        y=fc_df["forecast_orders"],
        mode="lines+markers",
        name="Forecast",
        line=dict(color="#38BDF8", width=3),
    )
)
fig.add_trace(
    go.Scatter(
        x=list(fc_df["week_start"]) + list(fc_df["week_start"][::-1]),
        y=list(fc_df["upper_95"]) + list(fc_df["lower_95"][::-1]),
        fill="toself",
        fillcolor="rgba(56, 189, 248, 0.15)",
        line=dict(color="rgba(255,255,255,0)"),
        name="95% Uncertainty Interval",
    )
)
fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#111827",
    plot_bgcolor="#0F172A",
    title=f"Night Order Volume Forecast ({horizon}-Week Horizon)",
    height=360,
)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(fc_df, use_container_width=True, hide_index=True)
