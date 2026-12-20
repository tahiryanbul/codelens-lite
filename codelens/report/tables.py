"""UC-03/04 rapor tabloları. Streamlit'ten bağımsızdır, birim testle doğrulanır."""

from __future__ import annotations

import pandas as pd

from codelens.analysis.complexity import ModuleMetric
from codelens.models import CC_THRESHOLD, FunctionMetric, SecurityFinding

RANKS = ["A", "B", "C", "D", "E", "F"]
SEVERITIES = ["HIGH", "MEDIUM", "LOW"]
ALL_FILES = "Tüm dosyalar"

COMPLEXITY_COLUMNS = ["Dosya", "Fonksiyon", "Satır", "CC", "Rank", "Karmaşık"]
FINDING_COLUMNS = ["Dosya", "Satır", "Kural", "Açıklama", "Severity", "Confidence"]
MODULE_COLUMNS = ["Dosya", "Satır", "Kod satırı", "Yorum", "MI", "Fonksiyon"]


def complexity_table(functions: list[FunctionMetric]) -> pd.DataFrame:
    """Fonksiyon tablosu, CC'ye göre azalan sırada (FR04.2)."""
    rows = [
        {
            "Dosya": f.file_path,
            "Fonksiyon": f.name,
            "Satır": f.lineno,
            "CC": f.complexity,
            "Rank": f.rank,
            "Karmaşık": f.is_complex,
        }
        for f in functions
    ]
    table = pd.DataFrame(rows, columns=COMPLEXITY_COLUMNS)
    return table.sort_values(
        ["CC", "Dosya", "Satır"], ascending=[False, True, True], kind="stable"
    ).reset_index(drop=True)


def filter_by_file(table: pd.DataFrame, file_path: str) -> pd.DataFrame:
    """Yalnızca seçilen dosyanın satırlarını bırakır (FR04.2)."""
    if file_path == ALL_FILES:
        return table
    return table[table["Dosya"] == file_path].reset_index(drop=True)


def highlight_complex(row: pd.Series) -> list[str]:
    """CC > 10 olan satırı vurgular (FR04.3). CC = 10 vurgulanmaz."""
    color = "background-color: rgba(232, 115, 31, 0.18)" if row["CC"] > CC_THRESHOLD else ""
    return [color] * len(row)


def rank_counts(table: pd.DataFrame) -> pd.DataFrame:
    """Rank başına fonksiyon sayısı; tüm rank'ler sıfır olsa da listelenir (FR04.4)."""
    counts = table["Rank"].value_counts() if not table.empty else pd.Series(dtype=int)
    return pd.DataFrame({"Rank": RANKS, "Fonksiyon sayısı": [int(counts.get(r, 0)) for r in RANKS]})


def findings_table(findings: list[SecurityFinding]) -> pd.DataFrame:
    """Güvenlik bulguları tablosu (FR05.1)."""
    rows = [
        {
            "Dosya": f.file_path,
            "Satır": f.line,
            "Kural": f.test_id,
            "Açıklama": f.description,
            "Severity": f.severity,
            "Confidence": f.confidence,
        }
        for f in findings
    ]
    return pd.DataFrame(rows, columns=FINDING_COLUMNS)


def severity_counts(findings: list[SecurityFinding]) -> pd.DataFrame:
    """Severity başına bulgu sayısı (FR05.2)."""
    counts = {s: 0 for s in SEVERITIES}
    for finding in findings:
        counts[finding.severity] += 1
    return pd.DataFrame({"Severity": SEVERITIES, "Bulgu sayısı": list(counts.values())})


def module_table(modules: list[ModuleMetric]) -> pd.DataFrame:
    """Dosya düzeyi metrikler (FR04.5)."""
    rows = [
        {
            "Dosya": m.file_path,
            "Satır": m.loc,
            "Kod satırı": m.sloc,
            "Yorum": m.comments,
            "MI": m.maintainability,
            "Fonksiyon": m.function_count,
        }
        for m in modules
    ]
    return pd.DataFrame(rows, columns=MODULE_COLUMNS)
