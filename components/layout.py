"""Shared layout components: sidebar filters, headers, KPI cards, and placeholders."""

from __future__ import annotations

from typing import Any

import plotly.graph_objects as go
import streamlit as st

from src.config import AWAITING_DATA_LABEL
from src.data_loader import extract_uploaded_zip, get_dataset_status


def init_global_filters() -> dict[str, str]:
    """Render global BI filters in the sidebar and return current selections."""
    with st.sidebar:
        st.markdown("### Global Filters")
        city = st.selectbox(
            "City",
            options=["All Cities", "Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
            key="filter_city",
        )
        period = st.selectbox(
            "Date / Week Window",
            options=[
                "Since Launch (Weeks 9–16)",
                "All 16 Weeks",
                "Pre-Launch (Weeks 1–8)",
            ],
            key="filter_period",
        )
        hour_band = st.selectbox(
            "Hour Band (IST)",
            options=[
                "All Hours",
                "Night (00:00–04:00 IST)",
                "Day (04:00–24:00 IST)",
            ],
            key="filter_hour_band",
        )
        exp_group = st.selectbox(
            "Experiment Group",
            options=["All Groups", "free_delivery", "control"],
            key="filter_exp_group",
        )
        st.divider()
        status = get_dataset_status()
        if status["ready"]:
            st.success(f"Raw Dataset Ready ({len(status['present_files'])} files)")
        else:
            st.warning(f"Missing {len(status['missing_files'])} dataset file(s)")

    return {
        "city": city,
        "period": period,
        "hour_band": hour_band,
        "experiment_group": exp_group,
    }


def render_page_header(title: str, subtitle: str, badge: str = "Phase 1 · Architecture & UI") -> None:
    """Render a consistent fintech-style page header."""
    st.markdown(
        f"""
        <div class="zno-header">
            <div>
                <h1 class="zno-title">{title}</h1>
                <div class="zno-subtitle">{subtitle}</div>
            </div>
            <span class="zno-badge">{badge}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_row(kpis: list[dict[str, Any]]) -> None:
    """Render a responsive row of KPI cards."""
    cols = st.columns(len(kpis))
    for col, kpi in zip(cols, kpis):
        value = kpi.get("value", AWAITING_DATA_LABEL)
        is_verified = value != AWAITING_DATA_LABEL
        val_class = "zno-kpi-value verified" if is_verified else "zno-kpi-value"
        delta = kpi.get("delta", "Pending verified calculation")
        with col:
            st.markdown(
                f"""
                <div class="zno-kpi-card">
                    <div class="zno-kpi-label">{kpi['label']}</div>
                    <div class="{val_class}">{value}</div>
                    <div class="zno-kpi-delta">{delta}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_empty_state(title: str, description: str) -> None:
    """Render a clean empty/awaiting-data state container."""
    st.markdown(
        f"""
        <div class="zno-empty-state">
            <div class="zno-empty-title">{title}</div>
            <div class="zno-empty-desc">{description}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_plotly_placeholder(title: str, subtitle: str = AWAITING_DATA_LABEL) -> None:
    """Render a dark-themed empty Plotly chart with no fabricated data."""
    fig = go.Figure()
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#0F172A",
        height=320,
        margin=dict(l=24, r=24, t=48, b=24),
        title=dict(text=title, font=dict(size=14, color="#E2E8F0")),
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        annotations=[
            dict(
                text=subtitle,
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=14, color="#F59E0B"),
            )
        ],
    )
    st.plotly_chart(fig, use_container_width=True)


def render_dataset_fallback_uploader() -> None:
    """If dataset files are missing, allow the user to upload the official ZIP."""
    status = get_dataset_status()
    if status["ready"]:
        return
    st.warning("Official dataset files are incomplete. Upload `zippto_night_owl_v1.1.zip` below to extract locally.")
    uploaded = st.file_uploader("Upload Dataset ZIP", type=["zip"])
    if uploaded is not None:
        with st.spinner("Extracting dataset..."):
            ok, msg = extract_uploaded_zip(uploaded)
        if ok:
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)
