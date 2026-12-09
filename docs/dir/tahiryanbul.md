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

## Limitations

- The standalone History demo uses sample analysis results rather than results produced by the integrated analysis module.
- AI-generated code was validated through local automated tests, static analysis and manual browser testing.
- Full application integration and peer code review are pending.
- GitHub Actions validation of the updated CI workflow is pending.