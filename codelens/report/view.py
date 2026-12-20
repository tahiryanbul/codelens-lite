"""UC-03/04 Streamlit rapor ekranı. Hesap yapmaz; analysis/ ve tables.py çıktısını gösterir."""

from __future__ import annotations

from html import escape

import streamlit as st

from codelens.analysis.complexity import module_metrics
from codelens.analysis.score import REASON_THRESHOLD, score_reasons
from codelens.models import AnalysisResult, SourceFile
from codelens.report import html
from codelens.report.charts import rank_chart, severity_chart
from codelens.report.html import SCORE_BANDS, score_band  # noqa: F401 (geriye uyumluluk)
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

COMPLEXITY_COLUMNS = {
    "Dosya": st.column_config.TextColumn("Dosya"),
    "Fonksiyon": st.column_config.TextColumn("Fonksiyon", width="medium"),
    "Satır": st.column_config.NumberColumn("Satır", format="%d", width="small"),
    "CC": st.column_config.NumberColumn("CC", format="%d", width="small"),
    "Rank": st.column_config.TextColumn("Rank", width="small"),
    "Karmaşık": st.column_config.CheckboxColumn("CC > 10", width="small"),
}


def _kpi(key: str, label: str, value: object) -> None:
    with st.container(key=f"cl-card-{key}"):
        st.metric(label, value)


def _render_summary(result: AnalysisResult) -> None:
    """Skor halkası ve dört özet kartı: fonksiyon, CC > 10, en yüksek CC, bulgu."""
    complex_count = sum(1 for f in result.functions if f.is_complex)
    highest = max((f.complexity for f in result.functions), default=0)
    left, right = st.columns([2, 3], gap="medium")
    with left, st.container(key="cl-card-score"):
        st.html(html.score_card(result.score))
    with right:
        row1 = st.columns(2, gap="medium")
        row2 = st.columns(2, gap="medium")
        with row1[0]:
            _kpi("kpi-functions", "Fonksiyon / metot", len(result.functions))
        with row1[1]:
            warn = "warn" if complex_count else "kpi-complex"
            _kpi(warn, "CC > 10", f"{complex_count} / {len(result.functions)}")
        with row2[0]:
            _kpi("kpi-highest", "En yüksek CC", highest)
        with row2[1]:
            _kpi("kpi-findings", "Güvenlik bulgusu", len(result.findings))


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


def _advice(result: AnalysisResult) -> str:
    count = sum(1 for f in result.functions if f.is_complex)
    if not count:
        return '<div class="cl-advice">Tüm fonksiyonlar CC ≤ 10 eşiğinin altında.</div>'
    gain = html.format_penalty(result.score.cc_penalty)
    return (
        f'<div class="cl-advice"><b>Öneri:</b> {count} fonksiyon eşiği aşıyor. '
        f"Bunlar CC ≤ 10'a indirilirse skor {gain} puan artar.</div>"
    )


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
        st.html(html.function_table(shown, show_file=table["Dosya"].nunique() > 1))
        st.caption("CC > 10 olan fonksiyonlar kırmızıdır. Liste CC'ye göre azalan sıradadır.")
    with right:
        st.markdown("**Rank dağılımı**")
        st.altair_chart(rank_chart(rank_counts(shown)), width="stretch")
        st.html(_advice(result))
    with st.expander("Ham veri tablosu (sıralanabilir)"):
        st.dataframe(
            shown.style.apply(highlight_complex, axis=1),
            hide_index=True,
            width="stretch",
            column_config=COMPLEXITY_COLUMNS,
        )
    with st.expander("Dosya düzeyi metrikler"):
        _render_module_metrics(result, sources)


def _render_score_details(result: AnalysisResult) -> None:
    breakdown = result.score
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
    """UC-04: bulgu kartları, severity grafiği ve skorun açıklaması."""
    if not result.findings:
        st.success(NO_FINDINGS_MESSAGE)
        _render_score_details(result)
        return
    st.html(html.severity_pills(result.findings))
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.html(html.finding_cards(result.findings))
    with right:
        st.markdown("**Severity dağılımı**")
        st.altair_chart(severity_chart(severity_counts(result.findings)), width="stretch")
        _render_score_details(result)
    with st.expander("Ham veri tablosu (sıralanabilir)"):
        st.dataframe(findings_table(result.findings), hide_index=True, width="stretch")


def render_report(result: AnalysisResult, sources: list[SourceFile]) -> None:
    """Analiz sonucunu özet kartları ve iki sekmeyle gösterir."""
    st.subheader("Analiz raporu")
    st.html(f'<div class="cl-mono cl-project">{escape(result.project_name)}</div>')
    _render_summary(result)
    finding_count = len(result.findings)
    with st.container(key="cl-card-report"):
        tab_cc, tab_sec = st.tabs(
            ["Karmaşıklık (UC-03)", f"Güvenlik ve skor (UC-04) · {finding_count}"]
        )
        with tab_cc:
            render_complexity(result, sources)
        with tab_sec:
            render_security(result)
