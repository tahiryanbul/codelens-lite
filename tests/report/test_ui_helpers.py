"""Görünüm yardımcıları: skor bandı ve karşılaştırma tablosundaki CC biçimi."""

import math

import pytest

from codelens.history.ui import format_cc
from codelens.report.view import score_band


@pytest.mark.parametrize(
    ("score", "label"),
    [(100, "İyi"), (80, "İyi"), (79, "Orta"), (50, "Orta"), (49, "Zayıf"), (0, "Zayıf")],
)
def test_score_band_boundaries(score, label):
    assert score_band(score)[0] == label


@pytest.mark.parametrize(
    ("value", "signed", "expected"),
    [
        (3, False, "3"),
        (3.0, False, "3"),
        (None, False, "–"),
        (math.nan, True, "–"),
        (2, True, "+2"),
        (-1, True, "-1"),
        (0, True, "0"),
    ],
)
def test_format_cc(value, signed, expected):
    assert format_cc(value, signed=signed) == expected
