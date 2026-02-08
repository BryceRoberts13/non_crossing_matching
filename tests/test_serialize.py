from __future__ import annotations

from non_crossing_matching.generate import iter_non_crossing_matchings
from non_crossing_matching.serialize import (
    read_matchings_json,
    read_matchings_txt,
    write_matchings_json,
    write_matchings_txt,
)


def test_txt_roundtrip(tmp_path) -> None:
    ms = list(iter_non_crossing_matchings(4))
    p = tmp_path / "m.txt"
    write_matchings_txt(p, ms)
    ms2 = list(read_matchings_txt(p))
    assert ms2 == ms


def test_json_roundtrip(tmp_path) -> None:
    ms = list(iter_non_crossing_matchings(4))
    p = tmp_path / "m.json"
    write_matchings_json(p, ms)
    ms2 = read_matchings_json(p)
    assert ms2 == ms

