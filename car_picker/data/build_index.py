from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Sequence

from ..utils.parser import ParsedCar, parse_filename

DEFAULT_EXTENSIONS: Sequence[str] = (".jpg", ".jpeg")


def discover_images(image_dir: Path, extensions: Sequence[str]) -> Iterable[Path]:
    for ext in extensions:
        yield from image_dir.rglob(f"*{ext}")


def build_index(
    image_dir: Path,
    output_path: Path,
    extensions: Sequence[str] = DEFAULT_EXTENSIONS,
) -> dict:
    image_dir = image_dir.resolve()
    output_path = output_path.resolve()

    entries: List[ParsedCar] = []
    skipped: List[str] = []

    for idx, image_path in enumerate(discover_images(image_dir, extensions), start=1):
        parsed = parse_filename(image_path.name)
        if not parsed:
            skipped.append(image_path.name)
            continue

        entries.append(parsed)

        if idx % 1000 == 0:
            print(f"[build_index] Processed {idx} images...")

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "image_dir": str(image_dir),
        "count": len(entries),
        "skipped": len(skipped),
        "images": [
            {
                "file": entry.filename,
                "make": entry.make,
                "model": entry.model,
                "year": entry.year,
                "display_name": entry.display_name,
                "tokens": entry.tokens,
            }
            for entry in entries
        ],
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    if skipped:
        skipped_path = output_path.with_suffix(".skipped.txt")
        with skipped_path.open("w", encoding="utf-8") as f:
            for item in skipped:
                f.write(f"{item}\n")
        print(
            f"[build_index] Completed: {len(entries)} indexed, "
            f"{len(skipped)} skipped (see {skipped_path.name})"
        )
    else:
        print(f"[build_index] Completed: {len(entries)} indexed, none skipped.")

    return payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build JSON metadata index for car images."
    )
    parser.add_argument(
        "--image-dir",
        type=Path,
        default=Path("."),
        help="Directory containing car images (default: current directory).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "index.json",
        help="Path to write the index JSON (default: data/index.json).",
    )
    parser.add_argument(
        "--ext",
        nargs="*",
        choices={ext.lstrip(".") for ext in DEFAULT_EXTENSIONS},
        help="Optional override for file extensions to include.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    extensions = (
        tuple(f".{ext}" for ext in args.ext)
        if args.ext
        else DEFAULT_EXTENSIONS
    )
    build_index(args.image_dir, args.output, extensions)


if __name__ == "__main__":
    main()
