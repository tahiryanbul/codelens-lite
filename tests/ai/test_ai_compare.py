"""UC-06: önerinin doğrulanması ve CC karşılaştırması."""

from codelens.ai.compare import (
    build_suggestion,
    compute_cc,
    defines_function,
    function_name,
    unified_diff,
    verdict,
)
from codelens.models import FunctionMetric

COMPLEX = """def grade(x):
    if x > 90:
        return "A"
    elif x > 80:
        return "B"
    elif x > 70:
        return "C"
    return "F"
"""

SIMPLE = """def grade(x):
    for limit, letter in ((90, "A"), (80, "B"), (70, "C")):
        if x > limit:
            return letter
    return "F"
"""

METRIC = FunctionMetric("g.py", "grade", 1, 8, 4, "A")


def test_compute_cc_known_values():
    assert compute_cc(COMPLEX) == 4
    assert compute_cc(SIMPLE) == 3


def test_compute_cc_invalid_python():
    assert compute_cc("def broken(:\n    pass") is None


def test_compute_cc_uses_max_of_helpers():
    code = COMPLEX + "\n\ndef helper():\n    return 1\n"
    assert compute_cc(code) == 4


def test_reduced():
    s = build_suggestion(METRIC, COMPLEX, SIMPLE, "", 0)
    assert s.suggested_cc == 3
    assert verdict(s) == "reduced"


def test_not_reduced():
    s = build_suggestion(METRIC, COMPLEX, COMPLEX, "", 0)
    assert verdict(s) == "not_reduced"


def test_invalid_suggestion():
    s = build_suggestion(METRIC, COMPLEX, "bu python değil", "", 0)
    assert s.suggested_cc is None
    assert verdict(s) == "invalid"


def test_suggestion_keeps_metadata():
    s = build_suggestion(METRIC, COMPLEX, SIMPLE, "açıklama", 2)
    assert s.function_key == "g.py::grade"
    assert s.original_cc == 4
    assert s.masked_count == 2


def test_unified_diff_shows_changes():
    diff = unified_diff(COMPLEX, SIMPLE)
    assert "-    elif x > 80:" in diff
    assert "+    for limit" in diff


def test_suggestion_without_function_is_rejected():
    # İnceleme sırasında bulundu: "pass" CC=1 ölçülüp "azaldı" sayılıyordu.
    s = build_suggestion(METRIC, COMPLEX, "pass", "", 0)
    assert s.suggested_cc == 1
    assert verdict(s) == "missing_function"


def test_renamed_function_is_rejected():
    s = build_suggestion(METRIC, COMPLEX, "def other(x):\n    return 1", "", 0)
    assert verdict(s) == "missing_function"


def test_method_name_from_key():
    assert function_name("pkg/a.py::Grader.grade") == "grade"
    assert function_name("a.py::top") == "top"


def test_defines_function():
    assert defines_function(SIMPLE, "grade")
    assert not defines_function(SIMPLE, "other")
    assert not defines_function("def broken(:", "broken")
