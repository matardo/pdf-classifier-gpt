# PDF Classifier with GPT

Minimal, portfolio-ready pipeline that:
1) Reads PDFs from `data/input/`
2) Extracts the first N pages' text
3) (Optionally) calls a GPT model
4) Saves results to `data/output/results.xlsx`

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # add your API key (optional)
python app.py --pages 5 --dry-run  # no API call
```
To use the API, remove `--dry-run` and set `OPENAI_API_KEY` in `.env`.
