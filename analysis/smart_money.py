"""
IDX-Ray — Smart Money & Volume Analysis
Replaces traditional Broker Summary with VWAP and Volume Profile analysis.
Analyzes if the stock is being accumulated based on volume footprints.
"""
import pandas as pd
import numpy as np
from utils.indicators import vwma, cmf
from config import SMART_MONEY
from utils.helpers import clamp

def score_smart_money(ohlcv: pd.DataFrame) -> dict:
    """Calculate Smart Money score (0-100) based on VWAP, POC, and Volume Trend."""
    if ohlcv is None or ohlcv.empty or len(ohlcv) < 20:
        return {"score": 50, "components": {}, "details": {}}

    scores = []
    details = {}
    
    df = ohlcv.copy()
    close_p = df["Close"].iloc[-1]
    
    # 1. VWAP (Intraday or Short Term)
    # Using VWMA as a proxy for multi-day VWAP since we use daily data
    vwma_period = SMART_MONEY.get("vwma_period", 20)
    try:
        df["VWMA"] = vwma(df["Close"], df["Volume"], length=vwma_period)
        vwma_val = df["VWMA"].iloc[-1]
        
        if pd.notna(vwma_val) and vwma_val > 0:
            ratio = close_p / vwma_val
            if ratio > 1.05:
                vwma_score = 90
            elif ratio > 1.0:
                vwma_score = 75
            elif ratio > 0.95:
                vwma_score = 40
            else:
                vwma_score = 20
            
            details["vwma_20"] = vwma_val
            details["vwma_status"] = "Bullish (Above VWAP)" if ratio > 1.0 else "Bearish (Below VWAP)"
        else:
            vwma_score = 50
    except Exception:
        vwma_score = 50
    scores.append(("vwap_trend", vwma_score, 0.40))
    
    # 2. Volume Trend (Is volume increasing on up days?)
    # Calculate Accumulation/Distribution Line (ADL) or CMF
    try:
        df["CMF"] = cmf(df["High"], df["Low"], df["Close"], df["Volume"], length=20)
        cmf_val = df["CMF"].iloc[-1]
        
        if pd.notna(cmf_val):
            # CMF oscillates between -1 and 1
            cmf_score = 50 + (cmf_val * 100)  # scale to roughly 0-100
            cmf_score = clamp(cmf_score)
            details["cmf"] = round(cmf_val, 3)
            details["cmf_status"] = "Accumulation" if cmf_val > 0.05 else "Distribution" if cmf_val < -0.05 else "Neutral"
        else:
            cmf_score = 50
    except Exception:
        cmf_score = 50
    scores.append(("volume_flow", cmf_score, 0.35))
    
    # 3. Point of Control (POC) Proxy
    # Find the price level with max volume in the last 60 days
    poc_score = 50
    try:
        lookback = SMART_MONEY.get("poc_lookback", 60)
        recent_df = df.tail(lookback)
        if len(recent_df) >= 20:
            # Create price bins
            min_p = recent_df["Low"].min()
            max_p = recent_df["High"].max()
            bins = np.linspace(min_p, max_p, 20)
            
            # Simple volume profile: assign typical price to bins
            recent_df["Typical"] = (recent_df["High"] + recent_df["Low"] + recent_df["Close"]) / 3
            recent_df["Bin"] = pd.cut(recent_df["Typical"], bins)
            
            vol_profile = recent_df.groupby("Bin", observed=False)["Volume"].sum()
            poc_bin = vol_profile.idxmax()
            poc_price = poc_bin.mid
            
            if pd.notna(poc_price) and poc_price > 0:
                dist_to_poc = (close_p - poc_price) / poc_price
                
                # If price is slightly above POC -> great (support). If way above -> overextended. 
                # If below POC -> POC is resistance.
                if dist_to_poc > 0.10:
                    poc_score = 70  # Overextended but bullish
                elif dist_to_poc > 0:
                    poc_score = 90  # Bullish, POC acting as strong support
                elif dist_to_poc > -0.05:
                    poc_score = 40  # Just below POC
                else:
                    poc_score = 20  # Rejected from POC
                    
                details["poc_price"] = poc_price
                details["poc_status"] = "Above POC (Support)" if dist_to_poc > 0 else "Below POC (Resistance)"
                
                # Calculate Value Area (VAH/VAL) - area with 70% volume
                va_pct = SMART_MONEY.get("value_area_pct", 0.70)
                target_vol = vol_profile.sum() * va_pct
                
                # Sort bins by distance to POC and expand
                sorted_bins = vol_profile.index.sort_values()
                poc_idx = list(sorted_bins).index(poc_bin)
                
                # Expand from POC until we reach 70% volume
                current_vol = vol_profile[poc_bin]
                low_idx = poc_idx
                high_idx = poc_idx
                
                while current_vol < target_vol:
                    can_go_lower = low_idx > 0
                    can_go_higher = high_idx < len(sorted_bins) - 1
                    
                    if not can_go_lower and not can_go_higher:
                        break
                    
                    # Check which side adds more volume
                    vol_lower = vol_profile.iloc[low_idx - 1] if can_go_lower else 0
                    vol_higher = vol_profile.iloc[high_idx + 1] if can_go_higher else 0
                    
                    if vol_lower >= vol_higher and can_go_lower:
                        low_idx -= 1
                        current_vol += vol_lower
                    elif can_go_higher:
                        high_idx += 1
                        current_vol += vol_higher
                    else:
                        break
                
                details["vah"] = sorted_bins[high_idx].right
                details["val"] = sorted_bins[low_idx].left
                details["in_value_area"] = details["val"] <= close_p <= details["vah"]
    except Exception as e:
        print(f"POC Error: {e}")
        pass
    scores.append(("poc_profile", poc_score, 0.25))
    
    total = sum(s * w for _, s, w in scores)
    return {
        "score": round(clamp(total), 1),
        "components": {n: round(s, 1) for n, s, _ in scores},
        "details": details,
    }
