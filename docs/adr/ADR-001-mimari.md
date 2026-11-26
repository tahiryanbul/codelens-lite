# ADR-001: Mimari seçimi

- Durum: Önerildi
- Tarih: 18.11.2026
- Karar sahibi: K1 (review: K2)

## Bağlam
CodeLens Lite, kullanıcının yüklediği Python kodunu çalıştırmadan analiz eden web tabanlı bir araçtır. Proje 4 kişilik ekiple 14 haftada tamamlanacak ve Streamlit Community Cloud'da yayınlanacak. Kapsam belgesine göre ayrı backend ve REST API kapsam dışıdır; yüklenen kod bellekte işlenir. Mimari, her kişinin kendi modülünü paralel geliştirebileceği ve birim testle doğrulayabileceği yapıda olmalıdır.

## Seçenekler

| Seçenek | Artıları | Eksileri |
|---|---|---|
| A. Tek Streamlit uygulaması, katmanlı modüller | Tek süreç, tek deployment; Streamlit Cloud'a doğrudan yayınlanır; öğrenme eğrisi düşük; arayüz ve analiz aynı dilde | Streamlit'in yeniden çalışma modeli durum yönetimini zorlaştırır; ileride ayrı istemci eklemek zor |
| B. FastAPI backend + Streamlit frontend | Arayüz ve iş mantığı net ayrılır; API ayrı test edilir | Kapsam dışı olan REST API gerekir; iki servis deploy etmek Cloud'da zor; küçük ekip için fazla iş yükü |
| C. Flask + Jinja | Arayüz üzerinde tam kontrol; olgun ekosistem | Grafik ve tablo için ekstra frontend işi; Streamlit Cloud kullanılamaz, ayrı hosting gerekir |

## Karar
**A seçildi.** Kod, `codelens/` altında katmanlı modüllere ayrılır: `ingest/`, `analysis/`, `report/`, `ai/`, `history/`. `app.py` yalnızca arayüzü kurar ve modül fonksiyonlarını çağırır. İş mantığı (ör. `load_sources`) Streamlit'e bağımlı olmaz.

## Sonuçlar
- Her modül Streamlit olmadan test edilebilir; modüller arası sözleşme `models.py` ve fonksiyon imzalarıdır.
- Ekran durumu `st.session_state` ile tutulur.
- Tek bir servis deploy edilir, kurulum ve CI sade kalır.
- SQLite dosyası Cloud'da yeniden başlatmada silinebilir; bu risk ADR-004'te ele alınacak.
- Ölçeklenme sınırlıdır (tek süreç, sınırlı bellek); bu nedenle yükleme limitleri sıkı tutulur (bkz. STRIDE R2, R9).