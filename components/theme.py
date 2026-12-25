"""Enterprise dark analytics design system for Zippto Night Owl."""

import plotly.graph_objects as go
import streamlit as st

CUSTOM_CSS = """
<style>
    /* Global Canvas */
    .stApp {
        background: radial-gradient(circle at 15% 10%, rgba(0, 212, 255, 0.06), transparent 35%),
                    radial-gradient(circle at 85% 20%, rgba(139, 92, 246, 0.06), transparent 35%),
                    #080B14;
        color: #F4F7FC;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1440px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D1321 0%, #080B14 100%);
        border-right: 1px solid #263449;
    }

    /* Page Header */
    .zno-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        padding: 1rem 1.25rem;
        margin-bottom: 1.25rem;
        background: rgba(18, 27, 43, 0.72);
        backdrop-filter: blur(12px);
        border: 1px solid #263449;
        border-radius: 14px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
    }
    .zno-title {
        font-size: 1.7rem;
        font-weight: 700;
        background: linear-gradient(90deg, #F4F7FC 0%, #00D4FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .zno-subtitle {
        font-size: 0.9rem;
        color: #94A3B8;
        margin-top: 0.3rem;
    }
    .zno-badge {
        display: inline-block;
        padding: 0.3rem 0.75rem;
        font-size: 0.75rem;
        font-weight: 600;
        border-radius: 9999px;
        background: rgba(0, 212, 255, 0.12);
        color: #00D4FF;
        border: 1px solid rgba(0, 212, 255, 0.35);
        white-space: nowrap;
    }

    /* KPI Card */
    .zno-kpi-card {
        background: linear-gradient(145deg, rgba(18, 27, 43, 0.92) 0%, rgba(13, 19, 33, 0.95) 100%);
        border: 1px solid #263449;
        border-radius: 14px;
        padding: 1.05rem 1.2rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.28);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .zno-kpi-card:hover {
        transform: translateY(-2px);
        border-color: rgba(0, 212, 255, 0.5);
        box-shadow: 0 8px 28px rgba(0, 212, 255, 0.12);
    }
    .zno-kpi-label {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 0.45rem;
    }
    .zno-kpi-value {
        font-size: 1.25rem;
        font-weight: 700;
        color: #F5B942;
        margin-bottom: 0.25rem;
    }
    .zno-kpi-value.verified {
        color: #F4F7FC;
        font-size: 1.6rem;
    }
    .zno-kpi-delta {
        font-size: 0.78rem;
        color: #00E5A8;
    }

    /* Empty State */
    .zno-empty-state {
        background: rgba(18, 27, 43, 0.65);
        border: 1px dashed #263449;
        border-radius: 14px;
        padding: 2rem 1.5rem;
        text-align: center;
        margin: 0.75rem 0;
    }
    .zno-empty-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #F4F7FC;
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

PALETTE = ["#00D4FF", "#00E5A8", "#8B5CF6", "#F5B942", "#FF5C70"]


def inject_theme() -> None:
    """Inject enterprise dark CSS into the active Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def style_plotly_fig(fig: go.Figure, height: int = 340) -> go.Figure:
    """Apply consistent enterprise dark styling to any Plotly figure."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(18, 27, 43, 0.85)",
        plot_bgcolor="rgba(13, 19, 33, 0.9)",
        font=dict(color="#F4F7FC", family="sans-serif"),
        height=height,
        margin=dict(l=28, r=24, t=48, b=28),
        xaxis=dict(gridcolor="#192438", zerolinecolor="#263449"),
        yaxis=dict(gridcolor="#192438", zerolinecolor="#263449"),
    )
    return fig
