"""
IDX-Ray — Reusable UI Components
Custom Streamlit components for a premium look.
"""
import streamlit as st
from utils.helpers import score_color, grade_from_score, fmt_number


def inject_custom_css():
    """Inject custom CSS for premium dark theme."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    /* Global */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Score Badge */
    .score-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 52px; height: 52px;
        border-radius: 14px;
        font-weight: 800;
        font-size: 18px;
        color: #fff;
        text-shadow: 0 1px 3px rgba(0,0,0,0.3);
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }

    /* Grade Badge */
    .grade-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 4px 14px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 14px;
        color: #fff;
        letter-spacing: 0.5px;
    }

    /* KPI Card */
    .kpi-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 20px 24px;
        text-align: center;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.3);
    }
    .kpi-value {
        font-size: 28px;
        font-weight: 800;
        margin: 8px 0 4px;
        background: linear-gradient(135deg, #00d4aa, #00b4d8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .kpi-label {
        font-size: 13px;
        color: rgba(255,255,255,0.5);
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .kpi-icon {
        font-size: 24px;
    }

    /* Stock Card */
    .stock-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 8px;
        transition: all 0.2s;
    }
    .stock-card:hover {
        border-color: #00d4aa;
        box-shadow: 0 4px 20px rgba(0,212,170,0.15);
    }
    .stock-ticker {
        font-size: 18px;
        font-weight: 700;
        color: #fff;
    }
    .stock-name {
        font-size: 12px;
        color: rgba(255,255,255,0.5);
        margin-top: 2px;
    }
    .stock-score {
        font-size: 22px;
        font-weight: 800;
    }
    .stock-sector {
        font-size: 11px;
        color: rgba(255,255,255,0.35);
        background: rgba(255,255,255,0.05);
        padding: 2px 8px;
        border-radius: 4px;
        display: inline-block;
    }

    /* Section Header */
    .section-header {
        font-size: 20px;
        font-weight: 700;
        margin: 24px 0 16px;
        padding-bottom: 8px;
        border-bottom: 2px solid rgba(255,255,255,0.08);
    }

    /* Radar chart container */
    .radar-container {
        background: linear-gradient(135deg, rgba(255,255,255,0.04), rgba(255,255,255,0.01));
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 16px;
        padding: 16px;
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.15); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.25); }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Dataframe styling */
    .stDataFrame { border-radius: 12px; overflow: hidden; }
    </style>
    """, unsafe_allow_html=True)


def render_kpi_card(icon: str, value: str, label: str):
    """Render a glassmorphism KPI card."""
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def render_score_badge(score: float, size: str = "normal"):
    """Render a colored score badge."""
    color = score_color(score)
    w = "52px" if size == "normal" else "72px"
    h = w
    fs = "18px" if size == "normal" else "26px"
    br = "14px" if size == "normal" else "18px"
    return f"""<div class="score-badge" style="background:{color};width:{w};height:{h};font-size:{fs};border-radius:{br};">{score:.0f}</div>"""


def render_grade_badge(score: float):
    """Render a grade badge."""
    grade = grade_from_score(score)
    color = score_color(score)
    return f"""<span class="grade-badge" style="background:{color};">{grade}</span>"""


def render_stock_card(ticker: str, name: str, sector: str, score: float, price=None, change=None):
    """Render a stock mini-card."""
    color = score_color(score)
    grade = grade_from_score(score)
    price_str = f"Rp {price:,.0f}" if price else ""
    change_str = ""
    if change is not None:
        ch_color = "#00d4aa" if change >= 0 else "#ff4757"
        ch_sign = "+" if change >= 0 else ""
        change_str = f'<span style="color:{ch_color};font-size:13px;font-weight:600;">{ch_sign}{change*100:.2f}%</span>'

    st.markdown(f"""
    <div class="stock-card" style="display:flex;align-items:center;justify-content:space-between;">
        <div>
            <div class="stock-ticker">{ticker}</div>
            <div class="stock-name">{name}</div>
            <div class="stock-sector">{sector}</div>
        </div>
        <div style="text-align:right;">
            <div class="stock-score" style="color:{color};">{score:.0f} <span style="font-size:13px;">{grade}</span></div>
            <div style="font-size:14px;color:rgba(255,255,255,0.7);font-weight:600;">{price_str}</div>
            <div>{change_str}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_section_header(text: str):
    """Render a styled section header."""
    st.markdown(f'<div class="section-header">{text}</div>', unsafe_allow_html=True)
