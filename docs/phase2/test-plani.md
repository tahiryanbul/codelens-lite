# CodeLens Lite – Test Planı

- **Şablon:** IEEE 829 test planı yapısı (ISO/IEC/IEEE 29119-3 ile uyumlu bölümler)
- **Sahibi ve test koordinatörü:** K3 – Tuana Sinem Dayanç
- **Sürüm:** 1.0 (09.12.2026). Phase 2'de taslak olarak planlanmış, Phase 4 başında ekip çıktılarıyla birlikte yazılmıştır.

## 1. Amaç

Bu plan, CodeLens Lite'ın UC-01 – UC-08 use case'lerinin ve kabul kriterlerinin hangi test seviyeleriyle, hangi ortamda, kim tarafından ve hangi geçme kriterleriyle doğrulanacağını tanımlar. Amaç yalnızca hata bulmak değil, ekibin quality gate'lerini ve risk tablosundaki önlemlerin kodda gerçekten var olduğunu ölçülebilir şekilde göstermektir.

## 2. Test kalemleri

| Modül | Paket | Use case | Sahibi |
|---|---|---|---|
| Dosya yükleme ve güvenlik | `codelens/ingest/` | UC-01, UC-02 | K1 |
| Kod analizi ve raporlama | `codelens/analysis/`, `codelens/report/` | UC-03, UC-04 | K2 |
| Yapay zekâ önerileri | `codelens/ai/` | UC-05, UC-06 | K3 |
| Analiz geçmişi | `codelens/history/` | UC-07, UC-08 | K4 |
| Ortak veri modeli ve arayüz | `codelens/models.py`, `codelens/app.py` | Tümü | K2 (model), ortak (app) |

## 3. Test edilecek özellikler

Her use case'in ölçülebilir kabul kriterleri sahibinin belgesindedir. Testler bu kriterlere ID ile bağlanır.

| Use case | Kabul kriterleri belgesi |
|---|---|
| UC-01, UC-02 | `docs/phase2/K1-kabul-kriterleri.md` (AC-01.x, AC-02.x) |
| UC-03, UC-04 | K2 kabul kriterleri belgesi |
| UC-05, UC-06 | `docs/phase2/K3-kabul-kriterleri.md` (AC-05.x, AC-06.x) |
| UC-07, UC-08 | K4 kabul kriterleri belgesi |

Güvenlik açısından ayrıca her modülün STRIDE tablosundaki önlemler test edilir (`K1-stride.md`, `K3-stride.md` ve diğerleri).

## 4. Test edilmeyecek özellikler

Phase 1 kapsam dışı listesindeki özellikler test edilmez: kullanıcı hesabı ve giriş, GitHub'dan depo çekme, Python dışındaki diller, ayrı REST API, yüklenen kodu çalıştırma, AI önerisini otomatik uygulama. Ayrıca:

- Gerçek AI servisinin öneri kalitesi birim testlerle ölçülmez (çıktı deterministik değildir). Bunun yerine önerinin geçerliliği ve CC'si ölçülür (UC-06) ve kullanıcı testinde gözlenir.
- Radon ve Bandit'in kendi doğruluğu test edilmez; bilinen CC değerli örneklerle projedeki kullanımları doğrulanır.

## 5. Yaklaşım ve test seviyeleri

| Seviye | Yöntem | Kim | Araç | Ne zaman |
|---|---|---|---|---|
| Statik analiz | Lint, karmaşıklık, güvenlik taraması, gizli bilgi taraması | Herkes, CI otomatik | Ruff, Radon, Bandit, pip-audit, detect-secrets | Her commit / PR |
| Birim (white-box) | Kendi modülünde dal kapsamı, sınır değerler, McCabe basis path sayısına göre test tasarımı | Modül sahibi | PyTest, pytest-cov, `unittest.mock` / `monkeypatch` | Phase 3–4 |
| Entegrasyon | `models.py` sözleşmesi üzerinden modüllerin birlikte çalışması; `app.py` akışı | Ortak | PyTest, Streamlit `AppTest` | Phase 4, merge sonrası |
| Sistem (black-box) | Eşin modülünü use case'e göre test etme: denklik sınıfları, sınır değerler, hata akışları | Review eşi | Streamlit `AppTest`, elle test | Phase 4 |
| Güvenlik | Kötü niyetli girdi setleri (zip bomb, path traversal, bozuk ZIP, prompt injection, gizli bilgi) | Modül sahibi | PyTest, Bandit | Phase 4 |
| Kullanıcı kabul | 5–8 sınıf arkadaşıyla görev senaryoları ve SUS anketi | K3 | Görev formu, SUS anketi | Phase 4, Hafta 11 |

**Dış bağımlılıklar:** AI servisleri (Anthropic, Ollama) testlerde hiçbir zaman gerçek olarak çağrılmaz. Sahte gönderici, sahte SDK ve sahte HTTP yanıtları kullanılır: ağ yok, ücret yok, sonuç her seferinde aynı. Gerçek modelle yanıt süresi yalnızca demo bilgisayarında elle ölçülür.

**Black-box test eşleri (Phase 4):** K1 ↔ K3, K2 ↔ K4. Kişi kendi modülünü white-box, eşinin modülünü black-box test eder.

**McCabe bağlantısı:** Her kişi modülünün en karmaşık 2 fonksiyonunun CC'sini elle hesaplar (V(G) = E − N + 2), akış grafiğini çizer ve Radon ile karşılaştırır. CC değeri, o fonksiyon için gereken en az bağımsız yol (basis path) testi sayısıdır; white-box testler bu sayıya göre tasarlanır.

## 6. Geçme / kalma kriterleri (quality gate'ler)

| Gate | Eşik | Araç | Ne zaman |
|---|---|---|---|
| Lint | 0 hata | Ruff | Her commit + PR |
| Birim testler | %100 geçme (`xfail` ile belgelenmiş bilinen sınırlamalar hariç) | PyTest | Her PR |
| Kod kapsamı | ≥ %75 satır; `ingest/` ≥ %85 | pytest-cov | Her PR |
| Karmaşıklık | Fonksiyon başı CC ≤ 10 | Radon | Her PR |
| Güvenlik | 0 High severity bulgu | Bandit, pip-audit | Her PR |
| Kod inceleme | En az 1 onay; sahibi kendi PR'ını onaylayamaz | Branch protection | Her PR |
| Gizli bilgi | Repoda anahtar yok | detect-secrets | Her commit |
| Kullanıcı testi | Görevlerin ≥ %80'i yardımsız tamamlanır; ortalama SUS ≥ 68 | Görev formu, SUS | Phase 4 |

Bir PR, CI'daki tüm gate'leri geçmeden ve en az bir onay almadan `main`'e birleştirilemez. CI'da hangi gate'lerin etkin olduğu `.github/workflows/` dosyasından takip edilir (K4).

## 7. Giriş, askıya alma ve çıkış kriterleri

**Giriş (bir modülün sistem testine başlaması için):** Modülün PR'ı açılmış, CI yeşil, birim testleri ve kabul kriterleri belgesi repoda.

**Askıya alma:** `main`'de CI kırmızıysa veya `models.py` sözleşmesi değiştiyse black-box testler durdurulur; düzeltme birleşince kaldığı yerden sürdürülür.

**Çıkış (Phase 4 sonu):**
- Tüm quality gate'ler `main` üzerinde yeşil.
- Her kabul kriterinin en az bir testi var veya test edilemiyorsa nedeni yazılı.
- Bulunan tüm hatalar GitHub Issue olarak kayıtlı; high önemdekilerin hepsi kapalı, açık kalanlar gerekçesiyle raporda.
- Kullanıcı testi tamamlanmış ve sonuçları raporda.

## 8. Test çıktıları

- Bu test planı ve kabul kriterleri belgeleri (`docs/phase2/`)
- Birim ve güvenlik testleri (`tests/`)
- Black-box test kayıtları (ör. K1 → K3 kaydı `docs/phase4/K1-rapor-ve-demo.md` içinde)
- McCabe analizleri (her modül için, `docs/phase4/`)
- Hata kayıtları: GitHub Issues (`bug` etiketi) ve modül bazında özet tablolar
- Kullanıcı testi sonuçları ve SUS puanı
- Test sonuç raporu (final rapor Bölüm 5)

## 9. Test ortamı

| Öğe | Değer |
|---|---|
| Python | 3.12 (herkes aynı sürüm) |
| İşletim sistemi | Geliştirme: Windows / macOS; CI: GitHub Actions `ubuntu-latest` |
| Bağımlılıklar | `requirements.txt` ve `requirements-dev.txt`, sürümleri sabit |
| Arayüz testi | Streamlit `AppTest` (tarayıcı gerekmez) |
| Yerel AI (demo) | Ollama, `qwen2.5-coder:3b` |
| Canlı ortam | Streamlit Community Cloud; smoke test K4 tarafından canlı URL'de yapılır |

Testler geçici dosyalar için `tmp_path` kullanır; gerçek veritabanına veya ağa yazmaz.

## 10. Sorumluluklar

| Kişi | White-box (kendi modülü) | Black-box (eşin modülü) | Ek |
|---|---|---|---|
| K1 | `ingest/` | UC-05/06 (K3) | Güvenlik testleri, kötü niyetli ZIP seti |
| K2 | `analysis/`, `report/` | UC-07/08 (K4) | Projenin McCabe özet tablosu |
| K3 | `ai/` | UC-01/02 (K1) | Test planı, test koordinasyonu, kullanıcı testi (SUS), test sonuç raporu |
| K4 | `history/` | UC-03/04 (K2) | CI gate'leri, deployment, canlı ortamda smoke test |

## 11. Takvim

| Hafta | İş |
|---|---|
| 10 | White-box ve black-box testler, hata kayıtları (Issue) |
| 11 | Kullanıcı testi, McCabe analizi, hata düzeltme |
| 12 | Deployment, regresyon testi (tüm testler `main` üzerinde), sınıf sunumu |
| 13 | Test sonuç raporu, final rapora aktarma |

## 12. Riskler ve önlemler

| Risk | Önlem |
|---|---|
| Modüller farklı zamanlarda birleşir, entegrasyon geç kalır | `models.py` sözleşmesi dondurulmuş; geçici köprüler açıkça işaretli; merge sonrası entegrasyon testleri |
| `app.py` ortak dosya olduğu için merge çakışması | Herkes kendi bölümünü ayrı fonksiyonda tutar; `main` düzenli olarak branch'lere alınır |
| AI çıktısı deterministik değil | Testlerde sahte gönderici; gerçek modelle yalnızca elle ölçüm |
| Yerel model demo bilgisayarında yavaş veya kurulu değil | Demo öncesi kurulum kontrol listesi ve soğuk başlangıç denemesi |
| Streamlit Cloud'da SQLite dosyasının silinmesi | K4 risk tablosunda; canlı ortamda smoke test |
| Testleri de AI'ın yazması nedeniyle hatalı testin hatalı kodu onaylaması | Kod incelemesi ve black-box testlerin farklı kişi tarafından yapılması; DIR kayıtları |

## 13. Personel ve eğitim ihtiyacı

- **Personel:** Ek personel yok; testleri 4 ekip üyesi yürütür (bkz. 10. Sorumluluklar). Kullanıcı testine 5–8 sınıf arkadaşı katılır.
- **Eğitim:** Her üye pytest ve Ruff'ı kullanabilmeli; black-box için eşdeğer sınıf ve sınır değer analizi, white-box için McCabe/Radon bilgisi gerekir. Eksikler araç dokümantasyonuyla ve eş kontrolüyle giderildi: grupta herkes kendi çiftinin (black-box eşinin) testlerini ve test belgelerini kontrol etti.
- **Ollama:** Demo bilgisayarında `qwen2.5-coder:3b` kurulu ve önceden ısıtılmış olmalıdır.
## 14. Onay

| Rol | Ad | Tarih |
|---|---|---|
| Test koordinatörü (K3) | Tuana Sinem Dayanç | |
| K1 | | |
| K2 | | |
| K4 | | |
