"""K2 → K4 black-box testleri: UC-07 (geçmiş) ve UC-08 (karşılaştırma).

Testler yalnızca herkese açık fonksiyonları ve kabul kriterlerini
(docs/uc-07-uc-08-history.md) kullanır; modülün iç yapısına bakılmaz.
Senaryo tablosu ve sonuçlar: docs/phase4/K2-blackbox-K4.md

Bilinen hatalar `xfail(strict=True)` ile işaretlidir: hata düzeltilince test
"XPASS" verip CI'ı kırar ve işaret kaldırılır.
"""

import copy
import subprocess
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from codelens.analysis import run_analysis
from codelens.history.comparison import compare_analyses
from codelens.history.repository import (
    find_duplicate,
    get_analysis,
    list_analyses,
    save_analysis,
)
from codelens.models import AnalysisResult, ScoreBreakdown, SourceFile

ROOT = Path(__file__).resolve().parents[2]


def _analysis(code: str, project: str = "proje.py", path: str = "a.py") -> AnalysisResult:
    return run_analysis(project, [SourceFile(path, code, len(code.splitlines()))])


SIMPLE = "def f():\n    return 1\n"
BRANCHY = "def f(x):\n    if x and x > 1:\n        return 1\n    return 2\n"
RISKY = "def g(s):\n    return eval(s)\n"


@pytest.fixture
def db(tmp_path) -> Path:
    return tmp_path / "history.db"


# ------------------------------------------------------------------ UC-07


# BB-07.1 (BVA: 0 kayıt) – AC-07.7
def test_bb07_1_empty_history(db):
    assert list_analyses(db) == []
    assert get_analysis(1, db) is None
    assert find_duplicate("0" * 64, db) is False


# BB-07.2 (BVA: 1 kayıt) – AC-07.1, 07.2, 07.3, 07.4, 07.6
def test_bb07_2_single_record_listed_with_summary(db):
    result = _analysis(SIMPLE)
    analysis_id = save_analysis(result, db)
    records = list_analyses(db)
    assert isinstance(analysis_id, int)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == analysis_id
    assert record["project_name"] == "proje.py"
    assert record["score"] == result.score.score
    assert record["created_at"]


# BB-07.3 (EP: çok kayıt) – AC-07.2, en yeni önce
def test_bb07_3_ids_unique_and_newest_first(db):
    ids = [save_analysis(_analysis(SIMPLE, f"p{i}.py"), db) for i in range(5)]
    assert len(set(ids)) == 5
    assert [r["id"] for r in list_analyses(db)] == sorted(ids, reverse=True)


# BB-07.4 (EP: aynı kod iki kez) – plan: "aynı kod iki kez"
def test_bb07_4_same_code_saved_twice(db):
    result = _analysis(SIMPLE)
    assert find_duplicate(result.fingerprint, db) is False
    first = save_analysis(result, db)
    assert find_duplicate(result.fingerprint, db) is True
    second = save_analysis(result, db)
    assert first != second
    assert len(list_analyses(db)) == 2


# BB-07.5 (EP: tam kayıt geri okunur) – AC-07.1
def test_bb07_5_round_trip_preserves_everything(db):
    result = run_analysis(
        "Türkçe proje ğüşİ.zip",
        [
            SourceFile("modül/çalış.py", BRANCHY + RISKY, 6),
            SourceFile("bozuk.py", "def(", 1, syntax_error="invalid syntax", syntax_error_line=1),
        ],
    )
    result.label = "ilk sürüm"
    loaded = get_analysis(save_analysis(result, db), db)
    assert loaded == result


# BB-07.6 (EP: fonksiyonsuz kod) – FR04.5 çıktısı da kaydedilebilmeli
def test_bb07_6_module_level_code_saved(db):
    result = _analysis("x = 1\n")
    loaded = get_analysis(save_analysis(result, db), db)
    assert loaded.functions == []
    assert loaded.score.score == 100


# BB-07.7 (BVA: geçersiz kimlik) – AC-08.8 ön koşulu
@pytest.mark.parametrize("analysis_id", [0, -1, 2, 10**9])
def test_bb07_7_unknown_id_returns_none(db, analysis_id):
    save_analysis(_analysis(SIMPLE), db)
    assert get_analysis(analysis_id, db) is None


# BB-07.8 (EP: uygulama yeniden başlatıldı) – AC-07.8
def test_bb07_8_records_survive_restart(db):
    save_analysis(_analysis(SIMPLE), db)
    code = (
        f"import sys; sys.path.insert(0, {str(ROOT)!r});"
        "from codelens.history.repository import list_analyses;"
        f"print(len(list_analyses({str(db)!r})))"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "1"


# BB-07.9 (EP: boş geçmiş ekranı) – AC-07.7
def test_bb07_9_empty_history_message(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_string(
        "from codelens.history.ui import render_history\nrender_history()", default_timeout=30
    ).run()
    assert not app.exception
    assert [i.value for i in app.info] == ["No saved analyses yet."]


# BB-07.10 (hata: veritabanına yazılamıyor) – AC-07.9
def test_bb07_10_save_failure_shows_error(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").write_text("klasör değil", encoding="utf-8")  # veritabanı klasörü açılamaz
    app = AppTest.from_string(
        "from codelens.analysis import run_analysis\n"
        "from codelens.models import SourceFile\n"
        "from codelens.history.ui import render_save_analysis\n"
        "render_save_analysis(run_analysis('p.py', [SourceFile('a.py', 'x = 1\\n', 1)]))",
        default_timeout=30,
    ).run()
    assert not app.exception
    assert len(app.error) == 1
    assert "Unable to save" in app.error[0].value
    assert len(app.success) == 0


# ------------------------------------------------------------------ UC-08


# BB-08.1 (EP: kendisiyle karşılaştırma) – FR09: fark 0
def test_bb08_1_compare_with_itself_is_zero():
    result = _analysis(BRANCHY + RISKY)
    comparison = compare_analyses(result, result)
    assert comparison.score_delta == 0
    assert comparison.security_delta == {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    assert {c.status for c in comparison.functions} == {"unchanged"}
    assert comparison.different_projects is False


# BB-08.2 (EP: iyileşme / kötüleşme) – AC-08.3, 08.5, 08.6
def test_bb08_2_improved_and_worsened():
    simple, branchy = _analysis(SIMPLE), _analysis(BRANCHY)
    worse = compare_analyses(simple, branchy).functions[0]
    better = compare_analyses(branchy, simple).functions[0]
    assert (worse.old_cc, worse.new_cc, worse.delta, worse.status) == (1, 3, 2, "worsened")
    assert (better.delta, better.status) == (-2, "improved")


# BB-08.3 (EP: eklenen / silinen fonksiyon) – AC-08.6
def test_bb08_3_added_and_deleted_functions():
    old = _analysis(SIMPLE + "\ndef g():\n    return 2\n")
    new = _analysis(SIMPLE + "\ndef h():\n    return 3\n")
    by_key = {c.key: c for c in compare_analyses(old, new).functions}
    assert by_key["a.py::g"].status == "deleted" and by_key["a.py::g"].new_cc is None
    assert by_key["a.py::h"].status == "added" and by_key["a.py::h"].old_cc is None
    assert by_key["a.py::f"].status == "unchanged"


# BB-08.4 (EP: aynı ad, farklı dosya) – eşleştirme "dosya::fonksiyon"
def test_bb08_4_same_name_in_different_files_not_mixed():
    sources = [SourceFile("a.py", SIMPLE, 2), SourceFile("b.py", BRANCHY, 4)]
    result = run_analysis("p", sources)
    pairs = {(c.key, c.old_cc) for c in compare_analyses(result, result).functions}
    assert pairs == {("a.py::f", 1), ("b.py::f", 3)}


# BB-08.5 (EP: güvenlik farkı) – AC-08.4
def test_bb08_5_security_delta_per_severity():
    clean, risky = _analysis(SIMPLE), _analysis(SIMPLE + RISKY)
    assert compare_analyses(clean, risky).security_delta == {"HIGH": 0, "MEDIUM": 1, "LOW": 0}
    assert compare_analyses(risky, clean).security_delta["MEDIUM"] == -1


# BB-08.6 (BVA: skor uçları 0 ↔ 100) – AC-08.5
def test_bb08_6_score_delta_extremes():
    best = _analysis(SIMPLE)
    worst = copy.deepcopy(best)
    worst.score = ScoreBreakdown(0, 1.0, 50.0, 50.0, 3, 0, 0)
    assert compare_analyses(worst, best).score_delta == 100
    assert compare_analyses(best, worst).score_delta == -100


# BB-08.7 (EP: farklı proje) – risk "Incorrect comparison"
def test_bb08_7_different_projects_flagged():
    comparison = compare_analyses(_analysis(SIMPLE, "a.zip"), _analysis(SIMPLE, "b.zip"))
    assert comparison.different_projects is True


# BB-08.8 – AC-08.9: karşılaştırma kayıtları ve girdileri değiştirmez
def test_bb08_8_comparison_does_not_modify_records(db):
    old_id = save_analysis(_analysis(SIMPLE), db)
    new_id = save_analysis(_analysis(BRANCHY), db)
    old, new = get_analysis(old_id, db), get_analysis(new_id, db)
    old_copy, new_copy = copy.deepcopy(old), copy.deepcopy(new)
    compare_analyses(old, new)
    assert (old, new) == (old_copy, new_copy)
    assert (get_analysis(old_id, db), get_analysis(new_id, db)) == (old_copy, new_copy)


# BB-08.9 (BVA: 0 ve 1 kayıt) – AC-08.7
@pytest.mark.parametrize("saved", [0, 1])
def test_bb08_9_compare_needs_two_records(tmp_path, monkeypatch, saved):
    monkeypatch.chdir(tmp_path)
    for _ in range(saved):
        save_analysis(_analysis(SIMPLE))
    app = AppTest.from_string(
        "from codelens.history.ui import render_compare\nrender_compare()", default_timeout=30
    ).run()
    assert not app.exception
    assert [i.value for i in app.info] == ["At least two saved analyses are required."]
    assert len(app.button) == 0


# BB-08.10 (EP: aynı kayıt iki kez seçildi) – AC-08.7
def test_bb08_10_same_record_selected_twice(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    save_analysis(_analysis(SIMPLE))
    save_analysis(_analysis(BRANCHY))
    app = AppTest.from_string(
        "from codelens.history.ui import render_compare\nrender_compare()", default_timeout=30
    ).run()
    old, new = app.selectbox
    new.set_value(old.value)
    app.button[0].click().run()
    assert not app.exception
    messages = [e.value for kind in (app.error, app.warning, app.info) for e in kind]
    assert messages == ["Please select two different analyses."]
    assert len(app.metric) == 0


# BB-08.11 (EP: aynı dosyada aynı adlı iki fonksiyon) – BUG, bkz. K2-blackbox-K4.md
@pytest.mark.xfail(
    strict=True, reason="BUG-K4-01: aynı anahtarlı fonksiyon karşılaştırmada kayboluyor"
)
def test_bb08_11_redefined_function_not_lost():
    code = "def f():\n    return 1\n\ndef f(x):\n    if x:\n        return 1\n    return 2\n"
    result = _analysis(code)
    assert len(result.functions) == 2  # analiz iki fonksiyonu da görüyor
    assert len(compare_analyses(result, result).functions) == 2
