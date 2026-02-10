from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .generate import Matching, Pair, canonicalize

if TYPE_CHECKING:  # pragma: no cover
    from manim import Mobject, VGroup


@dataclass(frozen=True)
class MatchingDiagram:
    """
    A stable Manim representation of a matching.

    The key design choice is that edges are returned in a dict keyed by canonical pairs,
    so later we can animate transforms between matchings (FadeIn/FadeOut/Transform).
    """

    group: "VGroup"
    edges_by_pair: dict[Pair, "Mobject"]


def build_matching_diagram(
    matching: Matching,
    *,
    style: str,
    show_labels: bool,
) -> MatchingDiagram:
    """
    Build a Manim VGroup for a non-crossing perfect matching on {1..2n}.

    Parameters
    ----------
    matching:
        A `Matching` as used throughout this project.
    style:
        Either "circle" (chords on a circle) or "arcs" (points on a line with arcs above).
    show_labels:
        Whether to show point labels.
    """
    # Import locally so the core package can be used without Manim installed.
    try:
        from manim import DOWN, ArcBetweenPoints, Dot, Line, Text, VGroup
    except ImportError as e:  # pragma: no cover
        raise ImportError(
            "Manim is not installed. Run: uv sync --extra manim"
        ) from e

    matching = canonicalize(matching)
    if style not in {"circle", "arcs"}:
        raise ValueError("style must be 'circle' or 'arcs'")

    n_points = 2 * len(matching)
    if n_points == 0:
        return MatchingDiagram(group=VGroup(Text("Empty matching (n=0)")), edges_by_pair={})

    # Compute point coordinates in a consistent normalized coordinate system.
    if style == "circle":
        coords = _circle_coords(n_points)
    else:
        coords = _line_coords(n_points)

    points = VGroup()
    labels = VGroup()
    for i in range(1, n_points + 1):
        x, y = coords[i]
        d = Dot([x, y, 0.0], radius=0.05)
        points.add(d)
        if show_labels:
            # Keep labels small; we’ll scale the whole matching later in the grid.
            t = Text(str(i), font_size=18)
            if style == "circle":
                # Push outward from center.
                r = math.hypot(x, y)
                ux, uy = (x / r, y / r) if r else (0.0, 1.0)
                t.move_to([x + 0.12 * ux, y + 0.12 * uy, 0.0])
            else:
                t.next_to(d, DOWN, buff=0.12)
            labels.add(t)

    edges = VGroup()
    edges_by_pair: dict[Pair, "Mobject"] = {}
    for a, b in matching:
        xa, ya = coords[a]
        xb, yb = coords[b]
        if style == "circle":
            edge = Line([xa, ya, 0.0], [xb, yb, 0.0])
        else:
            # Arc above the baseline. Radius is based on span to keep larger arcs taller.
            # angle=PI gives the upper semicircle.
            edge = ArcBetweenPoints(
                [xa, ya, 0.0],
                [xb, yb, 0.0],
                angle=math.pi,
            )
        edges.add(edge)
        edges_by_pair[(a, b)] = edge

    # Ensure deterministic submobject ordering: points, edges, labels.
    group = VGroup(points, edges, labels)
    return MatchingDiagram(group=group, edges_by_pair=edges_by_pair)


def _circle_coords(n_points: int) -> dict[int, tuple[float, float]]:
    # Mirror matplotlib version: start at top and go around.
    coords: dict[int, tuple[float, float]] = {}
    for i in range(1, n_points + 1):
        theta = 2.0 * math.pi * (i - 1) / n_points + math.pi / 2.0
        coords[i] = (math.cos(theta), math.sin(theta))
    return coords


def _line_coords(n_points: int) -> dict[int, tuple[float, float]]:
    # Spread points along x axis, centered at 0 for easier scaling/arrangement.
    coords: dict[int, tuple[float, float]] = {}
    mid = (n_points + 1) / 2.0
    for i in range(1, n_points + 1):
        coords[i] = (i - mid, 0.0)
    return coords

