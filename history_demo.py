import hashlib
from pathlib import Path

import streamlit as st

from codelens.history import ui
from codelens.history.repository import (
    find_duplicate,
    get_analysis,
    list_analyses,
    save_analysis,
)
from codelens.models import (
    AnalysisResult,
    FunctionMetric,
    ScoreBreakdown,
    SecurityFinding,
)

DEMO_DB = Path("data/history_demo.db")

st.set_page_config(
    page_title="CodeLens Lite - History Demo",
    layout="wide",
)


# Keep demo records separate from the real history database.
ui.find_duplicate = lambda fingerprint: find_duplicate(fingerprint, DEMO_DB)
ui.save_analysis = lambda result: save_analysis(result, DEMO_DB)
ui.list_analyses = lambda: list_analyses(DEMO_DB)
ui.get_analysis = lambda analysis_id: get_analysis(analysis_id, DEMO_DB)


def create_demo_analysis(version: str) -> AnalysisResult:
    """Create sample analysis data for the history demo."""
    improved = version == "v2"

    complexity = 5 if improved else 15

    functions = [
        FunctionMetric(
            file_path="main.py",
            name="calculate",
            lineno=1,
            endline=20,
            complexity=complexity,
            rank="A" if improved else "C",
        ),
        FunctionMetric(
            file_path="main.py",
            name="validate",
            lineno=22,
            endline=30,
            complexity=3,
            rank="A",
        ),
    ]

    findings = []

    if not improved:
        findings.append(
            SecurityFinding(
                file_path="main.py",
                line=12,
                test_id="B101",
                description="Example security finding",
                severity="LOW",
                confidence="HIGH",
            )
        )

    return AnalysisResult(
        project_name="demo-project",
        fingerprint=hashlib.sha256(version.encode()).hexdigest(),
        file_paths=["main.py"],
        functions=functions,
        findings=findings,
        score=ScoreBreakdown(
            score=100 if improved else 73,
            complex_ratio=0.0 if improved else 0.5,
            cc_penalty=0.0 if improved else 25.0,
            security_penalty=0.0 if improved else 2.0,
            high=0,
            medium=0,
            low=0 if improved else 1,
        ),
        label=version,
    )


st.title("CodeLens Lite")
st.caption("UC-07 & UC-08 — History Module Demo")
st.info("Demonstration using sample analysis data.")

save_tab, history_tab, compare_tab = st.tabs(["Save Analysis", "History", "Compare"])

with save_tab:
    version = st.radio(
        "Select sample analysis",
        ["v1", "v2"],
        format_func=lambda value: (
            "v1 - Before refactoring" if value == "v1" else "v2 - After refactoring"
        ),
    )

    result = create_demo_analysis(version)

    ui.render_saved_report(result)
    ui.render_save_analysis(result)

with history_tab:
    ui.render_history()

with compare_tab:
    ui.render_compare()
