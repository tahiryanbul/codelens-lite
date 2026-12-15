# ADR-002: Bandit entegrasyonu

- Durum: Önerildi
- Tarih: 09.12.2026
- Karar sahibi: K2 – Buğra (review: K1)
- İlgili: UC-04, FR05.1, risk R-12 (`docs/phase2/bugra-uc03-04.md`), ADR-001

## Bağlam

UC-04 güvenlik bulgularını Bandit 1.9.4 ile üretir. İki kısıt çakışıyor:

1. UC-02 (K1) ZIP'i **diske yazmadan, bellekte** açar ve kaynakları `SourceFile.content` metni olarak verir.
2. Bandit'in herkese açık arayüzü (CLI ve `BanditManager.discover_files`) **dosya yolu** ister; metin kabul eden resmi bir fonksiyonu yoktur.

Ayrıca yüklenen kod hiçbir koşulda çalıştırılmamalı ve kullanıcıdan gelen dosya adları (ör. `../../etc/x.py`) diske yazarken yol olarak kullanılmamalıdır. Streamlit Community Cloud tek süreçlidir ve `subprocess` ile ayrı Python süreci açmak hem yavaş hem de `tests/ingest/test_no_code_execution.py`'deki "subprocess yok" kuralına aykırıdır.

## Seçenekler

| Seçenek | Artıları | Eksileri |
|---|---|---|
| A. `bandit` CLI'yi `subprocess` ile çağırmak, geçici klasör | Bandit'in belgelenmiş kullanımı; JSON çıktı kararlı | Her analizde yeni Python süreci (~1 sn); `subprocess` import'u statik güvenlik testine ve Bandit'in kendi B404/B603 kurallarına takılır; hata yönetimi zor |
| **B. Bandit Python API'si (`BanditManager`), işletim sisteminin geçici klasörü, sıra numaralı dosya adları** | Aynı süreç, hızlı; `subprocess` yok; dosya adları `0.py, 1.py…` olduğu için path traversal imkânsız; `TemporaryDirectory` blok bitince her şeyi siler | Kısa süreliğine diske yazılır (UC-02'deki "diske yazmadan" ilkesinden küçük bir sapma); Bandit'in iç API'si sürüm değişince bozulabilir |
| C. Bandit API'sinin özel `_parse_file(fname, fdata, …)` metoduna bellekten veri vermek | Diske hiç yazılmaz | Alt çizgili (özel) metot; belgelenmemiş, her sürümde değişebilir; bakım riski yüksek |
| D. Bandit yerine kendi `ast` kurallarımızı yazmak | Tam kontrol, disk yok | Bandit'in onlarca kuralını yeniden yazmak kapsam dışı; doğruluk düşük, Phase 2'de Bandit'e göre yazılan kabul kriterleri geçersiz olur |

## Karar

**B seçildi.** `codelens/analysis/security.py`:

1. Yalnızca sözdizimi geçerli kaynaklar alınır.
2. `tempfile.TemporaryDirectory(prefix="codelens-")` ile işletim sisteminin geçici klasöründe bir klasör açılır.
3. Her kaynak `0.py`, `1.py`, … adıyla yazılır; `{geçici yol: orijinal yol}` eşlemesi tutulur.
4. `BanditManager(BanditConfig(), "file", quiet=True)` ile aynı süreçte tarama yapılır.
5. Bulgular orijinal dosya yoluna geri eşlenir, `SecurityFinding`'e çevrilir; Bandit'in `UNDEFINED` değeri `LOW` sayılır.
6. `with` bloğu bitince klasör ve tüm dosyalar silinir.

Yazılan dosyalar hiçbir zaman çalıştırılmaz ya da import edilmez; Bandit kodu yalnızca `ast` ile ayrıştırır.

## Sonuçlar

- R-12 kapatıldı. UC-02'nin "diske yazmadan aç" ilkesi **ZIP açma** adımı için geçerli kalır; analiz sırasında yalnızca kullanıcı adından bağımsız, kısa ömürlü geçici dosyalar oluşur.
- Doğrulayan testler (`tests/analysis/test_uc04_security.py`):
  - `test_temp_files_use_index_names_and_are_removed`: `../../etc/evil.py` adlı kaynak bile `0.py` olarak yazılır; tarama sonrası dosyalar ve klasör yoktur.
  - `test_scanned_code_is_not_executed`: dosya oluşturan kod taranır, dosya oluşmaz.
  - `test_known_bandit_findings`: B404 Low, B602 High, B307 Medium, B101 Low (FR05.1).
- `tests/analysis/test_analysis_no_code_execution.py`, `analysis/` ve `report/` içinde `exec`, `eval`, `subprocess`, `importlib` kullanılmadığını statik olarak denetler.
- Bandit sürümü `requirements.txt`'te 1.9.4'e sabitlidir. `BanditManager` iç API'si olduğu için sürüm yükseltilirse (ör. Dependabot PR'ı) bu testler önce çalıştırılmalıdır.
- Performans: Bandit eklenti yüklemesi analiz başına bir kez yapılır; 100 dosyalık ZIP için NFRPERF-1 (≤ 30 sn) Phase 4'te zamanlı testle ölçülecek.
- Hocaya sorulacak (Phase 2'den açık): geçici klasör yaklaşımı güvenlik açısından kabul edilebilir mi?
