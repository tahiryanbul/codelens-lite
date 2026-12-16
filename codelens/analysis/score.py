"""UC-04: 0–100 kalite skoru (formül: docs/phase2/bugra-uc03-04.md, bölüm 2).

Score = 100 − min(50, 50 · R_cc) − min(50, 20H + 8M + 2L)

- R_cc: CC > 10 olan fonksiyon sayısı / toplam fonksiyon sayısı (fonksiyon yoksa 0)
- H, M, L: Bandit High / Medium / Low bulgu sayısı
- Sonuç 0–100'e kırpılır ve tam sayıya yuvarlanır (.5 yukarı).
"""

from __future__ import annotations

import math

from codelens.models import FunctionMetric, ScoreBreakdown, SecurityFinding

MAX_PENALTY = 50.0
WEIGHTS: dict[str, int] = {"HIGH": 20, "MEDIUM": 8, "LOW": 2}
REASON_THRESHOLD = 50  # skor bunun ALTINDAYSA nedenler listelenir (FR05.4)
MAX_REASONS = 3


def complex_ratio(functions: list[FunctionMetric]) -> float:
    """R_cc: karmaşık fonksiyonların oranı, 0–1."""
    if not functions:
        return 0.0
    return sum(1 for f in functions if f.is_complex) / len(functions)


def _round_half_up(value: float) -> int:
    return math.floor(value + 0.5)


def compute_score(
    functions: list[FunctionMetric], findings: list[SecurityFinding]
) -> ScoreBreakdown:
    """Kalite skorunu ve bileşenlerini hesaplar (FR05.3)."""
    ratio = complex_ratio(functions)
    high = sum(1 for f in findings if f.severity == "HIGH")
    medium = sum(1 for f in findings if f.severity == "MEDIUM")
    low = sum(1 for f in findings if f.severity == "LOW")

    cc_penalty = min(MAX_PENALTY, MAX_PENALTY * ratio)
    raw_security = WEIGHTS["HIGH"] * high + WEIGHTS["MEDIUM"] * medium + WEIGHTS["LOW"] * low
    security_penalty = min(MAX_PENALTY, float(raw_security))

    raw_score = 100.0 - cc_penalty - security_penalty
    score = _round_half_up(max(0.0, min(100.0, raw_score)))
    return ScoreBreakdown(
        score=score,
        complex_ratio=ratio,
        cc_penalty=cc_penalty,
        security_penalty=security_penalty,
        high=high,
        medium=medium,
        low=low,
    )


def _candidate_reasons(
    breakdown: ScoreBreakdown, functions: list[FunctionMetric]
) -> list[tuple[float, str]]:
    """(puan kaybı, açıklama) çiftleri; kayıp > 0 olanlar."""
    complex_count = sum(1 for f in functions if f.is_complex)
    severity_parts = [
        ("HIGH", breakdown.high, "High"),
        ("MEDIUM", breakdown.medium, "Medium"),
        ("LOW", breakdown.low, "Low"),
    ]
    candidates: list[tuple[float, str]] = [
        (
            breakdown.cc_penalty,
            f"{complex_count}/{len(functions)} fonksiyonun CC değeri 10'un üzerinde",
        )
    ]
    for key, count, label in severity_parts:
        candidates.append((float(WEIGHTS[key] * count), f"{count} adet {label} güvenlik bulgusu"))
    return [c for c in candidates if c[0] > 0]


def score_reasons(breakdown: ScoreBreakdown, functions: list[FunctionMetric]) -> list[str]:
    """Skor 50'nin altındaysa puanı en çok düşüren en fazla 3 neden (FR05.4).

    Güvenlik bileşenleri 50 puan tavanından önceki ham katkılarıyla sıralanır.
    Skor 50 ve üstündeyse boş liste döner.
    """
    if breakdown.score >= REASON_THRESHOLD:
        return []
    candidates = sorted(_candidate_reasons(breakdown, functions), key=lambda c: -c[0])
    return [f"{text} (−{round(points, 1):g} puan)" for points, text in candidates[:MAX_REASONS]]
