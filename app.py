import os, argparse, json, time
from pathlib import Path
from dotenv import load_dotenv
import pandas as pd
from PyPDF2 import PdfReader
try:
    import tiktoken
except Exception:
    tiktoken = None
try:
    from openai import OpenAI
except Exception:
    OpenAI = None

load_dotenv()

# --- OpenRouter hotfix ---
or_key = os.getenv("OPENROUTER_API_KEY")
if or_key:
    # Δείξε στο OpenAI SDK να μιλήσει στο OpenRouter endpoint με το OpenRouter key
    os.environ["OPENAI_API_KEY"] = or_key
    os.environ["OPENAI_BASE_URL"] = "https://openrouter.ai/api/v1"
# --- end hotfix ---

INPUT_DIR = Path("data/input")
OUTPUT_DIR = Path("data/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", "You are a meticulous scientific librarian. Extract concise, accurate metadata.")

def estimate_tokens(text):
    if tiktoken is None:
        return int(len(text)/4)
    enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))

def extract_text_first_pages(pdf_path: Path, pages: int = 10) -> str:
    reader = PdfReader(str(pdf_path))
    content = []
    for i, page in enumerate(reader.pages[:pages]):
        try:
            content.append(page.extract_text() or "")
        except Exception:
            content.append("")
    return "\n\n".join(content)

def build_prompt(text, file_name):
    schema = {
        "type": "object",
        "properties": {
            "title_guess": {"type": "string"},
            "summary": {"type": "string"},
            "keywords": {"type": "array", "items": {"type": "string"}},
            "category": {"type": "string"},
            "confidence": {"type": "number"}
        },
        "required": ["title_guess", "summary", "keywords", "category", "confidence"]
    }
    user = f"""You will receive partial PDF text. Return STRICT JSON matching this schema:
{json.dumps(schema)}

Consider the document as academic/technical. Be concise, accurate, and avoid speculation.
File: {file_name}
PDF excerpt:
----
{text[:8000]}
----
"""
    return user

def call_gpt(system_prompt, user_prompt, model):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set; set it in .env or run with --dry-run")
    if OpenAI is None:
        raise RuntimeError("openai>=1.x is required")
    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role":"system","content":system_prompt},
            {"role":"user","content":user_prompt}
        ],
        temperature=0.2
    )
    return resp.choices[0].message.content

def parse_json(s: str):
    try:
        s = s.strip()
        if s.startswith("```"):
            s = s.split("```")[1]
            if s.startswith("json"):
                s = s[len("json"):].strip()
        return json.loads(s)
    except Exception:
        return None

def main(pages, dry_run=False):
    rows = []
    files = sorted(INPUT_DIR.glob("*.pdf"))
    for f in files:
        try:
            text = extract_text_first_pages(f, pages)
        except Exception:
            text = ""
        tokens_est = estimate_tokens(text)
        user_prompt = build_prompt(text, f.name)
        if dry_run:
            payload = {
                "title_guess": f.stem.replace("_"," ").title(),
                "summary": "DRY-RUN: Example summary based on filename only.",
                "keywords": ["example","dry-run","placeholder"],
                "category": "Uncategorized",
                "confidence": 0.3
            }
        else:
            raw = call_gpt(SYSTEM_PROMPT, user_prompt, DEFAULT_MODEL)
            parsed = parse_json(raw) or {}
            if not parsed:
                parsed = {
                    "title_guess": f.stem,
                    "summary": "Parsing failed; please re-run.",
                    "keywords": ["parse-error"],
                    "category": "Unknown",
                    "confidence": 0.0
                }
            payload = parsed

        rows.append({
            "file_name": f.name,
            "title_guess": payload.get("title_guess",""),
            "summary": payload.get("summary",""),
            "keywords": ", ".join(payload.get("keywords",[])),
            "category": payload.get("category",""),
            "confidence": payload.get("confidence",0),
            "pages_used": pages,
            "tokens_estimated": tokens_est,
            "notes": "" if not dry_run else "DRY RUN — no API calls"
        })
        time.sleep(0.02)

    df = pd.DataFrame(rows)
    out_xlsx = OUTPUT_DIR / "results.xlsx"
    df.to_excel(out_xlsx, index=False)
    print(f"Saved: {out_xlsx.resolve()}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=int, default=5)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    main(args.pages, dry_run=args.dry_run)
