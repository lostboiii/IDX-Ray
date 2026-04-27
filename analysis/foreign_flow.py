"""
IDX-Ray — Foreign Flow Analysis
Analyzes foreign investor buy/sell patterns.
"""
import pandas as pd
from config import FOREIGN_FLOW
from utils.helpers import clamp


def score_foreign_flow(df: pd.DataFrame) -> dict:
    """Calculate foreign flow score (0-100) from foreign flow DataFrame."""
    if df is None or df.empty:
        return {"score": 50, "components": {}, "details": {}}

    scores = []
    details = {}
    FF = FOREIGN_FLOW
    df_sorted = df.sort_values("date", ascending=True).copy()

    # 1. Short-term trend (5 days)
    short_score = 50
    try:
        recent = df_sorted.tail(FF["trend_short"])
        if len(recent) > 0:
            net_buy_days = (recent["foreign_net"] > 0).sum()
            ratio = net_buy_days / len(recent)
            short_score = ratio * 100
            total_net = recent["foreign_net"].sum()
            details["short_net"] = int(total_net)
            details["short_buy_days"] = f"{net_buy_days}/{len(recent)}"
    except Exception:
        pass
    scores.append(("short_trend", short_score, 0.35))

    # 2. Medium-term trend (20 days)
    med_score = 50
    try:
        recent = df_sorted.tail(FF["trend_medium"])
        if len(recent) > 0:
            net_buy_days = (recent["foreign_net"] > 0).sum()
            ratio = net_buy_days / len(recent)
            med_score = ratio * 100
            total_net = recent["foreign_net"].sum()
            details["medium_net"] = int(total_net)
            details["medium_buy_days"] = f"{net_buy_days}/{len(recent)}"
    except Exception:
        pass
    scores.append(("medium_trend", med_score, 0.30))

    # 3. Foreign participation level
    part_score = 50
    try:
        avg_pct = df_sorted["foreign_pct"].mean()
        if avg_pct > 0.4:
            part_score = 85
        elif avg_pct > 0.3:
            part_score = 70
        elif avg_pct > 0.2:
            part_score = 55
        else:
            part_score = 35
        details["avg_foreign_pct"] = f"{avg_pct * 100:.1f}%"
    except Exception:
        pass
    scores.append(("participation", part_score, 0.15))

    # 4. Flow momentum (acceleration)
    mom_score = 50
    try:
        if len(df_sorted) >= 10:
            recent_5 = df_sorted.tail(5)["foreign_net"].mean()
            prev_5 = df_sorted.tail(10).head(5)["foreign_net"].mean()
            if prev_5 != 0:
                accel = recent_5 / abs(prev_5)
                if accel > 1.5:
                    mom_score = 90
                elif accel > 1.0:
                    mom_score = 70
                elif accel > 0.5:
                    mom_score = 50
                else:
                    mom_score = 30
            elif recent_5 > 0:
                mom_score = 70
            details["flow_momentum"] = "Accelerating" if recent_5 > prev_5 else "Decelerating"
    except Exception:
        pass
    scores.append(("momentum", mom_score, 0.20))

    total = sum(s * w for _, s, w in scores)
    return {
        "score": round(clamp(total), 1),
        "components": {n: round(s, 1) for n, s, _ in scores},
        "details": details,
    }
