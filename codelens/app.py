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
from codelens.report.theme import HEADER, STYLE
from codelens.report.view import render_report


def render_header() -> None:
    """Uygulama başlığı ve ortak stil (sabit metin, kullanıcı verisi içermez)."""
    st.html(STYLE)
    # HEADER sabit metindir; logo SVG'si st.html'de temizlendiği için markdown ile çizilir.
    st.markdown(HEADER, unsafe_allow_html=True)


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
    with st.container(key="cl-card-upload"):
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
        render_report(result, sources)
        with st.container(key="cl-card-save"):
            render_save_analysis(result)
        render_ai_section(sources, result)


def render_ai_section(sources: list[SourceFile], result: AnalysisResult) -> None:
    """UC-05 / UC-06: K2'nin analiz sonucundaki fonksiyonlar için AI önerisi (K3)."""
    valid = [source for source in sources if source.is_valid]
    with st.container(key="cl-card-ai"):
        render_ai_panel(valid, result.functions)


st.set_page_config(page_title="CodeLens Lite", page_icon="🔍", layout="wide")
render_header()

# Sekmeler ana menüdür; hepsi aynı anda çizildiği için sekme değişince yükleme kaybolmaz.
analysis_tab, history_tab, compare_tab = st.tabs(["Analiz", "Geçmiş", "Karşılaştır"])

with analysis_tab:
    render_upload_section()

with history_tab:
    render_history()

with compare_tab:
    render_compare()
