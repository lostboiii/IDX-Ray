"""
MiroFish Simulation Module
Inspired by multi-agent social simulation for market sentiment.
"""
import random

def get_mirofish_simulation(ticker: str, metrics: dict, lang: str = "id"):
    """
    Simulates a multi-agent discussion about a stock.
    metrics: {
        'technical': score,
        'fundamental': score,
        'smart_money': score,
        'foreign_flow': score,
        'price': val,
        'upside': val,
        'relative_strength': val,
        'cmf': val,
        'trend': 'Bullish'/'Bearish'
    }
    """
    
    # 1. Define Agent Personas
    agents = [
        {
            "name": "Aris (Value Detective)",
            "avatar": "🕵️‍♂️",
            "personality": "Conservative, focuses on fair value and safety margin.",
            "color": "#4ecdc4"
        },
        {
            "name": "Budi (Momentum Rider)",
            "avatar": "🏎️",
            "personality": "Aggressive, follows the trend and Relative Strength.",
            "color": "#ffc048"
        },
        {
            "name": "Citra (Risk Guardian)",
            "avatar": "🛡️",
            "personality": "Prudent, focuses on volatility and exit plans.",
            "color": "#ff4757"
        },
        {
            "name": "Deni (Flow Tracker)",
            "avatar": "🌊",
            "personality": "Data-driven, follows the Big Money and Foreigners.",
            "color": "#00d4aa"
        }
    ]

    # 2. Generate Logic-based Comments
    comments = []
    
    # Aris Comment
    upside = metrics.get('upside', 0)
    fund_score = metrics.get('fundamental', 50)
    if upside > 0.2 and fund_score > 70:
        msg = f"Valuasi {ticker} sangat menarik. Upside ke Graham Number cukup lebar ({upside*100:.1f}%). Secara fundamental ini solid."
    elif upside < 0:
        msg = f"Hati-hati, harga {ticker} sudah di atas fair value. Margin of safety tipis sekali."
    else:
        msg = f"Fundamental {ticker} cukup oke, tapi belum ada diskon harga yang signifikan untuk masuk sekarang."
    comments.append({"agent": agents[0], "text": msg})

    # Budi Comment
    rs = metrics.get('relative_strength', 0)
    trend = metrics.get('trend', 'Neutral')
    if rs > 0.05 and trend == 'Bullish':
        msg = f"Momentumnya kencang! RS {rs*100:+.1f}% vs IHSG. Saya lebih suka follow the trend di sini."
    elif trend == 'Bearish':
        msg = f"Tren masih bearish. Belum ada tanda-tanda reversal yang kuat di {ticker}. Saya skip dulu."
    else:
        msg = f"Pergerakan {ticker} masih sideway. Menunggu breakout untuk konfirmasi momentum."
    comments.append({"agent": agents[1], "text": msg})

    # Citra Comment
    tech_score = metrics.get('technical', 50)
    if tech_score > 75:
        msg = "Chart-nya bersih, tapi jangan lupa pasang Stop Loss ketat di area support. Risk-reward ratio masih masuk akal."
    elif tech_score < 40:
        msg = "Volatilitas tinggi dan sinyal teknikal lemah. Resiko drawdown cukup besar, sebaiknya wait and see."
    else:
        msg = "Posisi nanggung. Perhatikan level support kunci sebelum entry agar resiko terukur."
    comments.append({"agent": agents[2], "text": msg})

    # Deni Comment
    sm_score = metrics.get('smart_money', 50)
    cmf = metrics.get('cmf', 0)
    if sm_score > 70 or cmf > 0.1:
        msg = f"Ada akumulasi halus di {ticker}. CMF positif ({cmf:.3f}). Sepertinya 'Smart Money' mulai cicil masuk."
    elif sm_score < 40 or cmf < -0.1:
        msg = f"Terdeteksi distribusi masif. Foreign net sell terus. Sebaiknya jangan melawan arus uang besar."
    else:
        msg = "Aktivitas bandarmologi netral. Belum ada akumulasi yang mencolok dari broker besar."
    comments.append({"agent": agents[3], "text": msg})

    # 3. Final Consensus
    avg_score = (fund_score + tech_score + metrics.get('smart_money', 50) + metrics.get('foreign_flow', 50)) / 4
    if avg_score >= 80:
        consensus = "STRONG CONVICTION (BULLISH)"
        consensus_color = "#00d4aa"
    elif avg_score >= 60:
        consensus = "CAUTIOUS OPTIMISM (ACCUMULATE)"
        consensus_color = "#ffc048"
    elif avg_score >= 40:
        consensus = "NEUTRAL (WAIT & SEE)"
        consensus_color = "#888"
    else:
        consensus = "HIGH RISK (BEARISH/AVOID)"
        consensus_color = "#ff4757"

    return {
        "comments": comments,
        "consensus": consensus,
        "consensus_color": consensus_color,
        "sentiment_score": avg_score
    }
