"""
IDX-Ray — Utility Helpers
"""
import math


# ─── Translations ────────────────────────────
TRANSLATIONS = {
    "id": {
        "app_title": "🛰️ IDX-Ray",
        "app_tagline": "Asisten Pintar Saham IDX",
        "nav_dashboard": "📊 Kondisi Pasar",
        "nav_screener": "🔍 Cari Peluang",
        "nav_detail": "📈 Bedah Saham",
        "nav_settings": "⚙️ Pengaturan",
        "total_score": "Skor Akhir",
        "technical": "Tren Harga (Teknikal)",
        "fundamental": "Kesehatan Keuangan",
        "foreign_flow": "Minat Asing",
        "sector": "Sektor Bisnis",
        "price": "Harga",
        "change": "Naik/Turun",
        "volume": "Keramaian (Volume)",
        "grade": "Peringkat",
        "market_cap": "Ukuran Perusahaan",
        "top_stocks": "🏆 Saham Paling Menarik Saat Ini",
        "market_overview": "📊 Kondisi IHSG Hari Ini",
        "score_distribution": "📈 Sebaran Kualitas Saham",
        "sector_heatmap": "🔥 Sektor Paling Kuat",
        "filter_sector": "Saring Berdasarkan Sektor",
        "filter_min_score": "Minimal Skor Kelayakan",
        "filter_preset": "Pilihan Cepat",
        "preset_all": "Tampilkan Semua",
        "preset_value": "💎 Saham Murah Berkualitas",
        "preset_technical": "📈 Sedang Tren Naik",
        "preset_foreign": "🌍 Diborong Asing",
        "search_stock": "Ketik nama atau kode saham...",
        "export_csv": "📥 Simpan Data (CSV)",
        "loading": "⏳ Sabar ya, sedang memproses data...",
        "refresh": "🔄 Perbarui Data Sekarang",
        "weight_settings": "Atur Kepentingan Penilaian",
        "cache_management": "Bersihkan Memori",
        "clear_cache": "🗑️ Hapus Memori (Biar Update)",
        "language": "Bahasa Aplikasi",
        "select_stock": "Mau lihat saham apa?",
        "score_breakdown": "Rincian Nilai Saham",
        "technical_chart": "Pergerakan Harga Saham",
        "fundamental_metrics": "Fakta Keuangan (Fundamental)",
        "foreign_activity": "Aktivitas Investor Asing",
        "per": "PER (Harga vs Untung)",
        "pbv": "PBV (Harga vs Aset)",
        "roe": "ROE (Kemampuan Mencetak Uang)",
        "roa": "ROA (Efisiensi Aset)",
        "der": "DER (Beban Utang)",
        "div_yield": "Bagi Untung (Dividen)",
        "eps": "Laba per Lembar (EPS)",
        "no_data": "Maaf, datanya belum tersedia",
        "fetch_progress": "Sedang menganalisa",
        "stocks_analyzed": "saham diproses",
    },
    "en": {
        "app_title": "🛰️ IDX-Ray",
        "app_tagline": "IDX Smart Stock Radar",
        "nav_dashboard": "📊 Dashboard",
        "nav_screener": "🔍 Screener",
        "nav_detail": "📈 Stock Detail",
        "nav_settings": "⚙️ Settings",
        "total_score": "Total Score",
        "technical": "Technical",
        "fundamental": "Fundamental",
        "foreign_flow": "Foreign Flow",
        "sector": "Sector",
        "price": "Price",
        "change": "Change",
        "volume": "Volume",
        "grade": "Grade",
        "market_cap": "Market Cap",
        "top_stocks": "🏆 Top Stocks",
        "market_overview": "📊 Market Overview",
        "score_distribution": "📈 Score Distribution",
        "sector_heatmap": "🔥 Sector Heatmap",
        "filter_sector": "Filter by Sector",
        "filter_min_score": "Minimum Score",
        "filter_preset": "Filter Presets",
        "preset_all": "All Stocks",
        "preset_value": "💎 Value Picks",
        "preset_technical": "📈 Technical Breakout",
        "preset_foreign": "🌍 Foreign Favorites",
        "search_stock": "Search stocks...",
        "export_csv": "📥 Export CSV",
        "loading": "⏳ Loading data...",
        "refresh": "🔄 Refresh Data",
        "weight_settings": "Scoring Weight Settings",
        "cache_management": "Cache Management",
        "clear_cache": "🗑️ Clear Cache",
        "language": "Language",
        "select_stock": "Select Stock",
        "score_breakdown": "Score Breakdown",
        "technical_chart": "Technical Chart",
        "fundamental_metrics": "Fundamental Metrics",
        "foreign_activity": "Foreign Activity",
        "per": "PER",
        "pbv": "PBV",
        "roe": "ROE",
        "roa": "ROA",
        "der": "DER",
        "div_yield": "Div. Yield",
        "eps": "EPS",
        "no_data": "Data not available",
        "fetch_progress": "Fetching data",
        "stocks_analyzed": "stocks analyzed",
    },
}


def t(key: str, lang: str = "id") -> str:
    """Get translation string."""
    return TRANSLATIONS.get(lang, TRANSLATIONS["id"]).get(key, key)


# ─── Number Formatting ───────────────────────
def fmt_number(value, decimals=2):
    """Format number with thousand separators."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "N/A"
    if abs(value) >= 1_000_000_000_000:
        return f"{value / 1_000_000_000_000:.{decimals}f}T"
    if abs(value) >= 1_000_000_000:
        return f"{value / 1_000_000_000:.{decimals}f}B"
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.{decimals}f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.{decimals}f}K"
    return f"{value:,.{decimals}f}"


def fmt_rupiah(value):
    """Format as Indonesian Rupiah."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "N/A"
    return f"Rp {value:,.0f}"


def fmt_percent(value, decimals=2):
    """Format as percentage."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "N/A"
    return f"{value * 100:.{decimals}f}%"


def fmt_change(value, decimals=2):
    """Format change with + / - sign and color hint."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "N/A", "gray"
    prefix = "+" if value >= 0 else ""
    color = "green" if value >= 0 else "red"
    return f"{prefix}{value * 100:.{decimals}f}%", color


# ─── Math Helpers ────────────────────────────
def safe_div(a, b, default=0):
    """Safe division."""
    try:
        if b is None or b == 0:
            return default
        return a / b
    except (TypeError, ZeroDivisionError):
        return default


def clamp(value, min_val=0, max_val=100):
    """Clamp value between min and max."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return min_val
    return max(min_val, min(max_val, value))


def normalize_score(value, min_val, max_val, invert=False):
    """Normalize a value to 0-100 range. If invert, lower raw = higher score."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return 50  # neutral
    if max_val == min_val:
        return 50
    score = (value - min_val) / (max_val - min_val) * 100
    if invert:
        score = 100 - score
    return clamp(score)


# ─── Color Helpers ───────────────────────────
def score_color(score):
    """Return hex color for a score 0-100 (red → yellow → green)."""
    score = clamp(score)
    if score >= 70:
        return "#00d4aa"  # green
    elif score >= 50:
        return "#ffc048"  # yellow/amber
    elif score >= 30:
        return "#ff8c42"  # orange
    else:
        return "#ff4757"  # red


def grade_from_score(score):
    """Return letter grade from score."""
    score = clamp(score)
    if score >= 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B+"
    elif score >= 60:
        return "B"
    elif score >= 50:
        return "C+"
    elif score >= 40:
        return "C"
    else:
        return "D"
