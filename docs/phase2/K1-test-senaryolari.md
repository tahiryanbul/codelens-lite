# K1 – Test Senaryoları (UC-01 / UC-02)

Her senaryo bir kabul kriterine (AC) bağlıdır. Sahte ZIP'ler testlerde `zipfile` ile bellekte üretilir, gerçek dosya gerekmez. Sınır değer testleri `limits.py` içindeki sabitleri kullanır.

## UC-01: Tek Python dosyası

| ID | AC | Girdi | Beklenen sonuç |
|---|---|---|---|
| T-01.1 | AC-01.1 | `ornek.py`, `ORNEK.PY` | Kabul edilir |
| T-01.2 | AC-01.1 | `a.txt`, `a.py.txt`, `ornek`, `ornek.pyc` | Reddedilir, "Yalnızca .py veya .zip yüklenebilir" |
| T-01.3 | AC-01.2 | 1 bayt, 1.048.576 bayt geçerli kod | Kabul edilir |
| T-01.4 | AC-01.2 | 1.048.577 bayt | Boyut hatası |
| T-01.5 | AC-01.3 | 0 bayt; yalnızca boşluk ve satır sonu | "Dosya boş" hatası |
| T-01.6 | AC-01.4 | Türkçe karakterli UTF-8 (ğüşıöç), UTF-8 BOM'lu | Kabul edilir, içerik bozulmaz |
| T-01.7 | AC-01.4 | cp1254 kodlu Türkçe metin | Kodlama tespit edilirse okunur, edilemezse hata; uygulama çökmez |
| T-01.8 | AC-01.4 | Rastgele bayt dizisi | Anlaşılır kodlama hatası |
| T-01.9 | AC-01.5 | `def f(:` | Sözdizimi hatası, satır numarası mesajda |
| T-01.10 | AC-01.6 | `b"x = 1\x00"` | Anlaşılır hata, çökme yok |
| T-01.11 | AC-01.7 | Çalışırsa dosya oluşturan kod (örn. `open("kanit.txt","w")`) | Dosya oluşmaz, kod çalışmamıştır |
| T-01.12 | AC-01.7 | `ingest/` kaynak kodu taranır | `exec(`, `eval(`, `__import__`, `importlib` yok |
| T-01.13 | AC-01.8 | Tüm hata durumları | Mesajda traceback yok |

## UC-02: ZIP proje

| ID | AC | Girdi | Beklenen sonuç |
|---|---|---|---|
| T-02.1 | AC-02.1 | Tam 20.971.520 bayt ZIP (içine .txt dolgu dosyası konur) | Kabul edilir |
| T-02.2 | AC-02.1 | 20.971.521 bayt | Boyut hatası, ZIP açılmadan reddedilir |
| T-02.3 | AC-02.2 | Geçerli ZIP yüklenir | Çalışma dizininde yeni dosya oluşmaz |
| T-02.4 | AC-02.3 | Girdi adları: `../evil.py`, `a/../../evil.py`, `/etc/evil.py`, `C:\evil.py`, `..\evil.py` | ZIP tamamen reddedilir, güvenlik uyarısı; geçerli dosyalar da dönmez |
| T-02.5 | AC-02.3 | Hem `ok.py` hem `../evil.py` içeren ZIP | Hepsi reddedilir |
| T-02.6 | AC-02.4 | `a.py`, `README.md`, `data.csv`, `ic.zip` | Yalnızca `a.py` döner |
| T-02.7 | AC-02.5 | 100 adet `.py` | Kabul edilir |
| T-02.8 | AC-02.5 | 101 adet `.py` | İşlem durur |
| T-02.9 | AC-02.5 | 1000 ve 1001 girdili ZIP (boş `.txt`'ler) | 1000 kabul, 1001 reddedilir |
| T-02.10 | AC-02.6 | Tek `.py` 1 MB / 1 MB + 1 bayt | 1 MB kabul, üstü reddedilir |
| T-02.11 | AC-02.6 | 100 dosya × 1 MB (tam 100 MB) | Kabul edilir (yavaş test, ayrı işaretlenir) |
| T-02.12 | AC-02.6 | Başlıkta beyan edilen boyutla gerçek boyutu uyuşmayan ZIP | Limit aşılmaz; ZIP reddedilir ya da güvenli şekilde hata verilir (Phase 3'te `zipfile` davranışına göre netleştirilecek) |
| T-02.13 | AC-02.7 | Rastgele baytlar, yarıda kesilmiş ZIP | Reddedilir, çökme yok |
| T-02.14 | AC-02.7 | Şifreli ZIP (flag biti ayarlı) | Reddedilir |
| T-02.15 | AC-02.8 | Symlink girdisi içeren ZIP | ZIP tamamen reddedilir |
| T-02.16 | AC-02.9 | Yalnızca `.txt` içeren ZIP | "Analiz edilecek Python dosyası bulunamadı" uyarısı |
| T-02.17 | AC-02.10 | 3 dosya: biri sözdizimi hatalı | Hatalı olanın `syntax_error` alanı dolu, diğer ikisi normal |
| T-02.18 | AC-02.10 | İçinde boş `.py` ve null byte'lı `.py` olan ZIP | O dosyalar işaretlenir, ZIP çökmez |
| T-02.19 | AC-02.11 | İçinde yan etki üreten kod olan ZIP | Hiçbir dosya çalışmaz |
| T-02.20 | - | `klasor/alt/ornek.py`, Türkçe karakterli dosya adı | Yol ve ad doğru korunur |

## Sahte ZIP hazırlama notları
- Path traversal: `zf.writestr("../evil.py", "x=1")` ile doğrudan yazılabilir.
- Symlink: `ZipInfo` nesnesinin `external_attr` alanına `0o120777 << 16` verilir.
- Şifreli ZIP: `ZipInfo.flag_bits` değerine `0x1` eklenir.
- Boyut sınırı testleri: ZIP_STORED ile sıkıştırmasız yazılırsa boyut kontrol edilebilir olur.

## Açık nokta
Hiç `.py` bulunamayan ZIP için davranış: boş liste döner ve arayüz uyarıyı gösterir (öneri). Sözleşmede kesinleştirilecek.