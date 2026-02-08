from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


def parse_indices(s: str | None) -> set[int]:
    """
    Parse comma-separated nonnegative integers.

    Example: "0,1,7,10" -> {0,1,7,10}
    """
    if s is None:
        return set()
    s = s.strip()
    if not s:
        return set()
    out: set[int] = set()
    for tok in s.split(","):
        tok = tok.strip()
        if not tok:
            continue
        try:
            val = int(tok)
        except ValueError as e:
            raise ValueError(f"Invalid index token: {tok!r}") from e
        if val < 0:
            raise ValueError("Indices must be >= 0")
        out.add(val)
    return out


def _parse_slice_token(token: str) -> slice:
    parts = token.split(":")
    if len(parts) not in (2, 3):
        raise ValueError(f"Invalid range token: {token!r}")

    def parse_part(p: str) -> int | None:
        p = p.strip()
        if p == "":
            return None
        try:
            val = int(p)
        except ValueError as e:
            raise ValueError(f"Invalid integer in range token: {token!r}") from e
        return val

    start = parse_part(parts[0])
    stop = parse_part(parts[1])
    step = parse_part(parts[2]) if len(parts) == 3 else None
    return slice(start, stop, step)


def parse_ranges(s: str | None, *, max_count: int | None) -> set[int]:
    """
    Parse comma-separated Python-slice-like tokens into concrete indices.

    Tokens:
    - a:b
    - :b
    - a:
    - a:b:s

    Open-ended slices require max_count.
    """
    if s is None:
        return set()
    s = s.strip()
    if not s:
        return set()

    out: set[int] = set()
    for tok in s.split(","):
        tok = tok.strip()
        if not tok:
            continue
        if ":" not in tok:
            raise ValueError(f"Range token must contain ':' (got {tok!r})")
        sl = _parse_slice_token(tok)

        # Validate
        if sl.step == 0:
            raise ValueError("Slice step cannot be 0")
        for name, val in (("start", sl.start), ("stop", sl.stop), ("step", sl.step)):
            if val is not None and val < 0:
                raise ValueError(f"Slice {name} must be >= 0")

        if (sl.start is None or sl.stop is None) and max_count is None:
            raise ValueError("Open-ended slices require a known max_count")

        start = 0 if sl.start is None else sl.start
        stop = max_count if sl.stop is None else sl.stop
        step = 1 if sl.step is None else sl.step

        if max_count is not None:
            start = min(start, max_count)
            stop = min(stop, max_count)

        out.update(range(start, stop, step))

    return out


def resolve_wanted_indices(
    *, indices: str | None, ranges: str | None, max_count: int | None
) -> list[int] | None:
    """
    Return sorted unique indices to select.

    If both indices and ranges are empty/None, returns None meaning "select all".
    """
    idx_set = parse_indices(indices)
    rng_set = parse_ranges(ranges, max_count=max_count)
    wanted = idx_set | rng_set
    if not wanted:
        return None
    if max_count is not None:
        bad = sorted(i for i in wanted if i >= max_count)
        if bad:
            preview = ", ".join(map(str, bad[:10]))
            suffix = "" if len(bad) <= 10 else f", ... (+{len(bad) - 10} more)"
            raise ValueError(
                f"Requested indices out of range (max index {max_count - 1}): {preview}{suffix}"
            )
    return sorted(wanted)


def select_from_sequence(seq: Sequence[T], wanted: list[int] | None) -> list[tuple[int, T]]:
    """Select items by index from an in-memory sequence; None means all."""
    if wanted is None:
        return list(enumerate(seq))
    out: list[tuple[int, T]] = []
    for i in wanted:
        out.append((i, seq[i]))
    return out


def select_from_iter(
    it: Iterable[T],
    wanted: list[int] | None,
) -> list[tuple[int, T]]:
    """
    Select items from an iterable by index.

    - wanted=None means collect all items with their indices.
    - wanted=list means collect only those indices (in that order).
    """
    if wanted is None:
        return list(enumerate(it))

    wanted_set = set(wanted)
    need = len(wanted_set)
    out_map: dict[int, T] = {}

    max_i = max(wanted) if wanted else -1
    for i, item in enumerate(it):
        if i in wanted_set:
            out_map[i] = item
            if len(out_map) == need:
                break
        if i >= max_i and i not in wanted_set:
            # We can stop once we've passed the max index and already found everything
            # (but this check is conservative; the found-everything break above is primary).
            pass

    return [(i, out_map[i]) for i in wanted if i in out_map]

