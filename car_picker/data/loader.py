from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence


@dataclass(frozen=True)
class CarRecord:
    file: str
    make: str
    model: str
    year: int
    display_name: str
    tokens: Sequence[str]


@dataclass
class CarIndex:
    entries: List[CarRecord]
    image_dir: Path
    generated_at: str
    by_make: Dict[str, List[int]]
    by_model: Dict[str, List[int]]
    by_display_name: Dict[str, List[int]]

    def __len__(self) -> int:
        return len(self.entries)

    def __iter__(self):
        return iter(self.entries)


def load_index(index_path: Path) -> CarIndex:
    index_path = index_path.resolve()
    if not index_path.exists():
        raise FileNotFoundError(
            f"Index file not found: {index_path}. "
            "Run `python -m data.build_index` first."
        )

    with index_path.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    image_dir = Path(raw["image_dir"])

    entries: List[CarRecord] = [
        CarRecord(
            file=item["file"],
            make=item["make"],
            model=item["model"],
            year=int(item["year"]),
            display_name=item["display_name"],
            tokens=item.get("tokens", []),
        )
        for item in raw["images"]
    ]

    by_make: Dict[str, List[int]] = defaultdict(list)
    by_model: Dict[str, List[int]] = defaultdict(list)
    by_display_name: Dict[str, List[int]] = defaultdict(list)

    for idx, entry in enumerate(entries):
        by_make[entry.make].append(idx)
        by_model[entry.model].append(idx)
        by_display_name[entry.display_name].append(idx)

    return CarIndex(
        entries=entries,
        image_dir=image_dir,
        generated_at=raw["generated_at"],
        by_make=dict(by_make),
        by_model=dict(by_model),
        by_display_name=dict(by_display_name),
    )
