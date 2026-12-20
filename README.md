# CodeLens Lite

Python kodunun kalite ve güvenlik açısından statik analizini yapan web uygulaması.

## Özellikler

- Tek Python dosyası ve ZIP proje yükleme, dosya doğrulama (UC-01/02).
- Radon ile McCabe karmaşıklığı, Bandit ile güvenlik bulguları ve kalite skoru (UC-03/04).
- AI ile fonksiyon sadeleştirme önerisi ve karmaşıklık karşılaştırması (UC-05/06).
- SQLite ile analiz geçmişi ve sürüm karşılaştırması (UC-07/08).

## Yerel kurulum

Gereksinim: Python 3.12. Depoyu klonladıktan sonra proje klasöründe işletim sisteminize uygun komutları çalıştırın.

```bash
git clone https://github.com/tahiryanbul/codelens-lite
cd codelens-lite
```

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m streamlit run codelens/app.py
```

### macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m streamlit run codelens/app.py
```

Uygulama terminalde belirtilen yerel Streamlit adresinden açılır.

## AI önerileri (isteğe bağlı)

Dosya yükleme ve statik analiz için AI sağlayıcısı gerekmez.
Öneri özelliği Anthropic, Gemini veya Ollama ile kullanılabilir.

### Gemini ile kullanım

Google AI Studio üzerinden API anahtarı oluşturun.
Ücretsiz kullanım için Free Tier durumunu ve güncel limitleri kontrol edin.

Streamlit secrets örneği:

```toml
AI_PROVIDER = "gemini"
GEMINI_API_KEY = "<your-api-key>"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```

Gemini kullanıldığında seçilen fonksiyon harici API'ye gönderilir.
Kullanıcı onayı zorunludur. Maskeleme tüm hassas bilgilerin
temizlenmesini garanti etmez. Gizli veya kişisel veri içeren kodları göndermeyin.

- [Gemini API kullanım koşulları](https://ai.google.dev/gemini-api/terms)
- [Gemini API fiyatlandırması](https://ai.google.dev/gemini-api/docs/pricing)

### Ollama ile yerel kullanım

Ollama uygulamasını başlatın ve modelin indirildiğinden emin olun:

```bash
ollama pull qwen2.5-coder:3b
```

### Sağlayıcı ayarları

Ayarlar ortam değişkeni veya Streamlit secrets üzerinden okunur:

- `AI_PROVIDER`: `auto` (varsayılan), `anthropic`, `gemini` veya `ollama`.
- `ANTHROPIC_API_KEY`: Anthropic API anahtarı.
- `GEMINI_API_KEY`: Gemini API anahtarı.
- `GEMINI_MODEL`: varsayılan `gemini-3.5-flash-lite`.
- `OLLAMA_URL`: varsayılan `http://localhost:11434`.
- `OLLAMA_MODEL`: varsayılan `qwen2.5-coder:3b`.

Otomatik seçimde önce Ollama tercih edilir. Ollama kullanılamıyorsa Anthropic API anahtarı kontrol edilir.
Gemini otomatik olarak seçilmez; yalnızca `AI_PROVIDER="gemini"` açıkça ayarlandığında kullanılır.
Belirli bir sağlayıcı için AI_PROVIDER ayarını açıkça tanımlayın.
İstek başarısız olduğunda başka bir sağlayıcıya otomatik geçiş yapılmaz.

API anahtarlarını kaynak koda veya Git deposuna eklemeyin.
AI önerileri otomatik uygulanmaz veya çalıştırılmaz.

## Test ve kalite kontrolü

Sanal ortam aktifken proje kökünde çalıştırın:

```bash
python -m pytest -q --cov=codelens --cov-branch --cov-report=term-missing
ruff check .
ruff format --check .
```

K1'in yükleme testlerini ayrı çalıştırmak için:

```bash
python -m pytest tests/ingest -q
```

## Proje belgeleri

Kabul kriterleri, tasarım kararları, test raporları ve ekip DİR kayıtları [docs/](docs/) klasöründe yer alır.
