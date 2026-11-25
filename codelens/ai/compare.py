"""UC-06: öneriyi orijinal kodla karşılaştırma.

Önerinin karmaşıklığı azaltıp azaltmadığına AI'ın kendi açıklamasıyla değil,
Radon ile ölçülen CC değeriyle karar verilir. Önerilen kod yalnızca ast.parse
ile okunur, hiçbir zaman çalıştırılmaz.
"""

import ast
import difflib
from typing import Literal

from radon.complexity import cc_visit

from codelens.models import FunctionMetric, Suggestion

Verdict = Literal["invalid", "missing_function", "reduced", "not_reduced"]


def compute_cc(code: str) -> int | None:
    """Koddaki en karmaşık fonksiyonun CC'sini döndürür; geçersiz Python ise None.

    Öneri yardımcı fonksiyonlara bölünmüş olabilir. En yüksek CC'yi almak,
    karmaşıklığın başka bir fonksiyona taşınıp azalmış gibi görünmesini engeller.
    """
    try:
        ast.parse(code)
    except SyntaxError:
        return None
    blocks = cc_visit(code)
    if not blocks:
        return 1
    return max(block.complexity for block in blocks)


def build_suggestion(
    metric: FunctionMetric,
    sent_code: str,
    suggested_code: str,
    explanation: str,
    masked_count: int,
) -> Suggestion:
    """Suggestion nesnesini oluşturur.

    original_code alanına AI'a gönderilen (maskelenmiş) kod konur; böylece diff
    yalnızca AI'ın yaptığı değişiklikleri gösterir ve gizli bilgi nesnede tutulmaz.
    """
    return Suggestion(
        function_key=metric.key,
        original_code=sent_code,
        suggested_code=suggested_code,
        explanation=explanation,
        masked_count=masked_count,
        original_cc=metric.complexity,
        suggested_cc=compute_cc(suggested_code),
    )


def function_name(function_key: str) -> str:
    """'pkg/a.py::Sinif.metot' -> 'metot'. Çıkarılan kodda yalnızca metot adı bulunur."""
    return function_key.split("::")[-1].split(".")[-1]


def defines_function(code: str, name: str) -> bool:
    """Kodda verilen adla tanımlanmış bir fonksiyon var mı? (Kod çalıştırılmaz.)"""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    return any(
        isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name == name
        for node in ast.walk(tree)
    )


def verdict(suggestion: Suggestion) -> Verdict:
    if suggestion.suggested_cc is None:
        return "invalid"
    # İnceleme sırasında bulundu: fonksiyonu hiç içermeyen bir öneri CC=1 ölçülüp
    # "azaldı" sayılıyordu. Önce seçilen fonksiyonun öneride var olduğu doğrulanır.
    if not defines_function(
        suggestion.suggested_code, function_name(suggestion.function_key)
    ):
        return "missing_function"
    if suggestion.suggested_cc < suggestion.original_cc:
        return "reduced"
    return "not_reduced"


def unified_diff(original: str, suggested: str) -> str:
    return "\n".join(
        difflib.unified_diff(
            original.splitlines(),
            suggested.splitlines(),
            fromfile="orijinal",
            tofile="öneri",
            lineterm="",
        )
    )
