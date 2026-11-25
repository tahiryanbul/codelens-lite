"""CodeLens Lite – Streamlit giriş noktası (ortak dosya)."""

import ast

import streamlit as st
from radon.complexity import cc_rank, cc_visit

from codelens.ai.ui import render_ai_panel
from codelens.models import FunctionMetric, SourceFile

MAX_UPLOAD_BYTES = 1_000_000  # UC-01: 1 MB

st.set_page_config(page_title="CodeLens Lite")
st.title("CodeLens Lite")


# --- GEÇİCİ KÖPRÜ (K3) -------------------------------------------------------
# K1'in ingest.load_sources ve K2'nin analiz modülü main'e birleşince bu iki
# fonksiyon silinecek ve AI sekmesi onların ürettiği SourceFile ve
# FunctionMetric listelerini st.session_state üzerinden kullanacak.
# Yüklenen kod burada da çalıştırılmaz: yalnızca ast.parse ve Radon ile okunur.


def _temp_load(uploaded) -> SourceFile | None:
    data = uploaded.getvalue()
    if len(data) > MAX_UPLOAD_BYTES:
        st.error("Dosya 1 MB sınırını aşıyor.")
        return None
    try:
        text = data.decode("utf-8")
        ast.parse(text)
    except (UnicodeDecodeError, SyntaxError) as exc:
        st.error(f"Dosya okunamadı: {exc}")
        return None
    return SourceFile(uploaded.name, text, len(text.splitlines()))


def _temp_metrics(source: SourceFile) -> list[FunctionMetric]:
    metrics = []
    for block in cc_visit(source.content):
        if hasattr(block, "methods"):  # sınıfın kendisi; metotları ayrıca listeleniyor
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


# -----------------------------------------------------------------------------

tab_upload, tab_report, tab_ai, tab_history = st.tabs(
    ["Yükleme", "Rapor", "AI önerisi", "Geçmiş"]
)

with tab_upload:
    st.info("UC-01/02 (K1) burada olacak.")

with tab_report:
    st.info("UC-03/04 (K2) burada olacak.")

with tab_ai:
    st.caption(
        "Geçici giriş: K1/K2 modülleri birleşene kadar tek .py dosyası yükleyin."
    )
    uploaded = st.file_uploader("Python dosyası", type=["py"], key="ai_temp_upload")
    if uploaded is not None:
        source = _temp_load(uploaded)
        if source is not None:
            render_ai_panel([source], _temp_metrics(source))

with tab_history:
    st.info("UC-07/08 (K4) burada olacak.")