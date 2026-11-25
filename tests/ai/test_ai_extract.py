"""UC-05 adım 2: fonksiyon kaynağını çıkarma."""

import ast

import pytest

from codelens.ai.extract import extract_function_source
from codelens.models import FunctionMetric, SourceFile

CONTENT = """import os


class Box:
    def size(self, x):
        if x > 0:
            return x
        return 0


def top():
    return 1
"""

SOURCE = SourceFile(path="box.py", content=CONTENT, line_count=CONTENT.count("\n"))


def _metric(name, start, end):
    return FunctionMetric("box.py", name, start, end, 2, "A")


def test_method_is_dedented_and_parseable():
    code = extract_function_source(SOURCE, _metric("Box.size", 5, 8))
    assert code.startswith("def size")
    ast.parse(code)


def test_top_level_function():
    code = extract_function_source(SOURCE, _metric("top", 11, 12))
    assert code == "def top():\n    return 1"


@pytest.mark.parametrize("start,end", [(0, 3), (5, 4), (11, 99)])
def test_invalid_line_range(start, end):
    with pytest.raises(ValueError):
        extract_function_source(SOURCE, _metric("x", start, end))
