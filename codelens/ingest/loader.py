"""UC-01 / UC-02: yüklenen dosyayı doğrular ve kaynak dosya listesi döndürür.

Yüklenen kod hiçbir koşulda çalıştırılmaz (exec, eval, import yok).
"""

from __future__ import annotations

import ast
import io
import zipfile
from pathlib import PurePath, PurePosixPath
from typing import TYPE_CHECKING

from charset_normalizer import from_bytes

from codelens.ingest.errors import IngestError, UnsafeArchiveError
from codelens.ingest.limits import (
    MAX_PY_BYTES,
    MAX_PY_FILES,
    MAX_TOTAL_UNCOMPRESSED,
    MAX_ZIP_BYTES,
    MAX_ZIP_ENTRIES,
    MB,
    PY_EXTENSION,
    ZIP_EXTENSION,
)

if TYPE_CHECKING:
    from codelens.models import SourceFile

_CHUNK_SIZE = 64 * 1024


def load_sources(name: str, data: bytes) -> list[SourceFile]:
    """Yüklenen .py veya .zip dosyasını doğrular, SourceFile listesi döndürür.

    Geçersiz yüklemede IngestError, güvenlik ihlalinde UnsafeArchiveError fırlatır.
    """
    raise NotImplementedError("Phase 3'te yazılacak")


# ---------------------------------------------------------------- UC-01


def _check_extension(name: str) -> str:
    """Uzantıyı doğrular, küçük harfli uzantıyı döndürür (AC-01.1)."""
    suffix = PurePath(name).suffix.lower()
    if suffix not in (PY_EXTENSION, ZIP_EXTENSION):
        raise IngestError("Yalnızca .py veya .zip yüklenebilir.")
    return suffix


def _check_py_size(data: bytes) -> None:
    """Tek .py dosyasının boyut sınırını denetler (AC-01.2)."""
    if len(data) > MAX_PY_BYTES:
        raise IngestError(f"Dosya boyutu en fazla {MAX_PY_BYTES // MB} MB olabilir.")


def _decode(data: bytes) -> str:
    """Baytları metne çevirir: UTF-8, olmazsa charset-normalizer (AC-01.4)."""
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        detected = from_bytes(data).best()
    if detected is None:
        raise IngestError(
            "Dosyanın kodlaması tespit edilemedi. UTF-8 olarak kaydedip tekrar yükleyin."
        )
    return str(detected)


def _check_not_empty(content: str) -> None:
    """Boş ya da yalnızca boşluktan oluşan dosyayı reddeder (AC-01.3)."""
    if not content.strip():
        raise IngestError("Yüklenen dosya boş.")


def _check_syntax(content: str) -> str | None:
    """Kodu çalıştırmadan sözdizimini denetler (AC-01.5, AC-01.6).

    Sorun yoksa None, varsa kullanıcıya gösterilecek kısa mesaj döndürür.
    """
    if "\x00" in content:
        return "Dosya null byte (\\x00) içeriyor."
    try:
        ast.parse(content)
    except SyntaxError as exc:
        return f"Satır {exc.lineno or '?'}: {exc.msg}"
    except (RecursionError, MemoryError):
        return "Kod çok iç içe ya da çok büyük olduğu için ayrıştırılamadı."
    return None


def _load_single(name: str, data: bytes) -> list[SourceFile]:
    """UC-01 akışı."""
    raise NotImplementedError


# ---------------------------------------------------------------- UC-02


def _check_zip_size(data: bytes) -> None:
    """Yüklenen ZIP'in boyut sınırını denetler (AC-02.1)."""
    if len(data) > MAX_ZIP_BYTES:
        raise IngestError(f"ZIP dosyası en fazla {MAX_ZIP_BYTES // MB} MB olabilir.")


def _open_zip(data: bytes) -> zipfile.ZipFile:
    """ZIP'i diske yazmadan bellekte açar (AC-02.2, AC-02.7)."""
    try:
        return zipfile.ZipFile(io.BytesIO(data))
    except (zipfile.BadZipFile, ValueError) as exc:
        raise IngestError("ZIP dosyası bozuk ya da açılamıyor.") from exc


def _has_drive_letter(name: str) -> bool:
    return len(name) > 1 and name[0].isalpha() and name[1] == ":"


def _check_entry_path(info: zipfile.ZipInfo) -> None:
    """'..', mutlak yol ya da sürücü harfi içeren girdiyi reddeder (AC-02.3)."""
    name = info.filename.replace("\\", "/")
    path = PurePosixPath(name)
    if path.is_absolute() or _has_drive_letter(name) or ".." in path.parts:
        raise UnsafeArchiveError(
            "Güvenlik uyarısı: ZIP içinde dizin dışına çıkan ya da mutlak bir yol var. "
            "Dosya reddedildi."
        )


def _check_not_symlink(info: zipfile.ZipInfo) -> None:
    """Sembolik bağlantı girdisini reddeder (AC-02.8)."""
    if (info.external_attr >> 16) & 0o170000 == 0o120000:
        raise UnsafeArchiveError(
            "Güvenlik uyarısı: ZIP içinde sembolik bağlantı (symlink) var. Dosya reddedildi."
        )


def _check_not_encrypted(info: zipfile.ZipInfo) -> None:
    """Şifreli girdiyi reddeder (AC-02.7)."""
    if info.flag_bits & 0x1:
        raise IngestError("Şifreli ZIP dosyaları desteklenmiyor.")


def _is_python_entry(info: zipfile.ZipInfo) -> bool:
    if info.is_dir():
        return False
    name = info.filename.replace("\\", "/")
    return PurePosixPath(name).suffix.lower() == PY_EXTENSION


def _check_declared_limits(py_infos: list[zipfile.ZipInfo]) -> None:
    """.py sayısını ve ZIP başlığında beyan edilen boyutları denetler (AC-02.5, 02.6)."""
    if len(py_infos) > MAX_PY_FILES:
        raise IngestError(f"ZIP en fazla {MAX_PY_FILES} adet .py dosyası içerebilir.")
    if any(info.file_size > MAX_PY_BYTES for info in py_infos):
        raise IngestError(
            f"ZIP içindeki her .py dosyası en fazla {MAX_PY_BYTES // MB} MB olabilir."
        )
    if sum(info.file_size for info in py_infos) > MAX_TOTAL_UNCOMPRESSED:
        raise IngestError(
            "ZIP içindeki dosyaların açılmış toplam boyutu "
            f"en fazla {MAX_TOTAL_UNCOMPRESSED // MB} MB olabilir."
        )


def _validate_entries(zf: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    """Hiçbir şey açmadan tüm girdileri denetler; analiz edilecek .py girdilerini döndürür.

    Güvenlik ihlali olan (path traversal, symlink) ya da şifreli tek bir girdi bile
    varsa ZIP'in tamamı reddedilir. .py yoksa boş liste döner (AC-02.9).
    """
    infos = zf.infolist()
    if len(infos) > MAX_ZIP_ENTRIES:
        raise IngestError(f"ZIP en fazla {MAX_ZIP_ENTRIES} girdi içerebilir.")
    for info in infos:
        _check_entry_path(info)
        _check_not_symlink(info)
        _check_not_encrypted(info)
    py_infos = [info for info in infos if _is_python_entry(info)]
    _check_declared_limits(py_infos)
    return py_infos


def _read_member(zf: zipfile.ZipFile, info: zipfile.ZipInfo, max_bytes: int) -> bytes:
    """Dosyayı parça parça okur; gerçek boyut max_bytes'ı aşarsa durur (AC-02.6)."""
    chunks: list[bytes] = []
    total = 0
    with zf.open(info) as member:
        while chunk := member.read(_CHUNK_SIZE):
            total += len(chunk)
            if total > max_bytes:
                raise IngestError("ZIP içeriği beklenen boyut sınırını aştı; dosya reddedildi.")
            chunks.append(chunk)
    return b"".join(chunks)


def _load_zip(data: bytes) -> list[SourceFile]:
    """UC-02 akışı."""
    raise NotImplementedError
