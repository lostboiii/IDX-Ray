"""
🛰️ IDX-Ray — IDX Smart Stock Screener
Main application entry point.

Run: streamlit run app.py
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
import time

from config import SCORING_WEIGHTS, APP
from data.stock_list import IDX_STOCKS, get_stock_dict
from scrapers.yfinance_fetcher import fetch_ohlcv, fetch_fundamental
from scrapers.idx_scraper import fetch_foreign_flow, fetch_market_summary
from analysis.technical import score_technical
from analysis.fundamental import score_fundamental
from analysis.smart_money import score_smart_money
from analysis.foreign_flow import score_foreign_flow
from analysis.scorer import calculate_total_score, build_screener_dataframe
from ui.components import inject_custom_css
from ui.page_dashboard import render_dashboard
from ui.page_screener import render_screener
from ui.page_detail import render_detail
from ui.page_settings import render_settings
from utils.helpers import t, grade_from_score

# ─── Page Config ─────────────────────────────
st.set_page_config(
    page_title="IDX-Ray — IDX Smart Stock Screener",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_session_state():
    """Initialize session state variables."""
    defaults = {
        "lang": APP.get("default_language", "id"),
        "weights": SCORING_WEIGHTS.copy(),
        "screener_df": None,
        "ohlcv_cache": {},
        "foreign_cache": {},
        "score_details": {},
        "market_data": {},
        "data_loaded": False,
        "force_refresh": False,
        "data_loaded": False,
        "force_refresh": False,
        "force_recalc": False,
        "watchlist": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


@st.cache_data(ttl=3600, show_spinner=False)
def load_all_data(_stock_list, _weights_tuple):
    """
    Load and score all stocks. Cached for 1 hour.
    _weights_tuple is used to bust cache when weights change.
    """
    stock_dict = {s[0]: {"name": s[1], "sector": s[2]} for s in _stock_list}
    tickers = list(stock_dict.keys())

    stock_scores = []
    ohlcv_cache = {}
    foreign_cache = {}
    score_details = {}

    progress_bar = st.progress(0)
    status_text = st.empty()

    total = len(tickers)

    weights = {
        "technical": _weights_tuple[0],
        "fundamental": _weights_tuple[1],
        "smart_money": _weights_tuple[2],
        "foreign_flow": _weights_tuple[3],
    }

    for i, ticker in enumerate(tickers):
        progress = (i + 1) / total
        progress_bar.progress(progress)
        status_text.text(f"📡 Analyzing {ticker} ({i+1}/{total})...")

        try:
            # Fetch data
            ohlcv = fetch_ohlcv(ticker)
            fund_data = fetch_fundamental(ticker)
            foreign_df = fetch_foreign_flow(ticker)

            # Store raw data
            if not ohlcv.empty:
                ohlcv_cache[ticker] = ohlcv
            foreign_cache[ticker] = foreign_df

            # Score each dimension
            tech_result = score_technical(ohlcv)
            fund_result = score_fundamental(fund_data)
            smart_money_result = score_smart_money(ohlcv)
            foreign_result = score_foreign_flow(foreign_df)

            # Combined score
            combined = calculate_total_score(
                tech_result, fund_result, smart_money_result, foreign_result,
                weights=weights,
            )

            # Calculate price change
            price = fund_data.get("price")
            prev_close = fund_data.get("prev_close")
            change = None
            if price and prev_close and prev_close > 0:
                change = (price - prev_close) / prev_close

            info = stock_dict.get(ticker, {})
            stock_scores.append({
                "ticker": ticker,
                "name": info.get("name", fund_data.get("name", ticker)),
                "sector": info.get("sector", fund_data.get("sector", "")),
                "price": price,
                "change": change,
                "total_score": combined["total_score"],
                "grade": combined["grade"],
                "technical_score": combined["technical_score"],
                "fundamental_score": combined["fundamental_score"],
                "smart_money_score": combined["smart_money_score"],
                "foreign_score": combined["foreign_score"],
            })

            # Store details
            score_details[ticker] = {
                "technical": tech_result,
                "fundamental": fund_result,
                "smart_money": smart_money_result,
                "foreign": foreign_result,
                "combined": combined,
            }

        except Exception as e:
            print(f"[app] Error processing {ticker}: {e}")
            info = stock_dict.get(ticker, {})
            stock_scores.append({
                "ticker": ticker,
                "name": info.get("name", ticker),
                "sector": info.get("sector", ""),
                "price": None,
                "change": None,
                "total_score": 50,
                "grade": "C+",
                "technical_score": 50,
                "fundamental_score": 50,
                "smart_money_score": 50,
                "foreign_score": 50,
            })
            # Also store default details to avoid KeyErrors later
            score_details[ticker] = {
                "technical": {"score": 50, "components": {}, "signals": []},
                "fundamental": {"score": 50, "metrics": {}},
                "smart_money": {"score": 50, "details": {}},
                "foreign": {"score": 50, "details": {}},
                "combined": {"total_score": 50, "grade": "C+", "weights": weights},
            }

    progress_bar.empty()
    status_text.empty()

    # --- Market / Benchmark Data for RS ---
    market_data = fetch_market_summary()
    ihsg_ticker = "^JKSE"
    ihsg_ohlcv = fetch_ohlcv(ihsg_ticker)

    # Recalculate with benchmark for RS and Momentum
    for row in stock_scores:
        ticker = row["ticker"]
        ohlcv = ohlcv_cache.get(ticker)
        if ohlcv is not None and not ohlcv.empty:
            # Current Tech Score with IHSG
            tech_res = score_technical(ohlcv, ihsg_ohlcv)
            row["technical_score"] = tech_res["score"]
            if ticker in score_details:
                score_details[ticker]["technical"] = tech_res
            
            # Score Momentum (Compare current with 5 days ago)
            if len(ohlcv) > 10:
                old_ohlcv = ohlcv.iloc[:-5]
                old_tech = score_technical(old_ohlcv, ihsg_ohlcv.iloc[:-5] if not ihsg_ohlcv.empty else None)
                row["score_momentum"] = tech_res["score"] - old_tech["score"]
            else:
                row["score_momentum"] = 0
            
            # Turnover (Likuiditas) - Price * Volume avg 20 days
            avg_vol = ohlcv["Volume"].tail(20).mean()
            price = row["price"] or 0
            row["turnover_miliar"] = (price * avg_vol) / 1_000_000_000

            # --- Weekly Trend Context (Proxy 100-Day SMA) ---
            if len(ohlcv) >= 100:
                sma100 = ohlcv["Close"].rolling(100).mean().iloc[-1]
                row["weekly_trend"] = "Bullish" if price > sma100 else "Bearish"
            else:
                row["weekly_trend"] = "Neutral"

            # Re-calculate Total Score to include RS impact
            weights = score_details[ticker]["combined"]["weights"]
            new_combined = calculate_total_score(
                tech_res, 
                score_details[ticker]["fundamental"],
                score_details[ticker]["smart_money"],
                score_details[ticker]["foreign"],
                weights=weights
            )
            row["total_score"] = new_combined["total_score"]
            row["grade"] = new_combined["grade"]
            score_details[ticker]["combined"] = new_combined
            
            # Generate Automated Insight
            from utils.helpers import generate_insight
            row["insight"] = generate_insight(row, st.session_state["lang"])

    screener_df = build_screener_dataframe(stock_scores)
    return screener_df, ohlcv_cache, foreign_cache, score_details, market_data


def main():
    """Main application loop."""
    init_session_state()
    inject_custom_css()

    lang = st.session_state["lang"]

    # ── Sidebar Navigation ──
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align:center;padding:20px 0 10px;">
            <div style="font-size:36px;">🛰️</div>
            <div style="font-size:22px;font-weight:800;
                        background:linear-gradient(135deg,#00d4aa,#00b4d8);
                        -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
                IDX-Ray
            </div>
            <div style="font-size:12px;color:rgba(255,255,255,0.4);margin-top:4px;">
                {t('app_tagline', lang)}
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        page = st.radio(
            "Navigation",
            [
                t("nav_dashboard", lang),
                t("nav_screener", lang),
                "⭐ Watchlist",
                t("nav_detail", lang),
                t("nav_settings", lang),
            ],
            label_visibility="collapsed",
            key="nav",
        )

        st.markdown("---")

        # Quick stats
        if st.session_state.get("screener_df") is not None:
            df = st.session_state["screener_df"]
            st.markdown(f"""
            <div style="padding:8px 12px;background:rgba(255,255,255,0.03);
                        border-radius:10px;font-size:12px;">
                <div style="color:rgba(255,255,255,0.4);margin-bottom:6px;">QUICK STATS</div>
                <div style="color:rgba(255,255,255,0.7);">📊 {len(df)} stocks loaded</div>
                <div style="color:#00d4aa;">🏆 {len(df[df['total_score']>=80])} grade A+/A</div>
                <div style="color:#ffc048;">⚡ {len(df[df['total_score']>=60])} above avg</div>
            </div>
            """, unsafe_allow_html=True)

        # Refresh button
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(t("refresh", lang), use_container_width=True, key="refresh_btn"):
            st.session_state["force_refresh"] = True
            load_all_data.clear()
            st.rerun()

    # ── Load Data ──
    weights = st.session_state.get("weights", SCORING_WEIGHTS)
    weights_tuple = (
        weights.get("technical", 0.25),
        weights.get("fundamental", 0.25),
        weights.get("smart_money", 0.25),
        weights.get("foreign_flow", 0.25),
    )

    # Check if we need to recalculate
    if st.session_state.get("force_recalc"):
        load_all_data.clear()
        st.session_state["force_recalc"] = False

    result = load_all_data(IDX_STOCKS, weights_tuple)
    screener_df, ohlcv_cache, foreign_cache, score_details, market_data = result

    # Store in session state
    st.session_state["screener_df"] = screener_df
    st.session_state["ohlcv_cache"] = ohlcv_cache
    st.session_state["foreign_cache"] = foreign_cache
    st.session_state["score_details"] = score_details
    st.session_state["market_data"] = market_data
    st.session_state["data_loaded"] = True

    # ── Render Page ──
    if t("nav_dashboard", lang) in page:
        render_dashboard(screener_df, market_data, lang)

    elif t("nav_screener", lang) in page:
        render_screener(screener_df, lang)
        
    elif "Watchlist" in page:
        from ui.page_watchlist import render_watchlist
        render_watchlist(screener_df, lang)

    elif t("nav_detail", lang) in page:
        render_detail(
            screener_df, ohlcv_cache, foreign_cache,
            score_details, lang,
        )

    elif t("nav_settings", lang) in page:
        render_settings(lang)


if __name__ == "__main__":
    main()
