from __future__ import annotations

from collections.abc import Iterable, Iterator
from itertools import islice
from math import comb

Pair = tuple[int, int]
Matching = tuple[Pair, ...]


def canonicalize(pairs: Iterable[Pair]) -> Matching:
    """Return a stable, sorted representation of a matching."""
    normalized = ((min(a, b), max(a, b)) for a, b in pairs)
    return tuple(sorted(normalized))


def shift_matching(matching: Matching, offset: int) -> Matching:
    """Shift all labels in a matching by an integer offset."""
    if offset == 0:
        return matching
    return tuple((a + offset, b + offset) for a, b in matching)


def catalan_number(n: int) -> int:
    """Catalan(n) = (1/(n+1)) * binom(2n, n)."""
    if n < 0:
        raise ValueError("n must be >= 0")
    return comb(2 * n, n) // (n + 1)


def iter_non_crossing_matchings(n: int) -> Iterator[Matching]:
    """
    Yield all non-crossing perfect matchings on {1,2,...,2n}.

    Ordering is deterministic:
    - match 1 with 2k for k=1..n
    - recursively enumerate inside then outside
    """
    if n < 0:
        raise ValueError("n must be >= 0")

    if n == 0:
        yield ()
        return

    # Pair 1 with j=2k (k from 1..n).
    for k in range(1, n + 1):
        j = 2 * k

        # Inside interval: {2,3,...,j-1} has size 2(k-1)
        # Outside interval: {j+1,...,2n} has size 2(n-k)
        for inside in iter_non_crossing_matchings(k - 1):
            inside_shifted = shift_matching(inside, 1)
            for outside in iter_non_crossing_matchings(n - k):
                outside_shifted = shift_matching(outside, j)
                yield canonicalize(((1, j),) + inside_shifted + outside_shifted)


def nth_non_crossing_matching(n: int, index: int) -> Matching:
    """Return the index-th (0-based) matching in generator order."""
    if index < 0:
        raise ValueError("index must be >= 0")
    try:
        return next(islice(iter_non_crossing_matchings(n), index, None))
    except StopIteration as e:
        raise IndexError("index out of range for matchings of size 2n") from e

