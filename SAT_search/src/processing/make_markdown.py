"""Generate Markdown slices from structured metadata."""
from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

SECTION_TEMPLATE = """---
{front_matter}
---

## 개요 (요약)
{summary}

## 기본 원리
{principles}

## 풀이 접근
{approach}

## 학습 팁
{tips}
"""

DEFAULT_SECTION_TEXT = {
    "summary": "핵심 개념과 문항 맥락을 간단히 정리하세요.",
    "principles": "필수 공식, 조건, 개념 정의를 정리합니다.",
    "approach": "풀이 전략과 단계별 접근을 설명합니다.",
    "tips": "오답 포인트, 유의사항, 연계 학습 소재를 남깁니다.",
}

FRONT_FIELDS = [
    "id",
    "year",
    "exam",
    "booklet",
    "subject",
    "question_no",
    "topics",
    "skills",
    "tags",
    "difficulty",
    "official_pdf_url",
    "official_pdf_pages",
    "solution_source",
    "solution_license",
    "created_at",
    "updated_at",
    "external_refs",
]


@dataclass
class SliceRecord:
    name: str
    meta: Dict
    sections: Dict[str, str]


def _load_json(path: Path) -> List[Dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("JSON input must be a list of objects.")
    return data


def _load_csv(path: Path) -> List[Dict]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_metadata(path: Path) -> List[Dict]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        return _load_json(path)
    if suffix == ".csv":
        return _load_csv(path)
    raise ValueError(f"Unsupported input format: {suffix}")


def normalize_sections(raw: Dict) -> Dict[str, str]:
    sections = {}
    for key, default in DEFAULT_SECTION_TEXT.items():
        value = raw.get(key)
        if isinstance(value, str) and value.strip():
            sections[key] = value.strip()
        else:
            sections[key] = default
    return sections


def extract_front_matter(raw: Dict) -> Dict:
    front = {}
    for field in FRONT_FIELDS:
        if field in raw and raw[field] not in (None, ""):
            front[field] = raw[field]
    return front


def slugify(record_id: str, question_no: str | int) -> str:
    safe_id = re.sub(r"[^0-9a-zA-Z\-]+", "-", record_id).strip("-").lower()
    suffix = f"q{question_no}"
    return f"{safe_id}-{suffix}"


def render_markdown(meta: Dict, sections: Dict[str, str]) -> str:
    front_matter = json.dumps(meta, ensure_ascii=False, indent=2)
    return SECTION_TEMPLATE.format(
        front_matter=front_matter,
        summary=sections["summary"],
        principles=sections["principles"],
        approach=sections["approach"],
        tips=sections["tips"],
    )


def build_records(rows: Iterable[Dict]) -> List[SliceRecord]:
    records: List[SliceRecord] = []
    for row in rows:
        if "id" not in row or "question_no" not in row:
            raise ValueError("Each record requires at least 'id' and 'question_no'.")
        front = extract_front_matter(row)
        sections = normalize_sections(row)
        name = slugify(str(row["id"]), row["question_no"])
        records.append(SliceRecord(name=name, meta=front, sections=sections))
    return records


def write_slice(record: SliceRecord, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{record.name}.md"
    markdown = render_markdown(record.meta, record.sections)
    path.write_text(markdown, encoding="utf-8")
    return path


def lint_slice(path: Path) -> Tuple[bool, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return False, "Missing front matter block."
    try:
        json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        return False, f"Invalid JSON front matter: {exc}"
    return True, "OK"


def run_generation(input_path: Path, output_dir: Path, lint: bool) -> None:
    rows = load_metadata(input_path)
    records = build_records(rows)
    for record in records:
        out_path = write_slice(record, output_dir)
        if lint:
            valid, message = lint_slice(out_path)
            if not valid:
                raise ValueError(f"Lint failed for {out_path}: {message}")
    print(f"Wrote {len(records)} slices into {output_dir}")


def run_lint(target_dir: Path) -> None:
    failures = []
    for path in target_dir.glob("*.md"):
        valid, message = lint_slice(path)
        if not valid:
            failures.append((path, message))
    if failures:
        summary = "\n".join(f"- {p}: {msg}" for p, msg in failures)
        raise SystemExit(f"Lint failed for {len(failures)} file(s):\n{summary}")
    print(f"Lint OK for {target_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Markdown slices from structured metadata.")
    parser.add_argument("--input", type=Path, help="Input metadata file (JSON or CSV).")
    parser.add_argument("--output", type=Path, default=Path("content/slices"), help="Destination directory.")
    parser.add_argument("--lint", action="store_true", help="Lint generated slices after writing.")
    parser.add_argument("--lint-only", type=Path, help="Lint an existing slices directory and exit.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.lint_only:
        run_lint(args.lint_only)
        return
    if not args.input:
        raise SystemExit("--input is required when not using --lint-only.")
    run_generation(args.input, args.output, args.lint)


if __name__ == "__main__":
    main()
