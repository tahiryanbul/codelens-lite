"""UC-03: Radon ile fonksiyon bazlı cyclomatic complexity (CC) hesabı.

Yüklenen kod yalnızca metin olarak Radon'a verilir; hiçbir koşulda çalıştırılmaz.
Radon `cc_visit` kodu `ast` ile ayrıştırır, `exec`/`import` yapmaz.
"""

from __future__ import annotations

from dataclasses import dataclass

from radon.complexity import cc_rank, cc_visit
from radon.metrics import mi_visit
from radon.raw import analyze
from radon.visitors import Class, Function

from codelens.models import FunctionMetric, SourceFile


@dataclass(frozen=True)
class ModuleMetric:
    """Dosya düzeyi metrikler (FR04.5). Yalnızca K2'nin rapor ekranında kullanılır."""

    file_path: str
    loc: int  # toplam satır
    sloc: int  # kaynak kod satırı
    comments: int  # yorum satırı
    maintainability: float  # Radon maintainability index, 0–100
    function_count: int


def _inner_class_methods(classes: list[Class]) -> list[Function]:
    """İç içe sınıfların metotları (Radon bunları üst düzey listeye koymaz)."""
    methods: list[Function] = []
    for cls in classes:
        for inner in cls.inner_classes:
            methods.extend(inner.methods)
            methods.extend(_inner_class_methods([inner]))
    return methods


def _flatten(blocks: list[Function | Class]) -> list[Function]:
    """Radon bloklarından yalnızca fonksiyon ve metotları alır; sınıf blokları atlanır.

    Radon `cc_visit` üst düzey sınıfların metotlarını zaten ayrı `Function` olarak
    döndürür; `Class.methods` ayrıca eklenirse metotlar iki kez sayılır.
    İç fonksiyonlar (closure) dış fonksiyonun CC'sine dahildir, ayrı satır olmaz.
    """
    functions = [block for block in blocks if not isinstance(block, Class)]
    classes = [block for block in blocks if isinstance(block, Class)]
    return functions + _inner_class_methods(classes)


def _to_metric(file_path: str, block: Function) -> FunctionMetric:
    return FunctionMetric(
        file_path=file_path,
        name=block.fullname,  # metotlarda "Sinif.metot"
        lineno=block.lineno,
        endline=block.endline,
        complexity=block.complexity,
        rank=cc_rank(block.complexity),
    )


def file_complexity(source: SourceFile) -> list[FunctionMetric]:
    """Tek dosyanın fonksiyon metrikleri. Radon ayrıştıramazsa hata fırlatır."""
    blocks = cc_visit(source.content)
    return [_to_metric(source.path, block) for block in _flatten(blocks)]


def analyze_complexity(
    sources: list[SourceFile],
) -> tuple[list[FunctionMetric], list[str]]:
    """Geçerli dosyalardaki tüm fonksiyon ve metotların CC'sini hesaplar (FR04.1).

    Sözdizimi hatalı ya da Radon'un işleyemediği dosyalar atlanır ve uyarı listesine
    eklenir; diğer dosyalar analiz edilmeye devam eder (FR04.6).
    Dönüş: (fonksiyon metrikleri CC'ye göre azalan sırada, uyarılar)
    """
    functions: list[FunctionMetric] = []
    warnings: list[str] = []
    for source in sources:
        if not source.is_valid:
            warnings.append(f"{source.path}: sözdizimi hatası nedeniyle analiz edilmedi.")
            continue
        try:
            functions.extend(file_complexity(source))
        except Exception as exc:  # noqa: BLE001 - Radon'un her hatası dosyayı atlatır
            warnings.append(f"{source.path}: karmaşıklık analizi yapılamadı ({exc}).")
    functions.sort(key=lambda m: (-m.complexity, m.file_path, m.lineno))
    return functions, warnings


def module_metrics(
    sources: list[SourceFile], functions: list[FunctionMetric]
) -> list[ModuleMetric]:
    """Geçerli dosyalar için satır sayıları ve maintainability index (FR04.5).

    Radon'un işleyemediği dosya burada sessizce atlanır; uyarısı zaten
    `analyze_complexity` tarafından üretilir.
    """
    counts: dict[str, int] = {}
    for metric in functions:
        counts[metric.file_path] = counts.get(metric.file_path, 0) + 1
    result: list[ModuleMetric] = []
    for source in sources:
        if not source.is_valid:
            continue
        try:
            raw = analyze(source.content)
            mi = mi_visit(source.content, multi=True)
        except Exception:  # noqa: BLE001  # nosec B112
            continue
        result.append(
            ModuleMetric(
                file_path=source.path,
                loc=raw.loc,
                sloc=raw.sloc,
                comments=raw.comments,
                maintainability=round(float(mi), 1),
                function_count=counts.get(source.path, 0),
            )
        )
    return result
