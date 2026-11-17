"""UC-01 / UC-02: yüklenen dosyayı doğrular ve kaynak dosya listesi döndürür.

Yüklenen kod hiçbir koşulda çalıştırılmaz (exec, eval, import yok).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from codelens.models import SourceFile


def load_sources(name: str, data: bytes) -> list[SourceFile]:
    """Yüklenen .py veya .zip dosyasını doğrular, SourceFile listesi döndürür.

    Geçersiz yüklemede IngestError, güvenlik ihlalinde UnsafeArchiveError fırlatır.
    """
    raise NotImplementedError("Phase 3'te yazılacak")


def _check_extension(name: str) -> str:
    """Uzantıyı doğrular, küçük harfli uzantıyı döndürür (AC-01.1)."""
    raise NotImplementedError


def _decode(data: bytes) -> str:
    """Baytları metne çevirir: UTF-8, olmazsa charset-normalizer (AC-01.4)."""
    raise NotImplementedError


def _check_syntax(content: str) -> str | None:
    """ast.parse ile kontrol eder; hata varsa 'Satır N: mesaj' döndürür (AC-01.5)."""
    raise NotImplementedError


def _load_single(name: str, data: bytes) -> list[SourceFile]:
    """UC-01 akışı."""
    raise NotImplementedError


def _load_zip(data: bytes) -> list[SourceFile]:
    """UC-02 akışı."""
    raise NotImplementedError
