
# Buğra – Phase 2: UC-03 ve UC-04

Sahibi: Buğra · Modüller: `analysis/`, `report/`, `models.py` · Durum: taslak, ekip onayı bekliyor

## 1. Functional Requirements ve acceptance criteria

| ID     | UC    | Requirement                                                                                                                   | Acceptance criteria                                                                                                   |
| ------ | ----- | ----------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| FR04.1 | UC-03 | Her geçerli `.py` dosyasındaki fonksiyon ve metotlar için Radon ile CC ve rank (A–F) hesaplanır                        | CC'si bilinen 10 örnek fonksiyonda sonuç Radon'la ve elle hesapla aynı                                             |
| FR04.2 | UC-03 | Sonuçlar dosya, fonksiyon, satır, CC, rank sütunlu tabloda gösterilir; CC'ye göre sıralanır, dosyaya göre filtrelenir | Azalan sıralamada ilk satır en yüksek CC; filtrede yalnızca seçilen dosyanın satırları kalır                 |
| FR04.3 | UC-03 | CC > 10 olan fonksiyonlar vurgulanır                                                                                         | CC = 10 vurgulanmaz, CC = 11 vurgulanır                                                                              |
| FR04.4 | UC-03 | CC dağılımı grafikle gösterilir                                                                                          | Grafikteki rank sayıları tablodaki sayılarla birebir aynı                                                         |
| FR04.5 | UC-03 | Fonksiyonsuz kodda modül metrikleri ve bilgi mesajı gösterilir                                                             | Sadece modül düzeyi kod içeren dosyada uygulama çökmez, mesaj çıkar                                            |
| FR04.6 | UC-03 | Radon'un işleyemediği dosya atlanır ve uyarı listesine eklenir                                                            | Diğer dosyalar analiz edilir; atlanan dosya `warnings` içinde                                                     |
| FR05.1 | UC-04 | Bandit bulguları dosya, satır, açıklama, severity, confidence ile listelenir                                              | `tests/fixtures/bandit_samples.py`'de B404 Low, B602 High, B307 Medium, B101 Low raporlanır (toplam 1 H, 1 M, 2 L) |
| FR05.2 | UC-04 | Bulgular severity'ye göre sayılır ve grafikle gösterilir                                                                  | Grafikteki sayılar listedeki sayılarla aynı                                                                        |
| FR05.3 | UC-04 | 0–100 kalite skoru, formül açıklamasıyla gösterilir                                                                     | Skor her zaman 0–100; bulgusuz ve tüm CC ≤ 10 kodda 100                                                            |
| FR05.4 | UC-04 | Skor < 50 ise puanı en çok düşüren 3 neden listelenir                                                                    | Skor 49'da liste çıkar, 50'de çıkmaz                                                                              |
| FR05.5 | UC-04 | Bulgu yoksa "Güvenlik sorunu bulunamadı" gösterilir                                                                        | Temiz kodda mesaj çıkar, boş tablo çıkmaz                                                                        |

İlgili NFR'ler: NFRFUN-1 (sonuç doğruluğu), NFRPERF-1 (100 dosyalı ZIP ≤ 30 sn; analiz bu sürenin büyük kısmı).

Notlar:

- Radon `cc_visit` sınıf bloklarını da döndürür; tabloya yalnızca fonksiyonlar ve metotlar alınır.
- Radon, koşullardaki `and` / `or` operatörlerini de karar noktası sayar. Elle hesapta aynı kuralı kullanın, yoksa sonuçlar tutmaz.
- Rank aralıkları (Radon): A 1–5, B 6–10, C 11–20, D 21–30, E 31–40, F 41+.

### Doğrulama (11.11.2026, Radon 6.0.1 ve Bandit 1.9.4)

- `known_cc.py` içindeki 11 fonksiyonun elle hesaplanan CC'si Radon'la birebir aynı çıktı (1, 2, 2, 3, 3, 4, 4, 4, 10, 11). CC 10 → rank B, CC 11 → rank C.
- Radon `Grader` sınıfını ayrıca A (5) olarak döndürdü; tabloya sınıf blokları alınmamalı.
- Bandit, beklenen 3 bulguya ek olarak `import subprocess` için B404 (Low) verdi; acceptance criteria buna göre düzeltildi.
- Radon ve Bandit sürümleri `requirements.txt`'te sabitlenmeli; sürüm değişirse bu fixture'lar tekrar çalıştırılır.

## 2. Quality score formülü

```
Score = 100 − min(50, 50 · R_cc) − min(50, 20H + 8M + 2L)
```

- `R_cc` = CC > 10 olan fonksiyon sayısı / toplam fonksiyon sayısı (fonksiyon yoksa 0)
- `H, M, L` = Bandit High / Medium / Low bulgu sayısı
- Sonuç tam sayıya yuvarlanır ve 0–100'e kırpılır.

Gerekçe:

- Karmaşıklık ve güvenlik eşit ağırlıkta (50'şer); biri diğerini tamamen ezemez.
- Karmaşıklık için **oran** kullanılır, böylece büyük projeler sırf fonksiyon sayısı yüzünden cezalanmaz.
- Güvenlikte **sayı** kullanılır, çünkü tek bir High bulgu bile önemlidir. 20 / 8 / 2 ağırlıkları High'ı Low'un 10 katı sayar; 3 High tek başına güvenlik payını tüketir.

Elle hesaplanmış örnekler (boundary value testlerine de girer):

| # | Durum                                                                                   | R_cc | Bandit          | Hesap           | Skor          |
| - | --------------------------------------------------------------------------------------- | ---- | --------------- | --------------- | ------------- |
| 1 | 8 fonksiyon, hepsi CC ≤ 10, bulgu yok                                                  | 0    | –              | 100 − 0 − 0   | **100** |
| 2 | 10 fonksiyon, 3'ü CC > 10; 1 M, 2 L                                                    | 0,3  | 8 + 4 = 12      | 100 − 15 − 12 | **73**  |
| 3 | 4 fonksiyon, 2'si CC > 10; 1 H                                                          | 0,5  | 20              | 100 − 25 − 20 | **55**  |
| 4 | Hepsi CC > 10; 3 H                                                                      | 1    | 60 → 50        | 100 − 50 − 50 | **0**   |
| 5 | Fonksiyon yok; 1 H                                                                      | 0    | 20              | 100 − 0 − 20  | **80**  |
| 6 | `bandit_samples.py` (gerçek Bandit çıktısı): 3 fonksiyon CC ≤ 10; 1 H, 1 M, 2 L | 0    | 20 + 8 + 4 = 32 | 100 − 0 − 32  | **68**  |

Sınırlar (sunumda açıkça söylenecek):

- Skor evrensel bir doğru değil, karşılaştırma için bir tahmindir.
- Küçük projede tek bir CC = 11 fonksiyon bile oranı çok yükseltir (2 fonksiyonda −25).
- Bandit Low bulguları gürültülü olabilir (ör. testlerdeki `assert`).
- Okunabilirlik, test kapsamı gibi kalite boyutları skora girmez.

## 3. Test senaryoları (UC-03 / UC-04)

| ID     | Teknik | Girdi                                                                    | Beklenen                                                     |
| ------ | ------ | ------------------------------------------------------------------------ | ------------------------------------------------------------ |
| T-03.1 | BVA    | CC = 10 ve CC = 11 fonksiyon                                             | Yalnızca 11 vurgulanır                                     |
| T-03.2 | EP     | `tests/fixtures/known_cc.py` (10 fonksiyon + 1 metot, `parametrize`) | Her CC ve rank doğru; `Grader` sınıf bloğu tabloda yok |
| T-03.3 | EP     | Sadece modül düzeyi kod                                                | Bilgi mesajı, çökme yok                                   |
| T-03.4 | EP     | Sınıf + metotlar                                                       | Ad `Sinif.metot` biçiminde                                |
| T-03.5 | Hata   | Radon'un işleyemediği dosya + geçerli dosya                           | Geçerli dosya analiz edilir, diğeri `warnings`'te        |
| T-04.1 | BVA    | Örnek 1 ve örnek 4                                                     | 100 ve 0; asla negatif ya da 100 üstü değil               |
| T-04.2 | EP     | Örnek 2, 3, 5                                                           | 73, 55, 80                                                   |
| T-04.3 | BVA    | Skoru 49 ve 50 olan girdiler                                             | Neden listesi yalnızca 49'da                                |
| T-04.4 | EP     | `bandit_samples.py`                                                    | B404 Low, B602 High, B307 Medium, B101 Low; skor 68          |
| T-04.5 | EP     | Temiz kod                                                                | "Güvenlik sorunu bulunamadı"                               |

White-box (Phase 4, kendi modülüm): `compute_score` için basis path testleri; yol sayısı = fonksiyonun CC'si.
Black-box: Tahir bu senaryoları kullanarak benim modülümü test eder.

## 4. Riskler

| ID   | Threat                                                | STRIDE | Score (L × I) | Mitigation                                                                                  | Verified by            |
| ---- | ----------------------------------------------------- | ------ | -------------- | ------------------------------------------------------------------------------------------- | ---------------------- |
| R-10 | Yanlış quality score                                | T      | 3 × 3 = 9     | Formül dokümante; 0–100 clamp; elle hesaplanmış örnekler                              | T-04.1, T-04.2         |
| R-11 | Radon bir dosyayı parse edemez / elle hesapla tutmaz | D      | 3 × 2 = 6     | Dosya atlanır ve uyarılır; Radon sürümü sabitlenir; `and`/`or` kuralı belgelenir | T-03.2, T-03.5         |
| R-12 | Bandit dosya yolu ister, UC-02 "diske yazma" der      | I      | 3 × 3 = 9     | ADR-002: Bandit Python API'si veya asla çalıştırılmayan geçici klasör                | ADR-002 kararı + test |
| R-13 | Büyük ZIP'te analiz 30 sn'yi aşar                  | D      | 2 × 3 = 6     | Dosya başına tek geçiş; Ayşenur'un limitleri (100 dosya, 20 MB)                        | Zamanlı PyTest        |

## 5. Modül sözleşmesi (fonksiyon imzaları, öneri)

Veri tipleri `codelens/models.py` içinde.

```python
# Ayşenur – ingest/
def load_sources(name: str, data: bytes) -> list[SourceFile]: ...  # Phase 3 kodu ile eşitlendi

# Buğra – analysis/, report/
def analyze_complexity(sources: list[SourceFile]) -> tuple[list[FunctionMetric], list[str]]: ...
def scan_security(sources: list[SourceFile]) -> list[SecurityFinding]: ...
def compute_score(functions: list[FunctionMetric],
                  findings: list[SecurityFinding]) -> ScoreBreakdown: ...

# Tuana – ai/
def get_suggestion(source: SourceFile, function: FunctionMetric) -> Suggestion: ...

# Tahir – history/
def save_analysis(result: AnalysisResult) -> int: ...
def list_analyses() -> list[AnalysisResult]: ...
```

`analyze_complexity` ikinci değer olarak uyarı listesini döndürür (FR04.6).

## 6. Hocaya sorulacaklar

1. Score formülü ve 50/50 ağırlık mantıklı mı?
2. Bandit için asla çalıştırılmayan geçici klasör güvenlik açısından kabul edilebilir mi?
3. `models.py` dondurulmadan önce eksik görülen bir alan var mı?
