# SAT Search – Work Plan

## Completed
- [x] Step 0 – Bootstrap repo
- [x] Step 1 – Legal & compliance guardrails
- [x] Step 2 – Taxonomy refresh
- [x] Step 3 – Metadata curation
- [x] Step 4 – PDF archiving
- [x] Step 5 – Markdown slicing pipeline
  - CLI accepts JSON/CSV input, generates slices, and supports lint-only mode.
- [x] Step 6 – TF-IDF weighting review
  - Weighted index builder plus unit test `tests/test_tfidf_weighting.py`.
- [x] Step 7 – MkDocs site polish
  - Updated docs, navigation, and ensured the GitHub Actions workflow builds cleanly.
- [x] Step 8 – Gradio UI iteration
  - Added topic filters, card-style summaries, and `logs/events.jsonl` logging.

## Next Up
- [ ] Step 9 – Embedding/FAISS prototype (`src/index/build_embeddings.py`)
- [ ] Step 10 – Retrieval evaluation harness (`scripts/eval_retrieval.py`)
- [ ] Step 11 – Deployment hardening (Docker image, env templates, secrets docs)
- [ ] Step 12 – Extended UI (user feedback capture, bookmarking)
