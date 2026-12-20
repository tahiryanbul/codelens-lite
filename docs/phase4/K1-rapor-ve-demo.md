# K1 – Rapor Metinleri ve Demo Planı (taslak)

Bu dosya raporda K1'e ait bölümlerin ve demonun taslağıdır. Rakamlar `docs/phase4/K1-whitebox-mccabe.md` ve `docs/phase4/K1-hata-kayitlari.md` dosyalarından alınmıştır. Raporda gerçek sayfa düzenine göre kısaltılır.

---

## A. Bölüm 2: Phase 1 çıktıları (≈3 sayfa)

### 2.1 Projenin amacı
CodeLens Lite, Python kodunun kalitesini ölçen web tabanlı bir araçtır. Kullanıcı bir `.py` dosyası ya da küçük bir projeyi ZIP olarak yükler; araç kodu çalıştırmadan analiz eder, fonksiyon bazlı McCabe karmaşıklığını ve olası güvenlik sorunlarını bulur, 0–100 arası bir kalite skoru verir. Karmaşık fonksiyonlar için yapay zekâdan sadeleştirme önerisi alınır ve aynı kodun farklı zamanlardaki analizleri karşılaştırılır. Amaç, geliştiricilerin kod kalitesindeki sorunları erken fark etmesini sağlamaktır.

Kapsam dışı: kullanıcı hesabı ve giriş sistemi, GitHub'dan doğrudan depo çekme, Python dışındaki diller, ayrı backend/REST API, yüklenen kodu çalıştırma ya da AI önerisini otomatik uygulama.

### 2.2 Aktörler
- **Geliştirici** (birincil kullanıcı)
- **AI API** (dış sistem; UC-05 ve UC-06'da)

### 2.3 Use case özet tablosu

| UC | Ad | Aktör | Modül | Sahibi |
|---|---|---|---|---|
| UC-01 | Tek Python dosyası yükleme | Geliştirici | `ingest/` | K1 |
| UC-02 | ZIP proje yükleme ve güvenli açma | Geliştirici | `ingest/` | K1 |
| UC-03 | Karmaşıklık raporunu görüntüleme | Geliştirici | `analysis/`, `report/` | K2 |
| UC-04 | Güvenlik bulguları ve kalite skoru | Geliştirici | `analysis/`, `report/` | K2 |
| UC-05 | AI sadeleştirme önerisi alma | Geliştirici, AI API | `ai/` | K3 |
| UC-06 | Öneriyi orijinal kodla karşılaştırma | Geliştirici | `ai/` | K3 |
| UC-07 | Analizi kaydetme ve geçmişi listeleme | Geliştirici | `history/` | K4 |
| UC-08 | İki analizi karşılaştırma | Geliştirici | `history/` | K4 |

Şekil 1: Use case diyagramı (8 UC, aktörler Geliştirici ve AI API). *(K3'ün draw.io çıktısı buraya eklenir.)*

### 2.4 UC-01 ve UC-02 özeti
Yükleme tek bir alandan yapılır; sistem uzantıya göre tek dosya ya da ZIP akışına yönlendirir.

- **UC-01:** Uzantı (`.py`) ve boyut (≤ 1 MB) kontrol edilir, dosya UTF-8 olarak okunur (olmazsa kodlama tespit edilir), boş dosya reddedilir ve `ast.parse` ile sözdizimi kodu çalıştırmadan denetlenir. Hata varsa satır numarasıyla gösterilir.
- **UC-02:** ZIP (≤ 20 MB) diske yazılmadan bellekte açılır. Her girdinin yolu açmadan önce denetlenir (`../`, mutlak yol, symlink, şifre); en fazla 1000 girdi, 100 `.py` dosyası ve 100 MB açılmış boyut kabul edilir. Sözdizimi hatalı dosyalar listede işaretlenir, diğerleri analize alınır.

Şekil 2: Güvenli yükleme sequence diyagramı (`docs/diagrams/guvenli-yukleme-sequence.png`).

Tam UC şablonları rapor ekinde ve `docs/usecases/` altındadır.

---

## B. Bölüm 3 için K1 katkısı: STRIDE risk analizi (≈1 sayfa)

Dosya yükleme modülü için 10 tehdit STRIDE ile sınıflandırıldı ve olasılık × etki (1–5) ile puanlandı. Spoofing ve Repudiation kapsam dışıdır, çünkü projede kullanıcı hesabı yoktur.

| # | Tehdit | STRIDE | Skor | Önlem |
|---|---|---|---|---|
| R1 | Path traversal | Tampering, Elevation | 15 | Yollar açmadan önce doğrulanır, ZIP tamamen reddedilir, diske yazılmaz |
| R2 | Zip bomb | Denial of Service | 12 | ZIP, tek dosya ve açılmış toplam boyut limitleri; okurken sayaç |
| R3 | Yüklenen kodun çalıştırılması | Elevation | 10 | Yalnızca `ast.parse`; `exec/eval/import` yok; kaynak tarama testi ve Bandit |
| R9, R10 | Bellek tükenmesi, bozuk ZIP içeriği | Denial of Service | 9 | Limitler, parça parça okuma, istisnaların `IngestError`'a çevrilmesi |

Tablonun tamamı `docs/phase2/K1-stride.md` dosyasındadır. Phase 4'te R10 (bozuk ZIP içeriği) test sırasında tabloya eklendi.

---

## C. Bölüm 5 için K1 test sonuçları (≈½ sayfa)

Ölçümler 09.12.2026 tarihinde K1 ve README PR'larının birleştiği `main` commit'i `732784d` üzerinde Python 3.12.5 ile yeniden alındı. Tüm depoda 123 test geçti ve Ruff hata raporlamadı. Streamlit AppTest ile geçerli Python, sözdizimi hatalı Python, karışık ZIP ve geçersiz ZIP için beklenen arayüz davranışı doğrulandı. Testler yükleyiciden gelen veriyi taklit etti. Canlı ortam regresyonu ekip entegrasyonu ve dağıtım sonrası yapılacak.

| Ölçüt | Sonuç |
|---|---|
| Test sayısı (`tests/ingest`) | 119 |
| Satır / dal kapsamı | %100 / %100 (hedef: ≥ %85) |
| Fonksiyon başına en yüksek CC | 6 (hedef: ≤ 10) |
| Ortalama CC (Radon) | 2,65 (A) |
| Bandit | 0 bulgu (hedef: 0 High) |
| K1 hata kayıtları (bulunan / kapatılan / açık) | 4 / 4 / 0 ([PR #42](https://github.com/tahiryanbul/codelens-lite/pull/42)) |

Yöntem: En karmaşık iki fonksiyon (`_check_declared_limits`, CC = 6; `_validate_entries`, CC = 5) için akış grafiği çizilip V(G) = E − N + 2 ile elle hesaplandı ve Radon ile karşılaştırıldı (sonuçlar aynı). Her fonksiyonun temel yolları testlerle çalıştırıldı; her ikisinde de bir temel yolun mantıksal olarak uygulanamadığı görüldü. Kötü niyetli ZIP seti (path traversal, symlink, şifreli ZIP, zip bomb, bozuk içerik, iç içe ZIP) bellekte üretilen sahte arşivlerle test edildi.

Bulunan hatalar: macOS ZIP'lerindeki `__MACOSX/._` dosyaları (BUG-01, medium), bozuk ZIP içeriğinin traceback olarak sızması (BUG-02, high), dosya adının arayüzde markdown olarak yorumlanması (BUG-03, low). Ayrıntılar `docs/phase4/K1-hata-kayitlari.md` dosyasındadır.

---

## D. Lessons learned (K1: security-by-design, ½ paragraf)

Güvenliği tasarım aşamasında düşünmek (STRIDE tablosu, kabul kriterleri, yüklenen kodun asla çalıştırılmaması) testleri doğru yere yönlendirdi: path traversal, zip bomb ve kod çalıştırma risklerinin üçü de önlem ve testle kapatıldı. Ancak test aşaması, yazılı önlemlerin kodda gerçekten var olduğunu doğrulamanın şart olduğunu gösterdi: dosya adlarının düz metin gösterileceği tasarımda yazılmıştı ama arayüz kodunda uygulanmamıştı (BUG-03) ve bozuk ZIP içeriği için hata yakalama eksikti (BUG-02). Üçüncü hata (BUG-01) ise tasarımda hiç öngörmediğimiz gerçek bir kullanım biçiminden, macOS ile oluşturulan ZIP'lerden geldi. Kalite kapıları (CC ≤ 10, kapsam, Bandit) bu hataları yakalamadı, onları kötü niyetli ZIP seti ve white-box incelemesi buldu; yani otomatik araçlar gerekli ama yeterli değil.

---

## E. Demo planı (UC-01 / UC-02, kişi başı ≈ 2–3 dakika)

**Hazırlık (bir kez):** proje kökünde `python docs/phase4/demo/make_demo_files.py` çalıştır. Dosyalar `docs/phase4/demo/dosyalar/` içine yazılır. Sonra `python -m streamlit run codelens/app.py` ile uygulamayı aç.

| Adım | Yüklenecek dosya | Beklenen sonuç | Anlatılacak nokta |
|---|---|---|---|
| 1 | `1_gecerli.py` | "1 geçerli dosya yüklendi", "Analiz et" aktif | UC-01 ana akış; kod çalıştırılmaz, yalnızca `ast.parse` |
| 2 | `2_sozdizimi_hatali.py` | Satır numarası, Türkçe sözdizimi hatası açıklaması ve Python'un ayrıntılı tanısı gösterilir | Kullanıcı hatalı satırı bulabilir |
| 3 | `3_proje.zip` | 2 geçerli dosya, 1 sorunlu dosya uyarısı (`proje/bozuk.py`) | UC-02: sorunlu dosya reddedilmez, işaretlenir |
| 4 | `4_path_traversal.zip` | Güvenlik uyarısı, ZIP tamamen reddedilir | Path traversal (STRIDE R1) |
| 5 | `5_zip_bomb_benzeri.zip` | "her .py dosyası en fazla 1 MB olabilir" hatası | Küçük ZIP, büyük açılmış veri (R2) |
| 6 | `6_bozuk_icerikli.zip` | "ZIP içindeki bir dosya bozuk" hatası, traceback yok | BUG-02 düzeltmesi |
| 7 | `8_macos_zip.zip` | Yalnızca `proje/utils.py` listelenir | BUG-01 düzeltmesi |

Konuşma akışı: yükle → doğrula → (ekip akışında) analiz et → öneri al → geçmişte karşılaştır. Benim bölümüm ilk adım olduğu için "yüklenen kod hiçbir yerde çalıştırılmıyor" mesajıyla bitir ve testlerin bunu otomatik doğruladığını (`test_no_code_execution.py`) göster.

**Not:** `4_path_traversal.zip` içindeki `../evil.py` bir saldırı örneğidir; uygulama onu açmadan reddeder, hiçbir dosya oluşturulmaz.

---

## F. Rapor teslimi öncesi K1 kontrol listesi
- [x] README komutları temiz Windows/Python 3.12 ortamında doğrulandı. Bağımlılıklar kuruldu, 123 test geçti ve Streamlit sağlık kontrolü başarılı oldu.
- [x] Issue #23, #24, #26 ve PR #25'in birleştirme durumu GitHub üzerinden doğrulandı
- [ ] Rapor ekine hata kayıtları ve inceleme ekran görüntüleri eklendi
- [ ] `docs/dir/aysenur.md` güncel (Phase 4)
- [ ] `docs/diagrams/guvenli-yukleme-sequence.png` rapora eklendi
- [ ] STRIDE tablosuna diğer üç kişi kendi risklerini ekledi
- [ ] Review yorumu ve düzeltmesinin ekran görüntüsü alındı
- [ ] Diğer üç modülü anlatabilecek durumdayım (midterm/final soruları)

## G. K1 → K3 black-box test kaydı

K3'ün K1'e ilettiği karşı test sonucuna göre UC-01/02 için 23 senaryonun tamamı geçti ve BZIP2 hata davranışı arayüzden doğrulandı. K3'ün önerisi üzerine sözdizimi hatalarına Türkçe açıklama eklendi.

K1 adına test eden ChatGPT (Codex), 09.12.2026. Ortam PR #20, ilk test `ebd4159`, BB-K3-02 tekrarı `7976672`, Streamlit AppTest. Sentetik kaynaklar AI paneline verildi ve sağlayıcı göndericisi taklit edildi. Test kapsamı AI paneli ve gönderim sınırıdır. Dosya yükleme ekranı ve canlı sağlayıcı birleşmiş sürümde ayrıca doğrulanacak.

| ID | UC | Girdi ve işlem | Beklenen sonuç | Sonuç ve kanıt |
|---|---|---|---|---|
| BB-K3-01 | UC-05 | Fonksiyon içermeyen geçerli bir Python kaynağı ver | Öneri alınamadığı açıklanır | Geçti. Bilgi mesajı gösterildi, öneri düğmesi görünmedi. |
| BB-K3-02 | UC-05 | 199, 200, 201 ve 502 satırlık geçerli fonksiyonları seç | 200 satıra kadar öneri istenebilir. 201 ve üzeri için uzunluk uyarısı gösterilir, düğme devre dışı kalır ve sağlayıcı çağrılmaz. | Geçti (`7976672`). 199 ve 200 satırda düğme etkindi, tıklama başına bir çağrı yapıldı. 201 ve 502 satırda uyarı gösterildi, düğme devre dışıydı ve çağrı sayısı sıfırdı. |
| BB-K3-03 | UC-05 | Yalnızca sahte anahtar içeren bir fonksiyon için taklit API ortamında öneri iste | Ekran maskeleme sayısını gösterir ve istekteki sahte anahtar maskelenir | Geçti. Ekran 1 öğenin maskelendiğini bildirdi. Taklit göndericiye ulaşan metinde maske vardı ve sahte değer bulunmadı. |
| BB-K3-04 | UC-06 | Taklit API'den daha düşük CC'li geçerli bir öneri al | İki kod, fark görünümü, CC değerleri ve CC farkı gösterilir | Geçti. Orijinal CC 2, öneri CC 1, fark −1. İki kod ve fark görünümü doğrulandı. |
| BB-K3-05 | UC-06 | Taklit API'den sözdizimi geçersiz bir öneri al | Uyarı gösterilir ve CC karşılaştırması yapılmaz | Geçti. Geçersiz Python uyarısı gösterildi ve CC kartları görünmedi. |

## H. Final düzeltmesi

Issue #29, PR #42 ile düzeltildi ve main dalına birleşti. Yinelenen normalize Python yolları reddedilir. Farklı klasörlerde aynı adlı kaynaklar kabul edilir. Düzeltme dalında 123 ingest testi ve Ruff kontrolleri geçti. Bölüm C önceki ölçümün tarihsel kaydını içerir.
