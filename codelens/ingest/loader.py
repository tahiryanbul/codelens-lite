"""UC-01 / UC-02: yüklenen dosyayı doğrular ve kaynak dosya listesi döndürür.

Yüklenen kod hiçbir koşulda çalıştırılmaz (exec, eval, import yok).
"""

from __future__ import annotations

import ast
import io
import lzma
import zipfile
import zlib
from pathlib import PurePath, PurePosixPath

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
from codelens.models import SourceFile

_CHUNK_SIZE = 64 * 1024
_IGNORED_DIR = "__MACOSX"  # macOS'in ZIP'e eklediği kaynak çatalı klasörü
_APPLE_DOUBLE_PREFIX = "._"
# ZIP üyesi okunurken arşiv ve sıkıştırma kütüphanelerinden gelen hatalar.
_CORRUPT_MEMBER_ERRORS = (
    zipfile.BadZipFile,
    zlib.error,
    OSError,  # BZIP2
    lzma.LZMAError,
    EOFError,
    NotImplementedError,
)

# (mesaj, satır numarası); satır bilinmiyorsa None
SyntaxProblem = tuple[str, int | None]


def load_sources(name: str, data: bytes) -> list[SourceFile]:
    """Yüklenen .py veya .zip dosyasını doğrular, SourceFile listesi döndürür.

    Tek .py'de her sorun IngestError fırlatır. ZIP'te sözdizimi, kodlama ya da boşluk
    sorunu olan dosyalar reddedilmez, SourceFile.syntax_error ile işaretlenir.
    Güvenlik ihlalinde (path traversal, symlink) UnsafeArchiveError fırlatılır.
    ZIP'te hiç .py yoksa boş liste döner.
    """
    if _check_extension(name) == ZIP_EXTENSION:
        return _load_zip(data)
    return _load_single(name, data)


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


def _check_syntax(content: str) -> SyntaxProblem | None:
    """Kodu çalıştırmadan sözdizimini denetler (AC-01.5, AC-01.6).

    Sorun yoksa None, varsa (mesaj, satır numarası) döndürür.
    """
    if "\x00" in content:
        return "Dosya null byte (\\x00) içeriyor.", None
    try:
        ast.parse(content)
    except SyntaxError as exc:
        return f"Python sözdizimi hatası: {exc.msg}", exc.lineno
    except (RecursionError, MemoryError):
        return "Kod çok iç içe ya da çok büyük olduğu için ayrıştırılamadı.", None
    return None


def _describe_problem(problem: SyntaxProblem) -> str:
    """Kullanıcıya gösterilecek tek cümlelik mesaj."""
    message, line = problem
    return f"Satır {line}: {message}" if line else message


def _build_source_file(path: str, content: str, problem: SyntaxProblem | None = None) -> SourceFile:
    message, line = problem if problem else (None, None)
    return SourceFile(
        path=path,
        content=content,
        line_count=len(content.splitlines()),
        syntax_error=message,
        syntax_error_line=line,
    )


def _load_single(name: str, data: bytes) -> list[SourceFile]:
    """UC-01 akışı: tek .py dosyasını doğrular, sorun varsa IngestError fırlatır."""
    _check_py_size(data)
    content = _decode(data)
    _check_not_empty(content)
    problem = _check_syntax(content)
    if problem is not None:
        raise IngestError(_describe_problem(problem))
    return [_build_source_file(PurePath(name).name, content)]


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
    """Analiz edilecek .py girdisi mi? Dizinleri ve macOS'in __MACOSX/._ dosyalarını atlar."""
    if info.is_dir():
        return False
    path = PurePosixPath(info.filename.replace("\\", "/"))
    if _IGNORED_DIR in path.parts or path.name.startswith(_APPLE_DOUBLE_PREFIX):
        return False
    return path.suffix.lower() == PY_EXTENSION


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


def _check_unique_python_paths(py_infos: list[zipfile.ZipInfo]) -> None:
    """Aynı normalize yola sahip Python kaynaklarının birlikte analizini engeller."""
    paths = {PurePosixPath(info.filename.replace("\\", "/")) for info in py_infos}
    if len(paths) != len(py_infos):
        raise IngestError("ZIP içinde aynı yola sahip birden fazla Python dosyası var.")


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
    _check_unique_python_paths(py_infos)
    return py_infos


def _read_member(zf: zipfile.ZipFile, info: zipfile.ZipInfo, max_bytes: int) -> bytes:
    """Dosyayı parça parça okur; gerçek boyut max_bytes'ı aşarsa durur (AC-02.6)."""
    chunks: list[bytes] = []
    total = 0
    try:
        with zf.open(info) as member:
            while chunk := member.read(_CHUNK_SIZE):
                total += len(chunk)
                if total > max_bytes:
                    msg = "ZIP içeriği beklenen boyut sınırını aştı; dosya reddedildi."
                    raise IngestError(msg)
                chunks.append(chunk)
    except _CORRUPT_MEMBER_ERRORS as exc:
        raise IngestError("ZIP içindeki bir dosya bozuk olduğu için ZIP reddedildi.") from exc
    return b"".join(chunks)


def _member_to_source(path: str, raw: bytes) -> SourceFile:
    """ZIP içindeki bir .py dosyasını denetler; sorun varsa reddetmez, işaretler (6a)."""
    try:
        content = _decode(raw)
        _check_not_empty(content)
    except IngestError as exc:
        return _build_source_file(path, "", (str(exc), None))
    return _build_source_file(path, content, _check_syntax(content))


def _load_zip(data: bytes) -> list[SourceFile]:
    """UC-02 akışı: ZIP'i doğrular, .py dosyalarını SourceFile olarak döndürür."""
    _check_zip_size(data)
    sources: list[SourceFile] = []
    total = 0
    with _open_zip(data) as zf:
        for info in _validate_entries(zf):
            budget = min(MAX_PY_BYTES, MAX_TOTAL_UNCOMPRESSED - total)
            raw = _read_member(zf, info, budget)
            total += len(raw)
            sources.append(_member_to_source(info.filename.replace("\\", "/"), raw))
    return sources
