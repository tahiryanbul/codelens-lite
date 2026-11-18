"""UC-01 / UC-02: yüklenen dosyayı doğrular ve kaynak dosya listesi döndürür.

Yüklenen kod hiçbir koşulda çalıştırılmaz (exec, eval, import yok).
"""

from __future__ import annotations

import ast
from pathlib import PurePath
from typing import TYPE_CHECKING

from charset_normalizer import from_bytes

from codelens.ingest.errors import IngestError
from codelens.ingest.limits import (
    MAX_PY_BYTES,
    MB,
    PY_EXTENSION,
    ZIP_EXTENSION,
)

if TYPE_CHECKING:
    from codelens.models import SourceFile


def load_sources(name: str, data: bytes) -> list[SourceFile]:
    """Yüklenen .py veya .zip dosyasını doğrular, SourceFile listesi döndürür.

    Geçersiz yüklemede IngestError, güvenlik ihlalinde UnsafeArchiveError fırlatır.
    """
    raise NotImplementedError("Phase 3'te yazılacak")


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


def _load_zip(data: bytes) -> list[SourceFile]:
    """UC-02 akışı."""
    raise NotImplementedError
