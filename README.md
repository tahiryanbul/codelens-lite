# codelens-lite
A web-based Python code quality analysis tool.

## Nasıl çalıştırılır

Gereksinim: Python 3.12

```bash
git clone https://github.com/tahiryanbul/codelens-lite
cd codelens-lite
python3.12 -m venv .venv          # Windows: py -3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pre-commit install
python -m streamlit run codelens/app.py
```

## Nasıl test edilir

```bash
ruff check .
pytest
```
