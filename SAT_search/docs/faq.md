# FAQ

**Q. Why can’t I download the original PDF here?**  
A. To respect copyright, the portal links to the official host (KICE, EBS, etc.). Use those links for the authoritative material; this site shares metadata, summaries, and learning notes only.

**Q. How do I add a new year of problems?**  
1. Obtain the official PDF legally and archive it:  
   `python -m src.ingest.archive_pdf --source <file.pdf> --dest-name <name.pdf> --record-id <id>`  
2. Append metadata:  
   `python -m src.ingest.collect_official_links --id <id> ... --pdf-url <url>`  
3. Generate or edit the Markdown slice (manual or `make_markdown`).  
4. Run `scripts/build_questions.py` and `src.index.build_tfidf`.

**Q. Can I run everything offline?**  
Yep. Once you have the Markdown slices, the build scripts, TF-IDF indexer, and Gradio UI work without network access.

**Q. Where are search logs stored?**  
Check `logs/events.jsonl`. Each entry records timestamp, query text, selected topic filters, and hit IDs for quick auditing.
