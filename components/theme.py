"""Custom CSS and dark fintech/BI theme helpers."""

import streamlit as st

CUSTOM_CSS = """
<style>
    /* Global typography & spacing */
    .block-container {
        padding-top: 1.75rem;
        padding-bottom: 2.5rem;
        max-width: 1400px;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #0F172A;
        border-right: 1px solid #1E293B;
    }

    /* Page header */
    .zno-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        padding-bottom: 1rem;
        margin-bottom: 1.25rem;
        border-bottom: 1px solid #1E293B;
    }
    .zno-title {
        font-size: 1.75rem;
        font-weight: 700;
        color: #F8FAFC;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .zno-subtitle {
        font-size: 0.92rem;
        color: #94A3B8;
        margin-top: 0.25rem;
    }
    .zno-badge {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        font-size: 0.75rem;
        font-weight: 600;
        border-radius: 9999px;
        background-color: rgba(56, 189, 248, 0.12);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.3);
        white-space: nowrap;
    }

    /* KPI Card */
    .zno-kpi-card {
        background: linear-gradient(180deg, #111827 0%, #0F172A 100%);
        border: 1px solid #1E293B;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        transition: border-color 0.2s ease;
    }
    .zno-kpi-card:hover {
        border-color: #334155;
    }
    .zno-kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
        margin-bottom: 0.45rem;
    }
    .zno-kpi-value {
        font-size: 1.25rem;
        font-weight: 700;
        color: #F59E0B;
        margin-bottom: 0.25rem;
    }
    .zno-kpi-value.verified {
        color: #F8FAFC;
        font-size: 1.55rem;
    }
    .zno-kpi-delta {
        font-size: 0.78rem;
        color: #64748B;
    }

    /* Empty / Awaiting state box */
    .zno-empty-state {
        background-color: #111827;
        border: 1px dashed #334155;
        border-radius: 12px;
        padding: 2rem 1.5rem;
        text-align: center;
        margin: 0.75rem 0;
    }
    .zno-empty-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #E2E8F0;
        margin-bottom: 0.35rem;
    }
    .zno-empty-desc {
        font-size: 0.88rem;
        color: #94A3B8;
        max-width: 620px;
        margin: 0 auto;
    }
</style>
"""


def inject_theme() -> None:
    """Inject custom fintech/BI CSS into the active Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
