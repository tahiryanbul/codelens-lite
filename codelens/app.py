"""CodeLens Lite – Streamlit giriş noktası."""

from __future__ import annotations

import streamlit as st
from radon.complexity import cc_rank, cc_visit

from codelens.ai.ui import render_ai_panel
from codelens.ingest import load_sources
from codelens.ingest.errors import IngestError, UnsafeArchiveError
from codelens.models import FunctionMetric, SourceFile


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
    """Sözdizimi veya okuma sorununu tek satırda biçimlendirir."""
    if source.syntax_error_line:
        return f"`{source.path}` → Satır {source.syntax_error_line}: " f"{source.syntax_error}"
    return f"`{source.path}` → {source.syntax_error}"


def _render_valid_files(valid: list[SourceFile]) -> None:
    """Geçerli dosyaların özetini ve listesini gösterir."""
    total_lines = 0
    for source in valid:
        total_lines += source.line_count
    st.success(f"{len(valid)} geçerli dosya yüklendi (toplam {total_lines} satır).")
    if valid:
        with st.expander("Geçerli dosyalar", expanded=True):
            for source in valid:
                st.write(f"- `{source.path}` ({source.line_count} satır)")


def _render_invalid_files(invalid: list[SourceFile]) -> None:
    """Sorunlu dosyaları uyarı olarak listeler (UC-02 6a)."""
    if not invalid:
        return
    st.warning(f"{len(invalid)} dosyada sorun var; bu dosyalar analize alınmayacak:")
    for source in invalid:
        st.write(f"- {_format_syntax_issue(source)}")


def render_upload_section() -> None:
    """UC-01 / UC-02: Dosya yükleme ve doğrulama arayüzü."""
    uploaded = st.file_uploader(
        "Python dosyası (.py, maks. 1 MB) veya ZIP arşivi (.zip, maks. 20 MB) yükleyin",
        type=["py", "zip"],
    )
    if uploaded is None:
        st.session_state.pop("sources", None)
        st.session_state.pop("project_name", None)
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

    if st.button("Analiz et", type="primary", disabled=not valid):
        st.info(
            "Kod analizi (K2), AI önerileri (K3) ve geçmiş (K4) modülleri "
            "entegrasyon aşamasında buraya bağlanacaktır."
        )


# --- GEÇİCİ (K3) ---------------------------------------------------------------
# K2'nin analiz modülü main'e birleşince bu fonksiyon silinecek ve AI bölümü
# K2'nin ürettiği FunctionMetric listesini kullanacak. Kod çalıştırılmaz,
# yalnızca Radon ile okunur.
def _temp_metrics(sources: list[SourceFile]) -> list[FunctionMetric]:
    metrics: list[FunctionMetric] = []
    for source in sources:
        for block in cc_visit(source.content):
            if hasattr(block, "methods"):  # sınıfın kendisi; metotları ayrıca gelir
                continue
            name = f"{block.classname}.{block.name}" if block.classname else block.name
            metrics.append(
                FunctionMetric(
                    source.path,
                    name,
                    block.lineno,
                    block.endline,
                    block.complexity,
                    cc_rank(block.complexity),
                )
            )
    return metrics


def render_ai_section() -> None:
    """UC-05 / UC-06: K1'in yüklediği geçerli dosyalar için AI önerisi."""
    valid, _ = _split_sources(st.session_state.get("sources", []))
    if not valid:
        return
    st.divider()
    render_ai_panel(valid, _temp_metrics(valid))


st.set_page_config(page_title="CodeLens Lite", layout="wide")
st.title("CodeLens Lite")
st.caption("Python kod kalitesi ve güvenlik analiz aracı (kod çalıştırılmaz).")

render_upload_section()
render_ai_section()
