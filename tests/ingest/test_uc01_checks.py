import pytest

from codelens.ingest import limits
from codelens.ingest.errors import IngestError
from codelens.ingest.loader import (
    _check_extension,
    _check_not_empty,
    _check_py_size,
    _check_syntax,
    _decode,
)


# AC-01.1 uzantı
@pytest.mark.parametrize("name", ["ornek.py", "ORNEK.PY", "klasor/ornek.Py"])
def test_valid_py_extension(name):
    assert _check_extension(name) == ".py"


def test_zip_extension_is_returned():
    assert _check_extension("proje.zip") == ".zip"


@pytest.mark.parametrize("name", ["a.txt", "a.py.txt", "ornek", "ornek.pyc", ".py"])
def test_invalid_extension_rejected(name):
    with pytest.raises(IngestError, match="Yalnızca .py veya .zip"):
        _check_extension(name)


# AC-01.2 boyut
def test_one_byte_is_accepted():
    _check_py_size(b"x")


def test_size_at_limit_is_accepted():
    _check_py_size(b"x" * limits.MAX_PY_BYTES)


def test_size_over_limit_is_rejected():
    with pytest.raises(IngestError, match="1 MB"):
        _check_py_size(b"x" * (limits.MAX_PY_BYTES + 1))


# AC-01.3 boş dosya
@pytest.mark.parametrize("content", ["", "   ", "\n\n", " \t\r\n"])
def test_blank_content_is_rejected(content):
    with pytest.raises(IngestError, match="boş"):
        _check_not_empty(content)


def test_non_blank_content_is_accepted():
    _check_not_empty("x = 1")


# AC-01.4 kodlama
def test_decode_turkish_utf8():
    text = "isim = 'ğüşıöçĞÜŞİÖÇ'\n"
    assert _decode(text.encode("utf-8")) == text


def test_decode_removes_utf8_bom():
    assert _decode(b"\xef\xbb\xbf" + b"x = 1\n") == "x = 1\n"


def test_decode_other_encodings_never_crash():
    text = "# Türkçe açıklama: şğüöçı İ\n" * 20
    for data in (text.encode("cp1254"), bytes(range(128, 256))):
        try:
            assert isinstance(_decode(data), str)
        except IngestError:
            pass  # tespit edilemezse anlaşılır hata vermesi de kabul


# AC-01.5, AC-01.6 sözdizimi
def test_valid_code_has_no_error():
    assert _check_syntax("def f():\n    return 1\n") is None


def test_syntax_error_reports_line_number():
    result = _check_syntax("x = 1\ny = 2\ndef f(:\n")
    assert result is not None
    message, line = result
    assert message
    assert line == 3


def test_null_byte_returns_error():
    result = _check_syntax("x = 1\x00")
    assert result is not None
    assert "null" in result[0]


def test_deeply_nested_code_does_not_crash():
    assert _check_syntax("(" * 5000 + ")" * 5000) is not None


# AC-01.7 kod çalıştırılmaz
def test_uploaded_code_is_not_executed(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert _check_syntax("open('kanit.txt', 'w').write('x')\n") is None
    assert not (tmp_path / "kanit.txt").exists()
