"""UC-04 kalite skoru testleri (T-04.1–T-04.3; formül örnekleri bölüm 2)."""

import pytest

from codelens.analysis.score import compute_score, score_reasons
from codelens.models import FunctionMetric, SecurityFinding


def _functions(total: int, complex_count: int) -> list[FunctionMetric]:
    return [
        FunctionMetric("f.py", f"f{i}", i + 1, i + 1, 11 if i < complex_count else 1, "A")
        for i in range(total)
    ]


def _findings(high: int = 0, medium: int = 0, low: int = 0) -> list[SecurityFinding]:
    result = []
    for severity, count in (("HIGH", high), ("MEDIUM", medium), ("LOW", low)):
        result += [SecurityFinding("f.py", 1, "B000", "x", severity, "HIGH")] * count
    return result


# Elle hesaplanmış örnekler (bugra-uc03-04.md bölüm 2 tablosu)
@pytest.mark.parametrize(
    ("example", "total", "complex_count", "findings", "expected"),
    [
        (1, 8, 0, {}, 100),
        (2, 10, 3, {"medium": 1, "low": 2}, 73),
        (3, 4, 2, {"high": 1}, 55),
        (4, 5, 5, {"high": 3}, 0),
        (5, 0, 0, {"high": 1}, 80),
        (6, 3, 0, {"high": 1, "medium": 1, "low": 2}, 68),
    ],
)
def test_documented_examples(example, total, complex_count, findings, expected):
    breakdown = compute_score(_functions(total, complex_count), _findings(**findings))
    assert breakdown.score == expected, f"örnek {example}"


# T-04.1: sınır değerler, skor asla 0–100 dışına çıkmaz (BVA)
def test_perfect_code_scores_100():
    breakdown = compute_score(_functions(5, 0), [])
    assert breakdown.score == 100
    assert breakdown.cc_penalty == 0
    assert breakdown.security_penalty == 0


def test_worst_code_scores_0_not_negative():
    breakdown = compute_score(_functions(3, 3), _findings(high=10, medium=10, low=10))
    assert breakdown.score == 0
    assert breakdown.cc_penalty == 50
    assert breakdown.security_penalty == 50


def test_empty_input_scores_100():
    breakdown = compute_score([], [])
    assert breakdown.score == 100
    assert breakdown.complex_ratio == 0


@pytest.mark.parametrize("high", [0, 1, 2, 3, 4, 100])
@pytest.mark.parametrize("complex_count", [0, 1, 2, 3])
def test_score_always_within_range(high, complex_count):
    score = compute_score(_functions(3, complex_count), _findings(high=high)).score
    assert 0 <= score <= 100


def test_security_penalty_cap_at_three_high():
    # 3 High = 60 ham ceza, 50'de kesilir
    assert compute_score([], _findings(high=2)).security_penalty == 40
    assert compute_score([], _findings(high=3)).security_penalty == 50


def test_counts_in_breakdown():
    breakdown = compute_score([], _findings(high=1, medium=2, low=3))
    assert (breakdown.high, breakdown.medium, breakdown.low) == (1, 2, 3)


def test_fractional_score_is_rounded():
    # 1/3 karmaşık -> ceza 16.67 -> 83.33 -> 83
    assert compute_score(_functions(3, 1), []).score == 83
    # 1/8 karmaşık -> ceza 6.25 -> 93.75 -> 94
    assert compute_score(_functions(8, 1), []).score == 94


def test_half_rounds_up():
    # 1/4 karmaşık + 1 L: 100 - 12.5 - 2 = 85.5 -> 86
    assert compute_score(_functions(4, 1), _findings(low=1)).score == 86


# T-04.3: nedenler yalnızca skor < 50 iken (BVA)
def test_reasons_listed_at_49():
    # 21/50 karmaşık (−21) + 1 H, 1 M, 1 L (−30) -> 100 − 21 − 30 = 49
    breakdown = compute_score(_functions(50, 21), _findings(high=1, medium=1, low=1))
    assert breakdown.score == 49
    reasons = score_reasons(breakdown, _functions(50, 21))
    assert 1 <= len(reasons) <= 3
    assert "CC" in reasons[0]


def test_no_reasons_at_50():
    breakdown = compute_score(_functions(50, 20), _findings(high=1, medium=1, low=1))
    assert breakdown.score == 50
    assert score_reasons(breakdown, _functions(50, 20)) == []


def test_reasons_are_top_three_sorted():
    functions = _functions(2, 1)  # −25
    findings = _findings(high=2, medium=1, low=1)  # 40, 8, 2
    breakdown = compute_score(functions, findings)
    reasons = score_reasons(breakdown, functions)
    assert len(reasons) == 3
    assert reasons[0].startswith("2 adet High")
    assert reasons[1].startswith("1/2 fonksiyonun")
    assert reasons[2].startswith("1 adet Medium")


def test_zero_penalty_parts_not_listed():
    functions = _functions(1, 1)  # −50
    breakdown = compute_score(functions, _findings(high=3))  # −60 -> 50 tavan
    assert breakdown.score == 0
    assert score_reasons(breakdown, functions) == [
        "3 adet High güvenlik bulgusu (−60 puan)",
        "1/1 fonksiyonun CC değeri 10'un üzerinde (−50 puan)",
    ]
