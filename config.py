"""
IDX-Ray — Configuration
Semua parameter scoring, bobot, dan threshold bisa diatur di sini.
"""

# ─────────────────────────────────────────────
# SCORING WEIGHTS (total harus = 1.0)
# ─────────────────────────────────────────────
SCORING_WEIGHTS = {
    "technical":    0.25,   # Bobot analisis teknikal
    "fundamental":  0.25,   # Bobot analisis fundamental
    "smart_money":  0.25,   # Bobot smart money / volume profile
    "foreign_flow": 0.25,   # Bobot foreign flow (asing)
}

# ─────────────────────────────────────────────
# TECHNICAL ANALYSIS PARAMETERS
# ─────────────────────────────────────────────
TECHNICAL = {
    "sma_short": 20,
    "sma_medium": 50,
    "sma_long": 200,
    "ema_fast": 12,
    "ema_slow": 26,
    "rsi_period": 14,
    "rsi_oversold": 30,
    "rsi_overbought": 70,
    "macd_fast": 12,
    "macd_slow": 26,
    "macd_signal": 9,
    "bbands_period": 20,
    "bbands_std": 2.0,
    "adx_period": 14,
    "adx_strong_trend": 25,
    "volume_sma_period": 20,
    "stoch_k": 14,
    "stoch_d": 3,
    "atr_period": 14,
    "atr_multiplier_sl": 2.0,  # Stop Loss multiplier
    "atr_multiplier_tp": 3.0,  # Take Profit multiplier
}

# ─────────────────────────────────────────────
# FUNDAMENTAL SCORING THRESHOLDS
# ─────────────────────────────────────────────
FUNDAMENTAL = {
    # PER — lower is better (value)
    "per_excellent": 10,
    "per_good": 15,
    "per_fair": 25,
    "per_max": 50,      # above this = 0 score

    # PBV — lower is better
    "pbv_excellent": 1.0,
    "pbv_good": 1.5,
    "pbv_fair": 3.0,
    "pbv_max": 5.0,

    # ROE — higher is better
    "roe_excellent": 0.20,
    "roe_good": 0.15,
    "roe_fair": 0.10,
    "roe_min": 0.05,

    # DER — lower is better (low leverage)
    "der_excellent": 0.5,
    "der_good": 1.0,
    "der_fair": 2.0,
    "der_max": 3.0,

    # Dividend Yield — higher is better (bonus)
    "divy_excellent": 0.05,
    "divy_good": 0.03,
    "divy_fair": 0.01,

    # ROA — higher is better
    "roa_excellent": 0.10,
    "roa_good": 0.05,
    "roa_fair": 0.02,
}

# ─────────────────────────────────────────────
# SMART MONEY PARAMETERS
# ─────────────────────────────────────────────
SMART_MONEY = {
    "vwma_period": 20,
    "poc_lookback": 60,
    "value_area_pct": 0.70,  # 70% of volume
}

# ─────────────────────────────────────────────
# RISK & LIQUIDITY PARAMETERS
# ─────────────────────────────────────────────
RISK_LIQUIDITY = {
    "min_turnover_miliar": 2.0,    # Default min 2 Miliar/hari
    "rs_period": 20,               # Relative Strength period
}

# ─────────────────────────────────────────────
# FOREIGN FLOW PARAMETERS
# ─────────────────────────────────────────────
FOREIGN_FLOW = {
    "trend_short": 5,     # 5 hari
    "trend_medium": 20,   # 20 hari (1 bulan)
    "trend_long": 60,     # 60 hari (3 bulan)
    "strong_buy_threshold": 0.7,    # >70% hari = net buy
    "strong_sell_threshold": 0.3,   # <30% hari = net sell
}

# ─────────────────────────────────────────────
# GRADE MAPPING
# ─────────────────────────────────────────────
GRADES = {
    "A+": (90, 100),
    "A":  (80, 89),
    "B+": (70, 79),
    "B":  (60, 69),
    "C+": (50, 59),
    "C":  (40, 49),
    "D":  (0,  39),
}

# ─────────────────────────────────────────────
# CACHE SETTINGS
# ─────────────────────────────────────────────
CACHE = {
    "dir": "data/cache",
    "ttl_price_hours": 4,        # OHLCV cache = 4 jam
    "ttl_fundamental_hours": 24, # Fundamental cache = 1 hari
    "ttl_foreign_hours": 4,
}

# ─────────────────────────────────────────────
# APP SETTINGS
# ─────────────────────────────────────────────
APP = {
    "name": "IDX-Ray",
    "version": "1.0.0",
    "tagline_id": "Radar Cerdas Saham IDX",
    "tagline_en": "IDX Smart Stock Radar",
    "default_language": "id",  # "id" or "en"
    "history_period": "6mo",   # yfinance period for OHLCV
    "max_concurrent_fetches": 5,
    "fetch_delay_seconds": 0.5,
}
