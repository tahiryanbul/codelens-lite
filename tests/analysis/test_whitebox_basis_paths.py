"""K2 Phase 4 white-box testleri: McCabe basis path testleri.

Akış grafikleri, yol tabloları ve elle CC hesabı: docs/phase4/K2-whitebox-mccabe.md
Her test adı yol numarasını taşır (P1, P2, ...). Uygulanamayan yolların gerekçesi
dokümanda yazılıdır.
"""

import pytest

from codelens.analysis.score import _candidate_reasons, compute_score
from codelens.models import FunctionMetric, ScoreBreakdown, SecurityFinding


def _finding(severity: str) -> SecurityFinding:
    return SecurityFinding("a.py", 1, "B000", "x", severity, "HIGH")


def _function(cc: int) -> FunctionMetric:
    return FunctionMetric("a.py", f"f{cc}", 1, 2, cc, "A")


# ------------------------------------------------------------------ compute_score
# V(G) = 7. Üç üreteç aynı `findings` listesini dolaştığı için uygulanabilir
# doğrusal bağımsız yol sayısı 4'tür (P1–P4); P5–P7 uygulanamaz.


def test_compute_score_p1_no_findings_all_loops_skipped():
    # 1 → 2 → 5 → 8 → 11: üç üreteç de hiç dönmez
    breakdown = compute_score([], [])
    assert (breakdown.high, breakdown.medium, breakdown.low) == (0, 0, 0)
    assert breakdown.score == 100


def test_compute_score_p2_single_high():
    # H üreteci: 3 → 4 (doğru); M ve L üreteçleri: 6 → 5, 9 → 8 (yanlış)
    breakdown = compute_score([], [_finding("HIGH")])
    assert (breakdown.high, breakdown.medium, breakdown.low) == (1, 0, 0)
    assert breakdown.security_penalty == 20
    assert breakdown.score == 80


def test_compute_score_p3_single_medium():
    # H üreteci: 3 → 2 (yanlış); M üreteci: 6 → 7 (doğru); L üreteci: 9 → 8
    breakdown = compute_score([], [_finding("MEDIUM")])
    assert (breakdown.high, breakdown.medium, breakdown.low) == (0, 1, 0)
    assert breakdown.score == 92


def test_compute_score_p4_single_low():
    # H ve M üreteçleri yanlış dal, L üreteci: 9 → 10 (doğru)
    breakdown = compute_score([], [_finding("LOW")])
    assert (breakdown.high, breakdown.medium, breakdown.low) == (0, 0, 1)
    assert breakdown.score == 98


# Radon'un saymadığı gizli dallar: min()/max() kırpmaları.
# Basis path testleri bunları kapsamaz; sınır değer testleriyle tamamlanır.
# Not: cc cezası için min() ve skor için max(0, ·)/min(100, ·) hiçbir zaman
# kırpma yapmaz (50·R_cc ≤ 50 ve 100 − 50 − 50 = 0); bunlar savunma amaçlıdır.
# Gerçekten kırpan tek dal güvenlik cezasındaki min(50, ·)'dir.
@pytest.mark.parametrize(
    ("functions", "findings", "cc_penalty", "security_penalty", "score"),
    [
        ([], [], 0, 0, 100),  # alt sınır: ceza yok
        ([_function(11)], [], 50, 0, 50),  # cc cezası tam tavanda (kırpmasız)
        ([], [_finding("HIGH")] * 2, 0, 40, 60),  # güvenlik tavanın altında
        ([], [_finding("HIGH")] * 3, 0, 50, 50),  # güvenlik min(): 60 -> 50
        ([_function(11)], [_finding("HIGH")] * 3, 50, 50, 0),  # skor alt sınırı
    ],
)
def test_compute_score_hidden_clamp_branches(
    functions, findings, cc_penalty, security_penalty, score
):
    breakdown = compute_score(functions, findings)
    assert breakdown.cc_penalty == cc_penalty
    assert breakdown.security_penalty == security_penalty
    assert breakdown.score == score


# ------------------------------------------------------------- _candidate_reasons
# V(G) = 6. `for` döngüsü her zaman 3 kez, liste üreteci her zaman 4 kez döner;
# bu yüzden uygulanabilir doğrusal bağımsız yol sayısı 4'tür (P1–P4).


def _breakdown(functions, findings) -> ScoreBreakdown:
    return compute_score(functions, findings)


def test_candidate_reasons_p1_no_functions_no_penalty():
    # 1 → 2 → 5 → 6(×3) → 8 → 9 → 8 (×4, hepsi yanlış) → 11
    assert _candidate_reasons(_breakdown([], []), []) == []


def test_candidate_reasons_p2_simple_function_skipped():
    # Üreteç: 2 → 3 → 2 (is_complex yanlış); süzgeçte hiçbir aday kalmaz
    functions = [_function(1)]
    assert _candidate_reasons(_breakdown(functions, []), functions) == []


def test_candidate_reasons_p3_complex_function_counted_and_kept():
    # Üreteç: 3 → 4 (is_complex doğru); süzgeçte CC adayı 9 → 10 ile kalır
    functions = [_function(11)]
    reasons = _candidate_reasons(_breakdown(functions, []), functions)
    assert reasons == [(50.0, "1/1 fonksiyonun CC değeri 10'un üzerinde")]


def test_candidate_reasons_p4_security_candidate_kept():
    # Fonksiyon yok, süzgeçte yalnızca High adayı 9 → 10 ile kalır
    reasons = _candidate_reasons(_breakdown([], [_finding("HIGH")]), [])
    assert reasons == [(20.0, "1 adet High güvenlik bulgusu")]
