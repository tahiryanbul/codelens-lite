import pytest
from streamlit.testing.v1 import AppTest

from codelens.history import ui
from codelens.history.repository import (
    find_duplicate,
    get_analysis,
    list_analyses,
    save_analysis,
)
from codelens.models import AnalysisResult, FunctionMetric, ScoreBreakdown


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db = tmp_path / "ui_test.db"

    monkeypatch.setattr(ui, "list_analyses", lambda: list_analyses(db))
    monkeypatch.setattr(ui, "get_analysis", lambda analysis_id: get_analysis(analysis_id, db))
    monkeypatch.setattr(ui, "save_analysis", lambda result: save_analysis(result, db))
    monkeypatch.setattr(ui, "find_duplicate", lambda fingerprint: find_duplicate(fingerprint, db))

    return db


def make_analysis(score=90, cc=5):
    return AnalysisResult(
        project_name="test-project",
        fingerprint=str(score) * 32,
        file_paths=["main.py"],
        functions=[
            FunctionMetric(
                file_path="main.py",
                name="calculate",
                lineno=1,
                endline=10,
                complexity=cc,
                rank="A" if cc <= 5 else "C",
            )
        ],
        findings=[],
        score=ScoreBreakdown(
            score=score,
            complex_ratio=0.0,
            cc_penalty=0.0,
            security_penalty=0.0,
            high=0,
            medium=0,
            low=0,
        ),
    )


def test_empty_history_ui(test_db):
    app = AppTest.from_string(
        "from codelens.history.ui import render_history\n" "render_history()"
    ).run()

    assert not app.exception
    assert app.info[0].value == "No saved analyses yet."


def test_history_with_record(test_db):
    save_analysis(make_analysis(), test_db)

    app = AppTest.from_string(
        "from codelens.history.ui import render_history\n" "render_history()"
    ).run()

    assert not app.exception
    assert len(app.selectbox) == 1
    assert app.metric[0].value == "90"


def test_compare_empty_history(test_db):
    app = AppTest.from_string(
        "from codelens.history.ui import render_compare\n" "render_compare()"
    ).run()

    assert not app.exception
    assert app.info[0].value == "At least two saved analyses are required."


def test_compare_two_records(test_db):
    save_analysis(make_analysis(70, 15), test_db)
    save_analysis(make_analysis(90, 5), test_db)

    app = AppTest.from_string(
        "from codelens.history.ui import render_compare\n" "render_compare()"
    ).run()

    assert not app.exception

    app.button[0].click().run()

    assert not app.exception
    assert app.metric[0].value == "70"
    assert app.metric[1].value == "90"
    assert app.metric[2].value == "20"


def test_status_colors():
    assert ui.status_color("improved") == "color: green"
    assert ui.status_color("worsened") == "color: red"
    assert ui.status_color("added") == "color: blue"
    assert ui.status_color("unchanged") == ""
    assert ui.status_color("deleted") == ""
