# K3 – STRIDE Risk Tablosu (UC-05 / UC-06)

Olasılık ve etki 1 (çok düşük) – 5 (çok yüksek) arasındadır. Risk skoru = olasılık × etki. Biçim, K1 risk tablosuyla (`K1-stride.md`) aynıdır.

| ID | Tehdit | STRIDE | Olasılık | Etki | Skor | Önlem | Sahip |
|---|---|---|---|---|---|---|---|
| R-AI1 | Kullanıcının kodundaki gizli bilgilerin (şifre, API anahtarı, token, e-posta) AI sağlayıcısına gönderilmesi | Information Disclosure | 4 | 4 | 16 | Gönderimden önce maskeleme (hassas değişken adı, yorumdaki tırnaksız değer, biçim desenleri); maskelenen sayı kullanıcıya gösterilir ve gönderilen maskelenmiş kod ekranda görünür; yalnızca seçilen fonksiyon gönderilir; varsayılan yerel modelde kod bilgisayardan hiç çıkmaz (ADR-003 rev. 1). **Kalan risk:** hassas olmayan adla veya bölünerek yazılmış değerler desenlerle yakalanamaz; dış AI sağlayıcısı (Anthropic) kullanıldığında bu risk sürer, olasılık 2'ye iner (kalan skor 2 × 4 = 8) | K3 |
| R-AI2 | Prompt injection: kodun içine yazılmış yorum veya metinle AI'ın talimatlarının değiştirilmesi | Tampering | 3 | 3 | 9 | Kod her istekte rastgele etiketle sarılır, sahte kapanış etiketi bloğu kapatamaz; prompt etiket içini "veri" olarak tanımlar; asıl güvence AI çıktısının hiçbir zaman çalıştırılmaması ve otomatik uygulanmamasıdır | K3 |
| R-AI3 | AI'ın ürettiği kodun çalıştırılması (zararlı öneri) | Elevation of Privilege | 2 | 5 | 10 | Öneri yalnızca `ast.parse` ve Radon ile okunur; `ai/` içinde exec/eval/compile/__import__ yoktur (kaynak tarama testi + Bandit); öneri otomatik uygulanmaz | K3 |
| R-AI4 | Yanlış veya davranışı bozan önerinin "iyileşme" olarak gösterilmesi | Tampering | 4 | 3 | 12 | AI'ın açıklamasına değil Radon ölçümüne güvenilir; fonksiyonu içermeyen öneri reddedilir; yardımcılara bölünmüş öneride en yüksek CC alınır; kullanıcıya "kendiniz değerlendirin" notu gösterilir | K3 |
| R-AI5 | AI'ın geç yanıt vermesi veya hiç vermemesiyle arayüzün kilitlenmesi | Denial of Service | 3 | 2 | 6 | Uçtan uca 20 sn sınırı (istek ayrı iş parçacığında, süre dolunca kullanıcıya hata döner; gerçek geçen süreyle test edildi); otomatik yeniden deneme kapalı; kullanıcı kontrollü yeniden deneme | K3 |
| R-AI6 | Çok uzun girdiyle maliyet artışı, sürenin aşılması veya yarıda kesilen yanıt | Denial of Service | 3 | 2 | 6 | 200 satır girdi sınırı (aşılırsa istek gönderilmez); yanıt 2000 token ile sınırlı; Phase 4'te K1 black-box testinde bulundu (BB-K3-02) | K3 |
| R-AI7 | API anahtarının koda veya repoya yazılması | Information Disclosure | 2 | 4 | 8 | Anahtar yalnızca `.streamlit/secrets.toml` veya ortam değişkeninden okunur; `.env` ve secrets dosyası commit edilmez; detect-secrets pre-commit kontrolü | K3 |
| R-AI8 | Ollama adresi ayarı ile beklenmeyen bir kaynağa istek gönderilmesi (ör. `file://`) | Tampering | 1 | 3 | 3 | Adresin şeması yalnızca http/https olabilir; adres yalnızca sunucu sahibinin ayarından okunur, kullanıcı arayüzünden değiştirilemez | K3 |
| R-AI9 | Yüklenen dosyanın yeni sürümünde eski önerinin gösterilmesi (yanlış karar) | Tampering | 3 | 2 | 6 | Öneri, dosyanın SHA-256 parmak iziyle saklanır; dosya veya fonksiyon değişince silinir (PR #20 review) | K3 |
| R-AI10 | Yerel modelin demo bilgisayarında çalışmaması veya yavaş olması | Denial of Service | 3 | 3 | 9 | Ollama durumu sayfa açılırken 1 sn içinde kontrol edilir, çalışmıyorsa düğme kapalı ve neden gösterilir; demo öncesi model bir kez çalıştırılır (soğuk başlangıç) | K3 |

Kapsam dışı: Spoofing ve Repudiation. Projede kullanıcı hesabı ve giriş sistemi yok (K1 ile aynı).

## Notlar

- R-AI1 ve R-AI4 en yüksek skorlu risklerdir; testlerin büyük bölümü bu ikisine yöneliktir (bkz. `K3-kabul-kriterleri.md`, AC-05.2 ve AC-06.2–06.3).
- R-AI2, R-AI4 ve R-AI9'un önlemleri kod incelemesi ve black-box test sırasında bulunan hatalardan sonra eklendi veya güçlendirildi. Risk tablosundaki önlemin kodda gerçekten var olduğu testle doğrulanmıştır.
