# K1 – Hata Kayıtları (Phase 4)

Her hata GitHub'da `bug` etiketli ayrı bir Issue olarak açılır (başlıklar ekibin düzenine uygun olarak İngilizce, `[BUG][UC-02] ...`). Ayrıntılı tekrar adımları, beklenen/gerçekleşen davranış ve düzeltme Issue'larda yer alır.

## Özet tablo

| ID | Issue | Başlık | Önem | Bulan | Düzelten | İlgili testler | Durum |
|---|---|---|---|---|---|---|---|
| BUG-01 | #23 | macOS ZIP'lerindeki `__MACOSX/._*.py` dosyaları geçersiz dosya olarak listeleniyor | medium | K1 (kötü niyetli ZIP seti hazırlanırken) | K1 | `test_macos_resource_fork_files_are_ignored` ve 2 test daha | Kapatıldı |
| BUG-02 | #24 | Bozuk ZIP içeriği `zipfile.BadZipFile` olarak yakalanmadan uygulamaya sızıyor (traceback) | high | K1 (white-box inceleme) | K1 | `test_corrupt_member_data_is_rejected_with_friendly_error` ve 2 test daha | Kapatıldı |
| BUG-03 | #26 | Dosya adı arayüzde Markdown olarak yorumlanıyor | low | K1 (STRIDE R6 önleminin kod incelemesi) | K1 | `tests/test_app_helpers.py` (3 test) | Kapatıldı |
| BUG-04 | [#29](https://github.com/tahiryanbul/codelens-lite/issues/29) | Aynı yola sahip iki ZIP girdisi kabul ediliyor (UC-02) | medium | K2 (Buğra) | K1 | `test_duplicate_python_paths_are_rejected_before_reading` ve `test_same_python_basename_in_different_directories_is_accepted` | Kapatıldı ([PR #42](https://github.com/tahiryanbul/codelens-lite/pull/42)) |

## Hata özeti (rapor için)

| | K1 (ingest/ ve yükleme arayüzü) |
|---|---|
| Bulunan hata | 4 |
| Kapatılan | 4 |
| Açık kalan | 0 |

## Kısa açıklamalar

**BUG-01.** macOS Finder'ın oluşturduğu ZIP'ler her dosya için `__MACOSX/<yol>/._<ad>.py` adlı ikili bir kaynak çatalı dosyası içerir. Bu dosyalar `.py` uzantılı olduğu için "null byte içeriyor" uyarısıyla sorunlu dosya olarak listeleniyordu. `_is_python_entry` artık bu girdileri atlıyor. Atlanan girdiler yine yol, symlink ve şifre kontrolünden geçiyor.

**BUG-02.** Merkezi dizini sağlam ama içeriği bozuk bir ZIP, okunurken `zipfile.BadZipFile: Bad CRC-32` istisnası fırlatıyor ve bu istisna `IngestError` olmadığı için kullanıcı hata mesajı yerine traceback görüyordu (AC-02.7 ve AC-01.8 ihlali). `_read_member` artık bu istisnaları yakalayıp `IngestError`'a çeviriyor. Üç bozulma türünde doğrulandı: bozuk sıkıştırılmış veri, CRC uyuşmazlığı, yalan söyleyen boyut alanı.

**BUG-03.** STRIDE R6 için "adlar düz metin gösterilir" önlemi yazılmıştı, ancak `app.py` dosya adlarını ters tırnak içinde `st.write` ile gösteriyordu. ZIP içindeki ``a`[Buraya tıkla](https://...)`.py`` gibi bir ad ters tırnağı kapatıp tıklanabilir bir bağlantı oluşturabiliyordu. Etki düşük (kullanıcı kendi yüklediği ZIP'te görür) ama önlem kağıt üzerinde kalmıştı. Adlar artık `st.text` ile düz metin gösteriliyor ve ters tırnak eklenmiyor.

## Çıkarılan ders
Üç hatanın ikisi (BUG-02, BUG-03) tasarım aşamasında listelenen risklerin (R8 "bozuk ZIP", R6 "ad enjeksiyonu") **uygulamada eksik kalmış** halleriydi. Risk tablosu önlemi yazmak yetmiyor, önlemin kodda gerçekten var olduğu testle doğrulanmalı. BUG-01 ise tasarımda hiç düşünülmeyen, gerçek dünyadaki bir kullanım biçiminden (macOS ZIP'i) geldi.

## Final güncellemesi

Issue #29, aynı normalize yola sahip Python girdilerinin arşiv okunmadan önce reddedilmesiyle giderildi. Farklı klasörlerde aynı dosya adına izin verilir. PR #42 birleşti ve Issue #29 kapandı.
