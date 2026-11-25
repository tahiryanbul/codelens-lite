
Sunum notları – Requirements Review (Buğra)

Hedef süre: 4–5 dakika. Slayt yok; bu notlar sadece hazırlık için.

1. Giriş (30 sn)

"Phase 1'de fikir ve use case'ler hazırdı. Phase 2'de iki şey yaptık: her requirement'a ölçülebilir bir acceptance criteria verdik ve Non-functional Requirements'ı ISO/IEC 25010 quality factor'larına bağladık."

2. Phase 1'de düzelttiklerimiz (1 dk)
   UC-02 "diske yazmadan aç" diyor ama Bandit dosya yolu istiyor → ADR-002'de çözülecek.
   Quality score'un formülü yoktu → tanımladık.
   ZIP için compression ratio limiti, nested ZIP ve symlink reddi eklendi.
   UC-08'de fonksiyonlar sadece adla eşleşiyordu → artık dosya yolu + ad (FunctionMetric.key).
   Streamlit Cloud'da SQLite silinebilir → uyarı + JSON export.
   UC-05'e prompt injection koruması eklendi.
3. Functional Requirements (1,5 dk)

Her UC'den bir örnekle "nasıl test ederiz"i göster:

FR01: 1 MB geçer, 1 MB + 1 bayt reddedilir → boundary value.
FR04: CC = 10 vurgulanmaz, CC = 11 vurgulanır. Radon 6.0.1 ile çalıştırıp doğruladık.
FR05: Skor her zaman 0–100.
FR06: Maskelenen key/e-posta AI isteğinde yok.
FR09: Bir analiz kendisiyle karşılaştırılınca fark 0.
4. Non-functional Requirements (1 dk)

ISO/IEC 25010'dan 6 faktör: functional suitability, performance efficiency, usability, reliability, security, maintainability + portability. Her biri için bir ölçüm yöntemi var (ör. performance: 100 dosyalı ZIP ≤ 30 sn, zamanlı PyTest). E�ikler önerilen değerler; gerekçelerini söyleyebiliriz (CC ≤ 10 McCabe'in yaygın sınırı, SUS 68 ortalama).

5. Quality score (1 dk) – tahtada bir örnek

Score = 100 − min(50, 50·R_cc) − min(50, 20H + 8M + 2L) Örnek (gerçek Bandit çıktısı): 3 fonksiyon, hepsi CC ≤ 10; 1 High, 1 Medium, 2 Low → 100 − 0 − 32 = 68. Sınırı açıkça söyle: "Skor evrensel bir doğru değil, aynı kodun zaman içindeki değişimini görmek için bir tahmin."

Hocanın sorabileceği sorular
Neden 50/50? Karmaşıklık ve güvenlik eşit önemde; biri diğerini tamamen ezemesin diye.
Neden karmaşıklıkta oran, güvenlikte sayı? Büyük proje fonksiyon sayısı yüzünden cezalanmasın; ama tek bir High bulgu bile önemli.
Radon'un CC'si elle hesapla neden farklı olabilir? Radon and/or'u da karar noktası sayar. Bizim fixture'ımızda elle hesap ve Radon birebir tuttu.
CC ile test arasındaki bağ? CC, basis path için gereken minimum test sayısı.
Başka modülden soru (ör. UC-02 zip bomb): Ayşenur'un limitleri → 100 dosya, 20 MB, compression ratio.
