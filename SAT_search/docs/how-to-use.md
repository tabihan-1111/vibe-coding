# How to Use the Portal

## 1. Refresh the Dataset
```powershell
pip install -r requirements.txt          # ensure core deps
python scripts\build_questions.py        # regenerate data/questions.json
```
The command reads Markdown slices under `content/slices/`, enriches them with metadata, and writes the consolidated JSON used by both the TF-IDF indexer and the Gradio UI.

## 2. Generate / Lint Markdown
```powershell
python -m src.processing.make_markdown --input data/questions.json --output content/slices --lint
```
Use this when you have metadata in CSV/JSON form and need to produce Markdown slices or validate existing ones (`--lint-only content/slices`).

## 3. Build the TF-IDF Index
```powershell
python -m src.index.build_tfidf
```
The command parses every slice, applies field-weighted tokenisation (topics & skills carry extra weight), and writes `data/index/tfidf.pkl` plus the metadata companion file.

## 4. Launch the Demo Search UI
```powershell
python app\gradio\main.py
```
The UI lets you enter keywords, optionally filter by topic, and view full Markdown notes side by side with the hit list. Activity is logged to `logs/events.jsonl` for auditing.

Need to add new official PDFs? Run:
```powershell
python -m src.ingest.collect_official_links --help
python -m src.ingest.archive_pdf --help
```
Both commands include robots/cookie compliance reminders so you stay within the legal boundaries described in the Legal Notice.
