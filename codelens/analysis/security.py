"""UC-04: Bandit ile güvenlik taraması (karar: docs/adr/ADR-002-bandit-entegrasyonu.md).

Bandit aynı süreç içinde Python API'si ile çağrılır (subprocess yok). Bandit dosya
yolu istediği için kaynaklar, işletim sisteminin verdiği geçici bir klasöre
`0.py`, `1.py`, ... adlarıyla yazılır, taranır ve klasör hemen silinir.

- Dosya adları kullanıcıdan alınmaz, bu yüzden path traversal mümkün değildir.
- Yazılan dosyalar hiçbir koşulda çalıştırılmaz ya da import edilmez; Bandit de
  kodu yalnızca `ast` ile ayrıştırır.
"""

from __future__ import annotations

import logging
import tempfile
from pathlib import Path

from bandit.core import config as bandit_config
from bandit.core import manager as bandit_manager

from codelens.models import SecurityFinding, Severity, SourceFile

_SEVERITY_ORDER: dict[str, int] = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def _normalize(level: str) -> Severity:
    """Bandit'in UNDEFINED değeri LOW sayılır (models.SecurityFinding)."""
    level = level.upper()
    if level in ("HIGH", "MEDIUM"):
        return level  # type: ignore[return-value]
    return "LOW"


def _write_sources(folder: Path, sources: list[SourceFile]) -> dict[str, str]:
    """Kaynakları sıra numarasıyla yazar; {geçici yol: orijinal yol} döndürür."""
    mapping: dict[str, str] = {}
    for index, source in enumerate(sources):
        target = folder / f"{index}.py"
        target.write_text(source.content, encoding="utf-8")
        mapping[str(target)] = source.path
    return mapping


def _run_bandit(paths: list[str]) -> list:
    """Bandit'i süreç içinde çalıştırır ve ham bulgu listesini döndürür."""
    logging.getLogger("bandit").setLevel(logging.ERROR)
    manager = bandit_manager.BanditManager(bandit_config.BanditConfig(), "file", quiet=True)
    manager.discover_files(paths, recursive=False)
    manager.run_tests()
    return manager.get_issue_list()


def _to_finding(issue, mapping: dict[str, str]) -> SecurityFinding:
    return SecurityFinding(
        file_path=mapping.get(issue.fname, issue.fname),
        line=issue.lineno,
        test_id=issue.test_id,
        description=issue.text,
        severity=_normalize(issue.severity),
        confidence=_normalize(issue.confidence),
    )


def scan_security(sources: list[SourceFile]) -> list[SecurityFinding]:
    """Geçerli kaynak dosyalarda Bandit bulgularını döndürür (FR05.1).

    Sıralama: severity (High → Low), sonra dosya ve satır.
    Sözdizimi hatalı dosyalar taranmaz.
    """
    valid = [source for source in sources if source.is_valid]
    if not valid:
        return []
    with tempfile.TemporaryDirectory(prefix="codelens-") as tmp:
        mapping = _write_sources(Path(tmp), valid)
        issues = _run_bandit(list(mapping))
        findings = [_to_finding(issue, mapping) for issue in issues]
    findings.sort(key=lambda f: (_SEVERITY_ORDER[f.severity], f.file_path, f.line))
    return findings


def count_by_severity(findings: list[SecurityFinding]) -> dict[str, int]:
    """Severity'ye göre bulgu sayıları (FR05.2); her anahtar her zaman vardır."""
    counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for finding in findings:
        counts[finding.severity] += 1
    return counts
