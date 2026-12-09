# K3 – Kullanıcı Testi Kiti (SUS)

- **Sorumlu:** K3 – Tuana Sinem Dayanç (test planı, bölüm 5)
- **Katılımcı:** 5–8 sınıf arkadaşı (ekip üyeleri hariç)
- **Süre:** Katılımcı başı ~15 dakika
- **Ortam:** Ollama kurulu demo bilgisayarı, `main`'in birleştirilmiş son hali
- **Geçme kriteri (test planı, bölüm 6):** Görevlerin en az %80'i yardımsız tamamlanır; ortalama SUS puanı en az 68.

## 1. Hazırlık (test gününden önce)

1. Repo klasöründe örnek dosyaları üret:
   ```
   python docs/phase4/K3-kullanici-testi/make_user_test_files.py
   ```
   Masaüstünde `kullanici_testi` klasörü oluşur: `not_hesapla.py`, `ogrenci_projesi.zip`, `supheli.zip`.
2. Ollama'yı bir kez çalıştır (model belleğe yüklensin): `ollama run qwen2.5-coder:3b`, sonra çık.
3. Uygulamayı başlat: `python -m streamlit run codelens/app.py`
4. Sonuç tablosunu aç: "CodeLens Lite Kullanıcı Testi Sonuçları" (Claude Sheets, https://claude.ai/artifact/CEncb14ELwQM3ucVFn8Wcw). Her katılımcı için `Görevler`, `SUS` ve `Yorumlar` sayfalarında bir satır doldurulur; `Özet` sayfası SUS puanlarını ve görev başarı oranlarını kendisi hesaplar. Sonunda `.xlsx` olarak indirilip bu klasöre eklenir.

**Not:** Yalnızca `main`'e birleşmiş modüllerin görevleri yapılır. Henüz birleşmemiş bir modülün görevi "uygulanmadı" olarak işaretlenir ve başarı oranına katılmaz.

## 2. Katılımcıya okunacak giriş (yaklaşık 1 dk)

> Merhaba, katıldığın için teşekkürler. Biz bir Python kod kalite aracı geliştirdik ve ne kadar kolay kullanıldığını görmek istiyoruz. Test edilen sen değilsin, uygulama. Takıldığın bir yer olursa bu bizim hatamız. Senden birkaç küçük görev yapmanı isteyeceğim. Yaparken aklından geçenleri sesli söylersen çok yardımcı olur. Ben yardım etmeyeceğim, sadece not alacağım. Sonunda 10 soruluk kısa bir anket var. Hiçbir kişisel bilgin kaydedilmeyecek, sadece "P1, P2" gibi numaralar kullanacağız.

## 3. Görevler

Her görev için not alınır: **Başarılı (yardımsız)** / **Yardımla** / **Başarısız**, süre (yaklaşık) ve katılımcının takıldığı yer.

| # | Use case | Görev (katılımcıya okunur) | Başarı ölçütü |
|---|---|---|---|
| G1 | UC-01 | "Masaüstündeki `kullanici_testi` klasöründen `not_hesapla.py` dosyasını uygulamaya yükle. Kaç satır olduğunu söyle." | Dosya yüklenir, satır sayısını ekrandan okur |
| G2 | UC-02 | "Şimdi `ogrenci_projesi.zip` dosyasını yükle. Hangi dosyada sorun var, neden?" | `eski_deneme.py` dosyasını ve sözdizimi hatasını gösterir |
| G3 | UC-02 | "`supheli.zip` dosyasını yükle. Ne oldu, sence neden?" | Güvenlik uyarısını görür ve dosyanın reddedildiğini söyler |
| G4 | UC-03 | "`not_hesapla.py` için karmaşıklık raporunu aç. En karmaşık fonksiyon hangisi?" | `harf_notu` fonksiyonunu bulur (CC 11, vurgulu) |
| G5 | UC-04 | "Kodun kalite skoru kaç? Güvenlik sorunu var mı?" | Skoru ve gizli şifre bulgusunu söyler |
| G6 | UC-05 | "`harf_notu` fonksiyonu için yapay zekâdan sadeleştirme önerisi al." | Fonksiyonu seçer ve "Öneri al"a basar |
| G7 | UC-05 | "AI'a gönderilmeden önce koddaki bir şey gizlendi. Ne gizlendi ve kaç tane?" | "1 gizli bilgi maskelendi" mesajını ve `***MASKED***` değerini bulur |
| G8 | UC-06 | "Öneri karmaşıklığı azalttı mı? Ne kadar?" | Orijinal ve öneri CC'sini ve farkı okur |
| G9 | UC-07 | "Bu analizi 'ilk deneme' etiketiyle kaydet ve geçmişte bul." | Kayıt yapılır, geçmiş listesinde görünür |
| G10 | UC-08 | "İki kaydı karşılaştır. Hangi fonksiyon değişti?" | Karşılaştırma tablosunu okur |

G9–G10 için önce aynı dosya iki kez (biri değiştirilmiş) kaydedilmiş olmalıdır; hazırlıkta yapılır.

## 4. SUS anketi

Her ifade için 1 (Kesinlikle katılmıyorum) – 5 (Kesinlikle katılıyorum) arasında puan verilir. Ölçek: Brooke, J. (1996). *SUS: A "quick and dirty" usability scale.* (Türkçe ifadeler ekip tarafından çevrilmiştir.)

| # | İfade |
|---|---|
| S1 | Bu uygulamayı sık sık kullanmak isteyeceğimi düşünüyorum. |
| S2 | Uygulamayı gereksiz yere karmaşık buldum. |
| S3 | Uygulamanın kullanımının kolay olduğunu düşündüm. |
| S4 | Bu uygulamayı kullanabilmek için teknik birinin yardımına ihtiyaç duyacağımı düşünüyorum. |
| S5 | Uygulamadaki farklı işlevlerin iyi bütünleştirildiğini düşündüm. |
| S6 | Uygulamada çok fazla tutarsızlık olduğunu düşündüm. |
| S7 | Çoğu insanın bu uygulamayı çok hızlı öğreneceğini düşünüyorum. |
| S8 | Uygulamayı kullanmayı çok zahmetli buldum. |
| S9 | Uygulamayı kullanırken kendimden emin hissettim. |
| S10 | Uygulamayı kullanmaya başlamadan önce çok şey öğrenmem gerekti. |

**Puanlama:** Tek numaralı ifadeler (olumlu): puan − 1. Çift numaralı ifadeler (olumsuz): 5 − puan. Toplam × 2,5 = 0–100 arası SUS puanı. Ortalama değer 68 kabul edilir; üstü ortalamanın üzerinde kullanılabilirlik demektir. Hesap sonuç tablosunda otomatik yapılır.

## 5. Kapanış soruları (açık uçlu, 2 dk)

1. En çok neyi beğendin?
2. En çok nerede zorlandın?
3. Bir şeyi değiştirebilsen ne olurdu?

## 6. Sonuçların raporlanması

- Her başarısız veya yardımla tamamlanan görev için nedeni yazılır; kullanılabilirlik hatası ise GitHub Issue açılır (`bug` veya `usability` etiketi).
- Rapora (Bölüm 5) şunlar girer: katılımcı sayısı, görev başarı oranları, ortalama SUS ve aralığı, en sık 3 sorun ve yapılan düzeltmeler.
- Kişisel bilgi tutulmaz; katılımcılar P1, P2, ... diye numaralanır (ekip rolleri K1–K4 ile karışmasın diye).
