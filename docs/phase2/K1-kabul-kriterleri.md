# K1 – Kabul Kriterleri (UC-01 / UC-02)

## Limitler (tek kaynak)

Limitler kodda tek yerde tutulur (`codelens/ingest/limits.py`) ve testler bu sabitleri kullanır.

| Sabit | Değer | Bayt |
|---|---|---|
| MAX_PY_BYTES (tek .py dosyası) | 1 MB | 1.048.576 |
| MAX_ZIP_BYTES (yüklenen ZIP) | 20 MB | 20.971.520 |
| MAX_PY_FILES (ZIP içindeki .py sayısı) | 100 | - |
| MAX_ZIP_ENTRIES (ZIP içindeki tüm girdiler) | 1000 | - |
| MAX_TOTAL_UNCOMPRESSED (açılmış toplam) | 100 MB | 104.857.600 |

Gerekçe: 100 dosya × 1 MB = 100 MB olduğu için limitler tutarlıdır. 100 MB üstü, Streamlit Community Cloud'un sınırlı belleğinde (yaklaşık 1 GB) bellek tükenmesi riski taşır.

## UC-01: Tek Python dosyası yükleme

| ID | Kriter | Nasıl test edilir |
|---|---|---|
| AC-01.1 | Yalnızca `.py` uzantısı kabul edilir (büyük/küçük harf fark etmez). `a.txt`, `a.py.txt`, uzantısız dosya reddedilir. | Parametreli test: 5 farklı ad |
| AC-01.2 | Boyutu ≤ 1.048.576 bayt olan dosya kabul edilir; 1.048.577 bayt reddedilir. | Sınır değer: 0, 1, limit, limit+1 |
| AC-01.3 | 0 bayt veya yalnızca boşluk içeren dosya "dosya boş" hatasıyla reddedilir. | Test: boş ve boşluklu dosya |
| AC-01.4 | UTF-8 (BOM'lu dahil) doğrudan okunur. Başka kodlama charset-normalizer ile denenir; tespit edilemezse hata verilir. | Test: UTF-8, UTF-8-BOM, cp1254, rastgele bayt |
| AC-01.5 | `ast.parse` ile sözdizimi kontrol edilir. Hata varsa satır numarası mesajda yer alır ve analiz başlamaz. | Test: bilinen hatalı kod, satır no kontrolü |
| AC-01.6 | Null byte içeren dosya çökmeden, anlaşılır hata ile reddedilir. | Test: `b"x=1\x00"` |
| AC-01.7 | Yüklenen kod hiçbir koşulda çalıştırılmaz: `ingest/` içinde yüklenen kodu çalıştıran `exec`, `eval`, `import` kullanımı yoktur. | Kod taraması (Bandit + kaynak tarama testi) |
| AC-01.8 | Her hata kullanıcıya tek cümlelik açıklayıcı mesajla gösterilir; Python yığın izi (traceback) gösterilmez. | Test: mesaj içeriği kontrolü |

## UC-02: ZIP proje yükleme ve güvenli açma

| ID | Kriter | Nasıl test edilir |
|---|---|---|
| AC-02.1 | ZIP ≤ 20.971.520 bayt kabul edilir; üstü reddedilir. Streamlit yükleme sınırı da `maxUploadSize = 20` ile ayarlanır. | Sınır değer testi |
| AC-02.2 | ZIP diske yazılmadan bellekte açılır (`zipfile.ZipFile(BytesIO)`). | Test: `tmp_path` boş kalıyor mu |
| AC-02.3 | Girdi adında `..` bulunan, `/` veya `C:\` ile başlayan (mutlak yol) ya da `\` ile traversal yapan girdi varsa **ZIP'in tamamı** reddedilir. | Test: hazır sahte ZIP'ler |
| AC-02.4 | Yalnızca `.py` dosyaları alınır. Diğer dosyalar (iç içe ZIP dahil) açılmadan atlanır. | Test: karışık içerikli ZIP |
| AC-02.5 | `.py` dosya sayısı ≤ 100, toplam girdi sayısı ≤ 1000. Aşılırsa işlem durur. | Sınır değer: 100/101 ve 1000/1001 |
| AC-02.6 | Açılmış toplam boyut ≤ 104.857.600 bayt; her tek dosya ≤ 1 MB. Boyut, ZIP başlığındaki beyana güvenilmeden dosya **parça parça okunurken sayaçla** denetlenir. | Test: başlığı yalan söyleyen ZIP |
| AC-02.7 | Bozuk ya da şifreli ZIP reddedilir. | Test: bozuk bayt dizisi, şifreli ZIP |
| AC-02.8 | Symlink girdisi içeren ZIP, path traversal gibi tamamen reddedilir. | Test: symlink içeren ZIP |
| AC-02.9 | Hiç `.py` yoksa "Analiz edilecek Python dosyası bulunamadı" uyarısı verilir. | Test: yalnızca `.txt` içeren ZIP |
| AC-02.10 | Her `.py` için AC-01.3 – AC-01.6 uygulanır. Sözdizimi hatalı dosyalar listede işaretlenir, geçerli olanlar analize alınır. | Test: 3 dosyadan biri hatalı |
| AC-02.11 | Hiçbir dosya çalıştırılmaz (AC-01.7 ile aynı). | Aynı tarama |
| AC-02.12 | macOS'in eklediği `__MACOSX/` klasörü ve `._` ile başlayan dosyalar listeye alınmaz; yine de yol, symlink ve şifre kontrolünden geçer (BUG-01). | Test: macOS ZIP'i, `__MACOSX/../evil.py` |
| AC-02.13 | Merkezi dizini sağlam ama içeriği bozuk ZIP (CRC hatası, bozuk sıkıştırma, yalan söyleyen başlık) istisna fırlatmadan `IngestError` ile reddedilir (BUG-02). | Test: 3 bozulma türü |

## Alınan kararlar
- ZIP limiti 20 MB, açılmış toplam limiti 100 MB olarak belirlendi (ilk taslaktaki 5 MB / 20 MB değerleri revize edildi).
- Toplam girdi sayısı limiti 1000 olarak eklendi (çok sayıda boş dosya içeren ZIP'lere karşı).
- Sıkıştırma oranı için ayrı bir kontrol konmadı; boyut sayaçları ve limitler zip bomb'u zaten engelliyor.