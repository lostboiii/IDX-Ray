"""
IDX-Ray — Screener Page
Interactive stock screener table with filters, presets, and export.
"""
import streamlit as st
import pandas as pd
from utils.helpers import t, score_color, grade_from_score, fmt_number
from ui.components import render_section_header


def render_screener(screener_df: pd.DataFrame, lang: str = "id"):
    """Render the screener page with interactive filtering."""

    if screener_df is None or screener_df.empty:
        st.info(t("loading", lang))
        return

    # ── Sidebar Filters ──
    with st.sidebar:
        st.markdown("---")
        render_section_header("🔍 Filters")

        # Preset filters
        preset = st.selectbox(
            t("filter_preset", lang),
            [
                t("preset_all", lang),
                t("preset_value", lang),
                t("preset_technical", lang),
                t("preset_smart_money", lang),
                t("preset_foreign", lang),
            ],
            key="screener_preset",
        )

        # Sector filter
        all_sectors = sorted(screener_df["sector"].unique())
        selected_sectors = st.multiselect(
            t("filter_sector", lang),
            options=all_sectors,
            default=[],
            key="screener_sectors",
        )

        # Score range
        min_score = st.slider(
            t("filter_min_score", lang),
            min_value=0, max_value=100, value=0, step=5,
            key="screener_min_score",
        )

        # Individual dimension filters
        st.markdown("**Dimension Filters**")
        min_tech = st.slider(f"Min {t('technical', lang)}", 0, 100, 0, 5, key="ft")
        min_fund = st.slider(f"Min {t('fundamental', lang)}", 0, 100, 0, 5, key="ff")
        min_sm = st.slider(f"Min {t('smart_money', lang)}", 0, 100, 0, 5, key="fsm")
        min_foreign = st.slider(f"Min {t('foreign_flow', lang)}", 0, 100, 0, 5, key="ffr")
        
        from config import RISK_LIQUIDITY
        min_turnover = st.slider(f"Min {t('turnover', lang)} (Miliar/Hari)", 0.0, 50.0, RISK_LIQUIDITY.get("min_turnover_miliar", 2.0), 0.5, key="fturn")

    # ── Apply Filters ──
    df = screener_df.copy()

    # Preset logic
    if t("preset_value", lang) in preset:
        df = df[df["fundamental_score"] >= 70]
    elif t("preset_technical", lang) in preset:
        df = df[df["technical_score"] >= 70]
    elif t("preset_foreign", lang) in preset:
        df = df[df["foreign_score"] >= 70]
    elif t("preset_smart_money", lang) in preset:
        df = df[df["smart_money_score"] >= 70]

    if selected_sectors:
        df = df[df["sector"].isin(selected_sectors)]

    df = df[df["total_score"] >= min_score]
    df = df[df["technical_score"] >= min_tech]
    df = df[df["fundamental_score"] >= min_fund]
    df = df[df["smart_money_score"] >= min_sm]
    df = df[df["foreign_score"] >= min_foreign]
    
    # --- Liquidity Filter ---
    df = df[df["turnover_miliar"] >= min_turnover]

    # ── Search ──
    search = st.text_input(t("search_stock", lang), "", key="screener_search")
    if search:
        search_upper = search.upper()
        df = df[
            df["ticker"].str.contains(search_upper, na=False)
            | df["name"].str.upper().str.contains(search_upper, na=False)
        ]

    # ── Results Header ──
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**{len(df)}** {t('stocks_analyzed', lang)}")
    with col2:
        csv = df.to_csv(index=False)
        st.download_button(
            label=t("export_csv", lang),
            data=csv,
            file_name="IDX-Ray_screener.csv",
            mime="text/csv",
        )

    # ── Styled Table ──
    if df.empty:
        st.warning(t("no_data", lang))
        return

    display_df = df[[
        "ticker", "name", "sector", "total_score", "score_momentum", "insight", "grade",
        "technical_score", "fundamental_score", "smart_money_score", "foreign_score", "turnover_miliar"
    ]].copy()

    display_df.columns = [
        "Ticker", "Name", t("sector", lang), t("total_score", lang), t("momentum", lang), "Insight", t("grade", lang),
        t("technical", lang), t("fundamental", lang), t("smart_money", lang), t("foreign_flow", lang), "Turnover (M)"
    ]

    # Color-code scores
    def color_score(val):
        try:
            v = float(val)
            c = score_color(v)
            return f"background-color: {c}22; color: {c}; font-weight: 700;"
        except (ValueError, TypeError):
            return ""

    def color_grade(val):
        grade_colors = {
            "A+": "#00d4aa", "A": "#00d4aa", "B+": "#4ecdc4",
            "B": "#ffc048", "C+": "#ff8c42", "C": "#ff6b6b", "D": "#ff4757"
        }
        c = grade_colors.get(val, "#888")
        return f"background-color: {c}33; color: {c}; font-weight: 800;"

    def color_momentum(val):
        try:
            v = float(val)
            if v > 0: return "color: #00d4aa; font-weight: bold;"
            if v < 0: return "color: #ff4757; font-weight: bold;"
            return "color: #888;"
        except: return ""

    score_cols = [
        t("total_score", lang), t("technical", lang), t("fundamental", lang),
        t("smart_money", lang), t("foreign_flow", lang),
    ]

    styled = display_df.style.map(
        color_score, subset=score_cols
    ).map(
        color_grade, subset=[t("grade", lang)]
    ).map(
        color_momentum, subset=[t("momentum", lang)]
    ).format({
        "Turnover (M)": "Rp {:.1f}B"
    })

    st.dataframe(
        styled,
        use_container_width=True,
        height=600,
        hide_index=True,
    )
