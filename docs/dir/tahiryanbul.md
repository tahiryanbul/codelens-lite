# DIR – AI Usage Record

**Author:** tahiryanbul  
**Role:** K4 – Analysis History and DevOps

| Tarih | Phase | AI aracı | Görev | Prompt özeti | Ne kadarı kullanıldı / nasıl değiştirildi | Doğrulama |
|---|---|---|---|---|---|---|
| 11–12.11.2026 | 1 | ChatGPT | Repository kurulumu, CI/CD, branch protection, Kanban | Proje ortamının ve GitHub altyapısının kurulması için adım adım destek istendi. | AI tarafından önerilen yapılandırmalar ve terminal komutları kullanıldı. | GitHub Actions, pre-commit ve repository ayarları kontrol edildi. |
| 12.11.2026 | 2 | ChatGPT | UC-07/08 kabul kriterleri, ER diyagramı, quality gates ve risk analizi | Proje gereksinimlerine göre K4 dokümantasyonunun hazırlanması istendi. | AI tarafından oluşturulan dokümantasyon taslağı kullanıldı. | Dosya GitHub branch'ine gönderildi ve CI kontrolleri gerçekleştirildi. |
| 25.11.2026 | 3 | ChatGPT | ADR-004 ve SQLite tasarımı | SQLite ve JSON seçeneklerinin karşılaştırılması, ortak veri modeline uygun veritabanı tasarımı istendi. | AI tarafından önerilen ADR metni ve üç tabloluk veritabanı şeması kullanıldı. | Ortak models.py incelendi. SQLite tabloları ve foreign key kontrolü doğrulandı. |
| 25.11.2026 | 3 | ChatGPT | UC-07 ve UC-08 geliştirme | Analiz kaydetme, listeleme, tekrar eden kayıtları tespit etme ve analiz karşılaştırma kodları istendi. | AI tarafından üretilen Python kodları kullanıldı. | 15 birim test başarıyla çalıştırıldı. Ruff, Radon ve Bandit kontrolleri yapıldı. |
| 25.11.2026 | 3 | ChatGPT | Streamlit arayüzü ve demo | History ve Compare ekranlarının oluşturulması istendi. | AI tarafından üretilen arayüz ve örnek veri kodları kullanıldı. | Tarayıcıda iki örnek analiz kaydedildi ve karşılaştırıldı. Kalite puanı 73'ten 100'e yükseldi. |
| 25.11.2026 | 3 | ChatGPT | Otomatik arayüz testleri | Coverage değerinin artırılması için Streamlit AppTest testleri istendi. | AI tarafından üretilen beş arayüz testi kullanıldı. | History coverage %49'dan %86'ya yükseldi. 20 History testi başarılı oldu. |
| 25.11.2026 | 3 | ChatGPT | CI/CD ve Git işlemleri | Quality gate entegrasyonu, merge, stash, commit ve format sorunları için destek istendi. | Önerilen CI yapılandırması ve Git komutları kullanıldı. | Yerel projede 21 test başarılı oldu. Coverage %87.25, Ruff 0 hata ve Bandit 0 High bulgu olarak ölçüldü. Pre-commit kontrolleri başarılı oldu. |
| 15.12.2026 | 4 | Codex | K4 dokümantasyonu ve test doğrulaması | Phase 4 çalışmalarının belgelenmesi ve GitHub bağlantısının paylaşılması istendi. | Codex, commit geçmişini ve test raporlarını inceleyerek bu kaydı ve UC-07/08 belgesini güncelledi. | Ana uygulama bağlantıları kod üzerinden kontrol edildi. Geçici ortamda History testleri tekrarlandı. |

## Phase 4 – K4 çalışmaları

9 Aralık 2026 tarihli çalışmalar aşağıda özetlenmiştir. AI kullanım kaydının tarihi dokümantasyonun güncellendiği gündür.

- [Test raporuna](../phase4/K4-test-results.md) göre 11 yeni testle History test sayısı 20’den 31’e çıktı. SQLite yazma hatasında üç tabloda da kısmi kayıt kalmadığı doğrulandı. #27 kapsamında yüklenemeyen kayıtlar için uyarı eklendi.
- [McCabe analizinde](../phase4/K4-mccabe.md) 18 kod bloğunun ortalama karmaşıklığı 2,94, en yüksek değeri 7 olarak ölçüldü.
- [CI iş akışına](../../.github/workflows/ci.yml) kapsam eşikleri, karmaşıklık ve bağımlılık kontrolleri eklendi.
- `8f947b7` ile [ana uygulamada](../../codelens/app.py) analiz raporundan kaydetme, Geçmiş ve Karşılaştır sekmeleri bağlandı. [UC-07 ve UC-08 belgesi](../uc-07-uc-08-history.md) bu akışı açıklar.

### 15 Aralık 2026 doğrulaması

`requirements-dev.txt` ile kurulan geçici ortamda `python -m pytest tests/history -q --cov=codelens.history --cov-branch` çalıştırıldı. İlk çalıştırmada bir arayüz testi zaman aşımına uğradı. Tekrarda 55 test geçti, 1 test beklenen başarısızlık (XFAIL) olarak sonuçlandı. History modülünde 181 ifadenin ve 36 dalın tamamı çalıştırıldı (%100). Bu ölçüm K2 kara kutu testlerini de içerir.

### Bilinen sınırlamalar

- [BUG-K4-01](../../tests/history/test_blackbox_k2.py) kapsamında aynı anahtara sahip fonksiyonlardan biri karşılaştırmada kaybolabiliyor.
- Bağımsız `history_demo.py` örnek veri kullanır. Bu doğrulamada ana uygulamanın uçtan uca tarayıcı testi yapılmadı.
