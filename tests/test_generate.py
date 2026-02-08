from __future__ import annotations

import pytest

from non_crossing_matching.generate import (
    catalan_number,
    iter_non_crossing_matchings,
    nth_non_crossing_matching,
)


def is_perfect_matching(matching: tuple[tuple[int, int], ...], n: int) -> bool:
    seen: set[int] = set()
    for a, b in matching:
        if a == b:
            return False
        if a < 1 or b < 1 or a > 2 * n or b > 2 * n:
            return False
        if a in seen or b in seen:
            return False
        seen.add(a)
        seen.add(b)
    return len(seen) == 2 * n


def is_non_crossing(matching: tuple[tuple[int, int], ...]) -> bool:
    pairs = [(min(a, b), max(a, b)) for a, b in matching]
    for i in range(len(pairs)):
        a, b = pairs[i]
        for j in range(i + 1, len(pairs)):
            c, d = pairs[j]
            # crossing iff endpoints interleave: a < c < b < d (or symmetric)
            if (a < c < b < d) or (c < a < d < b):
                return False
    return True


@pytest.mark.parametrize("n", list(range(0, 7)))
def test_counts_match_catalan(n: int) -> None:
    matchings = list(iter_non_crossing_matchings(n))
    assert len(matchings) == catalan_number(n)


@pytest.mark.parametrize("n", list(range(0, 7)))
def test_all_generated_are_valid(n: int) -> None:
    for m in iter_non_crossing_matchings(n):
        assert is_perfect_matching(m, n)
        assert is_non_crossing(m)


def test_nth_matches_generator_order() -> None:
    n = 5
    all_ms = list(iter_non_crossing_matchings(n))
    assert nth_non_crossing_matching(n, 0) == all_ms[0]
    assert nth_non_crossing_matching(n, 3) == all_ms[3]

    with pytest.raises(IndexError):
        _ = nth_non_crossing_matching(n, len(all_ms))

