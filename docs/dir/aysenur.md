# DIR Kaydı – Ayşenur (K1)

| Tarih | Phase | AI aracı ve sürümü | Görev | Prompt özeti | Çıktının ne kadarı kullanıldı / nasıl değiştirildi | Doğrulama yöntemi |
|---|---|---|---|---|---|---|
| 11.11.2026 | 1 | Claude | Repo kurulumu ve Git akışı | Klonlama, venv ve ilk PR adımlarını sordum | Komutları aynen uyguladım | Kendi makinemde çalıştırıp denedim |
| 17.11.2026 | 2 | Claude | UC-01/02 kabul kriterleri, STRIDE tablosu ve arayüz taslağı | ZIP limitini 20 MB yapmak istedim, makul bir açılmış boyut limiti ve Phase 2 belgelerinin taslağını istedim | Taslak tabloları temel aldım, ZIP limitini 20 MB olarak belirledim, açılmış toplam limiti (100 MB) belirledim | Limitleri UC metniyle ve Streamlit Cloud belleğiyle karşılaştırdım |
| 18.11.2026 | 2 | Claude | UC-01/02 test senaryoları | ingest modülü için test senaryolarını istedim | Senaryo listesi kabul kriterlerine bağlı olarak eklendi, Phase 3'te kodlama sırasında güncellenecek | Senaryo numaralarını kabul kriterleriyle eşleştirdim |
| 18.11.2026 | 2 | Claude | ingest/ iskeleti ve ilk testler | ingest modülü için limitler, hata sınıfları, fonksiyon taslağı ve ilk testleri istedim | Dosya taslakları eklendi, pyproject.toml'a pytest ayarı yazıldı | pytest ve ruff check çalıştırıldı, hatasız geçti |
| 18.11.2026 | 3 | Claude | ADR-001 mimari seçimi | ADR-001 için seçenekleri, karar ve sonuçları istedim | Taslak ADR eklendi; seçilen mimari (A) proje planıyla aynı | Kararı proje kapsamı ve phase planıyla karşılaştırdım |