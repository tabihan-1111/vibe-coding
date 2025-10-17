"""Archive official PDFs in a private directory and register their checksum.

Usage
-----
python -m src.ingest.archive_pdf \
    --source ./downloads/2023-math.pdf \
    --dest-name 2023-math.pdf \
    --record-id 2023-math-common-01

Guidelines
----------
- Run this script only after confirming that downloading the file complies with
  the official site's robots.txt, terms of service, and session policies.
- Archived files reside in `data/pdfs/private/` and must never be added to Git.
- Metadata updates are limited to `data/metadata/index.csv`; no raw PDF data is
  exposed in public builds.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import shutil
from pathlib import Path

PRIVATE_DIR = Path("data/pdfs/private")
META_CSV = Path("data/metadata/index.csv")


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def store_pdf(source: Path, dest_name: str) -> Path:
    PRIVATE_DIR.mkdir(parents=True, exist_ok=True)
    destination = PRIVATE_DIR / dest_name
    shutil.copy2(source, destination)
    return destination


def update_metadata(record_id: str, checksum: str) -> None:
    rows = []
    if META_CSV.exists():
        with META_CSV.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))

    updated = False
    for row in rows:
        if row["id"] == record_id:
            row["sha256"] = checksum
            updated = True
            break

    if not updated:
        rows.append(
            {
                "id": record_id,
                "year": "",
                "exam": "",
                "booklet": "",
                "subject": "",
                "question_no": "",
                "official_pdf_url": "",
                "official_pdf_pages": "",
                "sha256": checksum,
            }
        )

    fieldnames = rows[0].keys() if rows else ["id", "sha256"]
    with META_CSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Archive an official PDF privately and update metadata.")
    parser.add_argument("--source", type=Path, required=True, help="Path to the downloaded official PDF.")
    parser.add_argument("--dest-name", required=True, help="Filename to use inside the private archive directory.")
    parser.add_argument("--record-id", required=True, help="Question ID in data/metadata/index.csv.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.source.exists():
        raise FileNotFoundError(f"PDF source not found: {args.source}")
    archived_path = store_pdf(args.source, args.dest_name)
    checksum = sha256_of(archived_path)
    update_metadata(args.record_id, checksum)
    print(f"Stored {archived_path} with sha256={checksum}")


if __name__ == "__main__":
    main()
