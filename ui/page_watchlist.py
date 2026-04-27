"""
IDX-Ray — Watchlist Page
Shows only the user's favorite stocks.
"""
import streamlit as st
import pandas as pd
from utils.helpers import t, score_color
from ui.components import render_section_header

def render_watchlist(screener_df: pd.DataFrame, lang: str = "id"):
    render_section_header("⭐ Watchlist Pribadi")
    
    watchlist = st.session_state.get("watchlist", [])
    if not watchlist:
        st.info("Belum ada saham di watchlist. Silakan ke menu '📈 Bedah Saham' lalu klik '⭐ Tambah ke Watchlist' pada saham incaranmu!")
        return

    if screener_df is None or screener_df.empty:
        st.info(t("loading", lang))
        return

    df = screener_df[screener_df["ticker"].isin(watchlist)].copy()
    
    # Sort by total score
    df = df.sort_values("total_score", ascending=False)
    
    # ── Styled Table ──
    display_df = df[[
        "ticker", "name", "sector", "total_score", "grade",
        "technical_score", "fundamental_score", "smart_money_score", "foreign_score",
    ]].copy()

    display_df.columns = [
        "Ticker", "Name", t("sector", lang), t("total_score", lang), t("grade", lang),
        t("technical", lang), t("fundamental", lang), t("smart_money", lang), t("foreign_flow", lang),
    ]

    def color_score(val):
        try:
            v = float(val)
            c = score_color(v)
            return f"background-color: {c}22; color: {c}; font-weight: 700;"
        except:
            return ""

    def color_grade(val):
        grade_colors = {
            "A+": "#00d4aa", "A": "#00d4aa", "B+": "#4ecdc4",
            "B": "#ffc048", "C+": "#ff8c42", "C": "#ff6b6b", "D": "#ff4757"
        }
        c = grade_colors.get(val, "#888")
        return f"background-color: {c}33; color: {c}; font-weight: 800;"

    score_cols = [
        t("total_score", lang), t("technical", lang), t("fundamental", lang),
        t("smart_money", lang), t("foreign_flow", lang),
    ]

    styled = display_df.style.map(
        color_score, subset=score_cols
    ).map(
        color_grade, subset=[t("grade", lang)]
    )

    st.dataframe(
        styled,
        use_container_width=True,
        hide_index=True,
    )
