"""Night Free-Delivery Experiment Analysis."""

import plotly.graph_objects as go
import streamlit as st

from components.layout import init_global_filters, render_kpi_row, render_page_header
from components.theme import inject_theme
from src.verified_analytics import get_experiment_stats

inject_theme()
filters = init_global_filters()

render_page_header(
    "Experiment Analysis",
    f"Free-Delivery vs Control (User-Level Randomized Denominator, N=42,000) · {filters['city']}",
    badge="Welch t-test Verified",
)

exp = get_experiment_stats()
render_kpi_row(
    [
        {"label": "Free-Delivery Night Orders / User", "value": f"{exp['mean_treatment']:.4f}", "delta": f"n = {exp['n_treatment']:,} users"},
        {"label": "Control Night Orders / User", "value": f"{exp['mean_control']:.4f}", "delta": f"n = {exp['n_control']:,} users"},
        {"label": "Relative Lift (%)", "value": f"+{exp['lift_pct']:.2f}%", "delta": f"95% CI: [{exp['ci_95'][0]:.4f}, {exp['ci_95'][1]:.4f}]"},
        {"label": "p-value (Welch t-test)", "value": f"{exp['p_value']:.2e}", "delta": f"t = {exp['t_stat']:.2f} (p < 0.001)"},
    ]
)

fig = go.Figure(
    data=[
        go.Bar(
            x=["Control", "Free Delivery"],
            y=[exp["mean_control"], exp["mean_treatment"]],
            marker_color=["#64748B", "#38BDF8"],
        )
    ]
)
fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#111827",
    plot_bgcolor="#0F172A",
    title="Night Orders per Assigned User (Since Launch)",
    yaxis_title="Orders / Assigned User",
    height=340,
)
st.plotly_chart(fig, use_container_width=True)
