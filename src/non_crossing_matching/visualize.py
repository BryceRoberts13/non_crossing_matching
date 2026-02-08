from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Arc

from .generate import Matching, canonicalize


def draw_matching(
    matching: Matching,
    *,
    style: str = "circle",
    show_labels: bool = True,
    ax: Axes | None = None,
) -> tuple[Figure, Axes]:
    """
    Draw a non-crossing perfect matching.

    - style='circle': points on a circle with chords
    - style='arcs': points on a line with arcs above
    """
    matching = canonicalize(matching)
    if style not in {"circle", "arcs"}:
        raise ValueError("style must be 'circle' or 'arcs'")

    if ax is None:
        fig, ax = plt.subplots(figsize=(6, 6) if style == "circle" else (9, 3))
    else:
        fig = ax.figure

    n_points = 2 * len(matching)
    if n_points == 0:
        ax.text(0.5, 0.5, "Empty matching (n=0)", ha="center", va="center")
        ax.set_axis_off()
        return fig, ax

    if style == "circle":
        _draw_circle(ax, matching, n_points=n_points, show_labels=show_labels)
    else:
        _draw_arcs(ax, matching, n_points=n_points, show_labels=show_labels)

    return fig, ax


def save_or_show(fig: Figure, out_image: str | Path | None) -> None:
    if out_image is None:
        plt.show()
        return
    out_path = Path(out_image)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight", dpi=200)


def draw_many_matchings(
    indexed_matchings: list[tuple[int, Matching]],
    *,
    style: str = "circle",
    cols: int = 5,
    show_point_labels: bool = False,
    show_titles: bool = True,
) -> tuple[Figure, list[Axes]]:
    """
    Draw many matchings in a single matplotlib figure with a grid of subplots.

    `indexed_matchings` is a list of (index, matching) pairs; indices are shown in titles by default.
    """
    if cols <= 0:
        raise ValueError("cols must be >= 1")
    if style not in {"circle", "arcs"}:
        raise ValueError("style must be 'circle' or 'arcs'")

    k = len(indexed_matchings)
    if k == 0:
        fig, ax = plt.subplots(figsize=(6, 2))
        ax.text(0.5, 0.5, "No matchings selected.", ha="center", va="center")
        ax.set_axis_off()
        return fig, [ax]

    rows = (k + cols - 1) // cols

    if style == "circle":
        figsize = (3.0 * cols, 3.0 * rows)
    else:
        figsize = (3.2 * cols, 2.2 * rows)

    fig, axes = plt.subplots(rows, cols, figsize=figsize)
    if rows == 1 and cols == 1:
        ax_list = [axes]
    elif rows == 1 or cols == 1:
        ax_list = list(axes)
    else:
        ax_list = [ax for row in axes for ax in row]

    for ax in ax_list[k:]:
        ax.set_axis_off()

    for pos, (idx, m) in enumerate(indexed_matchings):
        ax = ax_list[pos]
        draw_matching(m, style=style, show_labels=show_point_labels, ax=ax)
        if show_titles:
            ax.set_title(f"#{idx}", fontsize=10)

    fig.tight_layout()
    return fig, ax_list[:k]


def _draw_circle(ax: Axes, matching: Matching, *, n_points: int, show_labels: bool) -> None:
    # Place points evenly on a unit circle.
    coords: dict[int, tuple[float, float]] = {}
    for i in range(1, n_points + 1):
        theta = 2.0 * math.pi * (i - 1) / n_points + math.pi / 2.0
        coords[i] = (math.cos(theta), math.sin(theta))

    xs = [coords[i][0] for i in range(1, n_points + 1)]
    ys = [coords[i][1] for i in range(1, n_points + 1)]
    ax.scatter(xs, ys, s=25)

    for a, b in matching:
        xa, ya = coords[a]
        xb, yb = coords[b]
        ax.plot([xa, xb], [ya, yb], linewidth=2)

    if show_labels:
        for i in range(1, n_points + 1):
            x, y = coords[i]
            ax.text(1.08 * x, 1.08 * y, str(i), ha="center", va="center", fontsize=10)

    ax.set_aspect("equal", adjustable="box")
    ax.set_axis_off()


def _draw_arcs(ax: Axes, matching: Matching, *, n_points: int, show_labels: bool) -> None:
    xs = list(range(1, n_points + 1))
    ax.scatter(xs, [0.0] * n_points, s=25)
    ax.plot([1, n_points], [0, 0], linewidth=1)

    max_span = 1
    for a, b in matching:
        span = b - a
        max_span = max(max_span, span)
        center = (a + b) / 2.0
        arc = Arc(
            (center, 0.0),
            width=span,
            height=span,
            angle=0.0,
            theta1=0.0,
            theta2=180.0,
            linewidth=2,
        )
        ax.add_patch(arc)

    if show_labels:
        for i in range(1, n_points + 1):
            ax.text(i, -0.08 * max_span, str(i), ha="center", va="top", fontsize=10)

    ax.set_xlim(0, n_points + 1)
    ax.set_ylim(-0.15 * max_span, 0.6 * max_span)
    ax.set_axis_off()

