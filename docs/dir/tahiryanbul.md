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
| 26.11.2026 | 3 | ChatGPT | Peer code review - K3 PR #20 | AI modülünün kod farklarının incelenmesi ve kalite sorunlarının belirlenmesi istendi. | AI destekli inceleme sonucunda timeout, eksik SDK ve eski öneri durumuna ilişkin üç yorum gönderildi. | PR dosyaları ve ilgili kod satırları incelendi. Request Changes gönderildi. |
| 09.12.2026 | 4 | ChatGPT | White-box testing | History modülündeki eksik satır ve dalların test edilmesi istendi. | AI tarafından önerilen AppTest, monkeypatch ve tmp_path testleri kullanıldı. SQLite rollback testi eklendi. | 31 History testi başarılı. 181 statement ve 36 branch tamamen kapsandı. |
| 09.12.2026 | 4 | ChatGPT | McCabe ve CFG | En karmaşık iki History fonksiyonunun manuel CC hesabı ve kontrol akış grafikleri istendi. | AI destekli hesaplamalar ve Mermaid diyagramları rapora aktarıldı. | Karar noktaları ve CFG hesapları Radon sonuçlarıyla karşılaştırıldı. Her iki fonksiyon CC 7. |
| 09.12.2026 | 4 | ChatGPT | Bug detection and fixing | Eksik hata geri bildiriminin test edilmesi ve düzeltilmesi istendi. | Regresyon testi ve Streamlit warning düzeltmesi kullanıldı. | Test düzeltmeden önce başarısız, sonra başarılı oldu. Issue #27 ve ce8f880 commit'i oluşturuldu. |
| 09.12.2026 | 4 | ChatGPT | Dependency security | pip-audit bulgularının değerlendirilmesi ve uyumlu bağımlılık sürümlerinin belirlenmesi istendi. | Önerilen sürümler ayrı sanal ortamda aşamalı olarak denendi. Requirements dosyaları güncellendi. | Uygulama bağımlılık taraması 73 bildirilen bulgudan 0 bulguya indi. pip check ve 109 regresyon testi başarılı. |
| 09.12.2026 | 4 | ChatGPT | Streamlit API compatibility | Deprecated parametrelerin güncel API ile değiştirilmesi istendi. | Beş use_container_width parametresi width="stretch" ile değiştirildi. | Git diff, Ruff, 109 regresyon testi ve History %100 coverage ile doğrulandı. |
| 09.12.2026 | 4 | ChatGPT | CI/CD quality gates | Ingest coverage, Radon eşiği ve bağımlılık güvenlik kontrollerinin CI sistemine eklenmesi istendi. | Önerilen workflow ve Python complexity gate scripti kullanıldı. | Ingest coverage %97.20. CC 10, CC 11 ve geçersiz syntax testleri başarılı. Main CI #73 başarılı. |
| 09.12.2026 | 4 | ChatGPT | Black-box testing - K2 | UC-03/04 için beklenen CC, rank, security ve quality score değerlerine dayalı testler istendi. | AI destekli test girdileri ve toplu API test scripti kullanıldı. | af6effb commit'inde 8/8 test başarılı. İlk UI kontrolleri ayrıca gerçekleştirildi. |
| 09.12.2026 | 4 | ChatGPT | Follow-up code review - K3 | Önceki PR yorumlarına yapılan düzeltmelerin bağımsız doğrulanması istendi. | AI destekli test komutları ve follow-up review metni kullanıldı. | fb8bb3f commit'inde 151 passed, 1 xfailed, coverage %76.01. Timeout testinin sınırları ve maskeleme riski belirtildi. |
| 09.12.2026 | 4 | ChatGPT | Test reporting and documentation | Test, güvenlik, CI ve review sonuçlarının raporlanması istendi. | AI tarafından hazırlanan Markdown rapor taslakları ve issue metinleri kullanıldı. | Raporlanan ölçümler terminal çıktıları, commit kimlikleri ve GitHub Actions sonuçlarıyla karşılaştırıldı. |

## Limitations

- The standalone History demo uses sample analysis
  results rather than integrated analysis output.
- AI-generated code was checked through automated
  tests, static analysis and selected browser tests.
- Full code coverage does not guarantee defect-free
  software or exhaustive input coverage.
- Dependency audit results reflect known vulnerabilities
  reported at the time of scanning.
- An initial Streamlit test timeout was not reproduced.
  Its root cause was not conclusively established.
- Black-box testing covered eight selected API-level
  scenarios and limited UI-level checks.
- K3 review identified residual masking and timeout
  verification limitations.
- PR #18 was merged and main CI #73 passed.
- Full application integration, cloud deployment and
  live smoke testing remain pending.
- Exact historical AI model versions were not recorded.
- Formal D, I, R scores and DIR bands remain pending
  until the official grading guide is available.
