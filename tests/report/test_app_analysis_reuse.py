"""Regresyon: aynı içerik farklı adla yüklenince eski analiz yeniden kullanılmaz.

PR review (Ayşenur): first.zip analiz edildikten sonra aynı .py dosyalarını içeren
second.zip yüklenince `AnalysisResult.project_name` "first.zip" olarak kalıyordu.
"""

from streamlit.testing.v1 import AppTest


def _script():
    import streamlit as st

    from codelens.app import render_analysis_section
    from codelens.models import SourceFile

    code = st.session_state.get("code", "def f():\n    return 1\n")
    name = st.session_state.get("upload_name", "first.zip")
    render_analysis_section(name, [SourceFile("pkg/a.py", code, len(code.splitlines()))])


def _app() -> AppTest:
    app = AppTest.from_function(_script, default_timeout=30)
    app.session_state["upload_name"] = "first.zip"
    return app.run()


def _analyze(app: AppTest) -> AppTest:
    next(b for b in app.button if b.label == "Analiz et").click()
    return app.run()


def test_same_content_different_name_is_not_reused():
    app = _analyze(_app())
    assert app.session_state["analysis"].project_name == "first.zip"

    app.session_state["upload_name"] = "second.zip"  # aynı içerik, yeni ad
    app.run()
    assert not app.exception
    assert "analysis" not in app.session_state
    assert len(app.tabs) == 0  # eski rapor gösterilmiyor

    _analyze(app)
    assert app.session_state["analysis"].project_name == "second.zip"


def test_same_content_same_name_is_reused():
    app = _analyze(_app())
    first = app.session_state["analysis"]
    app.run()  # ör. başka bir widget yüzünden yeniden çalışma
    assert app.session_state["analysis"] is first
    assert len(app.tabs) == 2


def test_different_content_same_name_is_not_reused():
    app = _analyze(_app())
    app.session_state["code"] = "def g(x):\n    return x\n"
    app.run()
    assert "analysis" not in app.session_state
