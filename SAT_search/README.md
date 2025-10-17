# SAT Search Portal

A lightweight CSAT math knowledge base. Markdown slices (from the `_skeleton` bundle) are converted to JSON, indexed with TF-IDF, and exposed through a Gradio interface.

## Quickstart

```powershell
cd SAT_search
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python scripts\build_questions.py        # regen data/questions.json from slices
python app\gradio\main.py                # launch the search UI
```

Optional tooling:

- MkDocs site: `pip install -r requirements-core.txt` then `mkdocs serve`
- Demo UI (minimal deps): `pip install -r requirements-min-demo.txt`
- Ingest helpers: `python -m src.ingest.collect_official_links --help`

## Project Layout

- `content/` – taxonomy and source Markdown slices (reference set from the skeleton bundle)
- `data/metadata/` – CSV/YAML describing official sources and PDF checksums
- `data/questions.json` – generated dataset consumed by the TF-IDF engine
- `src/search/query.py` – TF-IDF builder and query function
- `src/ingest/` – CLI tools for link curation and PDF archiving (private store)
- `docs/` – MkDocs documentation (legal, FAQ, usage guide)
- `app/gradio/main.py` – two-pane UI for searching and reading Markdown content
- `scripts/build_questions.py` – regenerates `data/questions.json` from Markdown slices

## Compliance Checklist

1. Link to official sources only; keep raw PDFs under `data/pdfs/private/`.
2. Review robots.txt, ToS, and cookie/session rules before scraping or archiving.
3. Record takedown requests within 24 hours and update `docs/legal.md` accordingly.
