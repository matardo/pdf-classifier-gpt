# PDF Classifier with GPT (OpenRouter/OpenAI)

“Lightweight pipeline to classify and summarize PDFs with GPT (via OpenRouter/OpenAI), exporting results to Excel.”

Minimal, portfolio-ready pipeline that:
1) Reads PDFs from data/input/
2) Extracts the first N pages text
3) Sends a structured prompt to a chat model (OpenRouter or OpenAI)
4) Writes data/output/results.xlsx (title_guess, summary, keywords, category, confidence)

---

## Features
- Works with **OpenRouter free models** (e.g. DeepSeek / Grok / GLM) or **OpenAI**.
- Deterministic-ish prompt + JSON schema parsing.
- dry-run mode (no API calls) for quick testing.
- Simple, clean codebase (PyPDF2, pandas).

---

## Setup

1) Clone / unzip

unzip the repo or clone it
cd pdf-classifier-gpt

2) Create venv & install

Windows (cmd):

python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt

macOS/Linux:

bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

3) Configure .env

Option A — OpenRouter (recommended, supports free models)

OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=deepseek/deepseek-chat-v3.1:free
HTTP_REFERER=http://localhost
X_TITLE=PDF-Classifier

Option B — OpenAI

OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o-mini
Never commit .env to GitHub.

## Usage

Put your PDFs in data/input/ and run:

Dry run (no API calls):

python app.py --pages 5 --dry-run

Real run (uses API):

python app.py --pages 5
Output: data/output/results.xlsx

Model choices (OpenRouter)
You can switch models by changing OPENAI_MODEL in .env:

deepseek/deepseek-chat-v3.1:free (balanced, good for summaries)

deepseek/deepseek-r1:free

x-ai/grok-4-fast:free

z-ai/glm-4.5-air:free

If you get 404 No endpoints found, the slug is wrong or not available. Try another from OpenRouter’s model list.

## Troubleshooting
OPENAI_API_KEY not set
Create .env and set either OPENROUTER_API_KEY (with OPENAI_MODEL=<provider/model:free>) or OPENAI_API_KEY.

Using OpenRouter but seeing OpenAI errors

401 Unauthorized: wrong/expired key.

429 Rate limited: free models hit a limit; retry or switch model.

No rows in Excel: put PDFs in data/input/ and rerun.

## Output columns
file_name — original PDF name

title_guess — inferred title

summary — concise abstract

keywords — comma-separated

category — coarse topic

confidence — 0..1 self-assessment

pages_used, tokens_estimated, notes

## Privacy

Do not upload proprietary PDFs to public repos. The script never commits files in data/.

## License

MIT – use freely for demos, portfolios, and internal tooling.
