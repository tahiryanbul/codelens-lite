"""ingest/ modülünün hata sınıfları."""


class IngestError(Exception):
    """Kullanıcıya gösterilecek, anlaşılır hata mesajı taşır."""


class UnsafeArchiveError(IngestError):
    """Path traversal, symlink gibi güvenlik ihlali; ZIP tamamen reddedilir."""
