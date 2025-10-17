# Search Guide

The portal currently supports TF-IDF retrieval with topic-aware weighting. Every document contributes tokens from multiple fields:

| Field            | Weight | Notes |
|------------------|--------|-------|
| Topics / Skills  | 2.0    | Boost domain-specific labels to the top |
| Tags             | 1.5    | Highlight custom keywords or curriculum codes |
| Subject          | 1.3    | Differentiate between common/selection tracks |
| Body / Sections  | 0.8–1.2| Markdown sections (`개요`, `풀이` …) provide context |

### Running the indexer
```powershell
python -m src.index.build_tfidf
```
This produces:

- `data/index/tfidf.pkl` – vocabulary, IDF table, and sparse TF-IDF vectors  
- `data/index/meta.pkl` – document metadata used by the UI and tests

### Query behaviour
The Gradio UI delegates to `src.search.query.search`. If `logs/events.jsonl` exists, every search/selection event is appended with timestamp, query text, filters, and the resulting IDs.

When using the CLI or adding automated tests, remember to:

1. Re-run `scripts/build_questions.py` after editing slices.  
2. Rebuild the TF-IDF index so topic weights reflect the new metadata.  
3. Clear caches in downstream services if they rely on the pickle payload.
