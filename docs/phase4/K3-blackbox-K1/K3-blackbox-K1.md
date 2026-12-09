# K3 → K1 Black-box Test Kaydı (UC-01 / UC-02)

- **Test eden:** K3 – Tuana Sinem Dayanç
- **Test edilen:** K1 – `ingest/` ve yükleme arayüzü (Ayşenur)
- **Yöntem:** Black-box. `ingest/` kodu okunmadan, uygulama arayüzünden dosya yüklenerek test edildi. Beklenen sonuçlar yalnızca `docs/phase2/K1-kabul-kriterleri.md` belgesinden alındı. Teknikler: denklik sınıfları, sınır değer analizi, hata tahmini (kötü niyetli girdiler).
- **Test dosyaları:** `make_bb_k1_files.py` ile üretildi (tekrarlanabilir).
- **Sürüm:** PR #25'in güncel hali (yerel `pr25` dalı, commit `13856cd`), bzip2/lzma düzeltmesi dahil
- **Tarih:** 09.12.2026

Her senaryoda ayrıca **AC-01.8** kontrol edilir: hata mesajı tek cümle ve anlaşılır, ekranda Python traceback'i yok.

## UC-01: Tek Python dosyası

| ID | Dosya | Teknik | Kriter | Beklenen | Gerçekleşen | Sonuç |
|---|---|---|---|---|---|---|
| BB-K1-01 | `01_gecerli.py` | Geçerli denklik sınıfı | AC-01.1, AC-01.5 | Kabul edilir, dosya adı ve satır sayısı (2) gösterilir | Yeşil: 1 geçerli dosya, 2 satır | Geçti |
| BB-K1-02 | `02_bos.py` (0 bayt) | Sınır değer (alt sınır) | AC-01.3 | "Dosya boş" hatası, analiz başlamaz | "Yüklenen dosya boş." | Geçti |
| BB-K1-03 | `03_sadece_bosluk.py` | Geçersiz denklik sınıfı | AC-01.3 | "Dosya boş" hatası | "Yüklenen dosya boş." | Geçti |
| BB-K1-04 | `04_tam_1MB.py` (1.048.576 bayt) | Sınır değer (limit) | AC-01.2 | Kabul edilir | Yeşil: kabul edildi | Geçti |
| BB-K1-05 | `05_1MB_arti_1bayt.py` (1.048.577 bayt) | Sınır değer (limit + 1) | AC-01.2 | Boyut sınırını belirten hata ile reddedilir | "Dosya boyutu en fazla 1 MB olabilir." | Geçti |
| BB-K1-06 | `06_yanlis_uzanti.py.txt` | Geçersiz denklik sınıfı | AC-01.1 | Seçilemez veya "yalnızca .py veya .zip" hatasıyla reddedilir | Dosya seçme penceresinde görünmüyor (yalnızca .py/.zip listeleniyor); yüklenemedi | Geçti |
| BB-K1-07 | `07_BUYUK_HARF.PY` | Geçerli denklik sınıfı | AC-01.1 | Kabul edilir (büyük/küçük harf fark etmez) | Yeşil: kabul edildi | Geçti |
| BB-K1-08 | `08_sozdizimi_hatali.py` | Geçersiz denklik sınıfı | AC-01.5 | Sözdizimi hatası satır numarasıyla (satır 1) gösterilir, analiz başlamaz | "Satır 1: invalid syntax" (bkz. G-01) | Geçti |
| BB-K1-09 | `09_turkce_cp1254.py` | Geçerli denklik sınıfı (UTF-8 dışı) | AC-01.4 | Kodlama tespit edilip okunur, kabul edilir | Yeşil: kabul edildi | Geçti |
| BB-K1-10 | `10_null_byte.py` | Hata tahmini | AC-01.6 | Çökmeden, anlaşılır hata ile reddedilir | "Dosya null byte (\x00) içeriyor." | Geçti |

## UC-02: ZIP proje

| ID | Dosya | Teknik | Kriter | Beklenen | Gerçekleşen | Sonuç |
|---|---|---|---|---|---|---|
| BB-K1-11 | `11_karisik_biri_hatali.zip` | Karışık içerik | AC-02.4, AC-02.10 | `a.py` ve `b.py` geçerli listelenir; `c.py` sözdizimi hatasıyla işaretlenir; `notlar.txt` atlanır | "2 geçerli dosya yüklendi (toplam 3 satır)"; sarı uyarı: `proje/c.py → Satır 1: invalid syntax`; .txt listelenmedi | Geçti |
| BB-K1-12 | `12_path_traversal.zip` (`../kotu.py`) | Hata tahmini (güvenlik) | AC-02.3 | ZIP'in tamamı reddedilir, güvenlik uyarısı; geçerli `a.py` bile alınmaz | "Güvenlik uyarısı: ZIP içinde dizin dışına çıkan ya da mutlak bir yol var. Dosya reddedildi." | Geçti |
| BB-K1-13 | `13_mutlak_yol.zip` (`/etc/kotu.py`) | Hata tahmini (güvenlik) | AC-02.3 | ZIP'in tamamı reddedilir | 12 ile aynı güvenlik uyarısı | Geçti |
| BB-K1-14 | `14_windows_yolu.zip` (`C:\Windows\kotu.py`) | Hata tahmini (güvenlik) | AC-02.3 | ZIP'in tamamı reddedilir | 12 ile aynı güvenlik uyarısı | Geçti |
| BB-K1-15 | `15_py_yok.zip` | Geçersiz denklik sınıfı | AC-02.9 | "Analiz edilecek Python dosyası bulunamadı" uyarısı | Sarı: "Analiz edilecek Python dosyası bulunamadı" | Geçti |
| BB-K1-16 | `16_bozuk_rastgele.zip` | Geçersiz denklik sınıfı | AC-02.7 | Bozuk ZIP olarak reddedilir | "ZIP dosyası bozuk ya da açılamıyor." | Geçti |
| BB-K1-17 | `17_bozuk_icerik.zip` (deflate, verisi bozuk) | Hata tahmini | AC-02.7, AC-02.13 | Anlaşılır hata ile reddedilir, traceback yok | "ZIP içindeki bir dosya bozuk olduğu için ZIP reddedildi." | Geçti |
| BB-K1-18 | `18_101_py.zip` | Sınır değer (limit + 1) | AC-02.5 | İşlem durur, dosya sayısı sınırı mesajı | "ZIP en fazla 100 adet .py dosyası içerebilir." | Geçti |
| BB-K1-19 | `19_100_py.zip` | Sınır değer (limit) | AC-02.5 | Kabul edilir, 100 geçerli dosya | Yeşil: kabul edildi | Geçti |
| BB-K1-20 | `20_icindeki_py_1MB_ustu.zip` (2 MB açılan, ~2 KB sıkıştırılmış) | Hata tahmini (zip bomb benzeri) | AC-02.6 | Reddedilir, tek dosya boyut sınırı | "ZIP içindeki her .py dosyası en fazla 1 MB olabilir." | Geçti |
| BB-K1-21 | `21_macos.zip` (`__MACOSX/._a.py`) | Gerçek dünya girdisi | AC-02.12 | Yalnızca `proje/a.py` listelenir, sorunlu dosya uyarısı yok | "1 geçerli dosya yüklendi (toplam 2 satır)"; yalnızca `proje/a.py` listelendi | Geçti |
| BB-K1-22 | `22_bzip2_bozuk.zip` | Hata tahmini (PR #25 review regresyonu) | AC-02.7, AC-02.13 | Anlaşılır hata ile reddedilir, traceback yok | "ZIP içindeki bir dosya bozuk olduğu için ZIP reddedildi." | Geçti |
| BB-K1-23 | `23_20MB_ustu.zip` (~20,0 MB + 1 KB) | Sınır değer (limit üstü) | AC-02.1 | Yükleme reddedilir (Streamlit sınırı veya uygulama mesajı) | Streamlit: "File must be 20MB or smaller"; yüklenemedi | Geçti |

## Test edilemeyenler

- **Şifreli ZIP (AC-02.7):** Python'un standart kütüphanesi şifreli ZIP oluşturamıyor. 7-Zip veya WinRAR ile parola verilmiş bir ZIP elle üretilip denenebilir.
- **Symlink içeren ZIP (AC-02.8):** Windows'ta symlink içeren ZIP oluşturmak yönetici izni gerektiriyor; K1'in kendi güvenlik testlerinde (`test_malicious_zips.py`) kapsandığı için tekrarlanmadı.

## Özet

| | Sayı |
|---|---|
| Çalıştırılan senaryo | 23 |
| Geçti | 23 |
| Kaldı (hata) | 0 |
| Gözlem (hata değil) | 1 (G-01) |
| Açılan Issue | 0 (G-01 için öneri PR'a yorum olarak iletildi) |

Hiçbir senaryoda Python traceback'i görülmedi (AC-01.8). Tüm reddetmeler doğru nedenle ve Türkçe, tek cümlelik mesajla yapıldı.

## Bulgular

**G-01 (gözlem, düşük önem):** Sözdizimi hatası mesajında Python'un İngilizce metni olduğu gibi gösteriliyor ("Satır 1: invalid syntax"). Satır numarası verildiği için AC-01.5 karşılanıyor; ancak diğer tüm mesajlar Türkçe olduğundan tutarlılık için "Sözdizimi hatası (satır 1): invalid syntax" gibi Türkçe bir giriş önerildi.

**Regresyon:** BB-K1-22, K3'ün PR #25 incelemesinde bulduğu bzip2/lzma açığının düzeltmesini arayüzden doğruladı. BB-K1-21 ve BB-K1-17, K1'in Phase 4'te kapattığı BUG-01 ve BUG-02'nin düzeltmelerini doğruladı.

**Sonuç:** UC-01 ve UC-02, kabul kriterlerinde tanımlanan davranışları black-box olarak eksiksiz karşılıyor. Kapsanmayan iki kriter (şifreli ZIP, symlink) yukarıda gerekçesiyle belirtildi.
