from dataclasses import dataclass

from codelens.models import AnalysisResult, FunctionMetric


@dataclass(frozen=True)
class FunctionComparison:
    key: str
    old_cc: int | None
    new_cc: int | None
    delta: int | None
    status: str


@dataclass(frozen=True)
class ComparisonResult:
    old_score: int
    new_score: int
    score_delta: int
    functions: list[FunctionComparison]
    security_delta: dict[str, int]
    different_projects: bool


def compare_function(key, old_cc, new_cc) -> FunctionComparison:
    """Compare complexity values for a single function."""
    if old_cc is None:
        status = "added"
        delta = None
    elif new_cc is None:
        status = "deleted"
        delta = None
    else:
        delta = new_cc - old_cc

        if delta < 0:
            status = "improved"
        elif delta > 0:
            status = "worsened"
        else:
            status = "unchanged"

    return FunctionComparison(
        key=key,
        old_cc=old_cc,
        new_cc=new_cc,
        delta=delta,
        status=status,
    )


def _index_functions(
    functions: list[FunctionMetric],
) -> dict[str, int]:
    """Preserve repeated function names in source order."""
    indexed: dict[str, int] = {}
    counts: dict[str, int] = {}

    for metric in sorted(functions, key=lambda m: (m.key, m.lineno, m.endline)):
        base_key = metric.key
        counts[base_key] = counts.get(base_key, 0) + 1
        occurrence = counts[base_key]
        key = base_key if occurrence == 1 else f"{base_key}#{occurrence}"
        indexed[key] = metric.complexity

    return indexed


def compare_functions(
    old: AnalysisResult,
    new: AnalysisResult,
) -> list[FunctionComparison]:
    """Match functions by file path and function name."""
    old_functions = _index_functions(old.functions)
    new_functions = _index_functions(new.functions)

    keys = sorted(old_functions.keys() | new_functions.keys())

    return [
        compare_function(
            key,
            old_functions.get(key),
            new_functions.get(key),
        )
        for key in keys
    ]


def compare_analyses(
    old: AnalysisResult,
    new: AnalysisResult,
) -> ComparisonResult:
    """Compare two historical analysis results."""
    return ComparisonResult(
        old_score=old.score.score,
        new_score=new.score.score,
        score_delta=new.score.score - old.score.score,
        functions=compare_functions(old, new),
        security_delta={
            "HIGH": new.score.high - old.score.high,
            "MEDIUM": new.score.medium - old.score.medium,
            "LOW": new.score.low - old.score.low,
        },
        different_projects=old.project_name != new.project_name,
    )
