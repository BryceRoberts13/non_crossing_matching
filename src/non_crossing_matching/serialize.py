from __future__ import annotations

import json
import re
from collections.abc import Iterable, Iterator
from pathlib import Path

from .generate import Matching, Pair, canonicalize

_PAIR_RE = re.compile(r"\(\s*(\d+)\s*,\s*(\d+)\s*\)")


def matching_to_text(matching: Matching) -> str:
    """Format as (a,b)(c,d)... with pairs in sorted order."""
    return "".join(f"({a},{b})" for a, b in canonicalize(matching))


def parse_matching_text(s: str) -> Matching:
    """Parse a matching from text like '(1,4)(2,3)' (spaces allowed)."""
    pairs: list[Pair] = [(int(a), int(b)) for a, b in _PAIR_RE.findall(s)]
    if not pairs:
        raise ValueError(f"Could not parse any pairs from: {s!r}")
    return canonicalize(pairs)


def write_matchings_txt(path: str | Path, matchings: Iterable[Matching]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for m in matchings:
            f.write(matching_to_text(m))
            f.write("\n")


def read_matchings_txt(path: str | Path) -> Iterator[Matching]:
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            yield parse_matching_text(line)


def matching_to_jsonable(matching: Matching) -> list[list[int]]:
    return [[a, b] for a, b in canonicalize(matching)]


def matching_from_jsonable(obj: object) -> Matching:
    if not isinstance(obj, list):
        raise TypeError("Matching must be a list of pairs")
    pairs: list[Pair] = []
    for item in obj:
        if (
            not isinstance(item, list)
            or len(item) != 2
            or not isinstance(item[0], int)
            or not isinstance(item[1], int)
        ):
            raise TypeError("Each pair must be [int, int]")
        pairs.append((item[0], item[1]))
    return canonicalize(pairs)


def write_matchings_json(path: str | Path, matchings: Iterable[Matching]) -> None:
    """
    Write as a single JSON list:
      [ [[a,b],[c,d],...], [[...]], ... ]

    Implemented as a streaming writer so it doesn't need to buffer all matchings.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write("[\n")
        first = True
        for m in matchings:
            if not first:
                f.write(",\n")
            json.dump(matching_to_jsonable(m), f)
            first = False
        f.write("\n]\n")


def read_matchings_json(path: str | Path) -> list[Matching]:
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise TypeError("Top-level JSON must be a list of matchings")
    return [matching_from_jsonable(item) for item in data]

