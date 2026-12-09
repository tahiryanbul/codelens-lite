# K1 – Hata Kayıtları (Phase 4)

Her hata GitHub'da `bug` etiketli bir Issue olarak açılır. Bu dosya Issue metinlerinin ve özet tablonun kaynağıdır.

## Özet tablo

| ID | Başlık | Önem | Bulan | Düzelten | İlgili test | Durum |
|---|---|---|---|---|---|---|
| BUG-01 | macOS'te oluşturulan ZIP'lerdeki `__MACOSX/._*.py` dosyaları sorunlu dosya olarak listeleniyor | medium | K1 (kötü niyetli ZIP seti hazırlanırken) | K1 | `test_macos_resource_fork_files_are_ignored` ve 2 test daha | Kapatıldı (düzeltme PR ile) |
| BUG-02 | Bozuk içerikli ZIP (CRC hatası, bozuk sıkıştırma, sahte başlık) kullanıcıya hata yerine istisna (traceback) olarak yansıyor | high | K1 (white-box inceleme) | K1 | `test_corrupt_member_data_is_rejected_with_friendly_error` ve 2 test daha | Kapatıldı (düzeltme PR ile) |

Toplam: 2 hata, 2 kapatıldı, 0 açık.

---

## BUG-01 Issue metni

**Başlık:** BUG-01: macOS ZIP'lerindeki `__MACOSX/._*.py` dosyaları geçersiz dosya olarak listeleniyor

**Etiketler:** `bug`, `severity:medium`, `UC-02`, `K1`

**Açıklama:**

macOS Finder ile "Sıkıştır" denilerek oluşturulan ZIP arşivleri, her dosya için `__MACOSX/<yol>/._<ad>.py` adlı ikili bir kaynak çatalı (resource fork) dosyası da içerir. Bu dosyalar `.py` uzantılı olduğu için UC-02 akışında Python dosyası sayılıyor.

**Adım adım tekrar:**
1. macOS'te içinde `a.py` bulunan bir klasörü Finder ile sıkıştır.
2. ZIP'i CodeLens Lite'a yükle.

**Beklenen:** Yalnızca `a.py` listelenir.

**Gerçekleşen:** `a.py` geçerli, `__MACOSX/._a.py` ise "Dosya null byte (\x00) içeriyor." uyarısıyla sorunlu dosya olarak listelenir. Her dosya için ekranda bir uyarı daha çıkar, kullanıcı yanlış bir hata olduğunu düşünür.

**Önem:** medium (veri kaybı yok, ama macOS kullanıcılarının her ZIP yüklemesinde yanıltıcı uyarı görmesine yol açıyor)

**Bulan:** K1

**Düzelten:** K1

**Düzeltme:** `_is_python_entry` fonksiyonu `__MACOSX` klasöründeki ve adı `._` ile başlayan girdileri atlıyor. Atlanan girdiler yine de yol, symlink ve şifre kontrolünden geçiyor, yani güvenlik kontrolü zayıflamıyor.

**İlgili testler:** `tests/ingest/test_malicious_zips.py`
- `test_macos_resource_fork_files_are_ignored`
- `test_apple_double_file_outside_macosx_folder_is_ignored`
- `test_ignored_macosx_entries_are_still_checked_for_traversal`

---

## BUG-02 Issue metni

**Başlık:** BUG-02: Bozuk ZIP içeriği `zipfile.BadZipFile` olarak yakalanmadan uygulamaya sızıyor

**Etiketler:** `bug`, `severity:high`, `UC-02`, `K1`

**Açıklama:**

`_open_zip` yalnızca ZIP'in açılışındaki hataları (`BadZipFile`) yakalıyor. Merkezi dizini sağlam ama içindeki veri bozuk bir ZIP, `_read_member` içinde okunurken `zipfile.BadZipFile: Bad CRC-32` istisnası fırlatıyor. Bu istisna `IngestError` olmadığı için `app.py` tarafından yakalanmıyor ve kullanıcı hata mesajı yerine Streamlit istisna ekranı (traceback) görüyor. AC-02.7 ("Bozuk ya da şifreli ZIP reddedilir") ve AC-01.8 ("Python yığın izi gösterilmez") ihlal ediliyor.

**Adım adım tekrar:**
1. İçinde `.py` dosyası olan bir ZIP oluştur.
2. Dosyanın sıkıştırılmış verisindeki bir baytı değiştir (ya da merkezi dizindeki boyut alanını değiştir).
3. ZIP'i yükle.

**Beklenen:** "ZIP içindeki bir dosya bozuk olduğu için ZIP reddedildi." mesajı.

**Gerçekleşen:** `zipfile.BadZipFile: Bad CRC-32 for file 'a.py'` istisnası; uygulama traceback gösteriyor.

Aynı davranış üç farklı bozulma türünde doğrulandı: bozuk sıkıştırılmış veri, CRC uyuşmazlığı, merkezi dizinde yalan söyleyen boyut.

**Önem:** high (hizmet kullanılabilirliğini bozar; kötü niyetli kişi ZIP ile uygulamayı hata ekranına düşürebilir)

**Bulan:** K1

**Düzelten:** K1

**Düzeltme:** `_read_member` içindeki okuma, `BadZipFile`, `zlib.error`, `EOFError` ve `NotImplementedError` istisnalarını yakalayıp `IngestError`'a çeviriyor.

**İlgili testler:** `tests/ingest/test_malicious_zips.py`
- `test_corrupt_member_data_is_rejected_with_friendly_error` (3 bozulma türü)
- `test_header_lying_about_size_is_rejected_not_crashed`

---

## Rapor için hata özeti (modül bazında)

| | K1 (ingest/) |
|---|---|
| Bulunan hata | 2 |
| Kapatılan | 2 |
| Açık kalan | 0 |
