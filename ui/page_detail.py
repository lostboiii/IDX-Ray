"""
IDX-Ray — Stock Detail Page
Detailed analysis view for a single stock with radar chart, candlestick, and breakdowns.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.helpers import t, score_color, grade_from_score, fmt_rupiah, fmt_percent, fmt_number
from ui.components import render_section_header, render_kpi_card


def render_detail(screener_df: pd.DataFrame, ohlcv_cache: dict,
                  foreign_data_cache: dict, score_details_cache: dict, lang: str = "id"):
    """Render the stock detail page."""

    if screener_df is None or screener_df.empty:
        st.info(t("loading", lang))
        return

    # Stock selector
    tickers = screener_df["ticker"].tolist()
    names = screener_df["name"].tolist()
    options = [f"{tk} — {nm}" for tk, nm in zip(tickers, names)]

    selected = st.selectbox(t("select_stock", lang), options, key="detail_select")
    if not selected:
        return

    ticker = selected.split(" — ")[0]
    row = screener_df[screener_df["ticker"] == ticker]
    if row.empty:
        return
    row = row.iloc[0]

    # ── Header ──
    h1, h2, h3 = st.columns([2, 1, 1])
    with h1:
        grade = grade_from_score(row["total_score"])
        color = score_color(row["total_score"])
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:16px;">
            <div style="background:{color};width:72px;height:72px;border-radius:18px;display:flex;
                        align-items:center;justify-content:center;font-size:28px;font-weight:900;
                        color:#fff;box-shadow:0 6px 20px {color}44;">
                {row['total_score']:.0f}
            </div>
            <div>
                <div style="font-size:28px;font-weight:800;color:#fff;">{ticker}</div>
                <div style="font-size:14px;color:rgba(255,255,255,0.5);">{row['name']} • {row['sector']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        is_watched = ticker in st.session_state.get("watchlist", [])
        btn_label = "❌ Hapus dari Watchlist" if is_watched else "⭐ Tambah ke Watchlist"
        if st.button(btn_label, key="btn_watchlist"):
            if is_watched:
                st.session_state["watchlist"].remove(ticker)
            else:
                st.session_state.setdefault("watchlist", []).append(ticker)
            st.rerun()

    with h2:
        price = row.get("price")
        if price:
            render_kpi_card("💰", fmt_rupiah(price), t("price", lang))

    with h3:
        change = row.get("change")
        if change is not None:
            ch_color = "#00d4aa" if change >= 0 else "#ff4757"
            ch_str = f"{'+' if change >= 0 else ''}{change * 100:.2f}%"
            render_kpi_card("📊", ch_str, t("change", lang))

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Radar Chart + Score Breakdown ──
    c1, c2 = st.columns([1, 1])

    with c1:
        render_section_header(t("score_breakdown", lang))
        categories = [t("technical", lang), t("fundamental", lang),
                      t("foreign_flow", lang)]
        values = [
            row.get("technical_score", 50),
            row.get("fundamental_score", 50),
            row.get("foreign_score", 50),
        ]
        values_closed = values + [values[0]]
        categories_closed = categories + [categories[0]]

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=values_closed,
            theta=categories_closed,
            fill="toself",
            fillcolor="rgba(0,212,170,0.15)",
            line=dict(color="#00d4aa", width=2.5),
            marker=dict(size=8, color="#00d4aa"),
            name="Score",
        ))
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True, range=[0, 100],
                    gridcolor="rgba(255,255,255,0.08)",
                    tickfont=dict(size=10, color="rgba(255,255,255,0.4)"),
                ),
                angularaxis=dict(
                    gridcolor="rgba(255,255,255,0.08)",
                    tickfont=dict(size=12, color="rgba(255,255,255,0.7)", family="Inter"),
                ),
                bgcolor="rgba(0,0,0,0)",
            ),
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=60, r=60, t=30, b=30),
            height=320,
            showlegend=False,
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with c2:
        render_section_header("📋 Dimension Details")
        dims = [
            (t("technical", lang), row.get("technical_score", 50)),
            (t("fundamental", lang), row.get("fundamental_score", 50)),
            (t("foreign_flow", lang), row.get("foreign_score", 50)),
        ]
        for dim_name, dim_score in dims:
            c = score_color(dim_score)
            g = grade_from_score(dim_score)
            st.markdown(f"""
            <div style="display:flex;justify-content:space-between;align-items:center;
                        padding:12px 16px;margin:6px 0;border-radius:10px;
                        background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.06);">
                <span style="font-weight:600;color:rgba(255,255,255,0.8);">{dim_name}</span>
                <div style="display:flex;align-items:center;gap:10px;">
                    <div style="width:120px;height:8px;background:rgba(255,255,255,0.08);border-radius:4px;overflow:hidden;">
                        <div style="width:{dim_score}%;height:100%;background:{c};border-radius:4px;"></div>
                    </div>
                    <span style="color:{c};font-weight:800;font-size:16px;min-width:40px;text-align:right;">{dim_score:.0f}</span>
                    <span style="background:{c}33;color:{c};padding:2px 8px;border-radius:6px;font-size:12px;font-weight:700;">{g}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Show fundamental metrics if available
        details = score_details_cache.get(ticker, {})
        fund_metrics = details.get("fundamental", {}).get("metrics", {})
        if fund_metrics:
            st.markdown("<br>", unsafe_allow_html=True)
            render_section_header(t("fundamental_metrics", lang))
            mcols = st.columns(3)
            for i, (k, v) in enumerate(fund_metrics.items()):
                with mcols[i % 3]:
                    st.metric(k, v)
                    
            # --- Valuation Analysis ---
            pe = fund_metrics.get("PER")
            pbv = fund_metrics.get("PBV")
            eps = fund_metrics.get("EPS")
            c_price = row.get("price")
            if isinstance(pbv, (int, float)) and isinstance(eps, (int, float)) and c_price and eps > 0 and pbv > 0:
                try:
                    if pbv > 100 or eps > c_price:
                        # Yahoo Finance sering salah menghitung PBV karena perbedaan kurs USD/IDR di laporan keuangan
                        st.markdown(f"""
                        <div style="background:rgba(255,192,72,0.1);padding:12px;border-radius:8px;margin-top:10px;border-left:3px solid #ffc048;">
                            <div style="font-weight:bold;margin-bottom:8px;color:#ffc048;">⚠️ Peringatan Data Anomali (Yahoo Finance)</div>
                            <div style="font-size:14px;color:rgba(255,255,255,0.8);">
                                Data PBV ({pbv:,.1f}x) dari Yahoo Finance terindikasi salah/corrupt (kemungkinan karena beda kurs USD/IDR di laporan keuangannya). Analisa Harga Wajar tidak dapat dilakukan.
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        bvps = c_price / pbv
                        graham = np.sqrt(22.5 * eps * bvps)
                        margin = (graham - c_price) / c_price * 100
                        status = "Undervalued (Murah)" if margin > 0 else "Overvalued (Mahal)"
                        val_color = "#00d4aa" if margin > 0 else "#ff4757"
                        
                        st.markdown(f"""
                        <div style="background:rgba(255,255,255,0.03);padding:12px;border-radius:8px;margin-top:10px;border-left:3px solid {val_color};">
                            <div style="font-weight:bold;margin-bottom:8px;">⚖️ Analisa Valuasi (Harga Wajar / Graham Number)</div>
                            <div style="display:flex;justify-content:space-between;align-items:center;">
                                <div>
                                    <span style="font-size:12px;color:rgba(255,255,255,0.6);">Estimasi Harga Wajar:</span><br>
                                    <span style="font-weight:bold;font-size:16px;">{fmt_rupiah(graham)}</span>
                                </div>
                                <div style="text-align:right;">
                                    <span style="font-size:12px;color:rgba(255,255,255,0.6);">Potensi / Resiko (Margin):</span><br>
                                    <span style="font-weight:bold;color:{val_color};">{margin:+.1f}%</span>
                                </div>
                                <div style="text-align:right;">
                                    <span style="font-size:12px;color:rgba(255,255,255,0.6);">Kesimpulan:</span><br>
                                    <span style="font-weight:bold;color:{val_color};">{status}</span>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                except Exception as e:
                    pass
                    
        # Show technical signals if available
        tech_signals = details.get("technical", {}).get("signals", [])
        if tech_signals:
            st.markdown("<br>", unsafe_allow_html=True)
            render_section_header("Sinyal Teknikal (Aksi)")
            for icon, msg in tech_signals:
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.03);padding:8px 12px;border-radius:6px;margin-bottom:6px;border-left:2px solid rgba(255,255,255,0.2);">
                    <span style="font-size:16px;margin-right:8px;">{icon}</span>
                    <span style="color:rgba(255,255,255,0.8);font-size:14px;">{msg}</span>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Candlestick Chart ──
    render_section_header(t("technical_chart", lang))
    ohlcv = ohlcv_cache.get(ticker)
    if ohlcv is not None and not ohlcv.empty:
        # Calculate Pivot Points (Support & Resistance) based on latest completed candle
        latest = ohlcv.iloc[-1]
        high, low, close_p = latest["High"], latest["Low"], latest["Close"]
        pivot = (high + low + close_p) / 3
        r1 = (pivot * 2) - low
        r2 = pivot + (high - low)
        s1 = (pivot * 2) - high
        s2 = pivot - (high - low)

        st.markdown(f"""
        <div style="display:flex; justify-content:space-around; background:rgba(255,255,255,0.03); padding:15px; border-radius:10px; margin-bottom:15px; border:1px solid rgba(255,255,255,0.05);">
            <div style="text-align:center;">
                <div style="font-size:12px;color:rgba(255,255,255,0.5);">Support 2 (S2)</div>
                <div style="font-size:16px;font-weight:bold;color:#00b894;">{fmt_rupiah(s2)}</div>
            </div>
            <div style="text-align:center;">
                <div style="font-size:12px;color:rgba(255,255,255,0.5);">Support 1 (S1)</div>
                <div style="font-size:16px;font-weight:bold;color:#00d4aa;">{fmt_rupiah(s1)}</div>
            </div>
            <div style="text-align:center;">
                <div style="font-size:12px;color:rgba(255,255,255,0.5);">Pivot Point</div>
                <div style="font-size:16px;font-weight:bold;color:#ffffff;">{fmt_rupiah(pivot)}</div>
            </div>
            <div style="text-align:center;">
                <div style="font-size:12px;color:rgba(255,255,255,0.5);">Resistance 1 (R1)</div>
                <div style="font-size:16px;font-weight:bold;color:#ff8c42;">{fmt_rupiah(r1)}</div>
            </div>
            <div style="text-align:center;">
                <div style="font-size:12px;color:rgba(255,255,255,0.5);">Resistance 2 (R2)</div>
                <div style="font-size:16px;font-weight:bold;color:#ff4757;">{fmt_rupiah(r2)}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        fig_candle = go.Figure()

        fig_candle.add_trace(go.Candlestick(
            x=ohlcv.index,
            open=ohlcv["Open"],
            high=ohlcv["High"],
            low=ohlcv["Low"],
            close=ohlcv["Close"],
            increasing_line_color="#00d4aa",
            decreasing_line_color="#ff4757",
            increasing_fillcolor="#00d4aa",
            decreasing_fillcolor="#ff4757",
            name="OHLC",
        ))

        # Add volume as bar below
        colors = ["#00d4aa" if c >= o else "#ff4757"
                  for o, c in zip(ohlcv["Open"], ohlcv["Close"])]

        fig_candle.add_trace(go.Bar(
            x=ohlcv.index,
            y=ohlcv["Volume"],
            marker_color=colors,
            opacity=0.3,
            yaxis="y2",
            name="Volume",
        ))

        fig_candle.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=30, b=20),
            height=450,
            showlegend=False,
            xaxis=dict(
                gridcolor="rgba(255,255,255,0.05)",
                rangeslider=dict(visible=False),
            ),
            yaxis=dict(
                gridcolor="rgba(255,255,255,0.05)",
                title="Price",
                side="right",
            ),
            yaxis2=dict(
                overlaying="y",
                side="left",
                showgrid=False,
                range=[0, ohlcv["Volume"].max() * 4],
                showticklabels=False,
            ),
        )
        st.plotly_chart(fig_candle, use_container_width=True)
    else:
        st.info(t("no_data", lang))

    # ── Foreign Flow Charts ──
    render_section_header(t("foreign_activity", lang))
    foreign_df = foreign_data_cache.get(ticker)
    if foreign_df is not None and not foreign_df.empty:
        foreign_sorted = foreign_df.sort_values("date")
        colors_f = ["#00d4aa" if v >= 0 else "#ff4757" for v in foreign_sorted["foreign_net"]]
        fig_f = go.Figure(go.Bar(
            x=foreign_sorted["date"],
            y=foreign_sorted["foreign_net"],
            marker_color=colors_f,
        ))
        fig_f.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=10, b=20),
            height=250,
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Foreign Net"),
        )
        st.plotly_chart(fig_f, use_container_width=True)
    else:
        st.info(t("no_data", lang))
