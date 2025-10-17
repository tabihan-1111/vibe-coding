"""Convert original markdown slices into a JSON dataset for search."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
RAW_SLICES = ROOT / "_skeleton" / "csat-math-portal" / "content" / "slices"
OUT_FILE = ROOT / "data" / "questions.json"

FRONT_MATTER_PATTERN = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.S)


def _load_front_matter(path: Path) -> Dict:
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER_PATTERN.match(text)
    if not match:
        raise ValueError(f"Missing front matter in {path}")
    meta_raw, body = match.groups()
    meta = json.loads(meta_raw)
    meta["body"] = body.strip()
    return meta


def _record_to_search_text(meta: Dict) -> str:
    parts: List[str] = [
        str(meta.get("id", "")),
        str(meta.get("exam", "")),
        str(meta.get("booklet", "")),
        str(meta.get("subject", "")),
        str(meta.get("question_no", "")),
        meta.get("body", ""),
    ]
    for key in ("topics", "skills", "tags"):
        values = meta.get(key) or []
        if isinstance(values, list):
            parts.extend(values)
        else:
            parts.append(str(values))
    return " ".join(filter(None, parts))


def build_dataset():
    if not RAW_SLICES.exists():
        raise FileNotFoundError(
            f"Expected markdown slices under {RAW_SLICES}. "
            "Make sure the skeleton archive is extracted."
        )

    records: List[Dict] = []
    for md_file in sorted(RAW_SLICES.glob("*.md")):
        meta = _load_front_matter(md_file)
        meta["search_text"] = _record_to_search_text(meta)
        meta["source_markdown"] = str(md_file.relative_to(ROOT))
        meta["source_markdown_url"] = md_file.resolve().as_uri()
        official_url = meta.get("official_pdf_url") or ""
        if "official.example" in official_url or not official_url:
            official_url = meta["source_markdown_url"]
            meta["official_pdf_fallback"] = True
        else:
            meta["official_pdf_fallback"] = False
        meta["official_pdf_url"] = official_url
        records.append(meta)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(records)} records to {OUT_FILE}")


if __name__ == "__main__":
    build_dataset()
