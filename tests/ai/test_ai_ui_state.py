"""Review (PR #20, Tahir): dosyanın yeni sürümü yüklenince eski öneri gösterilmemeli."""

from codelens.ai.compare import build_suggestion
from codelens.ai.ui import fingerprint, is_current
from codelens.models import FunctionMetric, SourceFile

OLD = "def f(x):\n    if x:\n        return 1\n    return 0\n"
NEW = OLD.replace("return 0", "return -1")
METRIC = FunctionMetric("a.py", "f", 1, 4, 2, "A")


def _entry(content):
    s = build_suggestion(METRIC, content, "def f(x):\n    return int(bool(x))", "", 0)
    return {"suggestion": s, "fingerprint": fingerprint(content)}


def test_same_function_same_file_is_current():
    assert is_current(_entry(OLD), METRIC, SourceFile("a.py", OLD, 4))


def test_updated_file_makes_suggestion_stale():
    assert not is_current(_entry(OLD), METRIC, SourceFile("a.py", NEW, 4))


def test_other_function_is_not_current():
    other = FunctionMetric("a.py", "g", 1, 4, 2, "A")
    assert not is_current(_entry(OLD), other, SourceFile("a.py", OLD, 4))


def test_no_entry_or_no_source():
    assert not is_current(None, METRIC, SourceFile("a.py", OLD, 4))
    assert not is_current(_entry(OLD), METRIC, None)


# --- BB-K3-02: uzun fonksiyonda düğme kapalı ve uyarı gösterilir ---


def test_long_function_disables_button():
    from streamlit.testing.v1 import AppTest

    def app():
        from codelens.ai import ui
        from codelens.models import FunctionMetric, SourceFile

        body = "def f():\n" + "    x = 1\n" * 499 + "    return x\n"
        from codelens.ai.provider import Provider

        ui._provider = lambda: (Provider("Test", "k", lambda *a: ""), "")
        ui.render_ai_panel(
            [SourceFile("a.py", body, 501)],
            [FunctionMetric("a.py", "f", 1, 501, 1, "A")],
        )

    at = AppTest.from_function(app).run()
    assert at.button[0].disabled
    assert any("200 satırdan uzun" in w.value for w in at.warning)


def _gemini_test_app():
    import streamlit as st

    from codelens.ai import ui
    from codelens.ai.provider import Provider
    from codelens.models import FunctionMetric, SourceFile

    def fake_send(*args):
        st.session_state["request_sent"] = True
        return '{"suggested_code": "def f(): return 1"}'

    ui._provider = lambda: (
        Provider("Gemini (test-model)", "test-key", fake_send),
        "",
    )

    updated = st.toggle("Kaynak kodu değiştir")
    body = "def f():\n    return 2\n" if updated else "def f():\n    return 1\n"

    ui.render_ai_panel(
        [SourceFile("a.py", body, 2)],
        [FunctionMetric("a.py", "f", 1, 2, 1, "A")],
    )


def test_gemini_requires_consent(monkeypatch):
    from streamlit.testing.v1 import AppTest

    from codelens.ai import ui

    monkeypatch.setattr(ui, "_provider", ui._provider)
    at = AppTest.from_function(_gemini_test_app).run()

    assert not at.exception
    assert not at.checkbox[0].value
    assert at.button[0].disabled
    assert "request_sent" not in at.session_state


def test_gemini_consent_enables_button(monkeypatch):
    from streamlit.testing.v1 import AppTest

    from codelens.ai import ui

    monkeypatch.setattr(ui, "_provider", ui._provider)
    at = AppTest.from_function(_gemini_test_app).run()
    at.checkbox[0].check().run()

    assert not at.exception
    assert not at.button[0].disabled


def test_gemini_changed_source_resets_consent(monkeypatch):
    from streamlit.testing.v1 import AppTest

    from codelens.ai import ui

    monkeypatch.setattr(ui, "_provider", ui._provider)
    at = AppTest.from_function(_gemini_test_app).run()
    at.checkbox[0].check().run()
    at.toggle[0].set_value(True).run()

    assert not at.exception
    assert not at.checkbox[0].value
    assert at.button[0].disabled


def _anthropic_test_app():
    import streamlit as st

    from codelens.ai import ui
    from codelens.ai.provider import Provider
    from codelens.models import FunctionMetric, SourceFile

    def fake_send(*args):
        st.session_state["request_sent"] = True
        return '{"suggested_code": "def f(): return 1"}'

    ui._provider = lambda: (
        Provider("Anthropic", "k", fake_send),
        "",
    )

    updated = st.toggle("Kaynak kodu değiştir")
    body = "def f():\n    return 2\n" if updated else "def f():\n    return 1\n"

    ui.render_ai_panel(
        [SourceFile("a.py", body, 2)],
        [FunctionMetric("a.py", "f", 1, 2, 1, "A")],
    )


def test_anthropic_requires_consent(monkeypatch):
    from streamlit.testing.v1 import AppTest

    from codelens.ai import ui

    monkeypatch.setattr(ui, "_provider", ui._provider)
    at = AppTest.from_function(_anthropic_test_app).run()

    assert not at.exception
    assert not at.checkbox[0].value
    assert at.button[0].disabled
    assert "request_sent" not in at.session_state


def test_anthropic_consent_enables_button(monkeypatch):
    from streamlit.testing.v1 import AppTest

    from codelens.ai import ui

    monkeypatch.setattr(ui, "_provider", ui._provider)
    at = AppTest.from_function(_anthropic_test_app).run()
    at.checkbox[0].check().run()

    assert not at.exception
    assert not at.button[0].disabled
    assert "request_sent" not in at.session_state


def test_anthropic_changed_source_resets_consent(monkeypatch):
    from streamlit.testing.v1 import AppTest

    from codelens.ai import ui

    monkeypatch.setattr(ui, "_provider", ui._provider)
    at = AppTest.from_function(_anthropic_test_app).run()
    at.checkbox[0].check().run()
    at.toggle[0].set_value(True).run()

    assert not at.exception
    assert not at.checkbox[0].value
    assert at.button[0].disabled
    assert "request_sent" not in at.session_state


def _provider_switch_test_app():
    import streamlit as st

    from codelens.ai import ui
    from codelens.ai.provider import Provider
    from codelens.models import FunctionMetric, SourceFile

    name = st.radio("Sağlayıcı", ["Gemini (test-model)", "Anthropic"])

    ui._provider = lambda: (
        Provider(name, "k", lambda *args: ""),
        "",
    )

    body = "def f():\n    return 1\n"

    ui.render_ai_panel(
        [SourceFile("a.py", body, 2)],
        [FunctionMetric("a.py", "f", 1, 2, 1, "A")],
    )


def test_cloud_provider_consent_is_not_shared(monkeypatch):
    from streamlit.testing.v1 import AppTest

    from codelens.ai import ui

    monkeypatch.setattr(ui, "_provider", ui._provider)
    at = AppTest.from_function(_provider_switch_test_app).run()

    assert not at.exception
    assert at.button[0].disabled

    at.checkbox[0].check().run()
    assert not at.button[0].disabled

    at.radio[0].set_value("Anthropic").run()
    assert not at.exception
    assert not at.checkbox[0].value
    assert at.button[0].disabled

    at.checkbox[0].check().run()
    assert not at.button[0].disabled

    at.radio[0].set_value("Gemini (test-model)").run()
    assert not at.exception
    assert not at.checkbox[0].value
    assert at.button[0].disabled
