from __future__ import annotations

import pytest

from non_crossing_matching.generate import iter_non_crossing_matchings
from non_crossing_matching.select import (
    parse_indices,
    parse_ranges,
    resolve_wanted_indices,
    select_from_iter,
    select_from_sequence,
)


def test_parse_indices() -> None:
    assert parse_indices(None) == set()
    assert parse_indices("") == set()
    assert parse_indices("0,1,7,10") == {0, 1, 7, 10}
    assert parse_indices(" 2 , 2 , 3 ") == {2, 3}
    with pytest.raises(ValueError):
        parse_indices("-1")
    with pytest.raises(ValueError):
        parse_indices("x")


def test_parse_ranges_bounded() -> None:
    assert parse_ranges(None, max_count=10) == set()
    assert parse_ranges("", max_count=10) == set()
    assert parse_ranges("0:5", max_count=10) == {0, 1, 2, 3, 4}
    assert parse_ranges(":3", max_count=10) == {0, 1, 2}
    assert parse_ranges("3:", max_count=6) == {3, 4, 5}
    assert parse_ranges("0:10:2", max_count=10) == {0, 2, 4, 6, 8}


def test_parse_ranges_requires_max_count_for_open_ended() -> None:
    with pytest.raises(ValueError):
        parse_ranges("3:", max_count=None)
    with pytest.raises(ValueError):
        parse_ranges(":3", max_count=None)


def test_resolve_wanted_indices_union_and_bounds() -> None:
    wanted = resolve_wanted_indices(indices="0,5", ranges="1:4", max_count=10)
    assert wanted == [0, 1, 2, 3, 5]

    with pytest.raises(ValueError):
        _ = resolve_wanted_indices(indices="10", ranges=None, max_count=10)


def test_select_from_sequence_and_iter() -> None:
    n = 4
    all_ms = list(iter_non_crossing_matchings(n))
    max_count = len(all_ms)
    wanted = resolve_wanted_indices(indices="0,2,5", ranges="1:4", max_count=max_count)
    assert wanted == [0, 1, 2, 3, 5]

    seq_selected = select_from_sequence(all_ms, wanted)
    assert [m for _i, m in seq_selected] == [all_ms[i] for i in wanted]

    it_selected = select_from_iter(iter_non_crossing_matchings(n), wanted)
    assert [m for _i, m in it_selected] == [all_ms[i] for i in wanted]

