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
from analysis.mirofish_simulation import get_mirofish_simulation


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
    # --- Automated Trade Insight Card ---
    insight = row.get("insight", "")
    st.markdown(f"""
    <div style="background:rgba(0,180,216,0.1);padding:18px;border-radius:12px;border:1px solid rgba(0,180,216,0.2);margin-bottom:20px;">
        <span style="font-size:12px;color:rgba(255,255,255,0.5);text-transform:uppercase;letter-spacing:1px;">🤖 IDX-Ray Smart Insight:</span><br>
        <span style="font-size:16px;font-weight:600;color:#00b4d8;">{insight}</span>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns([1.5, 1])

    with c1:
        render_section_header(t("score_breakdown", lang))
        categories = [t("technical", lang), t("fundamental", lang),
                      t("smart_money", lang), t("foreign_flow", lang)]
        values = [
            row.get("technical_score", 50),
            row.get("fundamental_score", 50),
            row.get("smart_money_score", 50),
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

        # --- Risk Management Section ---
        st.markdown("<br>", unsafe_allow_html=True)
        render_section_header(f"🛡️ {t('stop_loss', lang)} & {t('take_profit', lang)}")
        
        tech_metrics = score_details_cache.get(ticker, {}).get("technical", {}).get("indicators", {})
        sl = tech_metrics.get("stop_loss")
        tp = tech_metrics.get("take_profit")
        atr = tech_metrics.get("atr")
        
        c_r1, c_r2 = st.columns(2)
        with c_r1:
            st.markdown(f"""
            <div style="background:rgba(255,71,87,0.1);padding:15px;border-radius:10px;border:1px solid rgba(255,71,87,0.2);">
                <div style="font-size:12px;color:rgba(255,255,255,0.5);">STOP LOSS (2x ATR)</div>
                <div style="font-size:22px;font-weight:bold;color:#ff4757;">{fmt_rupiah(sl)}</div>
                <div style="font-size:11px;color:rgba(255,255,255,0.3);margin-top:4px;">Keluar jika harga sentuh ini</div>
            </div>
            """, unsafe_allow_html=True)
        with c_r2:
            st.markdown(f"""
            <div style="background:rgba(0,212,170,0.1);padding:15px;border-radius:10px;border:1px solid rgba(0,212,170,0.2);">
                <div style="font-size:12px;color:rgba(255,255,255,0.5);">TAKE PROFIT (3x ATR)</div>
                <div style="font-size:22px;font-weight:bold;color:#00d4aa;">{fmt_rupiah(tp)}</div>
                <div style="font-size:11px;color:rgba(255,255,255,0.3);margin-top:4px;">Target realistis swing trade</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown(f"<div style='font-size:11px;color:gray;text-align:center;margin-top:8px;'>ATR (14): {atr:.2f}</div>", unsafe_allow_html=True)
        
        # --- Relative Strength Card ---
        rs_val = tech_metrics.get("relative_strength")
        if rs_val is not None:
            rs_color = "#00d4aa" if rs_val > 0 else "#ff4757"
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.03);padding:15px;border-radius:10px;border:1px solid rgba(255,255,255,0.05);margin-top:15px;">
                <div style="font-size:12px;color:rgba(255,255,255,0.5);">{t('relative_strength', lang)}</div>
                <div style="font-size:22px;font-weight:bold;color:{rs_color};">{rs_val*100:+.1f}%</div>
                <div style="font-size:11px;color:rgba(255,255,255,0.3);margin-top:4px;">Performa dibanding IHSG (20H)</div>
            </div>
            """, unsafe_allow_html=True)

    with c2:
        render_section_header("📋 Dimension Details")
        dims = [
            (t("technical", lang), row.get("technical_score", 50)),
            (t("fundamental", lang), row.get("fundamental_score", 50)),
            (t("smart_money", lang), row.get("smart_money_score", 50)),
            (t("foreign_flow", lang), row.get("foreign_score", 50)),
        ]
        for dim_name, dim_score in dims:
            g = grade_from_score(dim_score)
            c = score_color(dim_score)
            st.markdown(f"""
            <div style="margin-bottom:12px;padding:10px;border-radius:8px;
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

        # Show fundamental metrics highlight
        details = score_details_cache.get(ticker, {})
        fund_metrics = details.get("fundamental", {}).get("metrics", {})
        if fund_metrics:
            st.markdown("<br>", unsafe_allow_html=True)
            render_section_header(t("fundamental_metrics", lang))
            
            # Highlight Graham Number & PER/PBV
            c_f1, c_f2 = st.columns(2)
            with c_f1:
                st.metric("PER", fund_metrics.get("PER", "N/A"))
                st.metric("ROE", fund_metrics.get("ROE", "N/A"))
            with c_f2:
                st.metric("PBV", fund_metrics.get("PBV", "N/A"))
                st.metric("DER", fund_metrics.get("DER", "N/A"))
            
            graham = fund_metrics.get("graham_number")
            upside = fund_metrics.get("upside", 0)
            if graham:
                st.markdown(f"""
                <div style="background:rgba(78,205,196,0.1);padding:12px;border-radius:8px;margin-top:5px;text-align:center;border:1px solid rgba(78,205,196,0.2);">
                    <div style="font-size:11px;color:rgba(255,255,255,0.5);">GRAHAM NUMBER (FAIR VALUE)</div>
                    <div style="font-size:20px;font-weight:bold;color:#4ecdc4;">{fmt_rupiah(graham)}</div>
                    <div style="font-size:12px;color:{'#00d4aa' if upside > 0 else '#ff4757'};">
                        {upside*100:+.1f}% Upside to Fair Value
                    </div>
                    <div style="font-size:10px;color:rgba(255,255,255,0.4);margin-top:4px;">
                        Verdict: <span style="color:#4ecdc4;font-weight:bold;">{details.get('fundamental', {}).get('verdict', 'N/A')}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # Fundamental signals list
            fund_signals = details.get("fundamental", {}).get("signals", [])
            if fund_signals:
                st.markdown("<br>", unsafe_allow_html=True)
                for icon, msg in fund_signals:
                    st.markdown(f"""
                    <div style="background:rgba(255,255,255,0.02);padding:6px 10px;border-radius:6px;margin-bottom:4px;border-left:2px solid rgba(78,205,196,0.3);">
                        <span style="font-size:14px;">{icon} {msg}</span>
                    </div>
                    """, unsafe_allow_html=True)

            # --- Fundamental Score Breakdown (Sub-scores) ---
            fund_components = details.get("fundamental", {}).get("components", {})
            if fund_components:
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("<div style='font-size:12px;color:gray;font-weight:bold;margin-bottom:8px;'>DETIL SKOR FUNDAMENTAL</div>", unsafe_allow_html=True)
                
                # Grouping for cleaner UI
                sub_dims = [
                    ("Valuation (PER/PBV)", (fund_components.get("per", 50) + fund_components.get("pbv", 50)) / 2),
                    ("Profitability (ROE/ROA)", (fund_components.get("roe", 50) + fund_components.get("roa", 50)) / 2),
                    ("Solvability (DER)", fund_components.get("der", 50)),
                    ("Dividends", fund_components.get("div_yield", 50)),
                ]
                
                for label, val in sub_dims:
                    c = score_color(val)
                    st.markdown(f"""
                    <div style="margin-bottom:6px;">
                        <div style="display:flex;justify-content:space-between;font-size:11px;color:rgba(255,255,255,0.5);">
                            <span>{label}</span>
                            <span>{val:.0f}</span>
                        </div>
                        <div style="width:100%;height:4px;background:rgba(255,255,255,0.05);border-radius:2px;">
                            <div style="width:{val}%;height:100%;background:{c};border-radius:2px;opacity:0.6;"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        # Show technical signals
        tech_signals = details.get("technical", {}).get("signals", [])
        if tech_signals:
            st.markdown("<br>", unsafe_allow_html=True)
            render_section_header("Sinyal Teknikal (Aksi)")
            for icon, msg in tech_signals[:4]: # Limit to top 4 signals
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

    # ── Smart Money & Foreign Flow Charts ──
    bf1, bf2 = st.columns(2)

    with bf1:
        render_section_header(t("smart_money_details", lang))
        details = score_details_cache.get(ticker, {})
        sm_details = details.get("smart_money", {}).get("details", {})
        
        if sm_details:
            vwma = sm_details.get("vwma_20")
            poc = sm_details.get("poc_price")
            vah = sm_details.get("vah")
            val = sm_details.get("val")
            cmf = sm_details.get("cmf")
            
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.03);padding:15px;border-radius:10px;border:1px solid rgba(255,255,255,0.05);">
                <div style="margin-bottom:12px;">
                    <span style="font-size:12px;color:rgba(255,255,255,0.5);">VWMA (20-Day):</span><br>
                    <span style="font-size:18px;font-weight:bold;color:#ffc048;">{fmt_rupiah(vwma)}</span>
                    <span style="font-size:12px;margin-left:8px;color:{'#00d4aa' if sm_details.get('vwma_status') == 'Bullish (Above VWAP)' else '#ff4757'};">
                        {sm_details.get('vwma_status')}
                    </span>
                </div>
                <div style="margin-bottom:12px; display: flex; justify-content: space-between;">
                    <div>
                        <span style="font-size:12px;color:rgba(255,255,255,0.5);">POC:</span><br>
                        <span style="font-size:18px;font-weight:bold;color:#4ecdc4;">{fmt_rupiah(poc)}</span>
                    </div>
                    <div style="text-align:right;">
                        <span style="font-size:10px;color:rgba(255,255,255,0.4);">VALUE AREA (70%):</span><br>
                        <span style="font-size:12px;color:#888;">{fmt_rupiah(val)} - {fmt_rupiah(vah)}</span>
                    </div>
                </div>
                <div>
                    <span style="font-size:12px;color:rgba(255,255,255,0.5);">Chaikin Money Flow (CMF):</span><br>
                    <span style="font-size:18px;font-weight:bold;color:#00d4aa;">{cmf:+.3f}</span>
                    <span style="font-size:12px;margin-left:8px;color:{'#00d4aa' if sm_details.get('cmf_status') == 'Accumulation' else '#ff4757' if sm_details.get('cmf_status') == 'Distribution' else '#888'};">
                        {sm_details.get('cmf_status')}
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info(t("no_data", lang))

    with bf2:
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

    st.markdown("<br>", unsafe_allow_html=True)

    # ── MiroFish Social AI Simulation ──
    render_section_header("🐟 MiroFish — Social AI Simulation")
    
    # Prepare metrics for simulation
    details = score_details_cache.get(ticker, {})
    fund_metrics = details.get("fundamental", {}).get("metrics", {})
    tech_indicators = details.get("technical", {}).get("indicators", {})
    sm_details = details.get("smart_money", {}).get("details", {})
    
    sim_metrics = {
        'technical': row.get("technical_score", 50),
        'fundamental': row.get("fundamental_score", 50),
        'smart_money': row.get("smart_money_score", 50),
        'foreign_flow': row.get("foreign_score", 50),
        'price': row.get("price"),
        'upside': fund_metrics.get("upside", 0),
        'relative_strength': tech_indicators.get("relative_strength", 0),
        'cmf': sm_details.get("cmf", 0),
        'trend': row.get("weekly_trend", "Neutral")
    }
    
    simulation = get_mirofish_simulation(ticker, sim_metrics, lang)
    
    sim_col1, sim_col2 = st.columns([1, 2])
    
    with sim_col1:
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.03);padding:20px;border-radius:15px;border:1px solid rgba(255,255,255,0.05);text-align:center;">
            <div style="font-size:12px;color:rgba(255,255,255,0.5);margin-bottom:10px;letter-spacing:1px;text-transform:uppercase;">AI Agent Consensus</div>
            <div style="font-size:20px;font-weight:900;color:{simulation['consensus_color']};margin-bottom:15px;">
                {simulation['consensus']}
            </div>
            <div style="font-size:48px;font-weight:900;color:#fff;">{simulation['sentiment_score']:.0f}</div>
            <div style="font-size:12px;color:rgba(255,255,255,0.4);margin-top:5px;">Social Sentiment Score</div>
            <div style="margin-top:20px;height:6px;background:rgba(255,255,255,0.1);border-radius:3px;overflow:hidden;">
                <div style="width:{simulation['sentiment_score']}%;height:100%;background:{simulation['consensus_color']};"></div>
            </div>
        </div>
        <div style="font-size:11px;color:rgba(255,255,255,0.3);margin-top:10px;font-style:italic;padding:0 10px;">
            *Simulasi ini dihasilkan oleh multi-agent AI yang menganalisis data teknikal, fundamental, dan aliran dana secara independen.
        </div>
        """, unsafe_allow_html=True)
        
    with sim_col2:
        for comment in simulation['comments']:
            agent = comment['agent']
            st.markdown(f"""
            <div style="display:flex;gap:15px;margin-bottom:15px;background:rgba(255,255,255,0.02);padding:12px;border-radius:12px;border-left:4px solid {agent['color']};">
                <div style="font-size:24px;">{agent['avatar']}</div>
                <div>
                    <div style="font-weight:bold;color:{agent['color']};font-size:13px;">{agent['name']}</div>
                    <div style="font-size:14px;color:rgba(255,255,255,0.8);line-height:1.4;margin-top:4px;">"{comment['text']}"</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
