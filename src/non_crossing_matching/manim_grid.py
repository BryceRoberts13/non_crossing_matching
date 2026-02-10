from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .generate import Matching
from .manim_visualize import build_matching_diagram


@dataclass(frozen=True)
class ManimGridRenderOptions:
    out: Path
    cols: int
    style: str
    show_point_labels: bool
    show_titles: bool
    quality: str
    pixel_width: int | None
    pixel_height: int | None


def render_grid_matchings(
    indexed_matchings: list[tuple[int, Matching]],
    *,
    options: ManimGridRenderOptions,
) -> Path:
    """
    Render a grid of matchings and write the final frame to `options.out`.

    Returns the written output path.
    """
    try:
        from manim import ORIGIN, UP, Scene, Text, VGroup, config, tempconfig
    except ImportError as e:  # pragma: no cover
        raise ImportError(
            "Manim is not installed. Run: uv sync --extra manim"
        ) from e

    if options.cols <= 0:
        raise ValueError("--cols must be >= 1")
    if options.style not in {"circle", "arcs"}:
        raise ValueError("--style must be 'circle' or 'arcs'")
    if not indexed_matchings:
        raise ValueError("No matchings selected.")

    out = Path(options.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Manim’s `output_file` config expects a path-like object; we’ll direct its image_dir
    # to a temporary media dir, then copy the resulting image to `out` for a stable output path.
    media_dir = out.parent / ".manim_media"
    media_dir.mkdir(parents=True, exist_ok=True)

    # Build the scene class with a closure over the chosen data.
    class GridMatchings(Scene):
        def construct(self) -> None:
            tiles = VGroup()
            for idx, m in indexed_matchings:
                diagram = build_matching_diagram(
                    m,
                    style=options.style,
                    show_labels=options.show_point_labels,
                )
                tile_group = diagram.group
                if options.show_titles:
                    title = Text(f"#{idx}", font_size=18)
                    title.next_to(tile_group, UP, buff=0.12)
                    tile = VGroup(title, tile_group)
                else:
                    tile = tile_group
                tiles.add(tile)

            tiles.arrange_in_grid(cols=options.cols, buff=0.35)
            tiles.move_to(ORIGIN)

            # Scale to fit frame with some margin.
            margin = 0.25
            max_w = config.frame_width - 2 * margin
            max_h = config.frame_height - 2 * margin
            if tiles.width > 0 and tiles.height > 0:
                tiles.scale(min(max_w / tiles.width, max_h / tiles.height, 1.0))

            self.add(tiles)

    # Configure render.
    cfg: dict[str, object] = {
        "quality": options.quality,
        "disable_caching": True,
        "write_to_movie": False,
        "save_last_frame": True,
        "media_dir": str(media_dir),
        # Put images directly under media_dir to keep paths simple.
        "images_dir": "{media_dir}",
        # Ensure a stable file name (without extension); extension comes from save_last_frame.
        "output_file": out.stem,
        # Avoid clutter during CLI runs.
        "progress_bar": "none",
        "verbosity": "WARNING",
    }
    if options.pixel_width is not None:
        cfg["pixel_width"] = int(options.pixel_width)
    if options.pixel_height is not None:
        cfg["pixel_height"] = int(options.pixel_height)

    with tempconfig(cfg):
        scene = GridMatchings()
        scene.render()

        # Manim determines the final image file path on the file writer.
        produced = Path(scene.renderer.file_writer.image_file_path)
        # Copy/replace to the exact requested output path.
        produced.replace(out)

    return out

