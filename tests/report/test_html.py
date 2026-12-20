"""Yeni görünümün HTML parçaları: kaçışlama, skor halkası, kartlar ve tablolar."""

import pandas as pd
import pytest

from codelens.history.comparison import FunctionComparison
from codelens.history.ui import comparison_chart_rows, delta_style
from codelens.models import FunctionMetric, ScoreBreakdown, SecurityFinding
from codelens.report import html
from codelens.report.tables import complexity_table

EVIL = '<img src=x onerror="alert(1)">'


def _breakdown(score=71, cc=25.0, sec=4.0):
    return ScoreBreakdown(
        score=score,
        complex_ratio=0.5,
        cc_penalty=cc,
        security_penalty=sec,
        high=0,
        medium=0,
        low=2,
    )


def _finding(severity="LOW", description="Use of assert detected", path="main.py"):
    return SecurityFinding(
        file_path=path,
        line=21,
        test_id="B101",
        description=description,
        severity=severity,
        confidence="HIGH",
    )


def test_score_card_shows_score_band_and_penalties():
    card = html.score_card(_breakdown())
    assert 'aria-label="Kalite skoru 71 / 100"' in card
    assert "Orta" in card
    assert "−25</b> karmaşıklık" in card
    assert "−4</b> güvenlik" in card


@pytest.mark.parametrize(("value", "text"), [(25.0, "25"), (16.666, "16.7"), (0.0, "0")])
def test_format_penalty(value, text):
    assert html.format_penalty(value) == text


def test_score_ring_is_clamped():
    assert "#EEF1F6 0% 100%" in html.score_card(_breakdown(score=0, cc=50, sec=50))
    assert "İyi" in html.score_card(_breakdown(score=100, cc=0, sec=0))


def test_function_table_marks_complex_rows_and_escapes_names():
    functions = [
        FunctionMetric(EVIL, "hesapla_not", 12, 58, 14, "C"),
        FunctionMetric("a.py", EVIL, 1, 3, 2, "A"),
    ]
    out = html.function_table(complexity_table(functions), show_file=True)
    assert "<img" not in out
    assert "&lt;img" in out
    assert out.index("hesapla_not") < out.index("&lt;img src=x")  # CC'ye göre azalan
    assert "#B42318" in out  # CC 14 kırmızı rozet


def test_function_table_hides_file_for_single_file():
    functions = [FunctionMetric("only.py", "f", 3, 5, 1, "A")]
    out = html.function_table(complexity_table(functions), show_file=False)
    assert "only.py" not in out
    assert "satır 3" in out


def test_finding_cards_sorted_by_severity_and_escaped():
    findings = [_finding("LOW"), _finding("HIGH", description=EVIL, path="<b>x</b>.py")]
    out = html.finding_cards(findings)
    assert "<img" not in out and "<b>x" not in out
    assert out.index("YÜKSEK") < out.index("DÜŞÜK")


def test_severity_pills_count_each_level():
    out = html.severity_pills([_finding("LOW"), _finding("LOW"), _finding("HIGH")])
    assert "Yüksek 1" in out and "Orta 0" in out and "Düşük 2" in out


def test_record_cards_escape_and_mark_selected():
    records = [
        {"id": 2, "project_name": EVIL, "label": "<script>", "created_at": "x", "score": 71},
        {"id": 1, "project_name": "a.py", "label": "", "created_at": "x", "score": 40},
    ]
    out = html.record_cards(records, selected_id=1)
    assert "<img" not in out and "<script>" not in out
    assert out.count("cl-record-on") == 1
    assert "71 · Orta" in out and "40 · Zayıf" in out


@pytest.mark.parametrize(
    ("value", "text"),
    [("2026-12-20T13:38:49.614919", "20.12.2026 13:38"), ("bozuk", "bozuk")],
)
def test_format_timestamp(value, text):
    assert html.format_timestamp(value) == text


@pytest.mark.parametrize(
    ("value", "color"), [("-8", "#2C4470"), ("+1", "#B42318"), ("0", None), ("–", None)]
)
def test_delta_style(value, color):
    style = delta_style(value)
    assert (color in style) if color else style == ""


def test_comparison_chart_rows_skip_missing_values():
    rows = comparison_chart_rows(
        [
            FunctionComparison("main.py::f", 22, 14, -8, "improved"),
            FunctionComparison("main.py::g", None, 2, None, "added"),
        ]
    )
    assert list(rows.itertuples(index=False, name=None)) == [
        ("f", "Old", 22),
        ("f", "New", 14),
        ("g", "New", 2),
    ]
    assert comparison_chart_rows([]).empty
    assert isinstance(rows, pd.DataFrame)


def test_comparison_chart_keeps_same_named_functions_apart():
    """PR review (Tahir): farklı dosyalardaki aynı adlı fonksiyonlar tek çubukta birleşmemeli."""
    rows = comparison_chart_rows(
        [
            FunctionComparison("a.py::calculate", 8, 3, -5, "improved"),
            FunctionComparison("b.py::calculate", 2, 6, 4, "worsened"),
            FunctionComparison("b.py::helper", 1, 1, 0, "unchanged"),
        ]
    )
    assert list(rows["Function"].unique()) == ["a.py::calculate", "b.py::calculate", "helper"]
    a_rows = rows[rows["Function"] == "a.py::calculate"]
    b_rows = rows[rows["Function"] == "b.py::calculate"]
    assert list(a_rows["CC"]) == [8, 3]
    assert list(b_rows["CC"]) == [2, 6]


def test_compare_chart_uses_given_rows():
    from codelens.report.charts import compare_chart

    rows = pd.DataFrame({"Function": ["f", "f"], "Analysis": ["Old", "New"], "CC": [3, 2]})
    pd.testing.assert_frame_equal(compare_chart(rows).data, rows)
