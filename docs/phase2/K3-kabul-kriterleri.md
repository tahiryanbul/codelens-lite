# K3 – Kabul Kriterleri (UC-05 / UC-06)

## Limitler ve sabitler (tek kaynak)

Değerler kodda tek yerde tutulur (`codelens/ai/client.py`, `codelens/ai/ui.py`, `codelens/ai/ollama.py`) ve testler bu sabitleri kullanır.

| Sabit | Değer | Gerekçe |
|---|---|---|
| TOTAL_TIME_BUDGET_SECONDS | 20 sn | Kullanıcının bir öneri için bekleyeceği en uzun süre; uçtan uca garanti edilir (istek ayrı iş parçacığında, süre dolunca hata döner) |
| MAX_RETRIES | 0 | Otomatik yeniden deneme toplam süreyi 20 sn'nin üstüne çıkarır; yeniden deneme kullanıcıya bırakılır (UC-05 4a) |
| MAX_FUNCTION_LINES | 200 satır | AI yanıtı MAX_TOKENS ile sınırlı (~150–200 satır kod); daha uzun fonksiyonun önerisi yarıda kesilir. CC ≤ 10 hedefli projede 200 satırı aşan fonksiyon önce elle bölünmelidir |
| MAX_TOKENS | 2000 | AI yanıtının üst sınırı (maliyet ve süre) |
| TEMPERATURE | 0 | Aynı girdi için mümkün olduğunca tutarlı öneri |
| LOW_CC_WARNING | 5 | Bu değerin altındaki fonksiyonda "öneri gerekli olmayabilir" uyarısı (UC-05 1a) |
| Varsayılan yerel model | `qwen2.5-coder:3b` | Kod odaklı, dizüstü bilgisayarda çalışabilecek boyutta (ADR-003 rev. 1) |

## UC-05: Fonksiyon için AI sadeleştirme önerisi alma

| ID | Kriter | Nasıl test edilir |
|---|---|---|
| AC-05.1 | Seçilen fonksiyonun kaynak kodu dosyadan satır aralığıyla çıkarılır; sınıf metotlarının girintisi düzeltilir ve çıkarılan kod tek başına `ast.parse` ile okunabilir. Geçersiz satır aralığı hata verir. | `test_method_is_dedented_and_parseable`, `test_top_level_function`, `test_invalid_line_range` |
| AC-05.2 | Gönderimden önce şunlar `***MASKED***` ile değiştirilir: adı password/secret/token/api_key/access_key/private_key içeren değişkenlerin tırnaklı değerleri; `sk-`, `AKIA`, `ghp_`, `xox-` biçimli anahtarlar; Bearer token'ları; özel anahtar blokları; e-posta adresleri; yorum satırında tırnaksız yazılmış hassas değerler (`# token: abc123`). Değişken adı korunur, değer AI'a gitmez. Yorum dışındaki tırnaksız değerler (ör. `api_key = load_key()`) kod olduğu için değiştirilmez. | `test_secret_is_masked` (8 parametre), `test_secret_value_does_not_remain`, `test_bearer_token_masked`, `test_private_key_block`, `test_unquoted_secret_in_comment_is_masked` (4 parametre), `test_code_with_sensitive_name_is_not_changed` |
| AC-05.3 | Maskelenen öğe sayısı kullanıcıya gösterilir (UC-05 3a). Gizli bilgi yoksa kod değişmez. | `test_multiple_secrets_counted`, `test_clean_code_unchanged`; black-box BB-K3-03 <!-- pragma: allowlist secret --> |
| AC-05.4 | Kod, her istekte rastgele üretilen bir etiketle (`<code-ID>`) sarılır; kodun içine yazılmış sahte bir kapanış etiketi veri bloğunu kapatamaz (prompt injection önlemi). | `test_fake_closing_tag_in_code_does_not_close_block`, `test_boundary_changes_every_request` |
| AC-05.5 | Prompt ve ayarlar sabittir: sıcaklık 0, token sınırı 2000, kod "talimat değil veri" olarak tanımlanır. | `test_prompt_settings_are_fixed`, `test_send_builds_fixed_request` |
| AC-05.6 | Kullanıcının beklediği toplam süre en fazla 20 sn'dir (uçtan uca, gerçek geçen süre). Süre aşılırsa ya da AI hata verirse açıklayıcı bir mesaj ve "tekrar dene" yönlendirmesi gösterilir; uygulama çökmez (UC-05 4a). | Geçen süre ölçülerek: `test_slow_sender_is_cut_at_budget`, `test_fast_sender_within_budget`; ayarlar: `test_total_wait_within_budget`, `test_sdk_called_without_automatic_retry`; hata dönüşümü: `test_sdk_timeout_becomes_request_error`, `test_send_errors_become_request_errors` |
| AC-05.7 | AI yanıtı JSON değilse, kod alanı yoksa veya boşsa anlaşılır bir hata verilir. | `test_bad_responses_raise` (5 parametre), `test_fenced_json_is_accepted`, `test_send_missing_content` |
| AC-05.8 | Kullanılabilir sağlayıcı yoksa (anahtar yok ve Ollama çalışmıyor, ya da model kurulu değil) "Öneri al" düğmesi kapalıdır ve nedeni gösterilir (UC-05 4b). | `test_auto_disabled_when_nothing_available`, `test_status_*` testleri, `test_missing_sdk_disables_feature` |
| AC-05.9 | 200 satıra kadar fonksiyon gönderilir; 201 satır ve üstünde uyarı gösterilir, düğme kapanır ve AI'a istek gitmez. | Sınır değer: `test_function_at_limit_is_sent`, `test_function_over_limit_is_not_sent`, `test_long_function_disables_button`; black-box BB-K3-02 |
| AC-05.10 | Yüklenen kod hiçbir koşulda çalıştırılmaz: `ai/` içinde `exec`, `eval`, `compile`, `__import__` çağrısı yoktur. | `test_ai_module_never_executes_code` + Bandit |
| AC-05.11 | Öneri hiçbir zaman otomatik uygulanmaz; ekranda "otomatik uygulanmaz, kendiniz değerlendirin" notu gösterilir. | Kod incelemesi; black-box (kullanıcı testi görevi) |
| AC-05.12 | auto modunda yalnızca yerel model (Ollama) kullanılır; kod, bulut sağlayıcı (Anthropic, Gemini) `AI_PROVIDER` ile açıkça seçilmeden ve kullanıcı onay vermeden dışarı gönderilmez. | `tests/ai/test_ai_provider.py` (auto modu), `tests/ai/test_ai_ui_state.py` (onay) |

## UC-06: Öneriyi orijinal kodla karşılaştırma

| ID | Kriter | Nasıl test edilir |
|---|---|---|
| AC-06.1 | Önerinin geçerli Python olup olmadığı `ast.parse` ile kontrol edilir; geçersizse CC karşılaştırması yapılmaz ve uyarı gösterilir (UC-06 1a). | `test_compute_cc_invalid_python`, `test_invalid_suggestion`; black-box BB-K3-05 |
| AC-06.2 | Öneri, seçilen fonksiyonu aynı adla içermiyorsa ("pass", yeniden adlandırılmış fonksiyon) "azaldı" sayılmaz; "fonksiyonu içermiyor" uyarısı gösterilir. | `test_suggestion_without_function_is_rejected`, `test_renamed_function_is_rejected`, `test_defines_function` |
| AC-06.3 | Önerinin CC'si Radon ile ölçülür. Öneri yardımcı fonksiyonlara bölünmüşse en yüksek CC alınır (karmaşıklık başka fonksiyona taşınarak gizlenemez). | `test_compute_cc_known_values`, `test_compute_cc_uses_max_of_helpers` |
| AC-06.4 | Orijinal ve öneri CC'si ile farkı gösterilir; öneri CC'si düşük değilse "Öneri karmaşıklığı azaltmadı" uyarısı verilir (UC-06 4a). | `test_reduced`, `test_not_reduced`; black-box BB-K3-04 |
| AC-06.5 | Orijinal ve önerilen kod yan yana ve birleşik fark (diff) görünümüyle gösterilir. | `test_unified_diff_shows_changes`; black-box BB-K3-04 |
| AC-06.6 | Önerilen kod çalıştırılmaz, yalnızca okunur. | AC-05.10 ile aynı tarama |
| AC-06.7 | Dosyanın yeni bir sürümü yüklenirse veya başka fonksiyon seçilirse eski öneri ekrandan kaldırılır (SHA-256 parmak izi ile). | `test_updated_file_makes_suggestion_stale`, `test_other_function_is_not_current`, `test_same_function_same_file_is_current` |

## Bilinen sınırlamalar

- **Kalan gizli bilgi riski:** Desen tabanlı maskeleme her biçimi yakalayamaz. Örneğin hassas olmayan adla (`x = "S3cr3t!"`) veya parçalara bölünerek (`"pa" + "ss"`) yazılmış bir değer AI'a gidebilir. Önlemler: (1) varsayılan sağlayıcı yerel modeldir (Ollama), bu durumda kod bilgisayardan hiç çıkmaz; (2) yalnızca seçilen fonksiyon gönderilir, dosyanın tamamı değil; (3) AI'a gönderilen maskelenmiş kod sonuç ekranında "Orijinal" olarak gösterilir, kullanıcı neyin gönderildiğini görebilir; (4) maskelenen öğe sayısı bildirilir. Kalan risk K3 STRIDE tablosunda (R-AI1) kayıtlıdır.
- Tırnaksız gizli bilgi ilk sürümde maskelenmiyordu (`xfail` testi). PR #20 follow-up review'undan sonra yorumlardaki tırnaksız değerler maskeleniyor; `xfail` kaldırıldı.
- Gerçek bir AI modeliyle 20 sn kriteri henüz ölçülmedi; Phase 4'te demo bilgisayarında ölçülecek.

## Alınan kararlar

- Otomatik yeniden deneme kapatıldı (PR #20 review, Tahir).
- 20 sn sınırı yapılandırılmış bir istek zaman aşımından uçtan uca garantiye çevrildi ve gerçek geçen süreyle test edildi (PR #20 follow-up review, Tahir).
- Yorum satırındaki tırnaksız gizli bilgiler maskelenmeye başlandı; kalan risk belgelendi (PR #20 follow-up review, Tahir).
- Girdi uzunluğu sınırı 200 satır olarak eklendi (K1 black-box testi BB-K3-02, Ayşenur).
- Eski önerinin temizlenmesi için parmak izi kontrolü eklendi (PR #20 review, Tahir).
- Ücretli API yerine yerel model (Ollama) desteği eklendi; Anthropic desteği korundu (ADR-003 rev. 1).
