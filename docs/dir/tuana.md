# DIR kayıtları – Tuana Sinem Dayanç (K3)

Bu dosya ham kayıttır. Resmi DIR formu (Week 4 ders içeriği) bu kayıtlardan doldurulur.

| Tarih | Phase | AI aracı ve sürümü | Görev | Prompt özeti | Çıktının ne kadarı kullanıldı, nasıl değiştirildi | Doğrulama yöntemi |
|---|---|---|---|---|---|---|
| 25.11.2026 | 3 | Claude (claude.ai, Claude Opus 5.5) | Proje planını anlama ve iş planı çıkarma | Phase planı ve UC belgesini yükleyip K3 olarak ne yapmam gerektiğini sordum | Önerilen iş sırası kullanıldı; demo tarihine göre öncelikler değiştirildi | Phase planındaki K3 görevleriyle tek tek karşılaştırıldı |
| 25.11.2026 | 3 | Claude (claude.ai, Claude Opus 5.5) | Geliştirme ortamı kurulumu ve Git kullanımı | Python 3.12, Git, venv kurulumu ve branch/commit/push/PR adımlarını sıfırdan anlatmasını istedim | Komutlar adım adım uygulandı; yanlış Python sürümü (3.9) ve Python kabuğu içinde komut yazma gibi hatalar birlikte düzeltildi | Komut çıktıları (`py -0`, `git status`) kontrol edildi |
| 25.11.2026 | 3 | Claude Code (VS Code eklentisi) | Repo yapısını inceleme | Hiçbir dosyayı değiştirmeden klasör yapısını, `models.py`'yi ve Phase 2 belgelerindeki eksikleri özetlemesini istedim | Özet, eksik görevlerin listesini çıkarmak için kullanıldı; kod değişikliği yapılmadı | Belirtilen dosyalar repoda elle açılıp kontrol edildi |
| 25.11.2026 | 3 | Claude (claude.ai, Claude Opus 5.5) | `codelens/ai/` modülü ve testleri (UC-05/06) | `models.py` sözleşmesine uygun maskeleme, AI istemcisi, CC karşılaştırması, Streamlit arayüzü ve mock'lu testler yazmasını istedim | Kodun büyük bölümü AI tarafından üretildi. Ben: dosyaları repoya yerleştirdim, `models.py`'de `suggested_cc` alanını açtım ve girinti hatasını düzelttim, uygulamayı elle test ettim | 39 birim testi (yerelde ve CI'da), Ruff, Radon (tüm fonksiyonlar CC ≤ 10), Bandit; uygulamada örnek dosyayla elle deneme |
| 25.11.2026 | 3 | Claude (claude.ai, Claude Opus 5.5) | Arayüzde "No secrets found" uyarısının giderilmesi | Elle testte gördüğüm uyarıyı yapıştırdım | Önerilen düzeltme (`st.secrets.load_if_toml_exists()`) uygulandı | Uygulama yeniden başlatılıp uyarının kaybolduğu görüldü |
| 25.11.2026 | 3 | Claude (claude.ai, Claude Opus 5.5) | CI'da başarısız olan test adımının teşhisi | CI çıktısını ve workflow dosyasını paylaştım | Önerilen teşhis (`pytest` ile `python -m pytest` farkı) önce yerelde hatayı yeniden üreterek doğrulandı; kök dizine `conftest.py` eklendi | Yerelde `pytest tests/ai` ve CI'da yeşil sonuç |
| 25.11.2026 | 3 | Claude (claude.ai, Claude Opus 5.5) | ADR-003 ve bu DIR dosyasının taslağı | Sağlayıcı kararını ve bugünkü AI kullanımımı belge haline getirmesini istedim | Taslak olarak üretildi; [kendi düzenlemelerini buraya yaz] | Plan ve kodla tutarlılığı kontrol edildi |

## Notlar

- AI sağlayıcı kararında (ADR-003) Anthropic'in modelinden yardım aldım. Bu bir çıkar çatışması olabileceği için kararı teknik kısıtlara (bütçe, test edilebilirlik, değiştirilebilirlik) dayandırdım ve sağlayıcıyı tek fonksiyonda izole ederek ekibin kolayca değiştirebilmesini sağladım.
- AI'ın yazdığı kodu anlamak için her dosyanın ne yaptığını açıklattım. Demo ve sınav için `masking.py`, `client.py` ve `compare.py` dosyalarının akışını kendi cümlelerimle anlatabilmeliyim.
- AI'ın bir tahmini yanlış çıktı: örnek fonksiyonun CC değerini 5 tahmin etti, Radon 6 ölçtü. Bu, modülün temel ilkesini ("AI'a güvenme, ölç") doğruluyor.
