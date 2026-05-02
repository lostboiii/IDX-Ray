"""
IDX-Ray — Fundamental Analysis
Scores fundamental metrics (PER, PBV, ROE, etc.) on a 0-100 scale.
"""
import math
from config import FUNDAMENTAL
from utils.helpers import clamp, normalize_score


def score_fundamental(data: dict) -> dict:
    """
    Calculate fundamental score (0-100) from yfinance info dict.
    Returns dict with total score and component scores.
    """
    if not data:
        return {"score": 50, "components": {}, "metrics": {}, "signals": [], "verdict": "No data"}

    scores = []
    metrics = {}
    signals = []
    F = FUNDAMENTAL

    # ── 1. PER Score (lower is better for value) ──
    per = data.get("per")
    per_score = 50
    if per is not None and not (isinstance(per, float) and math.isnan(per)):
        if per < 0:
            per_score = 10  # negative earnings
        elif per <= F["per_excellent"]:
            per_score = 95
        elif per <= F["per_good"]:
            per_score = 80
        elif per <= F["per_fair"]:
            per_score = 60
        elif per <= F["per_max"]:
            per_score = 35
        else:
            per_score = 15
        metrics["PER"] = round(per, 2)
        if per_score >= 80: signals.append(("💎", f"PER Rendah ({per:.1f}x) - Valuasi Murah"))
        elif per_score <= 30: signals.append(("⚠️", f"PER Tinggi ({per:.1f}x) - Valuasi Premium"))
    scores.append(("per", per_score, 0.20))

    # ── 2. PBV Score (lower is better) ──
    pbv = data.get("pbv")
    pbv_score = 50
    if pbv is not None and not (isinstance(pbv, float) and math.isnan(pbv)):
        if pbv < 0:
            pbv_score = 10
        elif pbv <= F["pbv_excellent"]:
            pbv_score = 95
        elif pbv <= F["pbv_good"]:
            pbv_score = 80
        elif pbv <= F["pbv_fair"]:
            pbv_score = 55
        elif pbv <= F["pbv_max"]:
            pbv_score = 30
        else:
            pbv_score = 15
        metrics["PBV"] = round(pbv, 2)
        if pbv_score >= 80: signals.append(("📚", f"PBV Rendah ({pbv:.1f}x) - Dibawah Nilai Buku"))
        elif pbv_score <= 30: signals.append(("⚠️", f"PBV Tinggi ({pbv:.1f}x) - Harga Premium"))
    scores.append(("pbv", pbv_score, 0.20))

    # ── 3. ROE Score (higher is better) ──
    roe = data.get("roe")
    roe_score = 50
    if roe is not None and not (isinstance(roe, float) and math.isnan(roe)):
        if roe >= F["roe_excellent"]:
            roe_score = 95
        elif roe >= F["roe_good"]:
            roe_score = 80
        elif roe >= F["roe_fair"]:
            roe_score = 60
        elif roe >= F["roe_min"]:
            roe_score = 40
        else:
            roe_score = 15
        metrics["ROE"] = f"{roe * 100:.1f}%"
        if roe_score >= 80: signals.append(("📈", f"ROE Tinggi ({roe*100:.1f}%) - Sangat Efisien"))
        elif roe_score <= 40: signals.append(("📉", f"ROE Rendah ({roe*100:.1f}%) - Kurang Efisien"))
    scores.append(("roe", roe_score, 0.25))

    # ── 4. DER Score (lower is better) ──
    der = data.get("der")
    der_score = 50
    if der is not None and not (isinstance(der, float) and math.isnan(der)):
        if der <= F["der_excellent"]:
            der_score = 95
        elif der <= F["der_good"]:
            der_score = 75
        elif der <= F["der_fair"]:
            der_score = 50
        elif der <= F["der_max"]:
            der_score = 30
        else:
            der_score = 10
        metrics["DER"] = round(der, 2)
        if der_score >= 80: signals.append(("🛡️", f"Hutang Rendah (DER {der:.2f}) - Struktur Modal Kuat"))
        elif der_score <= 30: signals.append(("☢️", f"Hutang Tinggi (DER {der:.2f}) - Resiko Solvabilitas"))
    scores.append(("der", der_score, 0.15))

    # ── 5. ROA Score (higher is better) ──
    roa = data.get("roa")
    roa_score = 50
    if roa is not None and not (isinstance(roa, float) and math.isnan(roa)):
        if roa >= F["roa_excellent"]:
            roa_score = 95
        elif roa >= F["roa_good"]:
            roa_score = 75
        elif roa >= F["roa_fair"]:
            roa_score = 50
        else:
            roa_score = 25
        metrics["ROA"] = f"{roa * 100:.1f}%"
    scores.append(("roa", roa_score, 0.10))

    # ── 6. Dividend Yield (bonus) ──
    divy = data.get("div_yield")
    divy_score = 40  # no dividend = not great but not terrible
    if divy is not None and not (isinstance(divy, float) and math.isnan(divy)):
        if divy >= F["divy_excellent"]:
            divy_score = 95
        elif divy >= F["divy_good"]:
            divy_score = 80
        elif divy >= F["divy_fair"]:
            divy_score = 60
        else:
            divy_score = 35
        metrics["Div Yield"] = f"{divy * 100:.2f}%"
    scores.append(("div_yield", divy_score, 0.10))

    # ── Other metrics (not scored but displayed) ──
    eps = data.get("eps")
    if eps is not None and not (isinstance(eps, float) and math.isnan(eps)):
        metrics["EPS"] = round(eps, 2)

    mcap = data.get("market_cap")
    if mcap is not None:
        if mcap >= 1e12:
            metrics["Market Cap"] = f"Rp {mcap / 1e12:.1f}T"
        elif mcap >= 1e9:
            metrics["Market Cap"] = f"Rp {mcap / 1e9:.1f}B"
        else:
            metrics["Market Cap"] = f"Rp {mcap / 1e6:.0f}M"

    pm = data.get("profit_margin")
    if pm is not None and not (isinstance(pm, float) and math.isnan(pm)):
        metrics["Profit Margin"] = f"{pm * 100:.1f}%"

    # ── Graham Number (Fair Value) ──
    try:
        eps = data.get("eps")
        price = data.get("price")
        pbv = data.get("pbv")
        if eps and price and pbv and pbv > 0 and eps > 0:
            bvps = price / pbv
            # Graham formula: sqrt(22.5 * eps * bvps)
            graham = (22.5 * eps * bvps) ** 0.5
            metrics["graham_number"] = graham
            metrics["upside"] = (graham - price) / price if price > 0 else 0
    except:
        pass

    # ── Verdict ──
    if total >= 80: verdict = "Undervalued / Quality"
    elif total >= 60: verdict = "Fair Value / Healthy"
    elif total >= 40: verdict = "Speculative / Average"
    else: verdict = "Overvalued / Weak"

    return {
        "score": round(clamp(total), 1),
        "components": {name: round(s, 1) for name, s, _ in scores},
        "metrics": metrics,
        "signals": signals,
        "verdict": verdict
    }
