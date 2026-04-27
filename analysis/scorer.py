"""
IDX-Ray — Combined Scorer
Merges 3 dimension scores into a single 0-100 total score per stock.
"""
import pandas as pd
from config import SCORING_WEIGHTS
from utils.helpers import clamp, grade_from_score


def calculate_total_score(
    technical_result: dict,
    fundamental_result: dict,
    foreign_result: dict,
    weights: dict = None,
) -> dict:
    """
    Combine 3 dimension scores into total score.
    Each *_result is a dict with at least {"score": float}.
    """
    w = weights or SCORING_WEIGHTS
    # Normalize weights to sum to 1
    total_w = sum(w.values())
    if total_w == 0:
        total_w = 1
    w = {k: v / total_w for k, v in w.items()}

    tech_s = technical_result.get("score", 50)
    fund_s = fundamental_result.get("score", 50)
    fore_s = foreign_result.get("score", 50)

    total = (
        w.get("technical", 0.35) * tech_s
        + w.get("fundamental", 0.35) * fund_s
        + w.get("foreign_flow", 0.30) * fore_s
    )
    total = round(clamp(total), 1)

    return {
        "total_score": total,
        "grade": grade_from_score(total),
        "technical_score": round(tech_s, 1),
        "fundamental_score": round(fund_s, 1),
        "foreign_score": round(fore_s, 1),
        "weights": w,
    }


def build_screener_dataframe(stock_scores: list) -> pd.DataFrame:
    """
    Convert list of stock score dicts into a sorted DataFrame for the screener.
    Each dict should have: ticker, name, sector, total_score, grade, 
    technical_score, fundamental_score, foreign_score, price, change
    """
    if not stock_scores:
        return pd.DataFrame()

    df = pd.DataFrame(stock_scores)
    df = df.sort_values("total_score", ascending=False).reset_index(drop=True)
    df.index = df.index + 1  # 1-based rank
    df.index.name = "Rank"
    return df
