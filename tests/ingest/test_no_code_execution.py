import ast
from pathlib import Path

INGEST_DIR = Path(__file__).resolve().parents[2] / "codelens" / "ingest"
FORBIDDEN_CALLS = {"exec", "eval", "compile", "__import__"}
FORBIDDEN_MODULES = {"importlib", "runpy", "subprocess"}


def _forbidden_call(node: ast.AST) -> str | None:
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        if node.func.id in FORBIDDEN_CALLS:
            return node.func.id
    return None


def _forbidden_import(node: ast.AST) -> str | None:
    if isinstance(node, ast.Import):
        names = [alias.name.split(".")[0] for alias in node.names]
    elif isinstance(node, ast.ImportFrom):
        names = [(node.module or "").split(".")[0]]
    else:
        return None
    for name in names:
        if name in FORBIDDEN_MODULES:
            return name
    return None


def test_ingest_never_executes_uploaded_code():
    problems = []
    for path in sorted(INGEST_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            hit = _forbidden_call(node) or _forbidden_import(node)
            if hit:
                problems.append(f"{path.name}:{node.lineno} {hit}")
    assert not problems, problems
