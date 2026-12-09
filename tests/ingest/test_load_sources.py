import io
import zipfile

import pytest

from codelens.ingest import limits, load_sources
from codelens.ingest.errors import IngestError, UnsafeArchiveError


def make_zip_bytes(entries: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    return buffer.getvalue()


# ------------------------------------------------------------ UC-01
def test_single_valid_file_is_loaded():
    code = "def f():\n    return 1\n"
    result = load_sources("ornek.py", code.encode("utf-8"))
    assert len(result) == 1
    source = result[0]
    assert source.path == "ornek.py"
    assert source.content == code
    assert source.line_count == 2
    assert source.is_valid


def test_single_file_keeps_turkish_characters():
    code = "isim = 'ğüşıöçĞÜŞİÖÇ'\n"
    assert load_sources("ornek.py", code.encode("utf-8"))[0].content == code


def test_single_file_with_wrong_extension_is_rejected():
    with pytest.raises(IngestError, match="Yalnızca"):
        load_sources("notlar.txt", b"x = 1")


def test_single_file_over_size_limit_is_rejected():
    with pytest.raises(IngestError, match="1 MB"):
        load_sources("a.py", b"x" * (limits.MAX_PY_BYTES + 1))


@pytest.mark.parametrize("data", [b"", b"   \n"])
def test_single_empty_file_is_rejected(data):
    with pytest.raises(IngestError, match="boş"):
        load_sources("a.py", data)


def test_single_file_with_syntax_error_reports_line():
    with pytest.raises(IngestError, match="Satır 3: Python sözdizimi hatası:"):
        load_sources("a.py", b"x = 1\ny = 2\ndef f(:\n")


def test_single_file_with_null_byte_is_rejected():
    with pytest.raises(IngestError, match="null"):
        load_sources("a.py", b"x = 1\x00")


def test_single_file_code_is_not_executed(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    load_sources("a.py", b"open('kanit.txt', 'w').write('x')\n")
    assert not (tmp_path / "kanit.txt").exists()


# ------------------------------------------------------------ UC-02
def test_zip_returns_only_py_files():
    data = make_zip_bytes({"a.py": "x = 1\n", "README.md": "# merhaba"})
    assert [s.path for s in load_sources("proje.zip", data)] == ["a.py"]


def test_zip_keeps_folder_paths_and_turkish_names():
    data = make_zip_bytes({"klasor/alt/ornek.py": "x = 1\n", "ğüş/çöl.py": "y = 2\n"})
    paths = [s.path for s in load_sources("proje.zip", data)]
    assert paths == ["klasor/alt/ornek.py", "ğüş/çöl.py"]


def test_zip_marks_syntax_error_and_keeps_valid_files():
    data = make_zip_bytes({"a.py": "x = 1\n", "bozuk.py": "def f(:\n", "c.py": "y = 2\n"})
    a, bozuk, c = load_sources("proje.zip", data)
    assert a.is_valid
    assert c.is_valid
    assert not bozuk.is_valid
    assert bozuk.syntax_error_line == 1
    assert bozuk.syntax_error.startswith("Python sözdizimi hatası:")


def test_zip_marks_empty_and_null_byte_files():
    data = make_zip_bytes({"bos.py": "", "null.py": "x = 1\x00", "ok.py": "x = 1\n"})
    bos, null, ok = load_sources("proje.zip", data)
    assert not bos.is_valid
    assert not null.is_valid
    assert ok.is_valid


def test_zip_without_py_returns_empty_list():
    data = make_zip_bytes({"notlar.txt": "merhaba"})
    assert load_sources("proje.zip", data) == []


def test_zip_with_path_traversal_is_rejected_completely():
    data = make_zip_bytes({"ok.py": "x = 1\n", "../evil.py": "x = 1\n"})
    with pytest.raises(UnsafeArchiveError):
        load_sources("proje.zip", data)


def test_corrupt_zip_is_rejected():
    with pytest.raises(IngestError, match="bozuk"):
        load_sources("proje.zip", b"bu bir zip degil")


def test_zip_over_size_limit_is_rejected():
    with pytest.raises(IngestError, match="20 MB"):
        load_sources("proje.zip", b"x" * (limits.MAX_ZIP_BYTES + 1))


def test_zip_code_is_not_executed(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = make_zip_bytes({"a.py": "open('kanit.txt', 'w').write('x')\n"})
    load_sources("proje.zip", data)
    assert not (tmp_path / "kanit.txt").exists()
