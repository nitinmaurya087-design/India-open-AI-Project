"""Executive Overview & 12-Business-Question Answer Table."""

import plotly.express as px
import streamlit as st

from components.layout import (
    init_global_filters,
    render_dataset_fallback_uploader,
    render_kpi_row,
    render_page_header,
    render_plotly_placeholder,
)
from components.theme import inject_theme
from src.analytics import get_city_net_gmv, get_overview_kpis, get_weekly_trends
from src.config import AWAITING_DATA_LABEL
from src.metrics_registry import get_questions_dataframe

inject_theme()
filters = init_global_filters()

render_page_header(
    "Executive Overview",
    f"Active Scope: {filters['city']} · {filters['period']} · {filters['hour_band']} · {filters['experiment_group']}",
    badge="Live DuckDB Connected",
)
render_dataset_fallback_uploader()

kpis = get_overview_kpis(filters)
if kpis:
    render_kpi_row(
        [
            {"label": "Delivered Orders (Filtered)", "value": f"{kpis['delivered_orders']:,}", "delta": "Live from DuckDB"},
            {"label": "Net GMV (Filtered)", "value": f"₹{kpis['net_gmv']:,.0f}", "delta": "GMV minus refunds"},
            {"label": "Night Order Share", "value": f"{kpis['night_share_pct']:.2f}%", "delta": "00:00–04:00 IST"},
            {"label": "Night Contribution Margin", "value": AWAITING_DATA_LABEL, "delta": "Q6 · Pending Phase 3"},
        ]
    )
else:
    render_kpi_row(
        [
            {"label": "Delivered Orders (Cleaned)", "value": AWAITING_DATA_LABEL, "delta": "Q1 · All 16 weeks"},
            {"label": "Net GMV (Since Launch)", "value": AWAITING_DATA_LABEL, "delta": "Q2 · GMV minus refunds"},
            {"label": "Night Order Share", "value": AWAITING_DATA_LABEL, "delta": "Q3 · 00:00–04:00 IST"},
            {"label": "Night Contribution Margin", "value": AWAITING_DATA_LABEL, "delta": "Q6 · Per order (INR)"},
        ]
    )

st.markdown("### Performance & Mix Trends")
col1, col2 = st.columns(2)
with col1:
    weekly_df = get_weekly_trends(filters)
    if weekly_df is not None and not weekly_df.empty:
        fig = px.line(
            weekly_df,
            x="week_start",
            y="net_gmv",
            color="segment",
            markers=True,
            template="plotly_dark",
            title="Weekly Net GMV (Night vs Day)",
        )
        fig.update_layout(paper_bgcolor="#111827", plot_bgcolor="#0F172A", height=320)
        st.plotly_chart(fig, use_container_width=True)
    else:
        render_plotly_placeholder("Weekly Net GMV & Order Volume (Night vs Day)")

with col2:
    city_df = get_city_net_gmv(filters)
    if city_df is not None and not city_df.empty:
        fig2 = px.bar(
            city_df,
            x="city",
            y="net_gmv",
            color="city",
            template="plotly_dark",
            title="Net GMV by City (Filtered)",
        )
        fig2.update_layout(paper_bgcolor="#111827", plot_bgcolor="#0F172A", height=320, showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)
    else:
        render_plotly_placeholder("Net GMV by City (Since Launch)")

st.markdown("### 12 Business Questions — Verified Answer Registry")
q_df = get_questions_dataframe()
st.dataframe(
    q_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "id": st.column_config.NumberColumn("#", width="small"),
        "question": st.column_config.TextColumn("Business Question", width="large"),
        "verified_answer": st.column_config.TextColumn("Verified Answer", width="medium"),
        "sql_query": st.column_config.TextColumn("SQL / Query", width="medium"),
        "interpretation": st.column_config.TextColumn("Interpretation", width="medium"),
    },
)
