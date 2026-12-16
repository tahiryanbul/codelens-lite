# K1 – White-box Test ve McCabe Analizi (ingest/)

Kapsam: `codelens/ingest/` (UC-01 / UC-02). Testler: `tests/ingest/`.

## 1. Radon sonuçları

Komut: `radon cc codelens/ingest -s -a`

| Ölçüt | Değer |
|---|---|
| Analiz edilen blok | 23 (fonksiyon ve sınıf) |
| Ortalama karmaşıklık | 2,65 (A) |
| En yüksek CC | 6 (`_check_declared_limits`, derece B) |
| CC > 10 olan fonksiyon | Yok |
| Bakım yapılabilirlik (MI) | `loader.py` A (46,5), diğer dosyalar A |

Quality gate (fonksiyon başına CC ≤ 10) sağlanıyor. CC > 10 fonksiyon bulunmadığı için refactor gerekmedi.

En yüksek CC değerleri:

| Fonksiyon | CC | Derece |
|---|---|---|
| `_check_declared_limits` | 6 | B |
| `_validate_entries` | 5 | A |
| `_check_syntax`, `_check_entry_path`, `_is_python_entry`, `_read_member` | 4 | A |

## 2. Elle CC hesabı

Yöntem: V(G) = E − N + 2 ve karar noktası + 1. Radon'un sayımıyla uyumlu olması için `if`, `for`, `while`, `except`, mantıksal operatör ve üreteç (generator/comprehension) döngüleri karar noktası sayıldı.

### 2.1 `_check_declared_limits`

Kaynak kod özeti:

```python
if len(py_infos) > MAX_PY_FILES: raise ...                                       # karar 1
if any(info.file_size > MAX_PY_BYTES for info in py_infos): raise ...            # karar 2 (if) + 3 (üreteç)
if sum(info.file_size for info in py_infos) > MAX_TOTAL_UNCOMPRESSED: raise ...  # karar 4 (if) + 5 (üreteç)
```

Akış grafiği:

```mermaid
flowchart TD
    N1{"1: len(py_infos) > MAX_PY_FILES?"}
    N2["2: raise IngestError (sayı)"]
    N3{"3: any() üreteci: sıradaki girdi var mı?"}
    N4["4: file_size > MAX_PY_BYTES hesapla"]
    N5{"5: any() sonucu True mu?"}
    N6["6: raise IngestError (tek dosya)"]
    N7{"7: sum() üreteci: sıradaki girdi var mı?"}
    N8["8: file_size topla"]
    N9{"9: toplam > MAX_TOTAL_UNCOMPRESSED?"}
    N10["10: raise IngestError (toplam)"]
    N11["11: dönüş (None)"]
    EXIT(["ÇIKIŞ"])
    N1 -- evet --> N2
    N1 -- hayır --> N3
    N3 -- evet --> N4
    N4 --> N3
    N3 -- hayır --> N5
    N5 -- evet --> N6
    N5 -- hayır --> N7
    N7 -- evet --> N8
    N8 --> N7
    N7 -- hayır --> N9
    N9 -- evet --> N10
    N9 -- hayır --> N11
    N2 --> EXIT
    N6 --> EXIT
    N10 --> EXIT
    N11 --> EXIT
```

- Düğüm sayısı N = 12 (11 düğüm + ÇIKIŞ), kenar sayısı E = 16.
- **V(G) = 16 − 12 + 2 = 6**
- Karar noktası: 3 `if` + 2 üreteç döngüsü = 5, 5 + 1 = **6**
- Radon: **B (6)**. Üç yöntem aynı sonucu veriyor.

Temel yollar ve testler (`tests/ingest/test_whitebox.py`):

| Yol | Akış | Test |
|---|---|---|
| P1 | 1 → 3 → 4 → 3 → 5 → 7 → 8 → 7 → 9 → 11 | `test_declared_limits_p1_baseline_all_within_limits` |
| P2 | 1 → 2 | `test_declared_limits_p2_too_many_files` |
| P3 | 1 → 3 → 4 → 3 → 5 → 6 | `test_declared_limits_p3_single_file_too_large` |
| P4 | 1 → 3 → 4 → 3 → 5 → 7 → 8 → 7 → 9 → 10 | `test_declared_limits_p4_total_too_large` |
| P5 | 1 → 3 → 5 → 7 → 9 → 11 (boş liste) | `test_declared_limits_p5_empty_list` |
| P6 | İlk üreteç hiç dönmeden ikinci üretecin dönmesi | Uygulanamaz (iki üreteç aynı listeyi dolaşır) |

V(G) = 6 olduğu için 6 temel yol vardır. Altısından beşi uygulanabilir ve beşi de test edildi. P6 mantıksal olarak mümkün olmadığı için testi yoktur.

### 2.2 `_validate_entries`

```mermaid
flowchart TD
    N1["1: infos = zf.infolist()"]
    N2{"2: len(infos) > MAX_ZIP_ENTRIES?"}
    N3["3: raise IngestError"]
    N4{"4: for: sıradaki girdi var mı?"}
    N5["5: yol, symlink ve şifre kontrolleri"]
    N6{"6: liste üreteci: sıradaki girdi var mı?"}
    N7{"7: _is_python_entry(info)?"}
    N8["8: listeye ekle"]
    N9["9: _check_declared_limits(py_infos)"]
    N10["10: return py_infos"]
    EXIT(["ÇIKIŞ"])
    N1 --> N2
    N2 -- evet --> N3
    N2 -- hayır --> N4
    N4 -- evet --> N5
    N5 --> N4
    N4 -- hayır --> N6
    N6 -- evet --> N7
    N7 -- evet --> N8
    N8 --> N6
    N7 -- hayır --> N6
    N6 -- hayır --> N9
    N9 --> N10
    N3 --> EXIT
    N10 --> EXIT
```

- N = 11, E = 14 → **V(G) = 14 − 11 + 2 = 5**
- Karar noktası: 1 `if` + 1 `for` + 1 üreteç döngüsü + 1 üreteç koşulu = 4, 4 + 1 = **5**
- Radon: **A (5)**

| Yol | Akış | Test |
|---|---|---|
| P1 | 1 → 2 → 4 → 5 → 4 → 6 → 7 → 8 → 6 → 9 → 10 | `test_validate_entries_p1_baseline_keeps_py_file` |
| P2 | 1 → 2 → 3 | `test_validate_entries_p2_too_many_entries` |
| P3 | 1 → 2 → 4 → 6 → 9 → 10 (boş ZIP) | `test_validate_entries_p3_empty_zip` |
| P4 | 1 → 2 → 4 → 5 → 4 → 6 → 7 → 6 → 9 → 10 | `test_validate_entries_p4_only_non_py_entries` |
| P5 | `for` döngüsüne girip liste üretecinin hiç dönmemesi | Uygulanamaz (aynı liste) |

Karışık girdi testi (`test_validate_entries_p5_mixed_entries`) bağımsız bir yol değil, P1 + P4 − P3 birleşimidir, ek güvence olarak durur. Döngü içindeki güvenlik kontrolleri (path traversal, symlink, şifre) `test_uc02_zip_checks.py` ve `test_malicious_zips.py` testleriyle kapsanıyor.

### 2.3 Rapor için not
CC, bir fonksiyonun gerektirdiği minimum bağımsız yol sayısıdır. Burada iki fonksiyonun temel yol sayısı 6 ve 5 çıktı, ancak her ikisinde de bir yol mantıksal olarak uygulanamaz. Bu yüzden uygulanabilir yol sayısı CC'den bir eksiktir. CC test sayısı için üst sınır değil, tasarım rehberidir.

## 3. Test kapsamı

Komut: `pytest --cov=codelens/ingest --cov-branch --cov-report=term-missing`

| | Phase 3 sonu | Phase 4 (şimdi) |
|---|---|---|
| Test sayısı (`tests/ingest`) | 77 | 117 |
| Satır kapsamı | %97 (4 satır eksik) | %100 |
| Dal (branch) kapsamı | 40 dalın 2'si kısmi | 42 dalın tamamı |

Quality gate: ingest/ için ≥ %85 → sağlanıyor.

Eklenen testler:
- `test_whitebox.py`: kapsanmayan dallar (kodlama tespit edilemedi, `RecursionError`/`MemoryError`, UTF-16/32 tespiti, dizin girdisi) ve basis path testleri.
- `test_malicious_zips.py`: kötü niyetli ZIP seti ve BUG-01 / BUG-02 regresyon testleri.

## 4. Güvenlik taraması (Bandit)

Komut: `bandit -r codelens/ingest`

Sonuç: 0 High, 0 Medium, 0 Low bulgu ("No issues identified"). Quality gate (0 High) sağlanıyor.

## 5. Kötü niyetli ZIP seti

`tests/ingest/test_malicious_zips.py` içinde bellekte üretilir, hiçbiri diske yazılmaz:

| Saldırı | Örnek | Sonuç |
|---|---|---|
| Path traversal | `../evil.py`, `/etc/evil.py`, `C:\evil.py`, `\\sunucu\paylasim\evil.py` (8 varyant) | ZIP tamamen reddedilir (UnsafeArchiveError) |
| Symlink | `external_attr` ile sembolik bağlantı girdisi | ZIP reddedilir |
| Şifreli ZIP | Şifreleme biti ayarlı girdi | Reddedilir |
| Zip bomb | 2 MB sıfır içeren, birkaç KB'lık ZIP | Reddedilir (tek dosya limiti) |
| Çok girdi / çok dosya | 1001 girdi, 101 `.py` | Reddedilir |
| Yalan söyleyen başlık | Merkezi dizinde beyan edilen boyut = 10 | Reddedilir (BUG-02 düzeltmesi) |
| Bozuk içerik | Bozuk sıkıştırma, CRC hatası, kesik veri | Reddedilir (BUG-02 düzeltmesi) |
| İç içe ZIP | ZIP içinde ZIP | Açılmaz |
| İkili çöp `.py` | Rastgele baytlardan oluşan `.py` | İşaretlenir, çökmez |

Bu çalışma sırasında iki hata bulundu: bkz. `docs/phase4/K1-hata-kayitlari.md`.
