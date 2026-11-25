import pytest

from codelens.history.comparison import compare_analyses, compare_function
from codelens.models import AnalysisResult, FunctionMetric, ScoreBreakdown


def make_analysis(project_name, score, functions, high=0, medium=0, low=0):
    return AnalysisResult(
        project_name=project_name,
        fingerprint="a" * 64,
        file_paths=["main.py"],
        functions=functions,
        findings=[],
        score=ScoreBreakdown(
            score=score,
            complex_ratio=0.0,
            cc_penalty=0.0,
            security_penalty=0.0,
            high=high,
            medium=medium,
            low=low,
        ),
    )


def make_metric(name, cc):
    return FunctionMetric(
        file_path="main.py",
        name=name,
        lineno=1,
        endline=10,
        complexity=cc,
        rank="C" if cc > 10 else "A",
    )


@pytest.mark.parametrize(
    "old_cc,new_cc,expected_delta,expected_status",
    [
        (15, 6, -9, "improved"),
        (3, 7, 4, "worsened"),
        (5, 5, 0, "unchanged"),
        (None, 4, None, "added"),
        (8, None, None, "deleted"),
    ],
)
def test_compare_function(old_cc, new_cc, expected_delta, expected_status):
    result = compare_function("main.py::calculate", old_cc, new_cc)

    assert result.delta == expected_delta
    assert result.status == expected_status


def test_score_comparison():
    old = make_analysis("demo", 70, [])
    new = make_analysis("demo", 90, [])

    result = compare_analyses(old, new)

    assert result.old_score == 70
    assert result.new_score == 90
    assert result.score_delta == 20


def test_security_comparison():
    old = make_analysis("demo", 70, [], high=2, medium=3, low=4)
    new = make_analysis("demo", 90, [], high=0, medium=1, low=4)

    result = compare_analyses(old, new)

    assert result.security_delta == {
        "HIGH": -2,
        "MEDIUM": -2,
        "LOW": 0,
    }


def test_different_projects():
    old = make_analysis("project-a", 70, [])
    new = make_analysis("project-b", 90, [])

    assert compare_analyses(old, new).different_projects


def test_function_matching():
    old = make_analysis(
        "demo",
        70,
        [
            make_metric("calculate", 15),
            make_metric("legacy", 8),
        ],
    )

    new = make_analysis(
        "demo",
        90,
        [
            make_metric("calculate", 6),
            make_metric("normalize", 2),
        ],
    )

    result = compare_analyses(old, new)
    statuses = {function.key: function.status for function in result.functions}

    assert statuses["main.py::calculate"] == "improved"
    assert statuses["main.py::legacy"] == "deleted"
    assert statuses["main.py::normalize"] == "added"
    assert not result.different_projects


def test_empty_functions():
    old = make_analysis("demo", 70, [])
    new = make_analysis("demo", 90, [])

    assert compare_analyses(old, new).functions == []
