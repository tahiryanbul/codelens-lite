from codelens.history.comparison import compare_analyses
from codelens.models import AnalysisResult, FunctionMetric, ScoreBreakdown


def make_result(functions):
    return AnalysisResult(
        project_name="example",
        fingerprint="test",
        file_paths=["a.py"],
        functions=functions,
        findings=[],
        score=ScoreBreakdown(100, 0.0, 0.0, 0.0, 0, 0, 0),
    )


def test_duplicate_function_names_are_preserved():
    result = make_result(
        [
            FunctionMetric("a.py", "f", 1, 2, 1, "A"),
            FunctionMetric("a.py", "f", 4, 8, 2, "A"),
        ]
    )

    comparison = compare_analyses(result, result)

    assert len(comparison.functions) == 2
    assert {f.old_cc for f in comparison.functions} == {1, 2}
    assert all(f.status == "unchanged" for f in comparison.functions)


def test_duplicate_function_added():
    first = FunctionMetric("a.py", "f", 1, 2, 1, "A")
    second = FunctionMetric("a.py", "f", 4, 8, 2, "A")

    old = make_result([first])
    new = make_result([first, second])

    rows = {f.key: f for f in compare_analyses(old, new).functions}

    assert rows["a.py::f"].status == "unchanged"
    assert rows["a.py::f#2"].status == "added"
    assert rows["a.py::f#2"].new_cc == 2


def test_duplicate_function_deleted():
    first = FunctionMetric("a.py", "f", 1, 2, 1, "A")
    second = FunctionMetric("a.py", "f", 4, 8, 2, "A")

    old = make_result([first, second])
    new = make_result([first])

    rows = {f.key: f for f in compare_analyses(old, new).functions}

    assert rows["a.py::f"].status == "unchanged"
    assert rows["a.py::f#2"].status == "deleted"


def test_duplicate_functions_with_shifted_lines():
    old = make_result(
        [
            FunctionMetric("a.py", "f", 1, 2, 1, "A"),
            FunctionMetric("a.py", "f", 4, 8, 2, "A"),
        ]
    )

    new = make_result(
        [
            FunctionMetric("a.py", "f", 14, 18, 3, "A"),
            FunctionMetric("a.py", "f", 11, 12, 1, "A"),
        ]
    )

    rows = {f.key: f for f in compare_analyses(old, new).functions}

    assert rows["a.py::f"].status == "unchanged"
    assert rows["a.py::f#2"].status == "worsened"
    assert rows["a.py::f#2"].delta == 1
