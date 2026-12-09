"""AC-05.10 / AC-06.6: ai/ modülü yüklenen veya önerilen kodu hiçbir koşulda çalıştırmaz."""

import ast
from pathlib import Path

FORBIDDEN_CALLS = {"exec", "eval", "compile", "__import__"}
AI_DIR = Path(__file__).resolve().parents[2] / "codelens" / "ai"


def _called_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }


def test_ai_module_never_executes_code():
    files = sorted(AI_DIR.glob("*.py"))
    assert files, "ai/ klasörü bulunamadı"
    for path in files:
        assert not (_called_names(path) & FORBIDDEN_CALLS), path.name
