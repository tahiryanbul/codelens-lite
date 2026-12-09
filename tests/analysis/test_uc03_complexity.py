"""UC-03 testleri (T-03.x, docs/phase2/bugra-uc03-04.md bölüm 3)."""

from pathlib import Path

import pytest

from codelens.analysis.complexity import analyze_complexity, module_metrics
from codelens.models import FunctionMetric, SourceFile

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def _source(path: str, content: str) -> SourceFile:
    return SourceFile(path=path, content=content, line_count=len(content.splitlines()))


@pytest.fixture(scope="module")
def known_cc() -> dict[str, FunctionMetric]:
    content = (FIXTURES / "known_cc.py").read_text(encoding="utf-8")
    functions, warnings = analyze_complexity([_source("known_cc.py", content)])
    assert warnings == []
    names = [f.name for f in functions]
    assert len(names) == len(set(names)), "aynı fonksiyon iki kez sayılmamalı"
    return {f.name: f for f in functions}


# T-03.2: elle hesaplanmış CC ve rank (EP)
@pytest.mark.parametrize(
    ("name", "cc", "rank"),
    [
        ("cc01_straight", 1, "A"),
        ("cc02_single_if", 2, "A"),
        ("cc02_ternary", 2, "A"),
        ("cc03_if_elif", 3, "A"),
        ("cc03_while", 3, "A"),
        ("cc04_loop_if_and", 4, "A"),
        ("cc04_try_except", 4, "A"),
        ("Grader.grade", 4, "A"),
        ("cc10_boundary", 10, "B"),
        ("cc11_boundary", 11, "C"),
    ],
)
def test_known_cc_values(known_cc, name, cc, rank):
    assert known_cc[name].complexity == cc
    assert known_cc[name].rank == rank


def test_class_block_is_not_in_table(known_cc):
    # Radon Grader sınıfını ayrıca A (5) döndürür; tabloya alınmamalı
    assert "Grader" not in known_cc
    assert len(known_cc) == 10


# T-03.1: CC = 10 vurgulanmaz, CC = 11 vurgulanır (BVA)
def test_cc_threshold_boundary(known_cc):
    assert known_cc["cc10_boundary"].is_complex is False
    assert known_cc["cc11_boundary"].is_complex is True


def test_functions_sorted_by_cc_descending(known_cc):
    functions, _ = analyze_complexity(
        [_source("k.py", (FIXTURES / "known_cc.py").read_text(encoding="utf-8"))]
    )
    values = [f.complexity for f in functions]
    assert values == sorted(values, reverse=True)
    assert functions[0].name == "cc11_boundary"


def test_line_numbers_and_file_path(known_cc):
    metric = known_cc["cc01_straight"]
    assert metric.file_path == "known_cc.py"
    assert metric.lineno < metric.endline
    assert metric.key == "known_cc.py::cc01_straight"


# T-03.3: yalnızca modül düzeyi kod (EP)
def test_module_level_code_has_no_functions():
    source = _source("script.py", "x = 1\nif x:\n    print(x)\n")
    functions, warnings = analyze_complexity([source])
    assert functions == []
    assert warnings == []
    modules = module_metrics([source], functions)
    assert modules[0].function_count == 0
    assert modules[0].loc == 3


# T-03.4: sınıf + metotlar, iç içe sınıf (EP)
def test_method_names_use_class_prefix():
    code = (
        "class Outer:\n"
        "    def a(self):\n"
        "        return 1\n"
        "    class Inner:\n"
        "        def b(self):\n"
        "            return 2\n"
    )
    functions, _ = analyze_complexity([_source("m.py", code)])
    assert sorted(f.name for f in functions) == ["Inner.b", "Outer.a"]


def test_methods_are_not_counted_twice():
    # Radon metotları hem üst düzeyde hem Class.methods içinde döndürür
    code = "class A:\n    def m(self):\n        return 1\n    def n(self):\n        return 2\n"
    functions, _ = analyze_complexity([_source("c.py", code)])
    assert sorted(f.name for f in functions) == ["A.m", "A.n"]


def test_async_function_is_measured():
    code = "async def f(x):\n    if x:\n        return 1\n    return 0\n"
    functions, _ = analyze_complexity([_source("a.py", code)])
    assert functions[0].name == "f"
    assert functions[0].complexity == 2


def test_nested_function_counted_in_outer():
    code = "def outer(x):\n    def inner(y):\n        return y if y else 0\n    return inner(x)\n"
    functions, _ = analyze_complexity([_source("n.py", code)])
    assert [f.name for f in functions] == ["outer"]


# T-03.5: işlenemeyen dosya atlanır, diğerleri analiz edilir (hata)
def test_invalid_source_is_skipped_with_warning():
    good = _source("good.py", "def f():\n    return 1\n")
    bad = SourceFile("bad.py", "def f(:\n", 1, syntax_error="invalid syntax", syntax_error_line=1)
    functions, warnings = analyze_complexity([bad, good])
    assert [f.file_path for f in functions] == ["good.py"]
    assert len(warnings) == 1 and warnings[0].startswith("bad.py")


def test_radon_failure_is_skipped_with_warning(monkeypatch):
    from codelens.analysis import complexity

    def broken(_code):
        raise ValueError("radon hatası")

    monkeypatch.setattr(complexity, "cc_visit", broken)
    functions, warnings = analyze_complexity([_source("x.py", "def f():\n    pass\n")])
    assert functions == []
    assert "radon hatası" in warnings[0]


def test_module_metrics_skip_invalid_and_count_functions():
    good = _source("good.py", "# yorum\ndef f():\n    return 1\n\ndef g():\n    return 2\n")
    bad = SourceFile("bad.py", "def f(:\n", 1, syntax_error="x")
    functions, _ = analyze_complexity([good, bad])
    modules = module_metrics([good, bad], functions)
    assert [m.file_path for m in modules] == ["good.py"]
    assert modules[0].function_count == 2
    assert modules[0].comments == 1
    assert 0 <= modules[0].maintainability <= 100


def test_module_metrics_skip_radon_failure(monkeypatch):
    from codelens.analysis import complexity

    def broken(_code):
        raise ValueError("x")

    monkeypatch.setattr(complexity, "analyze", broken)
    assert module_metrics([_source("x.py", "x = 1\n")], []) == []


def test_empty_input():
    assert analyze_complexity([]) == ([], [])
