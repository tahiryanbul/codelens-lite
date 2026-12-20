"""UC-03/04 Streamlit rapor ekranı. Hesap yapmaz; analysis/ ve tables.py çıktısını gösterir."""

from __future__ import annotations

import streamlit as st

from codelens.analysis.complexity import module_metrics
from codelens.analysis.score import REASON_THRESHOLD, score_reasons
from codelens.models import AnalysisResult, ScoreBreakdown, SourceFile
from codelens.report.charts import rank_chart, severity_chart
from codelens.report.tables import (
    ALL_FILES,
    complexity_table,
    filter_by_file,
    findings_table,
    highlight_complex,
    module_table,
    rank_counts,
    severity_counts,
)

NO_FUNCTIONS_MESSAGE = (
    "Yüklenen kodda fonksiyon ya da metot bulunamadı; yalnızca dosya düzeyi metrikler gösteriliyor."
)
NO_FINDINGS_MESSAGE = "Güvenlik sorunu bulunamadı."
FORMULA = r"Skor = 100 - \min(50,\ 50 \cdot R_{cc}) - \min(50,\ 20H + 8M + 2L)"

# Skor bandı: (alt sınır, etiket, renk). Yalnızca görünüm içindir, skoru değiştirmez.
SCORE_BANDS = [
    (80, "İyi", "#1E3A6E"),
    (50, "Orta", "#D9580D"),
    (0, "Zayıf", "#B42318"),
]

COMPLEXITY_COLUMNS = {
    "Dosya": st.column_config.TextColumn("Dosya"),
    "Fonksiyon": st.column_config.TextColumn("Fonksiyon", width="medium"),
    "Satır": st.column_config.NumberColumn("Satır", format="%d", width="small"),
    "CC": st.column_config.NumberColumn("CC", format="%d", width="small"),
    "Rank": st.column_config.TextColumn("Rank", width="small"),
    "Karmaşık": st.column_config.CheckboxColumn("CC > 10", width="small"),
}


def score_band(score: int) -> tuple[str, str]:
    """Skorun bandı ve rengi (ör. 68 → ("Orta", turuncu))."""
    for lower, label, color in SCORE_BANDS:
        if score >= lower:
            return label, color
    return SCORE_BANDS[-1][1], SCORE_BANDS[-1][2]


def _render_summary(result: AnalysisResult) -> None:
    """Rapor üstündeki özet kartları: fonksiyon, CC > 10, skor, bulgu."""
    complex_count = sum(1 for f in result.functions if f.is_complex)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Fonksiyon / metot", len(result.functions), border=True)
    col2.metric("CC > 10", complex_count, border=True)
    col3.metric("Kalite skoru", f"{result.score.score} / 100", border=True)
    col4.metric("Güvenlik bulgusu", len(result.findings), border=True)


def _render_warnings(result: AnalysisResult) -> None:
    if result.warnings:
        with st.expander(f"{len(result.warnings)} dosya analiz dışında kaldı"):
            for warning in result.warnings:
                st.write(f"- {warning}")


def _render_module_metrics(result: AnalysisResult, sources: list[SourceFile]) -> None:
    modules = module_metrics(sources, result.functions)
    if modules:
        st.caption("Dosya düzeyi metrikler (MI: Radon maintainability index, 0–100)")
        st.dataframe(module_table(modules), hide_index=True, width="stretch")


def render_complexity(result: AnalysisResult, sources: list[SourceFile]) -> None:
    """UC-03: CC tablosu, filtre, vurgulama ve rank grafiği."""
    _render_warnings(result)
    table = complexity_table(result.functions)
    if table.empty:
        st.info(NO_FUNCTIONS_MESSAGE)
        _render_module_metrics(result, sources)
        return

    files = [ALL_FILES, *sorted(table["Dosya"].unique())]
    selected = st.selectbox("Dosyaya göre filtrele", files, key="cc_file_filter")
    shown = filter_by_file(table, selected)
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.dataframe(
            shown.style.apply(highlight_complex, axis=1),
            hide_index=True,
            width="stretch",
            column_config=COMPLEXITY_COLUMNS,
        )
        st.caption(
            "CC > 10 olan fonksiyonlar turuncu ile vurgulanır. Tablo CC'ye göre azalan sıradadır."
        )
    with right:
        st.markdown("**Rank dağılımı**")
        st.altair_chart(rank_chart(rank_counts(shown)), width="stretch")
    with st.expander("Dosya düzeyi metrikler"):
        _render_module_metrics(result, sources)


def _score_card(breakdown: ScoreBreakdown) -> None:
    """Büyük skor kartı. Metin sabittir; yalnızca sayılar analizden gelir."""
    label, color = score_band(breakdown.score)
    st.markdown(
        f"""
<div style="border:1px solid #E1E6EF;border-radius:12px;padding:18px 20px;background:#F8FAFD">
  <div style="font-size:0.85rem;color:#5B6B86;font-weight:600">KALİTE SKORU</div>
  <div style="display:flex;align-items:baseline;gap:10px;margin-top:4px">
    <span style="font-size:3rem;font-weight:800;color:{color};line-height:1">
      {breakdown.score}</span>
    <span style="font-size:1.1rem;color:#5B6B86">/ 100</span>
    <span style="margin-left:auto;background:{color};color:#FFFFFF;border-radius:999px;
      padding:3px 12px;font-size:0.85rem;font-weight:700">{label}</span>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
    st.progress(breakdown.score / 100)


def _render_score(result: AnalysisResult) -> None:
    breakdown = result.score
    _score_card(breakdown)
    with st.expander("Skor nasıl hesaplandı?"):
        st.latex(FORMULA)
        st.write(
            f"- R_cc = {breakdown.complex_ratio:.2f} → karmaşıklık cezası "
            f"**{breakdown.cc_penalty:.1f}**\n"
            f"- H = {breakdown.high}, M = {breakdown.medium}, L = {breakdown.low} → "
            f"güvenlik cezası **{breakdown.security_penalty:.0f}**\n"
            "- Skor evrensel bir doğru değil; aynı kodun zaman içindeki değişimini "
            "görmek için bir tahmindir."
        )
    reasons = score_reasons(breakdown, result.functions)
    if reasons:
        st.error(f"Skor {REASON_THRESHOLD}'nin altında. Puanı en çok düşüren nedenler:")
        for reason in reasons:
            st.write(f"- {reason}")


def render_security(result: AnalysisResult) -> None:
    """UC-04: kalite skoru, bulgu listesi ve severity grafiği."""
    left, right = st.columns([2, 3], gap="large")
    with left:
        _render_score(result)
    with right:
        if not result.findings:
            st.success(NO_FINDINGS_MESSAGE)
            return
        st.markdown("**Severity dağılımı**")
        st.altair_chart(severity_chart(severity_counts(result.findings)), width="stretch")
    st.dataframe(findings_table(result.findings), hide_index=True, width="stretch")


def render_report(result: AnalysisResult, sources: list[SourceFile]) -> None:
    """Analiz sonucunu özet kartları ve iki sekmeyle gösterir."""
    st.subheader("Analiz raporu")
    _render_summary(result)
    tab_cc, tab_sec = st.tabs(["Karmaşıklık (UC-03)", "Güvenlik ve skor (UC-04)"])
    with tab_cc:
        render_complexity(result, sources)
    with tab_sec:
        render_security(result)
