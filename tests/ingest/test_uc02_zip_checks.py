import io
import zipfile

import pytest

from codelens.ingest import limits, loader
from codelens.ingest.errors import IngestError, UnsafeArchiveError
from codelens.ingest.loader import (
    _check_zip_size,
    _open_zip,
    _read_member,
    _validate_entries,
)


def make_zip_bytes(entries: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    return buffer.getvalue()


def open_zip(entries: dict[str, str]) -> zipfile.ZipFile:
    return zipfile.ZipFile(io.BytesIO(make_zip_bytes(entries)))


# AC-02.1 ZIP boyutu
def test_zip_size_at_limit_is_accepted():
    _check_zip_size(b"x" * limits.MAX_ZIP_BYTES)


def test_zip_size_over_limit_is_rejected():
    with pytest.raises(IngestError, match="20 MB"):
        _check_zip_size(b"x" * (limits.MAX_ZIP_BYTES + 1))


# AC-02.2, AC-02.7 açma ve bozuk ZIP
def test_valid_zip_opens_in_memory():
    zf = _open_zip(make_zip_bytes({"a.py": "x = 1"}))
    assert zf.namelist() == ["a.py"]


@pytest.mark.parametrize("data", [b"", b"bu bir zip degil", bytes(range(256))])
def test_corrupt_zip_is_rejected(data):
    with pytest.raises(IngestError, match="bozuk"):
        _open_zip(data)


def test_truncated_zip_is_rejected():
    valid = make_zip_bytes({"a.py": "x = 1" * 100})
    with pytest.raises(IngestError, match="bozuk"):
        _open_zip(valid[: len(valid) // 2])


# AC-02.3 path traversal
@pytest.mark.parametrize(
    "name",
    ["../evil.py", "a/../../evil.py", "/etc/evil.py", "C:\\evil.py", "..\\evil.py", "c:/evil.py"],
)
def test_unsafe_path_rejects_whole_zip(name):
    zf = open_zip({name: "x = 1"})
    with pytest.raises(UnsafeArchiveError, match="Güvenlik uyarısı"):
        _validate_entries(zf)


def test_one_unsafe_entry_rejects_even_valid_files():
    zf = open_zip({"ok.py": "x = 1", "../evil.py": "x = 1"})
    with pytest.raises(UnsafeArchiveError):
        _validate_entries(zf)


@pytest.mark.parametrize("name", ["ornek.py", "klasor/alt/ornek.py", "a..b.py", "ğüş/çöl.py"])
def test_safe_paths_are_accepted(name):
    zf = open_zip({name: "x = 1"})
    assert [info.filename for info in _validate_entries(zf)] == [name]


# AC-02.8 symlink
def test_symlink_entry_rejects_whole_zip():
    zf = open_zip({"link.py": "hedef.py"})
    zf.infolist()[0].external_attr = 0o120777 << 16
    with pytest.raises(UnsafeArchiveError, match="symlink"):
        _validate_entries(zf)


# AC-02.7 şifreli ZIP
def test_encrypted_entry_is_rejected():
    zf = open_zip({"a.py": "x = 1"})
    zf.infolist()[0].flag_bits |= 0x1
    with pytest.raises(IngestError, match="Şifreli"):
        _validate_entries(zf)


# AC-02.4, AC-02.9 yalnızca .py
def test_only_py_files_are_returned():
    zf = open_zip({"a.py": "x = 1", "README.md": "# merhaba", "data.csv": "1,2", "ic.zip": "PK"})
    assert [info.filename for info in _validate_entries(zf)] == ["a.py"]


def test_zip_without_py_returns_empty_list():
    zf = open_zip({"notlar.txt": "merhaba"})
    assert _validate_entries(zf) == []


@pytest.mark.parametrize("name", ["pkg/a.py", "./pkg/a.py", "pkg\\a.py"])
def test_duplicate_python_paths_are_rejected_before_reading(name, monkeypatch):
    with open_zip({"pkg/a.py": "x = 1"}) as zf:
        entries = [*zf.infolist(), zipfile.ZipInfo(name)]
        monkeypatch.setattr(zf, "infolist", lambda: entries)

        with pytest.raises(IngestError, match="aynı yola"):
            _validate_entries(zf)


def test_same_python_basename_in_different_directories_is_accepted():
    with open_zip({"first/a.py": "x = 1", "second/a.py": "x = 2"}) as zf:
        assert [info.filename for info in _validate_entries(zf)] == [
            "first/a.py",
            "second/a.py",
        ]


# AC-02.5 sayı limitleri
def test_100_py_files_are_accepted():
    zf = open_zip({f"m{i}.py": "x = 1" for i in range(limits.MAX_PY_FILES)})
    assert len(_validate_entries(zf)) == limits.MAX_PY_FILES


def test_101_py_files_are_rejected():
    zf = open_zip({f"m{i}.py": "x = 1" for i in range(limits.MAX_PY_FILES + 1)})
    with pytest.raises(IngestError, match="100"):
        _validate_entries(zf)


def test_1000_entries_are_accepted():
    zf = open_zip({f"f{i}.txt": "" for i in range(limits.MAX_ZIP_ENTRIES)})
    assert _validate_entries(zf) == []


def test_1001_entries_are_rejected():
    zf = open_zip({f"f{i}.txt": "" for i in range(limits.MAX_ZIP_ENTRIES + 1)})
    with pytest.raises(IngestError, match="1000"):
        _validate_entries(zf)


# AC-02.6 boyut limitleri
def test_py_file_at_limit_is_accepted():
    zf = open_zip({"a.py": "x" * limits.MAX_PY_BYTES})
    assert len(_validate_entries(zf)) == 1


def test_py_file_over_limit_is_rejected():
    zf = open_zip({"a.py": "x" * (limits.MAX_PY_BYTES + 1)})
    with pytest.raises(IngestError, match="1 MB"):
        _validate_entries(zf)


def test_declared_total_over_limit_is_rejected(monkeypatch):
    monkeypatch.setattr(loader, "MAX_TOTAL_UNCOMPRESSED", 3000)
    zf = open_zip({f"m{i}.py": "x" * 1000 for i in range(4)})
    with pytest.raises(IngestError, match="toplam"):
        _validate_entries(zf)


def test_read_member_returns_content_within_limit():
    zf = open_zip({"a.py": "x" * 10_000})
    assert len(_read_member(zf, zf.infolist()[0], 10_000)) == 10_000


def test_read_member_stops_when_real_size_exceeds_limit():
    zf = open_zip({"a.py": "x" * 10_000})
    with pytest.raises(IngestError, match="boyut sınırını"):
        _read_member(zf, zf.infolist()[0], 1_000)
