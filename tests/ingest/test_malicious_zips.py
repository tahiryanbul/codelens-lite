"""K1 güvenlik testi: kötü niyetli ve bozuk ZIP seti (Phase 4).

Her ZIP bellekte üretilir; hiçbiri diske yazılmaz, içindeki kod çalıştırılmaz.
Beklenen davranış: ZIP reddedilir (IngestError / UnsafeArchiveError), uygulama çökmez.
BUG-01 ve BUG-02 için regresyon testleri de burada (docs/phase4/K1-hata-kayitlari.md).
"""

import io
import lzma
import struct
import zipfile

import pytest

from codelens.ingest import limits, load_sources
from codelens.ingest.errors import IngestError, UnsafeArchiveError


def build_zip(entries: dict[str, str | bytes], method: int = zipfile.ZIP_STORED) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", method) as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    return buffer.getvalue()


def central_offset(data: bytes) -> int:
    return data.find(b"PK\x01\x02")


# ------------------------------------------------------------- path traversal
TRAVERSAL_NAMES = [
    "../evil.py",
    "a/../../evil.py",
    "a/b/../../../evil.py",
    "/etc/evil.py",
    "C:\\evil.py",
    "c:/evil.py",
    "..\\evil.py",
    "\\\\sunucu\\paylasim\\evil.py",
]


@pytest.mark.parametrize("name", TRAVERSAL_NAMES)
def test_path_traversal_variants_are_rejected(name):
    with pytest.raises(UnsafeArchiveError, match="Güvenlik uyarısı"):
        load_sources("proje.zip", build_zip({name: "x = 1\n"}))


def test_one_malicious_entry_rejects_the_whole_archive():
    data = build_zip({"ok1.py": "x = 1\n", "ok2.py": "y = 2\n", "../evil.py": "z = 3\n"})
    with pytest.raises(UnsafeArchiveError):
        load_sources("proje.zip", data)


# ------------------------------------------------------------------- symlink
def test_symlink_entry_is_rejected():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        link = zipfile.ZipInfo("link.py")
        link.external_attr = 0o120777 << 16
        zf.writestr(link, "/etc/passwd")
        zf.writestr("ok.py", "x = 1\n")
    with pytest.raises(UnsafeArchiveError, match="symlink"):
        load_sources("proje.zip", buffer.getvalue())


# ------------------------------------------------------------------- şifreli
def test_encrypted_zip_is_rejected():
    raw = bytearray(build_zip({"a.py": "x = 1\n"}))
    raw[6] |= 0x01  # yerel başlıktaki şifreleme biti
    raw[central_offset(raw) + 8] |= 0x01  # merkezi dizindeki şifreleme biti
    with pytest.raises(IngestError, match="Şifreli"):
        load_sources("proje.zip", bytes(raw))


# ------------------------------------------------------------------ zip bomb
def test_highly_compressed_oversized_file_is_rejected():
    data = build_zip({"bomba.py": "0" * (2 * limits.MB)}, zipfile.ZIP_DEFLATED)
    assert len(data) < 10_000  # küçük ZIP, büyük açılmış veri
    with pytest.raises(IngestError, match="1 MB"):
        load_sources("proje.zip", data)


def test_too_many_entries_is_rejected():
    data = build_zip({f"f{i}.txt": "" for i in range(limits.MAX_ZIP_ENTRIES + 1)})
    with pytest.raises(IngestError, match="1000"):
        load_sources("proje.zip", data)


def test_too_many_py_files_is_rejected():
    data = build_zip({f"m{i}.py": "x = 1\n" for i in range(limits.MAX_PY_FILES + 1)})
    with pytest.raises(IngestError, match="100"):
        load_sources("proje.zip", data)


def test_header_lying_about_size_is_rejected_not_crashed():
    raw = bytearray(build_zip({"a.py": "x" * 5000}, zipfile.ZIP_DEFLATED))
    struct.pack_into("<I", raw, central_offset(raw) + 24, 10)  # beyan edilen boyut = 10
    with pytest.raises(IngestError, match="bozuk"):
        load_sources("proje.zip", bytes(raw))


# --------------------------------------------- BUG-02: bozuk içerik uygulamayı çökertmemeli
def _corrupt_deflate(raw: bytearray) -> None:
    raw[30 + len("a.py") + 3] ^= 0xFF


def _corrupt_stored(raw: bytearray) -> None:
    raw[30 + len("a.py") + 2] ^= 0xFF


def _truncate_compressed_size(raw: bytearray) -> None:
    struct.pack_into("<I", raw, central_offset(raw) + 20, 5)


@pytest.mark.parametrize(
    ("method", "corrupt"),
    [
        (zipfile.ZIP_DEFLATED, _corrupt_deflate),
        (zipfile.ZIP_STORED, _corrupt_stored),
        (zipfile.ZIP_DEFLATED, _truncate_compressed_size),
    ],
)
def test_corrupt_member_data_is_rejected_with_friendly_error(method, corrupt):
    raw = bytearray(build_zip({"a.py": "x = 1\n" * 500}, method))
    corrupt(raw)
    with pytest.raises(IngestError, match="bozuk"):
        load_sources("proje.zip", bytes(raw))


@pytest.mark.parametrize(
    ("method", "read_error"),
    [
        pytest.param(zipfile.ZIP_BZIP2, OSError, id="bzip2"),
        pytest.param(zipfile.ZIP_LZMA, lzma.LZMAError, id="lzma"),
    ],
)
def test_decompression_read_errors_are_reported_as_ingest_errors(method, read_error, monkeypatch):
    data = build_zip({"a.py": "x = 1\n"}, method)
    assert [source.path for source in load_sources("proje.zip", data)] == ["a.py"]

    def fail_read(self, size):
        raise read_error("Simulated decompression failure")

    monkeypatch.setattr(zipfile.ZipExtFile, "read", fail_read)
    with pytest.raises(IngestError, match="ZIP içindeki bir dosya bozuk") as error:
        load_sources("proje.zip", data)

    assert isinstance(error.value.__cause__, read_error)


# ------------------------------- BUG-01: macOS'in eklediği __MACOSX/._ dosyaları atlanmalı
def test_macos_resource_fork_files_are_ignored():
    data = build_zip(
        {
            "proje/a.py": "x = 1\n",
            "__MACOSX/proje/._a.py": b"\x00\x05\x16\x07\x00\x02\x00\x00Mac OS X",
        }
    )
    assert [s.path for s in load_sources("proje.zip", data)] == ["proje/a.py"]


def test_apple_double_file_outside_macosx_folder_is_ignored():
    data = build_zip({"a.py": "x = 1\n", "._a.py": b"\x00\x05\x16\x07"})
    assert [s.path for s in load_sources("proje.zip", data)] == ["a.py"]


def test_ignored_macosx_entries_are_still_checked_for_traversal():
    data = build_zip({"a.py": "x = 1\n", "__MACOSX/../evil.py": "x = 1\n"})
    with pytest.raises(UnsafeArchiveError):
        load_sources("proje.zip", data)


# --------------------------------------------------------------- diğer uç durumlar
def test_nested_zip_is_not_opened():
    inner = build_zip({"evil.py": "x = 1\n"})
    assert load_sources("proje.zip", build_zip({"ic.zip": inner})) == []


def test_zip_with_only_directories_returns_empty_list():
    assert load_sources("proje.zip", build_zip({"klasor/": "", "klasor/alt/": ""})) == []


def test_binary_garbage_named_py_is_flagged_not_crashed():
    data = build_zip({"veri.py": bytes(range(256)) * 4, "ok.py": "x = 1\n"})
    veri, ok = load_sources("proje.zip", data)
    assert not veri.is_valid
    assert ok.is_valid
