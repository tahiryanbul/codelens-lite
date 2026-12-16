"""app.py yardımcı fonksiyonları (UC-01 / UC-02 arayüz metinleri)."""

from codelens.app import _format_syntax_issue, _split_sources
from codelens.models import SourceFile

EVIL_PATH = "a`[Buraya tıkla](https://evil.example)`.py"


def make_source(path: str, error: str | None = None, line: int | None = None) -> SourceFile:
    return SourceFile(
        path=path, content="x = 1", line_count=1, syntax_error=error, syntax_error_line=line
    )


def test_issue_text_is_plain_and_keeps_user_controlled_name_untouched():
    text = _format_syntax_issue(make_source(EVIL_PATH, "invalid syntax", 3))
    assert text == f"{EVIL_PATH} → Satır 3: invalid syntax"
    assert not text.startswith("`")


def test_issue_text_without_line_number():
    text = _format_syntax_issue(make_source("a.py", "Dosya boş."))
    assert text == "a.py → Dosya boş."


def test_split_sources_separates_valid_and_invalid_files():
    valid, invalid = _split_sources([make_source("a.py"), make_source("b.py", "hata", 1)])
    assert [s.path for s in valid] == ["a.py"]
    assert [s.path for s in invalid] == ["b.py"]
