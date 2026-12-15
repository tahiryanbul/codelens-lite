"""UC-03 + UC-04 akışını tek çağrıda birleştirir; app.py yalnızca bunu kullanır."""

from __future__ import annotations

import hashlib

from codelens.analysis.complexity import analyze_complexity
from codelens.analysis.score import compute_score
from codelens.analysis.security import scan_security
from codelens.models import AnalysisResult, SourceFile


def fingerprint(sources: list[SourceFile]) -> str:
    """Yüklenen kodun SHA-256 parmak izi (dosya sırasından bağımsız).

    UC-07/08'de aynı kodun farklı analizlerini eşlemek için kullanılır.
    """
    digest = hashlib.sha256()
    for source in sorted(sources, key=lambda s: s.path):
        digest.update(source.path.encode("utf-8"))
        digest.update(b"\x00")
        digest.update(source.content.encode("utf-8"))
        digest.update(b"\x00")
    return digest.hexdigest()


def run_analysis(project_name: str, sources: list[SourceFile]) -> AnalysisResult:
    """Kaynakları analiz eder ve K4'ün kaydedeceği AnalysisResult'ı döndürür."""
    functions, warnings = analyze_complexity(sources)
    findings = scan_security(sources)
    return AnalysisResult(
        project_name=project_name,
        fingerprint=fingerprint(sources),
        file_paths=[source.path for source in sources if source.is_valid],
        functions=functions,
        findings=findings,
        score=compute_score(functions, findings),
        warnings=warnings,
    )
