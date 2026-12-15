# K2 – White-box Test ve McCabe Analizi (analysis/, report/)

Kapsam: `codelens/analysis/`, `codelens/report/` (UC-03 / UC-04). Sahibi: Buğra.
Testler: `tests/analysis/`, `tests/report/`. Basis path testleri: `tests/analysis/test_whitebox_basis_paths.py`.
Araçlar: Radon 6.0.1, pytest 9, pytest-cov 5 (`--cov-branch`).

## 1. Radon sonuçları

Komut: `radon cc codelens/analysis codelens/report -s -a --total-average`

| Ölçüt | Değer |
|---|---|
| Analiz edilen blok | 35 (fonksiyon, metot ve sınıf) |
| Ortalama karmaşıklık | 2,6 (A) |
| En yüksek CC | 7 (`compute_score`, derece B) |
| CC > 10 olan fonksiyon | Yok |
| Bakım yapılabilirlik (MI, `radon mi -s`) | Tüm dosyalar A; en düşük `report/tables.py` (49,0) ve `report/view.py` (51,2) |

Quality gate (fonksiyon başına CC ≤ 10) sağlanıyor. CC > 10 fonksiyon olmadığı için refactor gerekmedi.

En yüksek CC değerleri:

| Fonksiyon | Dosya | CC | Derece |
|---|---|---|---|
| `compute_score` | `analysis/score.py` | 7 | B |
| `_candidate_reasons` | `analysis/score.py` | 6 | B |
| `scan_security`, `_flatten`, `module_metrics` | `analysis/` | 5 | A |
| `analyze_complexity`, `complex_ratio` | `analysis/` | 4 | A |

## 2. Elle CC hesabı

Yöntem: V(G) = E − N + 2 ve karar noktası + 1. Radon'un sayımıyla uyumlu olması için `if`, `for`, `while`, `except`, `and`/`or` ve üreteç/liste üreteci (comprehension) içindeki her `for` ve her `if` karar noktası sayıldı. `min()` ve `max()` fonksiyon çağrısıdır; Radon bunları karar noktası saymaz (bkz. 2.3).

### 2.1 `compute_score` (UC-04, kalite skoru)

Kaynak kod özeti:

```python
ratio = complex_ratio(functions)
high   = sum(1 for f in findings if f.severity == "HIGH")     # karar 1 (for) + 2 (if)
medium = sum(1 for f in findings if f.severity == "MEDIUM")   # karar 3 (for) + 4 (if)
low    = sum(1 for f in findings if f.severity == "LOW")      # karar 5 (for) + 6 (if)
cc_penalty = min(50, 50 * ratio)                              # Radon saymaz
security_penalty = min(50, 20*high + 8*medium + 2*low)        # Radon saymaz
score = round_half_up(max(0, min(100, 100 - cc_penalty - security_penalty)))
```

Akış grafiği:

```mermaid
flowchart TD
    N1["1: ratio = complex_ratio(functions)"]
    N2{"2: H üreteci: sıradaki bulgu var mı?"}
    N3{"3: severity == HIGH?"}
    N4["4: high += 1"]
    N5{"5: M üreteci: sıradaki bulgu var mı?"}
    N6{"6: severity == MEDIUM?"}
    N7["7: medium += 1"]
    N8{"8: L üreteci: sıradaki bulgu var mı?"}
    N9{"9: severity == LOW?"}
    N10["10: low += 1"]
    N11["11: cezalar, kırpma, ScoreBreakdown döndür"]
    EXIT(["ÇIKIŞ"])
    N1 --> N2
    N2 -- evet --> N3
    N3 -- evet --> N4
    N4 --> N2
    N3 -- hayır --> N2
    N2 -- hayır --> N5
    N5 -- evet --> N6
    N6 -- evet --> N7
    N7 --> N5
    N6 -- hayır --> N5
    N5 -- hayır --> N8
    N8 -- evet --> N9
    N9 -- evet --> N10
    N10 --> N8
    N9 -- hayır --> N8
    N8 -- hayır --> N11
    N11 --> EXIT
```

- Düğüm sayısı N = 12 (11 düğüm + ÇIKIŞ), kenar sayısı E = 17.
- **V(G) = 17 − 12 + 2 = 7**
- Karar noktası: 3 üreteç `for` + 3 üreteç `if` = 6, 6 + 1 = **7**
- Radon: **B (7)**. Üç yöntem aynı sonucu veriyor.

Temel yollar ve testler:

| Yol | Akış | Girdi | Test |
|---|---|---|---|
| P1 | 1 → 2 → 5 → 8 → 11 | bulgu yok | `test_compute_score_p1_no_findings_all_loops_skipped` |
| P2 | 1 → 2 → 3 → 4 → 2 → 5 → 6 → 5 → 8 → 9 → 8 → 11 | 1 High | `test_compute_score_p2_single_high` |
| P3 | 1 → 2 → 3 → 2 → 5 → 6 → 7 → 5 → 8 → 9 → 8 → 11 | 1 Medium | `test_compute_score_p3_single_medium` |
| P4 | 1 → 2 → 3 → 2 → 5 → 6 → 5 → 8 → 9 → 10 → 8 → 11 | 1 Low | `test_compute_score_p4_single_low` |
| P5 | H üreteci döner, M üreteci hiç dönmez | – | Uygulanamaz |
| P6 | M üreteci döner, L üreteci hiç dönmez | – | Uygulanamaz |
| P7 | H üreteci hiç dönmez, M üreteci döner | – | Uygulanamaz |

V(G) = 7 olduğu için 7 temel yol vardır. Üç üreteç aynı `findings` listesini dolaştığı için ya üçü de hiç dönmez (boş liste) ya da üçü de aynı sayıda döner. Kenar sayımları (1, H, M, L) dört değişkene bağlı olduğundan uygulanabilir doğrusal bağımsız yol sayısı **4**'tür; dördü de test edildi. P5–P7 mantıksal olarak mümkün değildir (K1'in `_check_declared_limits` P6'sı ile aynı durum).

### 2.2 `_candidate_reasons` (UC-04, FR05.4 neden listesi)

Kaynak kod özeti:

```python
complex_count = sum(1 for f in functions if f.is_complex)   # karar 1 (for) + 2 (if)
severity_parts = [("HIGH", ...), ("MEDIUM", ...), ("LOW", ...)]
candidates = [(cc_penalty, "...")]
for key, count, label in severity_parts:                     # karar 3
    candidates.append(...)
return [c for c in candidates if c[0] > 0]                   # karar 4 (for) + 5 (if)
```

Akış grafiği:

```mermaid
flowchart TD
    N1["1: üreteci başlat"]
    N2{"2: sıradaki fonksiyon var mı?"}
    N3{"3: is_complex?"}
    N4["4: complex_count += 1"]
    N5["5: severity_parts ve CC adayını oluştur"]
    N6{"6: for: sıradaki severity var mı?"}
    N7["7: adayı ekle"]
    N8{"8: süzgeç: sıradaki aday var mı?"}
    N9{"9: puan kaybı > 0?"}
    N10["10: adayı listeye al"]
    N11["11: listeyi döndür"]
    EXIT(["ÇIKIŞ"])
    N1 --> N2
    N2 -- evet --> N3
    N3 -- evet --> N4
    N4 --> N2
    N3 -- hayır --> N2
    N2 -- hayır --> N5
    N5 --> N6
    N6 -- evet --> N7
    N7 --> N6
    N6 -- hayır --> N8
    N8 -- evet --> N9
    N9 -- evet --> N10
    N10 --> N8
    N9 -- hayır --> N8
    N8 -- hayır --> N11
    N11 --> EXIT
```

- Düğüm sayısı N = 12, kenar sayısı E = 16.
- **V(G) = 16 − 12 + 2 = 6**
- Karar noktası: üreteç `for` + `if`, `for` döngüsü, liste üreteci `for` + `if` = 5, 5 + 1 = **6**
- Radon: **B (6)**. Üç yöntem aynı sonucu veriyor.

Temel yollar ve testler:

| Yol | Akış | Girdi | Test |
|---|---|---|---|
| P1 | 1 → 2 → 5 → 6 (×3) → 8 → 9 → 8 (×4, hepsi hayır) → 11 | fonksiyon yok, bulgu yok | `test_candidate_reasons_p1_no_functions_no_penalty` |
| P2 | 1 → 2 → 3 → 2 → 5 → … → 9 (hepsi hayır) → 11 | 1 basit fonksiyon | `test_candidate_reasons_p2_simple_function_skipped` |
| P3 | 1 → 2 → 3 → 4 → 2 → 5 → … → 9 → 10 (CC adayı) → … → 11 | 1 karmaşık fonksiyon | `test_candidate_reasons_p3_complex_function_counted_and_kept` |
| P4 | 1 → 2 → 5 → … → 9 → 10 (High adayı) → … → 11 | fonksiyon yok, 1 High | `test_candidate_reasons_p4_security_candidate_kept` |
| P5 | `for` döngüsü hiç dönmez | – | Uygulanamaz (`severity_parts` her zaman 3 elemanlı) |
| P6 | Süzgeç hiç dönmez | – | Uygulanamaz (`candidates` her zaman 4 elemanlı) |

V(G) = 6; uygulanabilir doğrusal bağımsız yol sayısı **4** (kenar sayımları 1, fonksiyon sayısı, karmaşık fonksiyon sayısı ve kalan aday sayısına bağlı). Dördü de test edildi.

### 2.3 Radon'un saymadığı dallar

`compute_score` içindeki `min()` / `max()` çağrıları gerçekte birer daldır, ama Radon bunları karar noktası saymaz. Bu yüzden basis path testleri bu dalları garanti etmez. White-box inceleme şunu gösterdi:

| İfade | Kırpma yapabilir mi? | Gerekçe |
|---|---|---|
| `min(50, 50·R_cc)` | Hayır | R_cc ≤ 1 olduğundan 50·R_cc ≤ 50 |
| `min(50, 20H + 8M + 2L)` | **Evet** | 3 High = 60 → 50 |
| `min(100, raw_score)` | Hayır | Cezalar ≥ 0 |
| `max(0, raw_score)` | Hayır | 100 − 50 − 50 = 0 |

Skorun 0–100 aralığında kalmasını (FR05.3) asıl sağlayan, iki cezanın 50'şer puanla sınırlanmasıdır; dış kırpma savunma amaçlıdır ve kaldırılmadı. Bu dallar `test_compute_score_hidden_clamp_branches` ile sınır değerlerde (0, 40, 50, 60 → 50 ceza; skor 100, 50, 0) test edildi.

## 3. Kapsam (coverage)

Komut: `pytest tests/analysis tests/report --cov=codelens.analysis --cov=codelens.report --cov-branch`

| Dosya | Satır | Dal (branch) | Kapsam |
|---|---|---|---|
| `analysis/complexity.py` | 59 | 14 | %100 |
| `analysis/security.py` | 43 | 8 | %100 |
| `analysis/score.py` | 36 | 6 | %100 |
| `analysis/pipeline.py` | 18 | 2 | %100 |
| `report/tables.py` | 35 | 4 | %100 |
| `report/view.py` | 65 | 14 | %100 |
| `report/charts.py` | 10 | 0 | %100 |
| **Toplam** | **271** | **48** | **%100** |

110 test durumu (parametrize dahil): UC-03 karmaşıklık 24, UC-04 skor 41, UC-04 güvenlik 16, basis path 13, rapor tabloları 10, rapor ekranı 5, statik "kod çalıştırma yok" kontrolü 1. Coverage.py üreteçlerin içindeki dalları ayrı ölçmez; bu dallar 2.1 ve 2.2'deki basis path testleriyle kapsandı.

## 4. Sonuç ve yorum

- Tüm fonksiyonlar CC ≤ 10; en karmaşık iki fonksiyon B (7) ve B (6). Refactor gerekmedi.
- İki fonksiyonun da karmaşıklığının çoğu `sum(1 for … if …)` gibi tek satırlık üreteçlerden geliyor. Radon bunları döngü + koşul olarak sayıyor, ama gerçek davranış basit. Buna karşılık skorun sınırlarını belirleyen `min()`/`max()` hiç sayılmıyor. **CC, kodun sözdizimsel yapısını ölçer; okunabilirliği ya da hata riskini doğrudan ölçmez.** Bu, Phase 5 "metriklerin sınırları" bölümünde kullanılacak.
- Phase 3'te testler sırasında bulunan hata (Radon'un sınıf metotlarını hem üst düzeyde hem `Class.methods` içinde döndürmesi, metotların iki kez sayılması) `test_methods_are_not_counted_twice` ile kalıcı olarak korunuyor.
- İsteğe bağlı iyileştirme: `compute_score` içindeki üç üreteç, `security.count_by_severity` kullanılarak tek döngüye indirilebilir (CC 7 → 1, sayım `count_by_severity` içinde CC 2). Davranış değişmeyeceği ve eşik aşılmadığı için Phase 4'te yapılmadı.
