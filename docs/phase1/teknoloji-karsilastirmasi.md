
# Teknoloji seçim gerekçeleri

Sahibi: Buğra · Phase 1 · Durum: final (Phase 5'te son koda göre güncellendi; değişiklikler en altta)

Her araç için en az bir alternatif değerlendirildi. Ortak ölçütler: projenin kapsamına uygunluk
(yalnızca Python, ayrı backend yok), 4 kişilik ekibin 14 haftada öğrenip kullanabilmesi,
ücretsiz olması ve Python 3.12 ile çalışması.

## 1. Web arayüzü

|                 | Streamlit                                      | Flask + Jinja                 | FastAPI + ayrı frontend           |
| --------------- | ---------------------------------------------- | ----------------------------- | ---------------------------------- |
| Arayüz yazma   | Sadece Python                                  | HTML/CSS şablonları gerekir | Ayrı bir frontend projesi gerekir |
| Dosya yükleme  | Hazır (`st.file_uploader`)                  | Elle yazılır                | Elle yazılır                     |
| Tablo ve grafik | Hazır (`st.dataframe`, `st.altair_chart`) | Ek kütüphane + JS           | Ek kütüphane + JS                |
| Yayınlama      | Streamlit Community Cloud, ücretsiz           | Ayrı sunucu gerekir          | İki ayrı servis                  |
| Esneklik        | Düşük                                       | Yüksek                       | En yüksek                         |

**Karar: Streamlit.** Kapsamda REST API ve ayrı backend yok; arayüzün tamamı Python'la yazılabiliyor
ve ekip HTML/JS'e zaman harcamadan kaliteye odaklanabiliyor.
**Bedeli:** Arayüz özelleştirmesi sınırlı; Cloud'da SQLite verisi kalıcı değil (risk R-05).
Ayrıntılı karar Phase 3'te ADR-001'de.

## 2. Karmaşıklık analizi

|                     | Radon                                    | mccabe                                            | lizard                     |
| ------------------- | ---------------------------------------- | ------------------------------------------------- | -------------------------- |
| Fonksiyon bazlı CC | Var                                      | Var                                               | Var                        |
| A–F derecesi       | Var                                      | Yok                                               | Yok                        |
| Ek metrikler        | Maintainability index, satır sayıları | Yok                                               | Satır, parametre sayısı |
| Python API          | Var (`cc_visit`)                       | Sınırlı, flake8 eklentisi olarak tasarlanmış | Var                        |
| Dil desteği        | Python                                   | Python                                            | Çok dilli                 |

**Karar: Radon.** UC-03'ün istediği A–F derecesini hazır veriyor ve Python içinden doğrudan
çağrılabiliyor. lizard'ın çok dilli olması bizim için avantaj değil, çünkü Python dışı diller
kapsam dışı.

## 3. Güvenlik analizi

|                       | Bandit                       | Semgrep                                 | pylint (güvenlik kuralları) |
| --------------------- | ---------------------------- | --------------------------------------- | ----------------------------- |
| Odak                  | Python güvenliği           | Genel amaçlı, çok dilli kural motoru | Genel kod kalitesi            |
| Severity + confidence | İkisi de var                | Severity var                            | Yok                           |
| Kurulum ve ayar       | `pip install`, ek ayar yok | Kural setleri seçilmeli                | Güvenlik için yetersiz      |
| CWE eşlemesi         | Var                          | Kurala bağlı                          | Yok                           |

**Karar: Bandit.** UC-04 ve skor formülü severity'ye dayanıyor; Bandit bunu confidence ve CWE
numarasıyla birlikte hazır veriyor. Aynı araç CI'da kendi kodumuzun güvenlik gate'i için de kullanılıyor.
**Bedeli:** Bandit dosya yolu ister; UC-02'nin "diske yazmadan" kuralıyla çelişki ADR-002'de çözüldü: Bandit aynı süreçte
Python API'siyle çağrılıyor, kaynaklar geçici klasöre `0.py`, `1.py` adlarıyla yazılıp tarama sonrası siliniyor.

## 4. Analiz geçmişinin saklanması

|                                              | SQLite                         | JSON dosyası  | PostgreSQL           |
| -------------------------------------------- | ------------------------------ | -------------- | -------------------- |
| Kurulum                                      | Python'da hazır (`sqlite3`) | Hazır         | Ayrı sunucu gerekir |
| Sorgu (filtre, sıralama, karşılaştırma) | SQL ile kolay                  | Elle yazılır | SQL ile kolay        |
| Eşzamanlı yazma                            | Sınırlı                     | Zayıf         | Güçlü             |
| Cloud'da kalıcılık                        | Yok                            | Yok            | Var                  |

**Karar: SQLite.** UC-07/08'in sıralama ve karşılaştırma ihtiyacı SQL ile kolay karşılanıyor;
tek kullanıcılı bir araç için ayrı bir veritabanı sunucusu gereksiz.
**Bedeli:** Cloud'da yeniden başlatmada veri silinebilir (R-05). Ayrıntılı karar ADR-004'te; kalıcı depolama
seçenekleri deployment aşamasında değerlendirilecek.

## 5. Geliştirme ve kalite araçları

| İhtiyaç      | Seçilen       | Alternatif              | Gerekçe                                                                            |
| -------------- | -------------- | ----------------------- | ----------------------------------------------------------------------------------- |
| Lint ve format | Ruff           | Flake8 + isort + Black  | Tek araç, çok hızlı; lint (`ruff check`) CI'da her PR'da, format (`ruff format`) pre-commit'te çalışıyor           |
| CC ≤ 10 gate   | Radon          | Ruff C901, mccabe       | CI'daki asıl CC ≤ 10 kontrolü Radon üzerinden (`scripts/check_complexity.py`); Ruff C901 ek kontrol |
| Test           | PyTest         | unittest                | Daha az kod, `parametrize` ile CC örneklerini tek testte denemek kolay           |
| Kapsam         | pytest-cov     | coverage.py (doğrudan) | PyTest ile tek komutta çalışıyor, CI gate'ine kolay bağlanıyor                |
| Grafik         | Altair         | Plotly, Matplotlib      | Streamlit ile birlikte geliyor (ek bağımlılık yok), üzerine gelince değer gösteriyor |
| CI             | GitHub Actions | GitLab CI, Jenkins      | Repo zaten GitHub'da; private repolarda da ücretsiz dakika veriyor                 |

## Phase 3'te verilen kararlar

- Bandit'in çağrılma biçimi: ADR-002 (K2). Python API + geçici klasör seçildi; subprocess kullanılmıyor.
- AI sağlayıcısı: ADR-003 (K3). Phase 3'te Anthropic API seçildi; sonradan Ollama desteği eklendi. Son hali: varsayılan
  `AI_PROVIDER = auto`. Bu modda API anahtarı tanımlıysa Anthropic, değilse yerelde çalışan Ollama kullanılıyor;
  ikisi de yoksa özellik kapalı. `AI_PROVIDER` ile sağlayıcı elle de seçilebiliyor.

## Phase 1 sonrası değişiklikler

| Konu | Phase 1 kararı | Son hali | Neden |
| --- | --- | --- | --- |
| Grafik kütüphanesi | Plotly | Altair | Streamlit ile birlikte geliyor; ek bağımlılık ve sürüm yönetimi gerekmedi |
| Bandit entegrasyonu | Açık karar | Python API + geçici klasör (ADR-002) | Subprocess kullanmadan, kullanıcı dosya adını diske yazmadan tarama |
| AI sağlayıcısı | Açık karar | `auto` modu: anahtar varsa Anthropic, yoksa Ollama (ADR-003) | API anahtarı olmadan da çalışabilen, ücretsiz ve yerel seçenek ihtiyacı |
