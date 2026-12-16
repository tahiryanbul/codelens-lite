# K3 – White-box Test ve McCabe Analizi (`codelens/ai/`)

- **Hazırlayan:** K3 – Tuana Sinem Dayanç
- **Tarih:** 09.12.2026
- **Komut:** `radon cc codelens/ai/ -s -a --total-average`

## 1. Modülün karmaşıklık özeti (Radon)

| Fonksiyon | Dosya | CC | Derece |
|---|---|---|---|
| `resolve_provider` | `provider.py` | 9 | B |
| `send_ollama` | `ollama.py` | 7 | B |
| `render_ai_panel` | `ui.py` | 7 | B |
| `_send_anthropic` | `client.py` | 6 | B |
| `parse_response` | `client.py` | 6 | B |
| Diğer 32 fonksiyon/sınıf | | 1–5 | A |
| **Ortalama** | | **2,95** | **A** |

Hiçbir fonksiyon quality gate sınırını (CC ≤ 10) aşmıyor. En karmaşık iki fonksiyon `resolve_provider` ve `send_ollama` aşağıda elle hesaplandı.

## 2. `resolve_provider` (Radon: CC = 9)

Hangi AI sağlayıcısının kullanılacağına karar verir (ADR-003 rev. 1).

### 2.1 Karar noktası yöntemiyle hesap

| # | Kod | Karar |
|---|---|---|
| 1 | `get("AI_PROVIDER") or "auto"` | `or`: ayar boş mu? |
| 2 | `if choice not in (...)` | Geçerli değer mi? |
| 3 | `if choice != "ollama" ...` | Ollama zorlanmış mı? |
| 4 | `... and key` | `and`: anahtar var mı? |
| 5 | `if choice == "anthropic"` | Anthropic zorlanmış mı? |
| 6 | `get("OLLAMA_URL") or DEFAULT_URL` | `or`: adres ayarlı mı? |
| 7 | `get("OLLAMA_MODEL") or DEFAULT_MODEL` | `or`: model ayarlı mı? |
| 8 | `if reason` | Ollama hazır mı? |

**CC = karar noktası + 1 = 8 + 1 = 9.** Radon ile aynı. `or` ve `and` ifadeleri de birer karar noktasıdır: kısa devre nedeniyle her biri iki ayrı yol açar.

### 2.2 Akış grafiği yöntemiyle hesap

```mermaid
flowchart TD
    N1["1: v = get(AI_PROVIDER)"] -->|boş| N2["2: v = 'auto'"]
    N1 -->|dolu| N3
    N2 --> N3["3: choice = v.strip().lower()"]
    N3 -->|geçersiz| N4["4: return None, 'Bilinmeyen...'"]
    N3 -->|geçerli| N5["5: key = get(KEY); choice != 'ollama'?"]
    N5 -->|evet| N6{"6: key var mı?"}
    N5 -->|hayır| N8
    N6 -->|var| N7["7: return Anthropic"]
    N6 -->|yok| N8{"8: choice == 'anthropic'?"}
    N8 -->|evet| N9["9: return None, 'anahtar yok'"]
    N8 -->|hayır| N10{"10: OLLAMA_URL boş mu?"}
    N10 -->|boş| N11["11: url = DEFAULT_URL"]
    N10 -->|dolu| N12
    N11 --> N12{"12: OLLAMA_MODEL boş mu?"}
    N12 -->|boş| N13["13: model = DEFAULT_MODEL"]
    N12 -->|dolu| N14
    N13 --> N14{"14: reason = status(url, model)"}
    N14 -->|neden var| N15["15: return None, reason"]
    N14 -->|hazır| N16["16: return Ollama"]
    N4 --> N17((17: Çıkış))
    N7 --> N17
    N9 --> N17
    N15 --> N17
    N16 --> N17
```

**N = 17 düğüm, E = 24 kenar → V(G) = E − N + 2 = 24 − 17 + 2 = 9.** Karar noktası yöntemi ve Radon ile aynı.

### 2.3 Bağımsız yollar (basis path) ve testler

| Yol | Düğümler | Senaryo | Test | Durum |
|---|---|---|---|---|
| P1 | 1-3-4 | `AI_PROVIDER = "gpt"` | `test_unknown_provider_value` | Vardı |
| P2 | 1-2-3-5-6-7 | Ayar yok, anahtar var | `test_auto_prefers_anthropic_when_key_exists` | Vardı |
| P3 | 1-3-5-6-8-9 | Anthropic zorlanmış, anahtar yok | `test_forced_anthropic_without_key_is_disabled` | Vardı |
| P4 | 1-2-3-5-6-8-10-11-12-13-14-16 | Ayar yok, anahtar yok, Ollama hazır | `test_auto_falls_back_to_ollama_without_key` | Vardı |
| P5 | 1-2-3-5-6-8-10-11-12-13-14-15 | Ayar yok, hiçbir şey çalışmıyor | `test_auto_disabled_when_nothing_available` | Vardı |
| P6 | 1-3-5-8-10-11-12-14-16 | Ollama zorlanmış, model ayarlı | `test_forced_ollama_ignores_key` | Vardı |
| P7 | 1-2-3-5-6-8-10-12-13-14-16 | Özel `OLLAMA_URL` | `test_custom_ollama_url_is_used` | **Eklendi** |
| P8 | 1-3-5-6-7 | Anthropic zorlanmış, anahtar var | `test_forced_anthropic_with_key` | **Eklendi** |
| P9 | 1-3-5-8-10-11-12-13-14-15 | Ollama zorlanmış, çalışmıyor | `test_forced_ollama_not_running` | **Eklendi** |

9 yolun doğrusal bağımsızlığı, kenar vektörlerinden oluşan matrisin rankı hesaplanarak doğrulandı (rank = 9).

**Bulgu:** Analizden önce bu fonksiyon için 6 test vardı ve 24 kenarın 23'ünü kapsıyordu. **`OLLAMA_URL` ayarlandığında çalışan dal (10 → 12) hiç test edilmemişti.** Sağlayıcı farklı bir bilgisayardaki Ollama'ya yönlendirildiğinde kullanılan dal tam da budur.

## 3. `send_ollama` (Radon: CC = 7)

Maskelenmiş kodu yerel Ollama sunucusuna gönderir ve yanıtı döndürür.

### 3.1 Karar noktası yöntemiyle hesap

| # | Kod | Karar |
|---|---|---|
| 1 | `except TimeoutError` | Zaman aşımı mı? |
| 2 | `except urllib.error.URLError` | Bağlantı hatası mı? |
| 3 | `if isinstance(exc.reason, TimeoutError)` | Bağlantı hatasının nedeni zaman aşımı mı? |
| 4 | `except ValueError` | Yanıt geçerli JSON değil mi? |
| 5 | `... if isinstance(data, dict) else None` | Yanıt sözlük mü? |
| 6 | `if not isinstance(content, str)` | İçerik metin mi? |

**CC = 6 + 1 = 7.** Radon ile aynı. Her `except` bloğu ayrı bir dal olarak sayılır.

### 3.2 Akış grafiği yöntemiyle hesap

```mermaid
flowchart TD
    S1["1: payload ve isteği hazırla"] --> S2{"2: urlopen + json.load"}
    S2 -->|TimeoutError| S3["3: raise '20 saniye'"]
    S2 -->|URLError| S4{"4: nedeni zaman aşımı mı?"}
    S2 -->|ValueError| S7["7: raise 'okunamadı'"]
    S2 -->|başarılı| S8{"8: data sözlük mü?"}
    S4 -->|evet| S5["5: raise '20 saniye'"]
    S4 -->|hayır| S6["6: raise 'bağlanılamadı'"]
    S8 -->|evet| S9["9: content = data.get(...)"]
    S8 -->|hayır| S10["10: content = None"]
    S9 --> S11{"11: content metin mi?"}
    S10 --> S11
    S11 -->|hayır| S12["12: raise 'içerik yok'"]
    S11 -->|evet| S13["13: return content"]
    S3 --> S14((14: Çıkış))
    S5 --> S14
    S6 --> S14
    S7 --> S14
    S12 --> S14
    S13 --> S14
```

**N = 14 düğüm, E = 19 kenar → V(G) = 19 − 14 + 2 = 7.** Radon ile aynı.

### 3.3 Bağımsız yollar ve testler

| Yol | Düğümler | Senaryo | Test | Durum |
|---|---|---|---|---|
| P1 | 1-2-8-9-11-13 | Başarılı yanıt | `test_send_builds_fixed_request` | Vardı |
| P2 | 1-2-3 | Zaman aşımı | `test_send_errors_become_request_errors[TimeoutError]` | Vardı |
| P3 | 1-2-4-5 | Bağlantı hatası, nedeni zaman aşımı | `test_send_errors_become_request_errors[URLError-timeout]` | Vardı |
| P4 | 1-2-4-6 | Bağlantı reddedildi | `test_send_errors_become_request_errors[URLError-refused]` | Vardı |
| P5 | 1-2-7 | Yanıt JSON değil (ör. HTML hata sayfası) | `test_send_invalid_json` | **Eklendi** |
| P6 | 1-2-8-10-11-12 | Yanıt JSON ama sözlük değil | `test_send_non_dict_response` | **Eklendi** |
| P7 | 1-2-8-9-11-12 | Sözlük ama içerik yok | `test_send_missing_content` | Vardı |

Rank = 7, tüm yollar bağımsız.

**Bulgu:** Analizden önce 5 yol test ediliyordu ve 19 kenarın yalnızca 15'i kapsanıyordu. **Bozuk JSON (ValueError) ve sözlük olmayan yanıt dalları hiç çalıştırılmamıştı.** Ollama'nın önünde bir vekil sunucu HTML hata sayfası döndürdüğünde kullanıcının göreceği hata mesajı test edilmemişti.

## 4. Refactor örneği: `render_ai_panel` (önce / sonra)

Girdi uzunluğu sınırı (BB-K3-02) eklendiğinde `render_ai_panel` fonksiyonunun CC'si **9**'a çıktı (sınır 10). Ollama desteği eklenirken uzunluk kontrolü `_check_length` (CC 2), sağlayıcı gösterimi `_show_provider` (CC 2) adlı yardımcı fonksiyonlara taşındı.

| | `render_ai_panel` CC | Not |
|---|---|---|
| Önce | 9 | Sınıra 1 kala; yeni bir koşul eklenmesi gate'i bozardı |
| Sonra | 7 | Her yardımcı tek bir sorumluluğa sahip ve ayrı test edilebilir |

## 5. Kapsam (pytest-cov, satır + dal)

`pytest tests/ai --cov=codelens.ai --cov-branch`

| Dosya | Önce (basis path testlerinden önce) | Sonra |
|---|---|---|
| `provider.py` | Dal eksik (10 → 12) | %100 |
| `ollama.py` | Dal eksik (2 dal) | %100 |
| `client.py` | %96 | %98 |
| `compare.py`, `extract.py`, `masking.py` | %100 | %100 |
| `ui.py` | %45 | %45 |
| **`ai/` toplam** | | **%80** |

Eklenen test sayısı: 6 (5 basis path + `_send_anthropic` genel `APIError` dalı). `ai/` testleri toplamı: 86.

**Kalan boşluklar (gerekçeli):**
- `client.py` satır 96: Rastgele etiketin kodun içinde zaten geçtiği durumda yeniden üretim döngüsü. 16 haneli rastgele bir değerin kodda bulunma olasılığı pratikte sıfır olduğundan test edilmedi.
- `ui.py` (%45): Streamlit arayüz kodu. Arayüzün mantık kısımları (`is_current`, `fingerprint`, uzunluk kontrolü) ayrı fonksiyonlara çıkarılıp test edildi; geri kalanı ekran çizimi. Bu kısım K1'in black-box testiyle (BB-K3-01 – 05) ve kullanıcı testiyle doğrulanıyor.

## 6. Sonuç

- İki fonksiyonda da elle hesap (karar noktası ve V(G) = E − N + 2), Radon ile birebir aynı çıktı.
- CC değeri, gereken en az bağımsız yol testi sayısını verdi. Bu sayıya göre testler eşleştirildiğinde **mevcut testlerin 3 dalı hiç çalıştırmadığı** ortaya çıktı; 5 yeni basis path testi eklendi.
- Çıkarılan ders: "Testler geçiyor" demek, "her dal test ediliyor" demek değil. McCabe sayısı, eksik testi bulmak için somut bir kontrol listesi sağladı.
- CC > 10 fonksiyon yok; CC'si sınıra yaklaşan `render_ai_panel` önceden refactor edilmişti.
