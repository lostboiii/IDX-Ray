"""
IDX-Ray — yfinance Data Fetcher
Fetches fundamental data and OHLCV from Yahoo Finance for IDX stocks (.JK suffix).
"""
import time
import pandas as pd
import yfinance as yf
from scrapers.cache_manager import get_cache, set_cache
from config import APP, CACHE


def _jk(ticker: str) -> str:
    """Ensure .JK suffix for IDX tickers."""
    if not ticker.endswith(".JK"):
        return f"{ticker}.JK"
    return ticker


def fetch_ohlcv(ticker: str, period: str = None) -> pd.DataFrame:
    """
    Fetch OHLCV data for a single ticker.
    Returns DataFrame with columns: Open, High, Low, Close, Volume
    """
    period = period or APP.get("history_period", "6mo")
    cache_key = f"ohlcv_{ticker}_{period}"
    cached = get_cache(cache_key, ttl_hours=CACHE["ttl_price_hours"])
    if cached is not None:
        return cached

    try:
        t = yf.Ticker(_jk(ticker))
        df = t.history(period=period)
        if df is not None and not df.empty:
            # Clean up multi-index if present
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
            df.index = pd.to_datetime(df.index)
            if hasattr(df.index, 'tz') and df.index.tz is not None:
                df.index = df.index.tz_localize(None)
            set_cache(cache_key, df)
            return df
    except Exception as e:
        print(f"[yfinance] Error fetching OHLCV for {ticker}: {e}")

    return pd.DataFrame()


def fetch_fundamental(ticker: str) -> dict:
    """
    Fetch fundamental data for a single ticker.
    Returns dict with keys: PER, PBV, ROE, ROA, DER, EPS, DivYield, MarketCap, etc.
    """
    cache_key = f"fundamental_{ticker}"
    cached = get_cache(cache_key, ttl_hours=CACHE["ttl_fundamental_hours"])
    if cached is not None:
        return cached

    try:
        t = yf.Ticker(_jk(ticker))
        info = t.info or {}
        result = {
            "ticker": ticker,
            "price": info.get("currentPrice") or info.get("regularMarketPrice"),
            "prev_close": info.get("previousClose") or info.get("regularMarketPreviousClose"),
            "market_cap": info.get("marketCap"),
            "per": info.get("trailingPE"),
            "forward_pe": info.get("forwardPE"),
            "pbv": info.get("priceToBook"),
            "roe": info.get("returnOnEquity"),
            "roa": info.get("returnOnAssets"),
            "der": info.get("debtToEquity"),
            "eps": info.get("trailingEps"),
            "div_yield": info.get("dividendYield"),
            "revenue": info.get("totalRevenue"),
            "profit_margin": info.get("profitMargins"),
            "operating_margin": info.get("operatingMargins"),
            "beta": info.get("beta"),
            "52w_high": info.get("fiftyTwoWeekHigh"),
            "52w_low": info.get("fiftyTwoWeekLow"),
            "avg_volume": info.get("averageVolume"),
            "name": info.get("shortName") or info.get("longName", ticker),
            "sector": info.get("sector", ""),
            "industry": info.get("industry", ""),
        }
        # Normalize DER from percentage to ratio if needed
        if result["der"] is not None and result["der"] > 10:
            result["der"] = result["der"] / 100.0

        set_cache(cache_key, result)
        return result
    except Exception as e:
        print(f"[yfinance] Error fetching fundamental for {ticker}: {e}")

    return {"ticker": ticker}


def fetch_batch_fundamentals(tickers: list, progress_callback=None) -> list:
    """Fetch fundamentals for multiple tickers with rate limiting."""
    results = []
    delay = APP.get("fetch_delay_seconds", 0.5)

    for i, ticker in enumerate(tickers):
        result = fetch_fundamental(ticker)
        results.append(result)
        if progress_callback:
            progress_callback(i + 1, len(tickers), ticker)
        time.sleep(delay)

    return results


def fetch_batch_ohlcv(tickers: list, period: str = None, progress_callback=None) -> dict:
    """Fetch OHLCV for multiple tickers. Returns dict {ticker: DataFrame}."""
    results = {}
    delay = APP.get("fetch_delay_seconds", 0.5)

    for i, ticker in enumerate(tickers):
        df = fetch_ohlcv(ticker, period)
        if not df.empty:
            results[ticker] = df
        if progress_callback:
            progress_callback(i + 1, len(tickers), ticker)
        time.sleep(delay)

    return results
