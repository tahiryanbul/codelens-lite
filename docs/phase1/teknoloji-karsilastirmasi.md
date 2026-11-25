
# Teknoloji seçim gerekçeleri

Sahibi: Buğra · Phase 1 · Durum: taslak, ekip onayı bekliyor

Her araç için en az bir alternatif değerlendirildi. Ortak ölçütler: projenin kapsamına uygunluk
(yalnızca Python, ayrı backend yok), 4 kişilik ekibin 14 haftada öğrenip kullanabilmesi,
ücretsiz olması ve Python 3.12 ile çalışması.

## 1. Web arayüzü

|                 | Streamlit                                      | Flask + Jinja                 | FastAPI + ayrı frontend           |
| --------------- | ---------------------------------------------- | ----------------------------- | ---------------------------------- |
| Arayüz yazma   | Sadece Python                                  | HTML/CSS şablonları gerekir | Ayrı bir frontend projesi gerekir |
| Dosya yükleme  | Hazır (`st.file_uploader`)                  | Elle yazılır                | Elle yazılır                     |
| Tablo ve grafik | Hazır (`st.dataframe`, `st.plotly_chart`) | Ek kütüphane + JS           | Ek kütüphane + JS                |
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
**Bedeli:** Bandit dosya yolu ister; UC-02'nin "diske yazmadan" kuralıyla çelişki ADR-002'de çözülecek.

## 4. Analiz geçmişinin saklanması

|                                              | SQLite                         | JSON dosyası  | PostgreSQL           |
| -------------------------------------------- | ------------------------------ | -------------- | -------------------- |
| Kurulum                                      | Python'da hazır (`sqlite3`) | Hazır         | Ayrı sunucu gerekir |
| Sorgu (filtre, sıralama, karşılaştırma) | SQL ile kolay                  | Elle yazılır | SQL ile kolay        |
| Eşzamanlı yazma                            | Sınırlı                     | Zayıf         | Güçlü             |
| Cloud'da kalıcılık                        | Yok                            | Yok            | Var                  |

**Karar: SQLite.** UC-07/08'in sıralama ve karşılaştırma ihtiyacı SQL ile kolay karşılanıyor;
tek kullanıcılı bir araç için ayrı bir veritabanı sunucusu gereksiz.
**Bedeli:** Cloud'da yeniden başlatmada veri silinebilir; uyarı ve JSON export ile karşılanıyor (R-05).
Ayrıntılı karar Phase 3'te ADR-004'te.

## 5. Geliştirme ve kalite araçları

| İhtiyaç      | Seçilen       | Alternatif              | Gerekçe                                                                            |
| -------------- | -------------- | ----------------------- | ----------------------------------------------------------------------------------- |
| Lint ve format | Ruff           | Flake8 + isort + Black  | Tek araç, çok hızlı; CC ≤ 10 kuralını (C90) da kontrol ediyor                |
| Test           | PyTest         | unittest                | Daha az kod, `parametrize` ile CC örneklerini tek testte denemek kolay           |
| Kapsam         | pytest-cov     | coverage.py (doğrudan) | PyTest ile tek komutta çalışıyor, CI gate'ine kolay bağlanıyor                |
| Grafik         | Plotly         | Altair, Matplotlib      | Etkileşimli (üzerine gelince değer gösteriyor), Streamlit'te doğrudan destekli |
| CI             | GitHub Actions | GitLab CI, Jenkins      | Repo zaten GitHub'da; private repolarda da ücretsiz dakika veriyor                 |

## Açık kalan kararlar

- Bandit'in çağrılma biçimi (Python API mi, geçici klasör mü): ADR-002
- AI sağlayıcısı (Anthropic mi, OpenAI mı): ADR-003, Tuana
