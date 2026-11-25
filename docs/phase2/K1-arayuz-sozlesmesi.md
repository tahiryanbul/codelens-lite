# Arayüz Sözleşmesi – ingest/ (K1)

## Fonksiyon

```python
def load_sources(name: str, data: bytes) -> list[SourceFile]:
    """Yüklenen .py veya .zip dosyasını doğrular ve kaynak dosya listesi döndürür."""
```

- `name`: Yüklenen dosyanın adı (uzantıdan .py / .zip akışı seçilir).
- `data`: Dosyanın ham baytları. Streamlit tarafında `load_sources(f.name, f.getvalue())` çağrılır.
- Dönüş: Her `.py` dosyası için bir `SourceFile`. Tek dosya yüklemede liste tek elemanlıdır.

## Veri modeli

`SourceFile` K2'nin `codelens/models.py` dosyasında tanımlıdır:

| Alan | Anlamı |
|---|---|
| `path` | Tek dosyada dosya adı, ZIP'te göreli yol (`pkg/utils.py`) |
| `content` | UTF-8'e çevrilmiş kaynak kod |
| `line_count` | Satır sayısı |
| `syntax_error` | Sorun varsa kısa mesaj, yoksa `None` |
| `syntax_error_line` | Sözdizimi hatasının satırı, bilinmiyorsa `None` |
| `is_valid` | `syntax_error` yoksa `True` |

İlk taslaktaki `size_bytes` alanı sözleşmeden çıkarıldı.

## Hatalar

- `IngestError`: kullanıcıya gösterilecek anlaşılır mesaj taşır.
- `UnsafeArchiveError` (IngestError'ın alt sınıfı): path traversal ya da symlink; arayüz güvenlik uyarısı gösterir.

## Davranış kuralları
- Tek `.py`: her sorun (uzantı, boyut, boş dosya, kodlama, sözdizimi) `IngestError` fırlatır. Sözdizimi hatasında mesaj `Satır N: ...` biçimindedir.
- ZIP: sözdizimi hatalı, boş ya da kodlaması çözülemeyen dosyalar listede kalır, `syntax_error` (ve biliniyorsa `syntax_error_line`) dolu gelir. Tüketen modüller `is_valid` ile bunları atlar.
- ZIP: path traversal, symlink, şifreli girdi, bozuk ZIP ya da limit aşımında ZIP'in tamamı reddedilir.
- ZIP'te hiç `.py` yoksa boş liste döner; arayüz "Analiz edilecek Python dosyası bulunamadı" uyarısını gösterir.
- Yüklenen kod hiçbir koşulda çalıştırılmaz.
- Limitler `codelens/ingest/limits.py` içindeki sabitlerden okunur.