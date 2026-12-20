"""CodeLens Lite – Streamlit giriş noktası."""

from __future__ import annotations

import streamlit as st

from codelens.ai.ui import render_ai_panel
from codelens.analysis import fingerprint, run_analysis
from codelens.history.ui import (
    render_compare,
    render_history,
    render_save_analysis,
)
from codelens.ingest import load_sources
from codelens.ingest.errors import IngestError, UnsafeArchiveError
from codelens.models import AnalysisResult, SourceFile
from codelens.report.view import render_report

# Yalnızca görünüm: sabit metin ve stil, kullanıcı verisi içermez.
_STYLE = """
<style>
.cl-hero {background: linear-gradient(120deg, #13213D 0%, #1E3A6E 100%); border-radius: 14px;
  padding: 26px 30px 22px 30px; margin: 4px 0 18px 0;}
.cl-title {color: #FFFFFF; font-size: 2.1rem; font-weight: 750; line-height: 1.2;}
.cl-title span {color: #F28A3C;}
.cl-hero p {color: #C9D3E6; font-size: 1rem; margin: 6px 0 14px 0;}
.cl-chip {display: inline-block; background: rgba(242, 138, 60, 0.16); color: #FFD9BD;
  border: 1px solid rgba(242, 138, 60, 0.45); border-radius: 999px; padding: 3px 12px;
  margin: 0 6px 6px 0; font-size: 0.82rem;}
[data-testid="stMetricValue"] {color: #1B2A47; font-weight: 700;}
button[data-baseweb="tab"] p {font-weight: 600;}
</style>
"""

_HERO = """
<div class="cl-hero">
  <div class="cl-title">CodeLens <span>Lite</span></div>
  <p>Python kod kalitesi ve güvenlik analiz aracı. Yüklenen kod hiçbir zaman çalıştırılmaz.</p>
  <span class="cl-chip">Karmaşıklık (Radon)</span>
  <span class="cl-chip">Güvenlik (Bandit)</span>
  <span class="cl-chip">AI sadeleştirme önerisi</span>
  <span class="cl-chip">Geçmiş ve karşılaştırma</span>
</div>
"""


def render_header() -> None:
    """Uygulama başlığı ve ortak stil."""
    st.markdown(_STYLE, unsafe_allow_html=True)
    st.markdown(_HERO, unsafe_allow_html=True)


def _split_sources(
    sources: list[SourceFile],
) -> tuple[list[SourceFile], list[SourceFile]]:
    """Kaynak dosyaları geçerli ve sorunlu olarak ayırır."""
    valid: list[SourceFile] = []
    invalid: list[SourceFile] = []
    for source in sources:
        if source.is_valid:
            valid.append(source)
        else:
            invalid.append(source)
    return valid, invalid


def _format_syntax_issue(source: SourceFile) -> str:
    """Sözdizimi veya okuma sorununu tek satırda, düz metin olarak biçimlendirir.

    Dosya adı kullanıcının kontrolündedir; markdown karakteri eklenmez ve çıktı
    st.text ile gösterilir (aksi halde ``[bağlantı](...)`` gibi adlar yorumlanır).
    """
    if source.syntax_error_line:
        return f"{source.path} → Satır {source.syntax_error_line}: {source.syntax_error}"
    return f"{source.path} → {source.syntax_error}"


def _render_valid_files(valid: list[SourceFile]) -> None:
    """Geçerli dosyaların özetini ve listesini gösterir."""
    total_lines = 0
    for source in valid:
        total_lines += source.line_count
    st.success(f"{len(valid)} geçerli dosya yüklendi (toplam {total_lines} satır).")
    if valid:
        with st.expander("Geçerli dosyalar", expanded=True):
            for source in valid:
                st.text(f"- {source.path} ({source.line_count} satır)")


def _render_invalid_files(invalid: list[SourceFile]) -> None:
    """Sorunlu dosyaları uyarı olarak listeler (UC-02 6a)."""
    if not invalid:
        return
    st.warning(f"{len(invalid)} dosyada sorun var; bu dosyalar analize alınmayacak:")
    for source in invalid:
        st.text(f"- {_format_syntax_issue(source)}")


def render_upload_section() -> None:
    """UC-01 / UC-02: Dosya yükleme ve doğrulama arayüzü."""
    with st.container(border=True):
        uploaded = st.file_uploader(
            "Python dosyası (.py, maks. 1 MB) veya ZIP arşivi (.zip, maks. 20 MB) yükleyin",
            type=["py", "zip"],
        )
    if uploaded is None:
        st.session_state.pop("sources", None)
        st.session_state.pop("project_name", None)
        st.session_state.pop("analysis", None)
        return

    try:
        sources = load_sources(uploaded.name, uploaded.getvalue())
    except (UnsafeArchiveError, IngestError) as exc:
        st.session_state.pop("sources", None)
        st.error(str(exc))
        return

    if not sources:
        st.session_state.pop("sources", None)
        st.warning("Analiz edilecek Python dosyası bulunamadı.")
        return

    st.session_state["sources"] = sources
    st.session_state["project_name"] = uploaded.name

    valid, invalid = _split_sources(sources)
    _render_valid_files(valid)
    _render_invalid_files(invalid)

    render_analysis_section(uploaded.name, sources)


def _is_reusable(result: AnalysisResult | None, project_name: str, current: str) -> bool:
    """Önceki analiz yalnızca aynı içerik VE aynı proje adı için yeniden kullanılır.

    Aynı içerik farklı adla yüklenirse (first.zip -> second.zip) eski sonuç eski
    proje adını taşır; K4 bunu kaydederse geçmişte yanlış ad görünür.
    """
    return (
        result is not None and result.fingerprint == current and result.project_name == project_name
    )


def render_analysis_section(project_name: str, sources: list[SourceFile]) -> None:
    """UC-03 / UC-04: Analizi çalıştırır ve raporu gösterir.

    Sonuç session_state'te parmak izi ve proje adıyla tutulur; farklı bir dosya ya da
    aynı içerik farklı adla yüklenince eski rapor gösterilmez. AI önerileri (K3) ve
    geçmiş (K4) bu sonucu kullanacak.
    """
    result = st.session_state.get("analysis")
    if not _is_reusable(result, project_name, fingerprint(sources)):
        st.session_state.pop("analysis", None)
        result = None

    has_valid = any(source.is_valid for source in sources)
    if st.button("Analiz et", type="primary", disabled=not has_valid):
        with st.spinner("Kod analiz ediliyor (kod çalıştırılmaz)..."):
            result = run_analysis(project_name, sources)
        st.session_state["analysis"] = result

    if result is not None:
        with st.container(border=True):
            render_report(result, sources)
        with st.container(border=True):
            render_save_analysis(result)
        render_ai_section(sources, result)


def render_ai_section(sources: list[SourceFile], result: AnalysisResult) -> None:
    """UC-05 / UC-06: K2'nin analiz sonucundaki fonksiyonlar için AI önerisi (K3)."""
    valid = [source for source in sources if source.is_valid]
    with st.container(border=True):
        render_ai_panel(valid, result.functions)


st.set_page_config(page_title="CodeLens Lite", page_icon="🔍", layout="wide")
render_header()

analysis_tab, history_tab, compare_tab = st.tabs(["Analiz", "Geçmiş", "Karşılaştır"])

with analysis_tab:
    render_upload_section()

with history_tab:
    render_history()

with compare_tab:
    render_compare()
