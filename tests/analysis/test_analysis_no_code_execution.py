"""analysis/ ve report/ yüklenen kodu hiçbir koşulda çalıştırmaz (statik kontrol)."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "codelens"
MODULE_DIRS = [ROOT / "analysis", ROOT / "report"]
FORBIDDEN_CALLS = {"exec", "eval", "compile", "__import__"}
FORBIDDEN_MODULES = {"importlib", "runpy", "subprocess"}


def _hits(tree: ast.AST) -> list[tuple[int, str]]:
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in FORBIDDEN_CALLS:
                hits.append((node.lineno, node.func.id))
        if isinstance(node, ast.Import):
            names = [alias.name.split(".")[0] for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [(node.module or "").split(".")[0]]
        else:
            continue
        hits += [(node.lineno, name) for name in names if name in FORBIDDEN_MODULES]
    return hits


def test_analysis_and_report_never_execute_code():
    problems = []
    for folder in MODULE_DIRS:
        for path in sorted(folder.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            problems += [f"{path.name}:{line} {name}" for line, name in _hits(tree)]
    assert not problems, problems
