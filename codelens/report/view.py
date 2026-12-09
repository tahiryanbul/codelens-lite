"""UC-03/04 Streamlit rapor ekranı. Hesap yapmaz; analysis/ ve tables.py çıktısını gösterir."""

from __future__ import annotations

import streamlit as st

from codelens.analysis.complexity import module_metrics
from codelens.analysis.score import REASON_THRESHOLD, score_reasons
from codelens.models import AnalysisResult, SourceFile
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


def _render_warnings(result: AnalysisResult) -> None:
    if result.warnings:
        with st.expander(f"{len(result.warnings)} dosya analiz dışında kaldı"):
            for warning in result.warnings:
                st.write(f"- {warning}")


def _render_module_metrics(result: AnalysisResult, sources: list[SourceFile]) -> None:
    modules = module_metrics(sources, result.functions)
    if modules:
        st.caption("Dosya düzeyi metrikler (MI: Radon maintainability index, 0–100)")
        st.dataframe(module_table(modules), hide_index=True, use_container_width=True)


def render_complexity(result: AnalysisResult, sources: list[SourceFile]) -> None:
    """UC-03: CC tablosu, filtre, vurgulama ve rank grafiği."""
    _render_warnings(result)
    table = complexity_table(result.functions)
    if table.empty:
        st.info(NO_FUNCTIONS_MESSAGE)
        _render_module_metrics(result, sources)
        return

    complex_count = int(table["Karmaşık"].sum())
    col1, col2 = st.columns(2)
    col1.metric("Fonksiyon / metot", len(table))
    col2.metric("CC > 10", complex_count)

    files = [ALL_FILES, *sorted(table["Dosya"].unique())]
    selected = st.selectbox("Dosyaya göre filtrele", files, key="cc_file_filter")
    shown = filter_by_file(table, selected)
    st.dataframe(
        shown.style.apply(highlight_complex, axis=1),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(
        "CC > 10 olan fonksiyonlar kırmızı ile vurgulanır. Tablo CC'ye göre azalan sıradadır."
    )
    st.altair_chart(rank_chart(rank_counts(shown)), use_container_width=True)
    with st.expander("Dosya düzeyi metrikler"):
        _render_module_metrics(result, sources)


def _render_score(result: AnalysisResult) -> None:
    breakdown = result.score
    st.metric("Kalite skoru", f"{breakdown.score} / 100")
    st.progress(breakdown.score / 100)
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
    _render_score(result)
    st.divider()
    if not result.findings:
        st.success(NO_FINDINGS_MESSAGE)
        return
    st.dataframe(findings_table(result.findings), hide_index=True, use_container_width=True)
    st.altair_chart(severity_chart(severity_counts(result.findings)), use_container_width=True)


def render_report(result: AnalysisResult, sources: list[SourceFile]) -> None:
    """Analiz sonucunu iki sekmede gösterir."""
    tab_cc, tab_sec = st.tabs(["Karmaşıklık (UC-03)", "Güvenlik ve skor (UC-04)"])
    with tab_cc:
        render_complexity(result, sources)
    with tab_sec:
        render_security(result)
