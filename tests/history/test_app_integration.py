"""Regression test for the main application History integration."""

from io import BytesIO
from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

from codelens.history import ui
from codelens.history.repository import (
    find_duplicate,
    get_analysis,
    list_analyses,
    save_analysis,
)

APP_PATH = Path(__file__).resolve().parents[2] / "codelens" / "app.py"


def test_main_app_history_and_comparison(tmp_path, monkeypatch):
    db = tmp_path / "integration.db"

    monkeypatch.setattr(ui, "list_analyses", lambda: list_analyses(db))
    monkeypatch.setattr(ui, "get_analysis", lambda analysis_id: get_analysis(analysis_id, db))
    monkeypatch.setattr(ui, "save_analysis", lambda result: save_analysis(result, db))
    monkeypatch.setattr(ui, "find_duplicate", lambda fingerprint: find_duplicate(fingerprint, db))

    uploaded = BytesIO(
        b"def calculate(x):\n" b"    if x > 0:\n" b"        return x\n" b"    return 0\n"
    )
    uploaded.name = "main.py"

    monkeypatch.setattr(st, "file_uploader", lambda *args, **kwargs: uploaded)

    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()

    assert not app.exception
    assert {"Analiz", "Geçmiş", "Karşılaştır"} <= {tab.label for tab in app.tabs}
    assert not list_analyses(db)

    # First analysis: CC = 2.
    next(b for b in app.button if b.label == "Analiz et").click().run()
    assert not app.exception

    app.text_input(key="history_label").set_value("Before").run()
    next(b for b in app.button if b.label == "Save Analysis").click().run()

    assert not app.exception
    assert not app.error
    records = list_analyses(db)
    assert len(records) == 1
    old_id = records[0]["id"]
    assert records[0]["label"] == "Before"

    # Second analysis: same function, reduced CC = 1.
    uploaded.seek(0)
    uploaded.truncate()
    uploaded.write(b"def calculate(x):\n    return max(x, 0)\n")
    uploaded.seek(0)

    app.run()
    assert not app.exception
    assert "analysis" not in app.session_state

    next(b for b in app.button if b.label == "Analiz et").click().run()
    app.text_input(key="history_label").set_value("After").run()
    next(b for b in app.button if b.label == "Save Analysis").click().run()

    assert not app.exception
    assert not app.error

    records = list_analyses(db)
    assert len(records) == 2

    by_label = {record["label"]: record for record in records}
    new_id = by_label["After"]["id"]

    old = get_analysis(old_id, db)
    new = get_analysis(new_id, db)

    assert old.functions[0].complexity == 2
    assert new.functions[0].complexity == 1

    # Reopen the application and verify persisted History records.
    history_app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    assert not history_app.exception

    for label in ("Before", "After"):
        history_app.selectbox(key="history_select").set_value(by_label[label]).run()

        assert not history_app.exception
        assert any(caption.value == f"Label: {label}" for caption in history_app.caption)

    # Compare the saved analyses through the main application.
    history_app.selectbox(key="compare_old").set_value(by_label["Before"])
    history_app.selectbox(key="compare_new").set_value(by_label["After"])

    next(b for b in history_app.button if b.label == "Compare Analyses").click().run()

    assert not history_app.exception
    assert not history_app.error

    metrics = {metric.label: metric.value for metric in history_app.metric}

    assert metrics["Old Score"] == str(old.score.score)
    assert metrics["New Score"] == str(new.score.score)
    assert metrics["Score Change"] == str(new.score.score - old.score.score)

    # Verify the displayed function comparison.
    frames = [element.value for element in history_app.dataframe]
    comparison = next(frame for frame in frames if "status" in frame.columns)

    assert len(comparison) == 1
    assert comparison.iloc[0]["status"] == "improved"
