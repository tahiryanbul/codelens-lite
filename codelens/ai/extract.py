"""UC-05 adım 2: seçilen fonksiyonun kaynak kodunu çıkarma."""

import textwrap

from codelens.models import FunctionMetric, SourceFile


def extract_function_source(source: SourceFile, metric: FunctionMetric) -> str:
    """Fonksiyonun satırlarını (lineno..endline) girintisi düzeltilmiş olarak döndürür.

    Metotlar sınıf içinde girintili olduğu için dedent uygulanır; böylece
    çıkarılan kod tek başına ast.parse ile okunabilir.
    """
    if metric.lineno < 1 or metric.endline < metric.lineno:
        raise ValueError(f"Geçersiz satır aralığı: {metric.lineno}-{metric.endline}")
    lines = source.content.splitlines()
    if metric.endline > len(lines):
        raise ValueError("Fonksiyonun bitiş satırı dosyanın dışında.")
    snippet = "\n".join(lines[metric.lineno - 1 : metric.endline])
    return textwrap.dedent(snippet)
