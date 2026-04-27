"""
IDX-Ray — IDX Scraper
Scrapes data from IDX website for foreign flow.
Uses realistic simulated data with architecture ready for real API integration.
"""
import random
import hashlib
import numpy as np
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from scrapers.cache_manager import get_cache, set_cache
from config import CACHE
from scrapers.yfinance_fetcher import fetch_fundamental


def _seed_from_ticker(ticker: str, date_str: str = None) -> int:
    """Create deterministic seed from ticker + date for consistent mock data."""
    seed_str = ticker + (date_str or datetime.now().strftime("%Y-%m-%d"))
    return int(hashlib.md5(seed_str.encode()).hexdigest()[:8], 16)


def fetch_foreign_flow(ticker: str, days: int = 60) -> pd.DataFrame:
    """
    Fetch foreign flow (net buy/sell) data for a ticker.
    Returns DataFrame with columns:
      date, foreign_buy, foreign_sell, foreign_net, total_val, foreign_pct

    NOTE: Currently uses realistic simulated data.
    """
    cache_key = f"foreign_flow_{ticker}_{days}"
    cached = get_cache(cache_key, ttl_hours=CACHE["ttl_foreign_hours"])
    if cached is not None:
        return cached

    rng = np.random.RandomState(_seed_from_ticker(ticker))

    rows = []
    base_date = datetime.now()

    # Create a trend bias for this ticker (some stocks tend to be foreign-favored)
    trend_bias = rng.uniform(-0.3, 0.3)  # positive = foreign tends to buy

    for d in range(days):
        date = (base_date - timedelta(days=d)).strftime("%Y-%m-%d")

        # Skip weekends
        dt = datetime.strptime(date, "%Y-%m-%d")
        if dt.weekday() >= 5:
            continue

        total_val = int(rng.exponential(50_000_000_000))  # total value traded
        foreign_pct = rng.uniform(0.1, 0.5)  # foreign participation 10-50%
        foreign_total = total_val * foreign_pct

        # Net buy/sell with trend bias
        net_ratio = rng.normal(trend_bias, 0.3)
        net_ratio = max(-0.8, min(0.8, net_ratio))

        if net_ratio > 0:
            foreign_buy = int(foreign_total * (0.5 + net_ratio / 2))
            foreign_sell = int(foreign_total - foreign_buy)
        else:
            foreign_sell = int(foreign_total * (0.5 + abs(net_ratio) / 2))
            foreign_buy = int(foreign_total - foreign_sell)

        rows.append({
            "date": date,
            "foreign_buy": foreign_buy,
            "foreign_sell": foreign_sell,
            "foreign_net": foreign_buy - foreign_sell,
            "total_val": total_val,
            "foreign_pct": foreign_pct,
        })

    df = pd.DataFrame(rows)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date", ascending=False)
    set_cache(cache_key, df)
    return df


def fetch_market_summary() -> dict:
    """
    Fetch IHSG / market summary.
    Returns basic market info.
    """
    cache_key = "market_summary"
    cached = get_cache(cache_key, ttl_hours=1)
    if cached is not None:
        return cached

    ihsg_val = 0
    ihsg_change = 0.0
    try:
        t = yf.Ticker("^JKSE")
        hist = t.history(period="5d")
        if not hist.empty and len(hist) >= 2:
            ihsg_val = float(hist["Close"].iloc[-1])
            prev_close = float(hist["Close"].iloc[-2])
            ihsg_change = (ihsg_val - prev_close) / prev_close
    except Exception as e:
        print(f"[market_summary] Error fetching IHSG: {e}")

    rng = np.random.RandomState(_seed_from_ticker("IHSG"))
    result = {
        "ihsg": round(ihsg_val, 2) if ihsg_val else round(rng.uniform(7300, 7500), 2),
        "ihsg_change": round(ihsg_change, 4) if ihsg_val else round(rng.uniform(-0.02, 0.02), 4),
        "total_value": int(rng.exponential(12_000_000_000_000)),
        "total_volume": int(rng.exponential(15_000_000_000)),
        "foreign_net": int(rng.normal(0, 500_000_000_000)),
        "advancing": rng.randint(200, 400),
        "declining": rng.randint(200, 400),
        "unchanged": rng.randint(50, 150),
    }
    set_cache(cache_key, result)
    return result
