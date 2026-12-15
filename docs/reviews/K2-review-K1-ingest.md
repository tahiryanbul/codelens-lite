# Code review: K1 `ingest/` (UC-01 / UC-02)

- İnceleyen: K2 – Buğra · Kod sahibi: K1 – Ayşenur
- Kapsam: `codelens/ingest/loader.py`, `limits.py`, `errors.py`, `tests/ingest/`
- Tarih: 09.12.2026 · Commit: `main` (PR #13 sonrası)

Bu notlar PR üzerinde yorum olarak yazılmak için hazırlandı. Rapor için en az bir yorumun ve düzeltmesinin ekran görüntüsü saklanmalı (phase planı, "Code review kuralı").

## Kontrol listesi

| Madde | Sonuç | Not |
|---|---|---|
| Okunabilirlik | ✅ | Fonksiyonlar küçük, her biri bir kabul kriterine (AC-01.x / AC-02.x) bağlı; docstring'ler net. |
| Test var mı | ✅ | 78 test geçiyor. `ingest/` satır kapsamı %97 (eşik %85). |
| CC ≤ 10 | ✅ | `radon cc codelens/ingest -s -a`: 23 blok, ortalama A (2.5); en yüksek CC 6 (`_check_declared_limits`). |
| Girdi doğrulaması | ⚠️ | Aşağıdaki 1. yorum. |
| Gizli bilgi | ✅ | Anahtar, şifre yok. |
| Kod çalıştırma yok | ✅ | `test_no_code_execution.py` ile statik olarak doğrulanıyor. |

## Yorumlar

### 1. ZIP içinde aynı yolda iki dosya kabul ediliyor (önem: orta)

`zipfile` aynı adla birden fazla girdiye izin verir. Şu an iki `a.py` girdisi olan ZIP, aynı `path`'e sahip iki `SourceFile` üretiyor:

```python
with zipfile.ZipFile(buf, "w") as z:
    z.writestr("a.py", "def f():\n    return 1\n")
    z.writestr("a.py", "def f():\n    return 2\n")
load_sources("x.zip", buf.getvalue())  # -> ['a.py', 'a.py']
```

Etkisi: `FunctionMetric.key` (`dosya::fonksiyon`) çakışır; UC-08'de (K4) iki analizi karşılaştırırken yanlış fonksiyon eşlenir, UC-03 tablosunda aynı dosya iki kez görünür.

Öneri: `_validate_entries` içinde normalize edilmiş yolları bir kümede tutup tekrar edeni reddetmek (`IngestError("ZIP içinde aynı adlı birden fazla dosya var: a.py")`) ve `test_uc02_zip_checks.py`'ye bir test eklemek.

### 2. Kapsanmayan üç dal (önem: düşük)

`pytest --cov` raporunda `loader.py` satır 74, 94–95 ve 175 çalışmıyor:

- 74: `charset-normalizer`'ın kodlamayı tespit edemediği durum (`detected is None`).
- 94–95: `ast.parse` sırasında `RecursionError` / `MemoryError` dalı.
- 175: `_read_member`'ın gerçek boyut sınırını aştığı durum (ZIP başlığında boyutu küçük gösterilen zip bomb).

175 özellikle önemli: başlığında yalan söyleyen ZIP, STRIDE tablosundaki zip bomb önleminin asıl kanıtı. Phase 4 white-box (branch coverage) testlerinde bu üç dal için test eklenmesi öneriliyor. 175 için `max_bytes` küçük verilerek `_read_member` doğrudan test edilebilir.

### 3. Sözleşmedeki imza ile kod farklı (önem: düşük, doküman)

`docs/phase2/bugra-uc03-04.md` bölüm 5'te `load_sources(uploaded_file)` yazıyor, kodda `load_sources(name: str, data: bytes)`. Kod daha iyi (Streamlit'ten bağımsız, test edilebilir). Dokümanı ben güncelleyeceğim; `K1-arayuz-sozlesmesi.md` de aynı imzayı göstermeli.

## Sonuç

Onay: ✅ 1. yorum düzeltildikten sonra. 2 ve 3 Phase 4'e bırakılabilir.
