"""report/ tablo ve grafik testleri (FR04.2–FR04.4, FR05.1–FR05.2)."""

import pandas as pd

from codelens.analysis.complexity import ModuleMetric
from codelens.models import FunctionMetric, SecurityFinding
from codelens.report.charts import rank_chart, severity_chart
from codelens.report.tables import (
    ALL_FILES,
    RANKS,
    complexity_table,
    filter_by_file,
    findings_table,
    highlight_complex,
    module_table,
    rank_counts,
    severity_counts,
)


def _fm(path: str, name: str, cc: int, rank: str, line: int = 1) -> FunctionMetric:
    return FunctionMetric(path, name, line, line + 1, cc, rank)


FUNCTIONS = [
    _fm("a.py", "low", 2, "A", 1),
    _fm("b.py", "high", 11, "C", 5),
    _fm("a.py", "mid", 10, "B", 9),
    _fm("b.py", "tiny", 1, "A", 20),
]


def test_complexity_table_sorted_descending():
    table = complexity_table(FUNCTIONS)
    assert list(table.columns) == ["Dosya", "Fonksiyon", "Satır", "CC", "Rank", "Karmaşık"]
    assert table.iloc[0]["Fonksiyon"] == "high"
    assert list(table["CC"]) == [11, 10, 2, 1]


def test_complex_flag_boundary():
    table = complexity_table(FUNCTIONS).set_index("Fonksiyon")
    assert bool(table.loc["high", "Karmaşık"]) is True
    assert bool(table.loc["mid", "Karmaşık"]) is False


def test_filter_by_file():
    table = complexity_table(FUNCTIONS)
    only_a = filter_by_file(table, "a.py")
    assert set(only_a["Dosya"]) == {"a.py"}
    assert len(only_a) == 2
    assert len(filter_by_file(table, ALL_FILES)) == 4


def test_highlight_only_above_10():
    table = complexity_table(FUNCTIONS)
    styles = {row["Fonksiyon"]: highlight_complex(row) for _, row in table.iterrows()}
    assert styles["high"][0].startswith("background-color")
    assert styles["mid"] == [""] * len(table.columns)


def test_rank_counts_match_table():
    table = complexity_table(FUNCTIONS)
    counts = rank_counts(table).set_index("Rank")["Fonksiyon sayısı"]
    assert list(counts.index) == RANKS
    for rank in RANKS:
        assert counts[rank] == (table["Rank"] == rank).sum()


def test_empty_tables():
    table = complexity_table([])
    assert table.empty
    assert rank_counts(table)["Fonksiyon sayısı"].sum() == 0
    assert findings_table([]).empty


FINDINGS = [
    SecurityFinding("a.py", 3, "B602", "shell", "HIGH", "HIGH"),
    SecurityFinding("a.py", 4, "B101", "assert", "LOW", "HIGH"),
    SecurityFinding("b.py", 1, "B404", "subprocess", "LOW", "HIGH"),
]


def test_findings_table_columns():
    table = findings_table(FINDINGS)
    assert list(table.columns) == ["Dosya", "Satır", "Kural", "Açıklama", "Severity", "Confidence"]
    assert len(table) == 3


def test_severity_counts_match_list():
    counts = severity_counts(FINDINGS).set_index("Severity")["Bulgu sayısı"]
    assert counts.to_dict() == {"HIGH": 1, "MEDIUM": 0, "LOW": 2}
    assert counts.sum() == len(findings_table(FINDINGS))


def test_charts_use_count_tables():
    counts = rank_counts(complexity_table(FUNCTIONS))
    chart = rank_chart(counts)
    pd.testing.assert_frame_equal(chart.data, counts)
    sev = severity_counts(FINDINGS)
    pd.testing.assert_frame_equal(severity_chart(sev).data, sev)


def test_module_table():
    table = module_table([ModuleMetric("a.py", 10, 8, 1, 75.5, 2)])
    assert table.iloc[0].to_dict() == {
        "Dosya": "a.py",
        "Satır": 10,
        "Kod satırı": 8,
        "Yorum": 1,
        "MI": 75.5,
        "Fonksiyon": 2,
    }
