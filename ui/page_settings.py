"""
IDX-Ray — Settings Page
Configure scoring weights, language, and cache management.
"""
import streamlit as st
from config import SCORING_WEIGHTS
from scrapers.cache_manager import clear_cache, cache_stats
from utils.helpers import t
from ui.components import render_section_header


def render_settings(lang: str = "id"):
    """Render the settings page."""

    # ── Language ──
    render_section_header(f"🌐 {t('language', lang)}")
    new_lang = st.selectbox(
        t("language", lang),
        options=["id", "en"],
        format_func=lambda x: "🇮🇩 Bahasa Indonesia" if x == "id" else "🇬🇧 English",
        index=0 if lang == "id" else 1,
        key="setting_lang",
    )
    if new_lang != lang:
        st.session_state["lang"] = new_lang
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Scoring Weights ──
    render_section_header(f"⚖️ {t('weight_settings', lang)}")

    st.markdown("""
    <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.06);
                border-radius:12px;padding:16px;margin-bottom:16px;">
        <p style="color:rgba(255,255,255,0.6);font-size:13px;margin:0;">
            Atur bobot masing-masing dimensi scoring. Total otomatis dinormalisasi ke 100%.
            Geser slider ke 0 untuk menonaktifkan dimensi tertentu.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Get current weights from session state or defaults
    current = st.session_state.get("weights", SCORING_WEIGHTS.copy())

    w_tech = st.slider(
        f"📈 {t('technical', lang)}",
        0.0, 1.0, current.get("technical", 0.25), 0.05,
        key="w_tech",
    )
    w_fund = st.slider(
        f"📊 {t('fundamental', lang)}",
        0.0, 1.0, current.get("fundamental", 0.25), 0.05,
        key="w_fund",
    )

    w_sm = st.slider(
        f"🐳 {t('smart_money', lang)}",
        0.0, 1.0, current.get("smart_money", 0.25), 0.05,
        key="w_sm",
    )
    w_foreign = st.slider(
        f"🌍 {t('foreign_flow', lang)}",
        0.0, 1.0, current.get("foreign_flow", 0.25), 0.05,
        key="w_foreign",
    )

    total_w = w_tech + w_fund + w_sm + w_foreign
    if total_w > 0:
        norm = {
            "technical": round(w_tech / total_w, 3),
            "fundamental": round(w_fund / total_w, 3),
            "smart_money": round(w_sm / total_w, 3),
            "foreign_flow": round(w_foreign / total_w, 3),
        }
    else:
        norm = SCORING_WEIGHTS.copy()

    # Show normalized weights
    st.markdown("**Normalized Weights:**")
    cols = st.columns(4)
    labels = [t("technical", lang), t("fundamental", lang), t("smart_money", lang), t("foreign_flow", lang)]
    keys = ["technical", "fundamental", "smart_money", "foreign_flow"]
    colors = ["#00d4aa", "#4ecdc4", "#ffc048", "#ff8c42"]
    for i, (label, key, color) in enumerate(zip(labels, keys, colors)):
        with cols[i]:
            pct = norm[key] * 100
            st.markdown(f"""
            <div style="text-align:center;padding:12px;border-radius:10px;
                        background:{color}15;border:1px solid {color}33;">
                <div style="font-size:22px;font-weight:800;color:{color};">{pct:.0f}%</div>
                <div style="font-size:11px;color:rgba(255,255,255,0.5);margin-top:4px;">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    if st.button("💾 Save Weights", use_container_width=True):
        st.session_state["weights"] = norm
        st.session_state["force_recalc"] = True
        st.success("✅ Weights saved! Scores will be recalculated.")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Cache Management ──
    render_section_header(f"🗄️ {t('cache_management', lang)}")

    stats = cache_stats()
    c1, c2 = st.columns(2)
    with c1:
        st.metric("Cache Files", stats["files"])
    with c2:
        st.metric("Cache Size", f"{stats['size_mb']} MB")

    if st.button(t("clear_cache", lang), use_container_width=True):
        count = clear_cache()
        st.session_state["force_refresh"] = True
        st.success(f"✅ Cleared {count} cache files!")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── About ──
    render_section_header("ℹ️ About")
    st.markdown("""
    <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.06);
                border-radius:12px;padding:20px;">
        <h3 style="margin:0 0 8px;color:#00d4aa;">🛰️ IDX-Ray v1.0</h3>
        <p style="color:rgba(255,255,255,0.6);font-size:13px;line-height:1.6;margin:0;">
            Radar cerdas untuk mendeteksi peluang saham terbaik di Bursa Efek Indonesia.
            Menggabungkan analisis teknikal, fundamental, smart money flow, dan foreign flow
            dalam satu platform dengan sistem scoring terintegrasi 0-100.
        </p>
        <br>
        <p style="color:rgba(255,255,255,0.35);font-size:11px;margin:0;">
            Data: yfinance • pandas-ta • IDX<br>
            Disclaimer: Aplikasi ini untuk edukasi dan riset. Bukan rekomendasi investasi.
        </p>
    </div>
    """, unsafe_allow_html=True)

    return norm
