"""Customer Behaviour & Night Repeat Rate Analysis."""

import plotly.express as px
import streamlit as st

from components.layout import init_global_filters, render_kpi_row, render_page_header
from components.theme import PALETTE, inject_theme, style_plotly_fig
from src.analytics import get_retention_metrics

inject_theme()
filters = init_global_filters()

render_page_header(
    "Customer Behaviour & Retention",
    f"Night repeat behavior (>= 2 night orders) & daytime cross-ordering · {filters['city']}",
    badge="Live DuckDB Connected",
)

ret = get_retention_metrics(filters)
if ret:
    render_kpi_row(
        [
            {"label": "Night Repeat Rate (%)", "value": f"{ret['repeat_rate_pct']:.2f}%", "delta": ">= 2 night orders"},
            {"label": "Night-Active Customers", "value": f"{ret['night_customers']:,}", "delta": "Filtered scope"},
            {"label": "Repeat Night Customers", "value": f"{ret['repeat_customers']:,}", "delta": "2+ night orders"},
        ]
    )
    day_df = ret["day_comparison"]
    if day_df is not None and not day_df.empty:
        st.markdown("### Bonus: Do Night-Active Users Order More During Daytime?")
        fig = px.bar(
            day_df,
            x="segment",
            y="day_orders_per_user",
            color="segment",
            title="Daytime Orders per User: Night-Active vs Day-Only Users",
            color_discrete_sequence=PALETTE,
        )
        st.plotly_chart(style_plotly_fig(fig), use_container_width=True)
        st.dataframe(day_df, use_container_width=True, hide_index=True)
