# Arayüz Sözleşmesi – ingest/ (K1)

## Fonksiyon

```python
def load_sources(name: str, data: bytes) -> list[SourceFile]:
    """Yüklenen .py veya .zip dosyasını doğrular ve kaynak dosya listesi döndürür."""
```

- `name`: Yüklenen dosyanın adı (uzantıdan .py / .zip akışı seçilir).
- `data`: Dosyanın ham baytları. Streamlit tarafında `load_sources(f.name, f.getvalue())` çağrılır.
- Dönüş: Her geçerli `.py` dosyası için bir `SourceFile`. Tek dosya yüklemede liste tek elemanlıdır.
- Hata: Geçersiz yükleme `IngestError` fırlatır. Mesaj kullanıcıya olduğu gibi gösterilir.

## Veri modeli (K2'nin `models.py` dosyasında tanımlanır)

```python
@dataclass(frozen=True)
class SourceFile:
    path: str                        # ZIP içindeki yol ya da dosya adı
    content: str                     # UTF-8'e çevrilmiş kaynak kod
    line_count: int
    size_bytes: int
    syntax_error: str | None = None  # örn. "Satır 12: invalid syntax"
```

```python
class IngestError(Exception):
    """Kullanıcıya gösterilecek, anlaşılır hata mesajı taşır."""
```

## Davranış kuralları
- Tek `.py` yüklemede sözdizimi hatası varsa `IngestError` fırlatılır (analiz başlamaz).
- ZIP'te sözdizimi hatalı dosyalar listeye `syntax_error` dolu olarak girer, geçerli dosyalar kullanılabilir.
- Yüklenen kod hiçbir koşulda çalıştırılmaz.
- Limitler `codelens/ingest/limits.py` içindeki sabitlerden okunur.
- Sözleşme Phase 2 sonunda dondurulur; değişiklik PR ile ve 4 kişinin onayıyla yapılır.