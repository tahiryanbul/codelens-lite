"""K1 white-box testleri (Phase 4).

1. Branch coverage boşlukları: kapsanmayan dallar için testler.
2. Basis path testleri: en karmaşık iki fonksiyon için (_check_declared_limits, CC = 6 ve
   _validate_entries, CC = 5) temel yolların her biri en az bir testle çalıştırılır.
   Yol numaraları docs/phase4/K1-whitebox-mccabe.md içindeki akış grafikleriyle eşleşir.
"""

import io
import zipfile

import pytest

from codelens.ingest import limits, loader
from codelens.ingest.errors import IngestError
from codelens.ingest.loader import (
    _check_declared_limits,
    _check_syntax,
    _decode,
    _is_python_entry,
    _validate_entries,
)


def make_zip(entries: dict[str, str]) -> zipfile.ZipFile:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    return zipfile.ZipFile(io.BytesIO(buffer.getvalue()))


def info(size: int, name: str = "a.py") -> zipfile.ZipInfo:
    zip_info = zipfile.ZipInfo(name)
    zip_info.file_size = size
    return zip_info


# ----------------------------------------------------- branch coverage boşlukları
class _NoMatch:
    """charset-normalizer'ın hiçbir kodlama bulamadığı durumu taklit eder."""

    def best(self):
        return None


def test_decode_raises_when_encoding_cannot_be_detected(monkeypatch):
    monkeypatch.setattr(loader, "from_bytes", lambda data: _NoMatch())
    with pytest.raises(IngestError, match="kodlaması"):
        _decode(b"\xff\xfe\xfa\x80")


@pytest.mark.parametrize("error", [RecursionError, MemoryError])
def test_syntax_check_handles_parser_resource_errors(monkeypatch, error):
    def boom(_source):
        raise error

    monkeypatch.setattr(loader.ast, "parse", boom)
    result = _check_syntax("x = 1")
    assert result is not None
    message, line = result
    assert "ayrıştırılamadı" in message
    assert line is None


@pytest.mark.parametrize("encoding", ["utf-16", "utf-32"])
def test_decode_detects_bom_encodings_with_charset_normalizer(encoding):
    text = "isim = 'ğüşıöç'\n"
    assert _decode(text.encode(encoding)) == text


def test_directory_entry_is_not_a_python_entry():
    assert _is_python_entry(zipfile.ZipInfo("klasor/")) is False


# ----------------------------------------- basis path: _check_declared_limits (CC = 6)
# P1 temel yol | P2 sayı limiti | P3 tek dosya limiti | P4 toplam limit | P5 boş liste
# Altıncı temel yol (ilk üreteç hiç dönmez, ikincisi döner) uygulanamaz: iki üreteç de
# aynı listeyi dolaşır.
def test_declared_limits_p1_baseline_all_within_limits():
    assert _check_declared_limits([info(100), info(200)]) is None


def test_declared_limits_p2_too_many_files():
    with pytest.raises(IngestError, match="100"):
        _check_declared_limits([info(1)] * (limits.MAX_PY_FILES + 1))


def test_declared_limits_p3_single_file_too_large():
    with pytest.raises(IngestError, match="1 MB"):
        _check_declared_limits([info(10), info(limits.MAX_PY_BYTES + 1)])


def test_declared_limits_p4_total_too_large(monkeypatch):
    monkeypatch.setattr(loader, "MAX_TOTAL_UNCOMPRESSED", 250)
    with pytest.raises(IngestError, match="toplam"):
        _check_declared_limits([info(100), info(100), info(100)])


def test_declared_limits_p5_empty_list():
    assert _check_declared_limits([]) is None


# ---------------------------------------------- basis path: _validate_entries (CC = 5)
# P1 temel yol | P2 girdi sayısı limiti | P3 boş ZIP | P4 yalnızca .py olmayanlar
# Beşinci temel yol (döngüye girilip listenin hiç dolaşılmaması) uygulanamaz: aynı liste
# iki döngüde de dolaşılır. Karışık girdi testi (P5) bağımsız yol değil, P1 + P4 - P3
# birleşimidir; ek güvence olarak durur.
def test_validate_entries_p1_baseline_keeps_py_file():
    names = [i.filename for i in _validate_entries(make_zip({"a.py": "x = 1"}))]
    assert names == ["a.py"]


def test_validate_entries_p2_too_many_entries():
    zf = make_zip({f"f{i}.txt": "" for i in range(limits.MAX_ZIP_ENTRIES + 1)})
    with pytest.raises(IngestError, match="1000"):
        _validate_entries(zf)


def test_validate_entries_p3_empty_zip():
    assert _validate_entries(make_zip({})) == []


def test_validate_entries_p4_only_non_py_entries():
    assert _validate_entries(make_zip({"a.txt": "", "b.md": ""})) == []


def test_validate_entries_p5_mixed_entries():
    zf = make_zip({"a.py": "", "b.txt": "", "c/d.py": ""})
    assert [i.filename for i in _validate_entries(zf)] == ["a.py", "c/d.py"]
