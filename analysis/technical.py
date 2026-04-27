"""
IDX-Ray — Technical Analysis
Pure pandas/numpy implementation of technical indicators (no pandas-ta dependency).
Produces a 0-100 technical score.
"""
import pandas as pd
import numpy as np
from config import TECHNICAL
from utils.helpers import clamp


# ─── Indicator Calculations (pure numpy/pandas) ─────────

def _sma(series: pd.Series, length: int) -> pd.Series:
    return series.rolling(window=length, min_periods=length).mean()

def _ema(series: pd.Series, length: int) -> pd.Series:
    return series.ewm(span=length, adjust=False).mean()

def _rsi(series: pd.Series, length: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.ewm(alpha=1/length, min_periods=length).mean()
    avg_loss = loss.ewm(alpha=1/length, min_periods=length).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))

def _macd(series: pd.Series, fast=12, slow=26, signal=9):
    ema_fast = _ema(series, fast)
    ema_slow = _ema(series, slow)
    macd_line = ema_fast - ema_slow
    signal_line = _ema(macd_line, signal)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram

def _bbands(series: pd.Series, length=20, std=2.0):
    mid = _sma(series, length)
    rolling_std = series.rolling(window=length, min_periods=length).std()
    upper = mid + (rolling_std * std)
    lower = mid - (rolling_std * std)
    return upper, mid, lower

def _adx(high: pd.Series, low: pd.Series, close: pd.Series, length=14):
    plus_dm = high.diff()
    minus_dm = -low.diff()
    plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0.0)
    minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0.0)
    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1/length, min_periods=length).mean()
    plus_di = 100 * (plus_dm.ewm(alpha=1/length, min_periods=length).mean() / atr.replace(0, np.nan))
    minus_di = 100 * (minus_dm.ewm(alpha=1/length, min_periods=length).mean() / atr.replace(0, np.nan))
    dx = 100 * ((plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan))
    adx = dx.ewm(alpha=1/length, min_periods=length).mean()
    return adx, atr

def _stochastic(high: pd.Series, low: pd.Series, close: pd.Series, k=14, d=3):
    lowest_low = low.rolling(window=k, min_periods=k).min()
    highest_high = high.rolling(window=k, min_periods=k).max()
    denom = (highest_high - lowest_low).replace(0, np.nan)
    stoch_k = 100 * (close - lowest_low) / denom
    stoch_d = stoch_k.rolling(window=d, min_periods=d).mean()
    return stoch_k, stoch_d

def _obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    direction = np.sign(close.diff())
    direction.iloc[0] = 0
    return (volume * direction).cumsum()


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add technical indicators to OHLCV DataFrame."""
    if df is None or df.empty or len(df) < 30:
        return df
    df = df.copy()
    T = TECHNICAL
    try:
        df["SMA_20"] = _sma(df["Close"], T["sma_short"])
        df["SMA_50"] = _sma(df["Close"], T["sma_medium"])
        df["SMA_200"] = _sma(df["Close"], T["sma_long"])
        df["EMA_12"] = _ema(df["Close"], T["ema_fast"])
        df["EMA_26"] = _ema(df["Close"], T["ema_slow"])
        macd_line, signal_line, histogram = _macd(df["Close"], T["macd_fast"], T["macd_slow"], T["macd_signal"])
        df["MACD"] = macd_line
        df["MACD_Signal"] = signal_line
        df["MACD_Hist"] = histogram
        df["ADX"], df["ATR"] = _adx(df["High"], df["Low"], df["Close"], T["adx_period"])
        df["RSI_14"] = _rsi(df["Close"], T["rsi_period"])
        df["STOCHk"], df["STOCHd"] = _stochastic(df["High"], df["Low"], df["Close"], T["stoch_k"], T["stoch_d"])
        df["BBU"], df["BBM"], df["BBL"] = _bbands(df["Close"], T["bbands_period"], T["bbands_std"])
        df["OBV"] = _obv(df["Close"], df["Volume"])
        df["VOL_SMA_20"] = _sma(df["Volume"], T["volume_sma_period"])
    except Exception as e:
        print(f"[technical] Error calculating indicators: {e}")
    return df


def score_technical(df: pd.DataFrame, benchmark_df: pd.DataFrame = None) -> dict:
    """
    Calculate technical score (0-100) from OHLCV DataFrame.
    benchmark_df is usually IHSG for Relative Strength.
    """
    if df is None or df.empty or len(df) < 30:
        return {"score": 50, "components": {}, "signals": []}

    df = calculate_indicators(df)
    latest = df.iloc[-1]
    signals = []
    scores = []

    def _val(key):
        v = latest.get(key)
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return None
        return float(v)

    # ── 1. Trend Score ──
    trend_points = 0
    close = _val("Close") or 0
    sma20 = _val("SMA_20")
    sma50 = _val("SMA_50")
    sma200 = _val("SMA_200")
    adx = _val("ADX")

    if sma20 is not None:
        if close > sma20:
            trend_points += 20; signals.append(("✅", "Price > SMA20"))
        else:
            signals.append(("❌", "Price < SMA20"))
    if sma50 is not None:
        if close > sma50:
            trend_points += 20; signals.append(("✅", "Price > SMA50"))
        else:
            signals.append(("❌", "Price < SMA50"))
    if sma200 is not None:
        if close > sma200:
            trend_points += 20; signals.append(("✅", "Price > SMA200"))
        else:
            signals.append(("❌", "Price < SMA200"))
    if sma20 is not None and sma50 is not None:
        if sma20 > sma50:
            trend_points += 20; signals.append(("✅", "SMA20 > SMA50 (Bullish)"))
        else:
            signals.append(("⚠️", "SMA20 < SMA50 (Bearish)"))
    if adx is not None:
        if adx > TECHNICAL["adx_strong_trend"]:
            trend_points += 20; signals.append(("✅", f"ADX={adx:.0f} (Strong Trend)"))
        else:
            signals.append(("⚠️", f"ADX={adx:.0f} (Weak Trend)"))
    scores.append(("trend", clamp(trend_points), 0.35))

    # ── 2. Momentum Score ──
    mom_points = 0
    rsi = _val("RSI_14")
    macd_h = _val("MACD_Hist")
    stoch_k = _val("STOCHk")

    if rsi is not None:
        if rsi < TECHNICAL["rsi_oversold"]:
            mom_points += 70; signals.append(("🟢", f"RSI={rsi:.0f} (Oversold → Buy Signal)"))
        elif rsi > TECHNICAL["rsi_overbought"]:
            mom_points += 15; signals.append(("🔴", f"RSI={rsi:.0f} (Overbought)"))
        elif 40 <= rsi <= 60:
            mom_points += 40
        else:
            mom_points += 50; signals.append(("⚪", f"RSI={rsi:.0f}"))
    if macd_h is not None:
        if macd_h > 0:
            mom_points += 30; signals.append(("✅", "MACD Histogram > 0"))
        else:
            signals.append(("❌", "MACD Histogram < 0"))
    if stoch_k is not None:
        if stoch_k < 20:
            mom_points += 30; signals.append(("🟢", f"Stoch K={stoch_k:.0f} (Oversold)"))
        elif stoch_k > 80:
            mom_points += 10; signals.append(("🔴", f"Stoch K={stoch_k:.0f} (Overbought)"))
        else:
            mom_points += 20
    scores.append(("momentum", clamp(mom_points), 0.30))

    # ── 3. Volume Score ──
    vol = _val("Volume") or 0
    vol_sma = _val("VOL_SMA_20")
    volume_score = 50
    if vol_sma and vol_sma > 0:
        vr = vol / vol_sma
        if vr > 2.0:
            volume_score = 90; signals.append(("🔥", f"Volume {vr:.1f}x avg"))
        elif vr > 1.5:
            volume_score = 75
        elif vr > 1.0:
            volume_score = 60
        elif vr > 0.5:
            volume_score = 40; signals.append(("⚠️", f"Low volume ({vr:.1f}x)"))
        else:
            volume_score = 20
    scores.append(("volume", volume_score, 0.20))

    # ── 4. Volatility Score ──
    bbl = _val("BBL")
    bbu = _val("BBU")
    vol_score = 50
    if bbl is not None and bbu is not None and (bbu - bbl) > 0:
        bb_pos = (close - bbl) / (bbu - bbl)
        if bb_pos < 0.2:
            vol_score = 80; signals.append(("🟢", "Near lower Bollinger Band"))
        elif bb_pos > 0.8:
            vol_score = 30; signals.append(("🔴", "Near upper Bollinger Band"))
        else:
            vol_score = 55
    scores.append(("volatility", vol_score, 0.15))

    # ── 5. Relative Strength vs IHSG ──
    rs_score = 50
    if benchmark_df is not None and not benchmark_df.empty:
        try:
            rs_period = 20
            # Align dates
            common_idx = df.index.intersection(benchmark_df.index)
            if len(common_idx) >= rs_period:
                stock_ret = df["Close"].loc[common_idx].pct_change(rs_period).iloc[-1]
                bench_ret = benchmark_df["Close"].loc[common_idx].pct_change(rs_period).iloc[-1]
                rs_ratio = stock_ret - bench_ret
                
                if rs_ratio > 0.05:
                    rs_score = 90; signals.append(("💪", f"Outperform IHSG ({rs_ratio*100:+.1f}%)"))
                elif rs_ratio > 0:
                    rs_score = 70
                elif rs_ratio > -0.05:
                    rs_score = 40
                else:
                    rs_score = 20; signals.append(("📉", f"Underperform IHSG ({rs_ratio*100:+.1f}%)"))
        except:
            pass
    scores.append(("rs", rs_score, 0.20))

    total = sum(s * w for _, s, w in scores)
    
    # --- SL/TP based on ATR ---
    atr = _val("ATR")
    sl = None
    tp = None
    if atr and close:
        sl = close - (atr * 2.0)
        tp = close + (atr * 3.0)

    return {
        "score": round(clamp(total), 1),
        "components": {n: round(s, 1) for n, s, _ in scores},
        "signals": signals,
        "indicators": {
            "close": close, 
            "sma20": sma20, 
            "sma50": sma50, 
            "rsi": rsi,
            "atr": atr,
            "stop_loss": sl,
            "take_profit": tp,
        },
    }
