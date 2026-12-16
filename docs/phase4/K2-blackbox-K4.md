# K2 → K4 Black-box Testleri: UC-07 / UC-08 (history/)

- Test eden: K2 – Buğra · Modül sahibi: K4 – Tahir
- Tarih: 09.12.2026 · Branch: `bugra` (Tahir'in `history/` kodu dahil)
- Kaynak: `docs/uc-07-uc-08-history.md` kabul kriterleri (AC-07.x, AC-08.x) ve herkese açık fonksiyonlar (`save_analysis`, `list_analyses`, `get_analysis`, `find_duplicate`, `compare_analyses`, `render_history`, `render_compare`, `render_save_analysis`)
- Testler: `tests/history/test_blackbox_k2.py`

Black-box ilkesi: Testler modülün iç yapısına (SQL sorguları, tablo yapısı, yardımcı fonksiyonlar) bakılmadan, yalnızca girdi–çıktı davranışı ve kabul kriterleri üzerinden tasarlandı. Veritabanı her testte `tmp_path` altında ayrı bir dosyadır; arayüz testlerinde yalnızca çalışma klasörü değiştirildi (modül içi fonksiyonlar taklit edilmedi).

## 1. Teknikler

- **Denklik sınıfları (EP):** kayıt durumu (boş / tek / çok), kod türü (fonksiyonlu / fonksiyonsuz / sözdizimi hatalı dosya içeren), karşılaştırma türü (aynı / iyileşme / kötüleşme / ekleme / silme / farklı proje / aynı ad farklı dosya / aynı ad aynı dosya).
- **Sınır değer analizi (BVA):** kayıt sayısı 0, 1, 2; kimlik 0, −1, var olmayan, çok büyük; skor farkı −100 ve +100.
- **Hata tahmini:** veritabanına yazılamaması, uygulamanın yeniden başlatılması, Türkçe karakterli proje ve dosya adları.

## 2. Senaryolar ve sonuçlar

### UC-07 – Analizi kaydetme ve listeleme

| ID | Teknik | Girdi / koşul | Beklenen | Gerçekleşen | Sonuç |
|---|---|---|---|---|---|
| BB-07.1 | BVA (0) | Boş veritabanı | Liste boş, kimlik 1 → `None`, tekrar yok | Aynı | ✅ |
| BB-07.2 | BVA (1) | Tek analiz kaydı | Tamsayı kimlik; listede proje adı, tarih, skor (AC-07.2–07.6) | Aynı | ✅ |
| BB-07.3 | EP | 5 farklı analiz | 5 farklı kimlik, en yeni önce | Aynı | ✅ |
| BB-07.4 | EP | Aynı kod iki kez | İlk kayıttan sonra tekrar algılanır; iki ayrı kayıt | Aynı | ✅ |
| BB-07.5 | EP | Türkçe adlı proje, etiket, bulgu, atlanan dosya uyarısı | Geri okunan kayıt kaydedilenle birebir aynı | Aynı | ✅ |
| BB-07.6 | EP | Yalnızca modül düzeyi kod (fonksiyon yok) | Kaydedilir, fonksiyon listesi boş, skor 100 | Aynı | ✅ |
| BB-07.7 | BVA | Kimlik 0, −1, 2 (yok), 10⁹ | `None`, hata yok | Aynı | ✅ |
| BB-07.8 | Hata tahmini | Ayrı bir Python sürecinden okuma (yeniden başlatma) | Kayıt kalıcı (AC-07.8) | Aynı | ✅ |
| BB-07.9 | EP | Boş geçmiş ekranı | Bilgi mesajı (AC-07.7) | "No saved analyses yet." | ✅ |
| BB-07.10 | Hata tahmini | Veritabanı klasörü açılamıyor | Anlaşılır hata, başarı mesajı yok (AC-07.9) | "Unable to save the analysis. Your current results are preserved." | ✅ |
| BB-07.11 | Sistem | Ana uygulamadan (`streamlit run codelens/app.py`) geçmiş sayfasına ulaşma | Kaydet / geçmiş / karşılaştır ekranları erişilebilir (AC-07.5, AC-08.1) | Ekranlar yalnızca `history_demo.py`'de var, `app.py`'ye bağlı değil | ❌ **BUG-K4-02** |

### UC-08 – İki analizi karşılaştırma

| ID | Teknik | Girdi / koşul | Beklenen | Gerçekleşen | Sonuç |
|---|---|---|---|---|---|
| BB-08.1 | EP | Analiz kendisiyle | Skor farkı 0, güvenlik farkı 0, tüm fonksiyonlar "unchanged" | Aynı | ✅ |
| BB-08.2 | EP | CC 1 → 3 ve 3 → 1 | "worsened" (+2) ve "improved" (−2) | Aynı | ✅ |
| BB-08.3 | EP | Fonksiyon silindi / eklendi | "deleted" (yeni CC yok), "added" (eski CC yok) | Aynı | ✅ |
| BB-08.4 | EP | `a.py::f` ve `b.py::f` | İki ayrı satır, karışmaz | Aynı | ✅ |
| BB-08.5 | EP | `eval` eklendi / kaldırıldı | MEDIUM +1 / −1 (AC-08.4) | Aynı | ✅ |
| BB-08.6 | BVA | Skor 0 ↔ 100 | +100 / −100 (AC-08.5) | Aynı | ✅ |
| BB-08.7 | EP | Farklı proje adları | `different_projects = True` | Aynı | ✅ |
| BB-08.8 | EP | Kayıtlı iki analiz karşılaştırıldı | Girdiler ve veritabanı değişmez (AC-08.9) | Aynı | ✅ |
| BB-08.9 | BVA (0, 1) | 0 ve 1 kayıtlı geçmiş | Karşılaştırma engellenir (AC-08.7) | "At least two saved analyses are required." | ✅ |
| BB-08.10 | EP | Aynı kayıt iki kez seçildi | Karşılaştırma engellenir (AC-08.7) | "Please select two different analyses." | ✅ |
| BB-08.11 | EP | Aynı dosyada aynı adlı iki fonksiyon | İki fonksiyon da karşılaştırmada görünür | Yalnızca biri görünüyor | ❌ **BUG-K4-01** (`xfail`) |

**Özet:** 22 senaryo (otomatik testte parametrelerle 25 durum), 20 geçti, 2 hata bulundu.

## 3. Bulunan hatalar (GitHub Issue taslakları)

Her hata için GitHub'da `bug` etiketli bir issue açılmalı ve Tahir'e atanmalı. Aşağıdaki metinler doğrudan yapıştırılabilir.

### BUG-K4-01 – Aynı dosyada aynı adlı iki fonksiyon karşılaştırmada kayboluyor

- **Önem:** Orta · **Bulan:** Buğra (black-box, BB-08.11) · **Düzeltecek:** Tahir (+ Buğra, ortak sözleşme)
- **Adımlar:**
  1. Şu kodu analiz et: `def f(): return 1` ve ardından `def f(x): if x: return 1; return 2` (Python'da bir fonksiyonu yeniden tanımlamak geçerlidir).
  2. Analizi kendisiyle karşılaştır: `compare_analyses(result, result)`.
- **Beklenen:** Analiz iki fonksiyon bulduğu için (`result.functions` 2 eleman) karşılaştırmada da iki satır olmalı ya da tekrar eden anahtar için uyarı verilmeli.
- **Gerçekleşen:** Karşılaştırmada tek satır var (`a.py::f`, CC 1); CC 2 olan fonksiyon sessizce kayboluyor.
- **Kök neden (tahmin):** Eşleştirme anahtarı `FunctionMetric.key = dosya::ad` bir dosyada tekil değil. Aynı sorun K1'in ZIP içinde aynı adlı dosya hatasında da (`docs/reviews/K2-review-K1-ingest.md`) görülüyor.
- **Öneri:** Karşılaştırmada tekrar eden anahtarları yakalayıp uyarı göstermek ya da anahtara sıra numarası eklemek (`a.py::f#2`). `models.py` değişirse ekip onayı gerekir.
- **İlgili test:** `tests/history/test_blackbox_k2.py::test_bb08_11_redefined_function_not_lost` (düzeltilince `xfail` işareti kaldırılmalı).

### BUG-K4-02 – Geçmiş ve karşılaştırma ekranları ana uygulamaya bağlı değil

- **Önem:** Yüksek (UC-07/08 kullanıcıya ulaşmıyor) · **Bulan:** Buğra (black-box, BB-07.11) · **Düzeltecek:** Tahir
- **Adımlar:**
  1. `streamlit run codelens/app.py` ile uygulamayı aç.
  2. Bir `.py` dosyası yükle, "Analiz et"e bas.
  3. Analizi kaydetme, geçmişi görme ya da karşılaştırma seçeneği ara.
- **Beklenen:** Analiz sonrası "Kaydet", ayrıca "Geçmiş" ve "Karşılaştır" ekranları (AC-07.5, AC-08.1).
- **Gerçekleşen:** Bu ekranlar yalnızca `history_demo.py` içinde çağrılıyor; `codelens/app.py` içinde `render_save_analysis`, `render_history` ve `render_compare` kullanılmıyor.
- **Not:** UC-03/04 entegrasyonu hazır. Analiz sonucu `st.session_state["analysis"]` içinde `AnalysisResult` olarak tutuluyor, bu yüzden `render_save_analysis(st.session_state["analysis"])` doğrudan bağlanabilir. Phase 4 deployment'tan (Hafta 12) önce kapanmalı.

## 4. Gözlemler (hata değil)

- **Dil tutarlılığı:** Geçmiş ekranları İngilizce ("No saved analyses yet.", "Compare Analyses"), uygulamanın geri kalanı Türkçe. Kullanıcı testinden (K3, SUS anketi) önce tek dile çekilmesi önerilir.
- **Veritabanı yolu:** `data/history.db` göreli bir yol; uygulamanın hangi klasörden başlatıldığına göre farklı dosya kullanılır. Streamlit Cloud'daki veri kaybı riski ADR-004'te ele alınmış.
- **Aynı kodun tekrar kaydı** engellenmiyor, yalnızca algılanıyor (BB-07.4). Kabul kriterleri bunu yasaklamadığı için hata sayılmadı; arayüzdeki onay adımı (Tahir'in `test_duplicate_requires_confirmation` testi) yeterli.
