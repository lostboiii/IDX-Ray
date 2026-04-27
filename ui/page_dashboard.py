"""
IDX-Ray — Dashboard Page
Main overview with top stocks, market summary, and score distributions.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from ui.components import render_kpi_card, render_stock_card, render_section_header
from utils.helpers import t, fmt_number, fmt_percent


def render_dashboard(screener_df: pd.DataFrame, market_data: dict, lang: str = "id"):
    """Render the dashboard page."""

    if screener_df is None or screener_df.empty:
        st.info(t("loading", lang))
        return

    # ── Market KPI Row ──
    render_section_header(t("market_overview", lang))
    k1, k2, k3, k4 = st.columns(4)

    with k1:
        ihsg = market_data.get("ihsg", 0)
        ihsg_ch = market_data.get("ihsg_change", 0)
        ch_str = f"{'+' if ihsg_ch >= 0 else ''}{ihsg_ch * 100:.2f}%"
        render_kpi_card("📈", f"{ihsg:,.0f}", f"IHSG ({ch_str})")

    with k2:
        top_count = len(screener_df[screener_df["total_score"] >= 80])
        render_kpi_card("🏆", str(top_count), "Grade A+ / A")

    with k3:
        foreign_net = market_data.get("foreign_net", 0)
        fn_str = fmt_number(foreign_net)
        render_kpi_card("🌍", fn_str, "Foreign Net Flow")

    with k4:
        total_stocks = len(screener_df)
        render_kpi_card("📊", str(total_stocks), t("stocks_analyzed", lang))

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Top 10 Stocks ──
    render_section_header(t("top_stocks", lang))

    top10 = screener_df.head(10)
    cols = st.columns(2)

    for i, (_, row) in enumerate(top10.iterrows()):
        with cols[i % 2]:
            render_stock_card(
                ticker=row.get("ticker", ""),
                name=row.get("name", ""),
                sector=row.get("sector", ""),
                score=row.get("total_score", 0),
                price=row.get("price"),
                change=row.get("change"),
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts Row ──
    ch1, ch2 = st.columns(2)

    # Score Distribution
    with ch1:
        render_section_header(t("score_distribution", lang))
        fig_hist = px.histogram(
            screener_df,
            x="total_score",
            nbins=20,
            color_discrete_sequence=["#00d4aa"],
            labels={"total_score": "Score"},
        )
        fig_hist.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=30, b=20),
            height=300,
            showlegend=False,
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)", title=""),
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    # Sector Heatmap
    with ch2:
        render_section_header(t("sector_heatmap", lang))
        sector_avg = screener_df.groupby("sector")["total_score"].mean().sort_values(ascending=True)

        fig_bar = go.Figure(go.Bar(
            x=sector_avg.values,
            y=sector_avg.index,
            orientation="h",
            marker=dict(
                color=sector_avg.values,
                colorscale=[[0, "#ff4757"], [0.5, "#ffc048"], [1, "#00d4aa"]],
                cmin=30, cmax=80,
            ),
            text=[f"{v:.0f}" for v in sector_avg.values],
            textposition="outside",
            textfont=dict(color="white", size=11),
        ))
        fig_bar.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=40, t=30, b=20),
            height=300,
            xaxis=dict(
                gridcolor="rgba(255,255,255,0.05)",
                range=[0, 100],
                title="",
            ),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # ── Grade Summary ──
    render_section_header("📋 Grade Summary")
    grade_counts = screener_df["grade"].value_counts().reindex(
        ["A+", "A", "B+", "B", "C+", "C", "D"], fill_value=0
    )
    grade_colors = ["#00d4aa", "#00d4aa", "#4ecdc4", "#ffc048", "#ff8c42", "#ff6b6b", "#ff4757"]

    fig_grade = go.Figure(go.Bar(
        x=grade_counts.index,
        y=grade_counts.values,
        marker=dict(color=grade_colors[:len(grade_counts)]),
        text=grade_counts.values,
        textposition="outside",
        textfont=dict(color="white", size=13, family="Inter"),
    ))
    fig_grade.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=20, b=20),
        height=220,
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", title=""),
    )
    st.plotly_chart(fig_grade, use_container_width=True)
