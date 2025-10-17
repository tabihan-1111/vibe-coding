"""CLI helper for registering official PDF links.

Usage
-----
python -m src.ingest.collect_official_links \
    --id 2024-math-common-02 \
    --year 2024 \
    --exam suneung \
    --booklet common \
    --subject mathematics_common \
    --question-no 2 \
    --pdf-url https://official.example/2024/math.pdf \
    --pages "[5, 6]"

Compliance Checklist
--------------------
- Confirm robots.txt, cookie policy, and session requirements before scraping.
- Only store URLs that are publicly shareable; never embed private download links.
- Keep raw PDFs inside `data/pdfs/private/` and commit metadata only.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict, List

CSV_PATH = Path("data/metadata/index.csv")
FIELDNAMES = [
    "id",
    "year",
    "exam",
    "booklet",
    "subject",
    "question_no",
    "official_pdf_url",
    "official_pdf_pages",
    "sha256",
]


def load_rows(csv_path: Path) -> List[Dict[str, str]]:
    if not csv_path.exists():
        return []
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_rows(csv_path: Path, rows: List[Dict[str, str]]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def upsert_row(rows: List[Dict[str, str]], new_row: Dict[str, str]) -> List[Dict[str, str]]:
    found = False
    for existing in rows:
        if existing["id"] == new_row["id"]:
            existing.update(new_row)
            found = True
            break
    if not found:
        rows.append(new_row)
    return rows


def build_row(args: argparse.Namespace) -> Dict[str, str]:
    return {
        "id": args.id,
        "year": str(args.year),
        "exam": args.exam,
        "booklet": args.booklet,
        "subject": args.subject,
        "question_no": str(args.question_no),
        "official_pdf_url": args.pdf_url,
        "official_pdf_pages": args.pages,
        "sha256": args.sha256 or "",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Append or update official PDF metadata.")
    parser.add_argument("--id", required=True, help="Unique question identifier.")
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--exam", required=True, help="Exam name (e.g., suneung).")
    parser.add_argument("--booklet", required=True, help="Booklet/category label.")
    parser.add_argument("--subject", required=True, help="Subject label.")
    parser.add_argument("--question-no", type=int, required=True, dest="question_no")
    parser.add_argument("--pdf-url", required=True, dest="pdf_url", help="Public official PDF URL.")
    parser.add_argument("--pages", default="", help="Relevant page list, e.g. \"[1, 2]\".")
    parser.add_argument("--sha256", default="", help="Optional checksum if already archived.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    rows = load_rows(CSV_PATH)
    updated = upsert_row(rows, build_row(args))
    write_rows(CSV_PATH, updated)
    print(f"Stored metadata for {args.id} (total rows: {len(updated)})")


if __name__ == "__main__":
    main()
