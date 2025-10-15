from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable, List, Optional

YEAR_PATTERN = re.compile(r"^(19|20)\d{2}$")
TOKEN_PATTERN = re.compile(r"[A-Za-z0-9\-]+")


@dataclass(frozen=True)
class ParsedCar:
    filename: str
    make: str
    model: str
    year: int
    display_name: str
    tokens: List[str]

    @property
    def canonical_id(self) -> str:
        return f"{self.make}|{self.model}|{self.year}"


def _clean_token(token: str) -> str:
    """Return a prettier version of a token for display."""
    if not token:
        return token

    segments = token.split("-")
    cleaned_segments: List[str] = []
    for segment in segments:
        if not segment:
            cleaned_segments.append(segment)
            continue

        # Preserve acronyms (BMW, GT, etc.)
        if segment.isupper() and len(segment) <= 4:
            cleaned_segments.append(segment)
        else:
            cleaned_segments.append(segment.capitalize())
    return "-".join(cleaned_segments)


def _normalise_make(make: str) -> str:
    if make.isupper() and len(make) <= 4:
        return make
    return _clean_token(make)


def _normalise_model(tokens: Iterable[str]) -> str:
    cleaned = [_clean_token(token) for token in tokens if token]
    return " ".join(cleaned)


def parse_filename(path_like: str | Path) -> Optional[ParsedCar]:
    """
    Parse a scraper-generated filename into structured car metadata.

    Parameters
    ----------
    path_like:
        Full path or filename. Only the stem is considered when parsing.

    Returns
    -------
    Optional[ParsedCar]
        Parsed metadata if the filename matches the expected pattern,
        otherwise ``None``.
    """
    path = Path(path_like)
    stem = path.stem  # remove extension
    tokens = stem.split("_")
    if len(tokens) < 3:
        return None

    # Find first 4-digit year token
    year_index: Optional[int] = None
    for idx, token in enumerate(tokens[1:], start=1):
        if YEAR_PATTERN.match(token):
            year_index = idx
            break

    if year_index is None:
        return None

    make_raw = tokens[0]
    model_tokens = tokens[1:year_index]
    if not model_tokens:
        return None

    year_token = tokens[year_index]
    try:
        year = int(year_token)
    except ValueError:
        return None

    make = _normalise_make(make_raw)
    model = _normalise_model(model_tokens)
    if not make or not model:
        return None

    display_name = f"{make} {model}"

    remaining_tokens = tokens[year_index + 1 :]
    filtered_tokens = [
        token for token in remaining_tokens if TOKEN_PATTERN.match(token)
    ]

    return ParsedCar(
        filename=path.name,
        make=make,
        model=model,
        year=year,
        display_name=display_name,
        tokens=filtered_tokens,
    )
