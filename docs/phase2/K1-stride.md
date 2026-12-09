# STRIDE Risk Tablosu – Dosya Yükleme (ingest/)

Olasılık ve etki 1 (çok düşük) – 5 (çok yüksek) arasındadır. Risk skoru = olasılık × etki.

| # | Tehdit | STRIDE | Olasılık | Etki | Skor | Önlem | Sahip |
|---|---|---|---|---|---|---|---|
| R1 | Path traversal (`../`, mutlak yol, symlink girdisi) | Tampering, Elevation of Privilege | 3 | 5 | 15 | Girdi yolları işlenmeden önce doğrulanır, ZIP tamamen reddedilir, dosyalar diske yazılmaz | K1 |
| R2 | Zip bomb (küçük ZIP, çok büyük açılmış veri) | Denial of Service | 3 | 4 | 12 | ZIP ≤ 20 MB, açılmış toplam ≤ 100 MB, tek dosya ≤ 1 MB, dosya sayısı limitleri; boyut okurken sayaçla denetlenir | K1 |
| R3 | Yüklenen kodun çalıştırılması | Elevation of Privilege | 2 | 5 | 10 | Yalnızca `ast.parse`; `exec/eval/import` yok; testle ve Bandit ile doğrulama | K1 |
| R4 | Kodlama saldırısı (null byte, geçersiz kodlama, BOM) | Tampering, Denial of Service | 3 | 2 | 6 | UTF-8 + charset-normalizer, hataları yakalama, anlaşılır mesaj | K1 |
| R5 | Aşırı iç içe kodla `ast.parse` kilitlenmesi (RecursionError, MemoryError) | Denial of Service | 2 | 3 | 6 | Boyut limiti, `RecursionError` ve `MemoryError` yakalama | K1 |
| R6 | Dosya adı ile arayüze HTML/Markdown enjeksiyonu | Tampering | 2 | 2 | 4 | Adlar `st.text` ile düz metin gösterilir, adın etrafına markdown karakteri eklenmez (ilk sürümde `st.write` ve ters tırnak kullanıldığı için uygulanmamıştı, BUG-03 ile düzeltildi) | K1 |
| R7 | Yüklenen kodun loglara yazılması | Information Disclosure | 2 | 3 | 6 | Loglarda dosya içeriği tutulmaz, yalnızca ad ve boyut | K1 |
| R8 | Şifreli/bozuk ZIP ile kaynak tüketimi | Denial of Service | 2 | 2 | 4 | Şifreli ZIP'i erken reddetme, hata yakalama | K1 |
| R9 | Bellek tükenmesi (Cloud'da sınırlı RAM, 100 MB açılmış veri bellekte tutulur) | Denial of Service | 3 | 3 | 9 | Açılmış toplam limiti 100 MB'da tutulur; ZIP içindeki dosyalar sırayla okunur, gereksizler atlanır | K1 |
| R10 | Merkezi dizini sağlam ama içeriği bozuk ZIP (CRC hatası, bozuk sıkıştırma, sahte başlık) ile işlenmemiş istisna (Phase 4'te test sırasında eklendi) | Denial of Service | 3 | 3 | 9 | Okuma sırasındaki `BadZipFile`, `zlib.error`, `EOFError` ve `NotImplementedError` yakalanıp `IngestError`'a çevrilir (BUG-02) | K1 |

Kapsam dışı: Spoofing ve Repudiation. Projede kullanıcı hesabı ve giriş sistemi yok.

Diğer modül riskleri (yanlış skor, gizli bilgi sızıntısı, prompt injection, Cloud'da veri kaybı, bağımlılık açıkları) ilgili kişiler tarafından bu tabloya eklenir.