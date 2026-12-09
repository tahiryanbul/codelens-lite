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


def make_save_app(result):
    app = AppTest.from_string(
        "import streamlit as st\n"
        "from codelens.history.ui import render_save_analysis\n"
        "render_save_analysis(st.session_state['result'])"
    )
    app.session_state["result"] = result
    return app.run()


def test_save_analysis_success(test_db):
    app = make_save_app(make_analysis())

    app.text_input[0].set_value("Phase 4 test").run()
    app.button[0].click().run()

    assert not app.exception
    assert len(app.success) == 1

    records = list_analyses(test_db)
    assert len(records) == 1
    assert records[0]["label"] == "Phase 4 test"

    saved = get_analysis(records[0]["id"], test_db)
    assert saved.score.score == 90


def test_duplicate_requires_confirmation(test_db):
    result = make_analysis()
    save_analysis(result, test_db)

    app = make_save_app(result)

    assert not app.exception
    assert app.warning[0].value == "This analysis has already been saved."
    assert app.button[0].disabled
    assert len(list_analyses(test_db)) == 1

    app.checkbox[0].check().run()

    assert not app.button[0].disabled

    app.button[0].click().run()

    assert not app.exception
    assert len(app.success) == 1
    assert len(list_analyses(test_db)) == 2


def test_save_database_failure(test_db, monkeypatch):
    import sqlite3

    def fail_save(result):
        raise sqlite3.OperationalError("Simulated database failure")

    monkeypatch.setattr(ui, "save_analysis", fail_save)

    app = make_save_app(make_analysis())
    app.button[0].click().run()

    assert not app.exception
    assert app.error[0].value == (
        "Unable to save the analysis. Your current results are preserved."
    )
    assert app.session_state["result"].score.score == 90
    assert len(list_analyses(test_db)) == 0


def test_saved_report_details(test_db):
    from codelens.models import SecurityFinding

    result = make_analysis()
    result.functions = []
    result.findings = [
        SecurityFinding(
            file_path="main.py",
            line=5,
            test_id="B101",
            description="Use of assert detected",
            severity="LOW",
            confidence="HIGH",
        )
    ]
    result.warnings = ["Sample analysis warning"]
    save_analysis(result, test_db)

    app = AppTest.from_string(
        "from codelens.history.ui import render_history\n" "render_history()"
    ).run()

    assert not app.exception
    assert any(item.value == "No functions found." for item in app.info)
    assert any(item.value == "Sample analysis warning" for item in app.warning)
    assert len(app.dataframe) == 2


def test_compare_different_projects(test_db):
    old = make_analysis(70, 15)
    new = make_analysis(90, 5)

    old.functions = []
    new.functions = []
    new.project_name = "another-project"

    save_analysis(old, test_db)
    save_analysis(new, test_db)

    app = AppTest.from_string(
        "from codelens.history.ui import render_compare\n" "render_compare()"
    ).run()

    app.button[0].click().run()

    assert not app.exception
    assert any(
        item.value == "You are comparing analyses from different projects." for item in app.warning
    )
    assert any(item.value == "No functions to compare." for item in app.info)
    assert app.metric[2].value == "20"


def test_compare_same_analysis(test_db):
    save_analysis(make_analysis(70, 15), test_db)
    save_analysis(make_analysis(90, 5), test_db)

    app = AppTest.from_string(
        "from codelens.history.ui import render_compare\n" "render_compare()"
    ).run()

    app.selectbox[1].set_value(app.selectbox[0].value).run()

    assert not app.exception
    assert app.warning[0].value == "Please select two different analyses."
    assert len(app.button) == 0


def test_compare_missing_record(test_db, monkeypatch):
    save_analysis(make_analysis(70, 15), test_db)
    save_analysis(make_analysis(90, 5), test_db)

    monkeypatch.setattr(ui, "get_analysis", lambda analysis_id: None)

    app = AppTest.from_string(
        "from codelens.history.ui import render_compare\n" "render_compare()"
    ).run()

    app.button[0].click().run()

    assert not app.exception
    assert app.error[0].value == "Selected analyses could not be loaded."


@pytest.mark.parametrize(
    "screen,message",
    [
        ("render_history", "Unable to load analysis history."),
        ("render_compare", "Unable to compare saved analyses."),
    ],
)
def test_database_read_failure(test_db, monkeypatch, screen, message):
    import sqlite3

    def fail_list():
        raise sqlite3.OperationalError("Simulated read failure")

    monkeypatch.setattr(ui, "list_analyses", fail_list)

    app = AppTest.from_string(f"from codelens.history.ui import {screen}\n" f"{screen}()").run()

    assert not app.exception
    assert app.error[0].value == message


def test_history_missing_record(test_db, monkeypatch):
    save_analysis(make_analysis(), test_db)

    monkeypatch.setattr(ui, "get_analysis", lambda analysis_id: None)

    app = AppTest.from_string(
        "from codelens.history.ui import render_history\n" "render_history()"
    ).run()

    assert not app.exception
    assert len(app.metric) == 0
    assert any(item.value == "Selected analysis could not be loaded." for item in app.warning)
