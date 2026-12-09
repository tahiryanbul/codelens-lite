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

| Ölçüt | Sonuç |
|---|---|
| Test sayısı (`tests/ingest`) | 117 |
| Satır / dal kapsamı | %100 / %100 (hedef: ≥ %85) |
| Fonksiyon başına en yüksek CC | 6 (hedef: ≤ 10) |
| Ortalama CC (Radon) | 2,65 (A) |
| Bandit | 0 bulgu (hedef: 0 High) |
| Bulunan / kapatılan hata | 3 / 3 |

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
| 2 | `2_sozdizimi_hatali.py` | "Satır 1: invalid syntax" hatası | Hata satır numarasıyla gösterilir |
| 3 | `3_proje.zip` | 2 geçerli dosya, 1 sorunlu dosya uyarısı (`proje/bozuk.py`) | UC-02: sorunlu dosya reddedilmez, işaretlenir |
| 4 | `4_path_traversal.zip` | Güvenlik uyarısı, ZIP tamamen reddedilir | Path traversal (STRIDE R1) |
| 5 | `5_zip_bomb_benzeri.zip` | "her .py dosyası en fazla 1 MB olabilir" hatası | Küçük ZIP, büyük açılmış veri (R2) |
| 6 | `6_bozuk_icerikli.zip` | "ZIP içindeki bir dosya bozuk" hatası, traceback yok | BUG-02 düzeltmesi |
| 7 | `8_macos_zip.zip` | Yalnızca `proje/utils.py` listelenir | BUG-01 düzeltmesi |

Konuşma akışı: yükle → doğrula → (ekip akışında) analiz et → öneri al → geçmişte karşılaştır. Benim bölümüm ilk adım olduğu için "yüklenen kod hiçbir yerde çalıştırılmıyor" mesajıyla bitir ve testlerin bunu otomatik doğruladığını (`test_no_code_execution.py`) göster.

**Not:** `4_path_traversal.zip` içindeki `../evil.py` bir saldırı örneğidir; uygulama onu açmadan reddeder, hiçbir dosya oluşturulmaz.

---

## F. Rapor teslimi öncesi K1 kontrol listesi
- [ ] README'de `python -m streamlit run codelens/app.py` komutu var; temiz bir klasörde denendi
- [ ] Issue #23, #24, #25 kapandı, kapalı halin ekran görüntüleri alındı
- [ ] `docs/dir/aysenur.md` güncel (Phase 4)
- [ ] `docs/diagrams/guvenli-yukleme-sequence.png` rapora eklendi
- [ ] STRIDE tablosuna diğer üç kişi kendi risklerini ekledi
- [ ] Review yorumu ve düzeltmesinin ekran görüntüsü alındı
- [ ] Diğer üç modülü anlatabilecek durumdayım (midterm/final soruları)
