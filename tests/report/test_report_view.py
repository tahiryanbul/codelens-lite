"""Rapor ekranı testleri (Streamlit AppTest; tarayıcı gerekmez).

FR04.3 vurgulama, FR04.5 fonksiyonsuz kod, FR05.4 neden listesi, FR05.5 temiz kod.
"""

import re

from streamlit.testing.v1 import AppTest


def _app(code: str, paths: tuple[str, ...] = ()) -> AppTest:
    """Verilen kodla bir rapor ekranı kurar ve çalıştırır."""

    def script(code: str, paths: tuple[str, ...]):
        from pathlib import Path

        from codelens.analysis import run_analysis
        from codelens.models import SourceFile
        from codelens.report.view import render_report

        sources = [SourceFile("main.py", code, len(code.splitlines()))]
        for path in paths:
            text = Path(path).read_text(encoding="utf-8")
            sources.append(SourceFile(Path(path).name, text, len(text.splitlines())))
        render_report(run_analysis("test", sources), sources)

    app = AppTest.from_function(script, kwargs={"code": code, "paths": paths}, default_timeout=30)
    return app.run()


def _texts(app: AppTest) -> str:
    parts = [e.value for e in app.info] + [e.value for e in app.success]
    parts += [e.value for e in app.error] + [e.value for e in app.markdown]
    parts += [e.proto.body for e in app.get("html")]
    return "\n".join(str(p) for p in parts)


def _score(app: AppTest) -> str:
    """Skor halkasındaki değer (erişilebilirlik etiketinden), ör. "100 / 100"."""
    match = re.search(r'aria-label="Kalite skoru (\d+ / 100)"', _texts(app))
    assert match, "skor halkası bulunamadı"
    return match.group(1)


def test_clean_code_report():
    app = _app("def f(x):\n    return x + 1\n")
    assert not app.exception
    assert "Güvenlik sorunu bulunamadı." in _texts(app)
    assert _score(app) == "100 / 100"
    assert len(app.error) == 0  # skor ≥ 50 -> neden listesi yok


def test_module_level_code_shows_info():
    app = _app("x = 1\nprint(x)\n")
    assert not app.exception
    assert "fonksiyon ya da metot bulunamadı" in _texts(app)


def test_score_exactly_50_has_no_reasons():
    risky = (
        "import subprocess\n"
        "def a(c):\n    return subprocess.call(c, shell=True)\n"
        "def b(c):\n    return subprocess.call(c, shell=True)\n"
        "def d(c):\n    return subprocess.call(c, shell=True)\n"
    )
    app = _app(risky)
    assert not app.exception
    assert _score(app) == "50 / 100"  # 3 High -> 50, nedenler çıkmaz
    assert len(app.error) == 0


def test_score_below_50_shows_reasons(tmp_path):
    complex_fn = "def c(x):\n" + "".join(
        f"    if x == {i}:\n        return {i}\n" for i in range(11)
    )
    risky = "import subprocess\n" + complex_fn
    risky += "def a(c):\n    return subprocess.call(c, shell=True)\n"
    # main.py: 1/2 karmaşık (−25), B602 High + B404 Low;
    # extra.py: sabit komutla shell=True Bandit'te Low + B404 + B607 -> 20 + 4·2 = 28 -> 47
    path = tmp_path / "extra.py"
    path.write_text("import subprocess\nsubprocess.call('x', shell=True)\n", encoding="utf-8")
    app = _app(risky, (str(path),))
    assert not app.exception
    assert _score(app) == "47 / 100"
    assert len(app.error) == 1
    assert "nedenler" in app.error[0].value


def test_complexity_filter_and_warnings():
    app = _app("def f(:\n")
    assert not app.exception
    app = _app("def f():\n    return 1\n", ("tests/fixtures/known_cc.py",))
    assert not app.exception
    select = app.selectbox(key="cc_file_filter")
    assert "known_cc.py" in select.options
    select.set_value("known_cc.py").run()
    assert not app.exception
    assert app.metric[0].value == "11"
