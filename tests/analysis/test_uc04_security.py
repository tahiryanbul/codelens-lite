"""UC-04 Bandit taraması testleri (T-04.4, T-04.5) ve ADR-002 doğrulaması."""

import os
from pathlib import Path

import pytest

from codelens.analysis import security
from codelens.analysis.pipeline import fingerprint, run_analysis
from codelens.analysis.security import count_by_severity, scan_security
from codelens.models import SourceFile

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def _source(path: str, content: str) -> SourceFile:
    return SourceFile(path=path, content=content, line_count=len(content.splitlines()))


@pytest.fixture(scope="module")
def bandit_sample() -> SourceFile:
    return _source("pkg/bandit_samples.py", (FIXTURES / "bandit_samples.py").read_text("utf-8"))


# T-04.4: bilinen Bandit bulguları (EP)
def test_known_bandit_findings(bandit_sample):
    findings = scan_security([bandit_sample])
    found = {(f.test_id, f.severity) for f in findings}
    assert found == {("B404", "LOW"), ("B602", "HIGH"), ("B307", "MEDIUM"), ("B101", "LOW")}
    assert count_by_severity(findings) == {"HIGH": 1, "MEDIUM": 1, "LOW": 2}


def test_findings_keep_original_path_and_line(bandit_sample):
    findings = scan_security([bandit_sample])
    assert {f.file_path for f in findings} == {"pkg/bandit_samples.py"}
    b602 = next(f for f in findings if f.test_id == "B602")
    assert b602.line == 13
    assert b602.description


def test_findings_sorted_high_first(bandit_sample):
    severities = [f.severity for f in scan_security([bandit_sample])]
    assert severities == ["HIGH", "MEDIUM", "LOW", "LOW"]


def test_bandit_sample_scores_68(bandit_sample):
    result = run_analysis("ornek", [bandit_sample])
    assert result.score.score == 68
    assert len(result.functions) == 3


# T-04.5: temiz kod (EP)
def test_clean_code_has_no_findings():
    assert scan_security([_source("clean.py", "def f(x):\n    return x + 1\n")]) == []


def test_no_valid_sources_returns_empty():
    bad = SourceFile("bad.py", "def f(:\n", 1, syntax_error="x")
    assert scan_security([bad]) == []
    assert scan_security([]) == []


def test_invalid_sources_are_not_scanned(bandit_sample):
    bad = SourceFile("bad.py", "eval('1')\n", 1, syntax_error="x")
    findings = scan_security([bad, bandit_sample])
    assert "bad.py" not in {f.file_path for f in findings}


def test_multiple_files_mapped_back():
    a = _source("a.py", "x = eval('1')\n")
    b = _source("dir/b.py", "assert True\n")
    paths = {f.file_path for f in scan_security([a, b])}
    assert paths == {"a.py", "dir/b.py"}


@pytest.mark.parametrize(
    ("level", "expected"),
    [("HIGH", "HIGH"), ("medium", "MEDIUM"), ("LOW", "LOW"), ("UNDEFINED", "LOW")],
)
def test_severity_normalization(level, expected):
    assert security._normalize(level) == expected


# ADR-002: geçici dosyalar kullanıcı yolunu kullanmaz ve tarama sonrası silinir
def test_temp_files_use_index_names_and_are_removed(monkeypatch):
    seen: list[str] = []
    original = security._run_bandit

    def spy(paths):
        seen.extend(paths)
        return original(paths)

    monkeypatch.setattr(security, "_run_bandit", spy)
    scan_security([_source("../../etc/evil.py", "x = 1\n"), _source("b.py", "y = 2\n")])
    assert [os.path.basename(p) for p in seen] == ["0.py", "1.py"]
    assert all(not os.path.exists(p) for p in seen)
    assert not os.path.exists(os.path.dirname(seen[0]))


def test_scanned_code_is_not_executed(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    code = "open('kanit.txt', 'w').write('x')\n"
    scan_security([_source("x.py", code)])
    assert not (tmp_path / "kanit.txt").exists()


# Pipeline
def test_fingerprint_is_order_independent():
    a, b = _source("a.py", "x = 1\n"), _source("b.py", "y = 2\n")
    assert fingerprint([a, b]) == fingerprint([b, a])
    assert fingerprint([a]) != fingerprint([_source("a.py", "x = 2\n")])
    assert len(fingerprint([a])) == 64


def test_run_analysis_collects_everything(bandit_sample):
    bad = SourceFile("bad.py", "def f(:\n", 1, syntax_error="x")
    result = run_analysis("proje.zip", [bandit_sample, bad])
    assert result.project_name == "proje.zip"
    assert result.file_paths == ["pkg/bandit_samples.py"]
    assert len(result.findings) == 4
    assert result.warnings and result.warnings[0].startswith("bad.py")
