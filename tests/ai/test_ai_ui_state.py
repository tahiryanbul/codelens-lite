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
