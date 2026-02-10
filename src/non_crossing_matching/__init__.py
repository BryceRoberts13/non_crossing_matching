from __future__ import annotations

import argparse
from itertools import islice
from pathlib import Path

from .generate import catalan_number, iter_non_crossing_matchings, nth_non_crossing_matching
from .serialize import (
    parse_matching_text,
    read_matchings_json,
    read_matchings_txt,
    write_matchings_json,
    write_matchings_txt,
)
from .select import resolve_wanted_indices, select_from_iter, select_from_sequence
from .visualize import draw_many_matchings, draw_matching, save_or_show
from .manim_grid import ManimGridRenderOptions, render_grid_matchings


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="non-crossing-matching",
        description="Generate, save, and visualize non-crossing perfect matchings of 2n points.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gen = sub.add_parser("generate", help="Generate all matchings and save TXT+JSON.")
    p_gen.add_argument("--n", type=int, required=True, help="Generate matchings on {1..2n}.")
    p_gen.add_argument(
        "--out-prefix",
        type=Path,
        default=None,
        help="Output prefix (writes <prefix>.txt and <prefix>.json). Default: matchings_n{n}",
    )
    p_gen.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Only write the first K matchings (0-based generator order).",
    )

    p_viz = sub.add_parser("viz", help="Visualize one matching (by index).")
    p_viz.add_argument("--style", choices=("circle", "arcs"), default="circle")
    p_viz.add_argument("--index", type=int, required=True, help="0-based index into generator/file.")
    p_viz.add_argument("--n", type=int, default=None, help="Used when generating on the fly.")
    src = p_viz.add_mutually_exclusive_group()
    src.add_argument("--in-json", type=Path, default=None, help="Load matchings from JSON file.")
    src.add_argument("--in-txt", type=Path, default=None, help="Load matchings from TXT file.")
    p_viz.add_argument("--out-image", type=Path, default=None, help="Write image (png/svg/etc).")
    p_viz.add_argument("--no-labels", action="store_true", help="Hide point labels.")

    p_one = sub.add_parser("viz-one", help="Visualize a matching specified as text pairs.")
    p_one.add_argument("--pairs", type=str, required=True, help='Like "(1,4)(2,3)".')
    p_one.add_argument("--style", choices=("circle", "arcs"), default="circle")
    p_one.add_argument("--out-image", type=Path, default=None)
    p_one.add_argument("--no-labels", action="store_true")

    p_many = sub.add_parser("viz-many", help="Visualize many matchings in one large figure.")
    p_many.add_argument("--style", choices=("circle", "arcs"), default="circle")
    p_many.add_argument("--n", type=int, default=None, help="Used when generating on the fly.")
    src_many = p_many.add_mutually_exclusive_group()
    src_many.add_argument("--in-json", type=Path, default=None, help="Load matchings from JSON file.")
    src_many.add_argument("--in-txt", type=Path, default=None, help="Load matchings from TXT file.")
    p_many.add_argument(
        "--indices",
        type=str,
        default=None,
        help="Comma-separated indices to show, e.g. 0,1,7,10",
    )
    p_many.add_argument(
        "--ranges",
        type=str,
        default=None,
        help="Comma-separated slice ranges, e.g. 0:10,50:60 or 10:100:2",
    )
    p_many.add_argument("--cols", type=int, default=5, help="Number of columns in the grid.")
    p_many.add_argument("--out-image", type=Path, default=None, help="Write image (png/svg/etc).")
    p_many.add_argument("--labels", action="store_true", help="Show point labels (can be cluttered).")
    p_many.add_argument("--no-titles", action="store_true", help="Hide subplot titles.")

    p_manim = sub.add_parser("manim-grid", help="Render many matchings as a Manim grid (writes PNG).")
    p_manim.add_argument("--style", choices=("circle", "arcs"), required=True)
    p_manim.add_argument("--n", type=int, default=None, help="Used when generating on the fly.")
    src_manim = p_manim.add_mutually_exclusive_group()
    src_manim.add_argument("--in-json", type=Path, default=None, help="Load matchings from JSON file.")
    src_manim.add_argument("--in-txt", type=Path, default=None, help="Load matchings from TXT file.")
    p_manim.add_argument(
        "--indices",
        type=str,
        default=None,
        help="Comma-separated indices to show, e.g. 0,1,7,10",
    )
    p_manim.add_argument(
        "--ranges",
        type=str,
        default=None,
        help="Comma-separated slice ranges, e.g. 0:10,50:60 or 10:100:2",
    )
    p_manim.add_argument("--cols", type=int, default=12, help="Number of columns in the grid.")
    p_manim.add_argument("--out", type=Path, required=True, help="Output image path (png).")
    p_manim.add_argument("--labels", action="store_true", help="Show point labels (can be cluttered).")
    p_manim.add_argument("--no-titles", action="store_true", help="Hide tile titles (#index).")
    p_manim.add_argument(
        "--quality",
        type=str,
        default="medium_quality",
        help="Manim quality preset (e.g. low_quality, medium_quality, high_quality).",
    )
    p_manim.add_argument("--pixel-width", type=int, default=None)
    p_manim.add_argument("--pixel-height", type=int, default=None)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.cmd == "generate":
        n: int = args.n
        prefix = args.out_prefix or Path(f"matchings_n{n}")
        txt_path = prefix.with_suffix(".txt")
        json_path = prefix.with_suffix(".json")

        matchings = iter_non_crossing_matchings(n)
        if args.limit is not None:
            if args.limit < 0:
                raise SystemExit("--limit must be >= 0")
            matchings = islice(matchings, args.limit)

        # We need two passes, so materialize only if limited; otherwise generate twice.
        if args.limit is not None:
            cached = list(matchings)
            write_matchings_txt(txt_path, cached)
            write_matchings_json(json_path, cached)
        else:
            write_matchings_txt(txt_path, iter_non_crossing_matchings(n))
            write_matchings_json(json_path, iter_non_crossing_matchings(n))

        print(f"Wrote {txt_path}")
        print(f"Wrote {json_path}")
        return

    if args.cmd == "viz":
        show_labels = not args.no_labels
        idx: int = args.index
        if idx < 0:
            raise SystemExit("--index must be >= 0")

        if args.in_json is not None:
            matchings = read_matchings_json(args.in_json)
            try:
                m = matchings[idx]
            except IndexError as e:
                raise SystemExit("Index out of range for file") from e
        elif args.in_txt is not None:
            matchings = list(read_matchings_txt(args.in_txt))
            try:
                m = matchings[idx]
            except IndexError as e:
                raise SystemExit("Index out of range for file") from e
        else:
            if args.n is None:
                raise SystemExit("Provide --n when not using --in-json/--in-txt")
            m = nth_non_crossing_matching(args.n, idx)

        fig, _ax = draw_matching(m, style=args.style, show_labels=show_labels)
        save_or_show(fig, args.out_image)
        return

    if args.cmd == "viz-one":
        m = parse_matching_text(args.pairs)
        fig, _ax = draw_matching(m, style=args.style, show_labels=not args.no_labels)
        save_or_show(fig, args.out_image)
        return

    if args.cmd == "viz-many":
        show_point_labels = bool(args.labels)
        show_titles = not bool(args.no_titles)

        # Load/generate matchings and determine max_count for slice bounds.
        if args.in_json is not None:
            matchings = read_matchings_json(args.in_json)
            max_count = len(matchings)
            try:
                wanted = resolve_wanted_indices(
                    indices=args.indices, ranges=args.ranges, max_count=max_count
                )
            except ValueError as e:
                raise SystemExit(str(e)) from e
            indexed = select_from_sequence(matchings, wanted)
        elif args.in_txt is not None:
            matchings = list(read_matchings_txt(args.in_txt))
            max_count = len(matchings)
            try:
                wanted = resolve_wanted_indices(
                    indices=args.indices, ranges=args.ranges, max_count=max_count
                )
            except ValueError as e:
                raise SystemExit(str(e)) from e
            indexed = select_from_sequence(matchings, wanted)
        else:
            if args.n is None:
                raise SystemExit("Provide --n when not using --in-json/--in-txt")
            n: int = args.n
            max_count = catalan_number(n)
            try:
                wanted = resolve_wanted_indices(
                    indices=args.indices, ranges=args.ranges, max_count=max_count
                )
            except ValueError as e:
                raise SystemExit(str(e)) from e
            indexed = select_from_iter(iter_non_crossing_matchings(n), wanted)

        k = len(indexed)
        if k > 200 and args.out_image is None:
            print(
                f"Warning: displaying {k} matchings in one figure may be slow/cluttered.",
            )

        fig, _axes = draw_many_matchings(
            indexed,
            style=args.style,
            cols=args.cols,
            show_point_labels=show_point_labels,
            show_titles=show_titles,
        )
        save_or_show(fig, args.out_image)
        return

    if args.cmd == "manim-grid":
        show_point_labels = bool(args.labels)
        show_titles = not bool(args.no_titles)

        if args.in_json is not None:
            matchings = read_matchings_json(args.in_json)
            max_count = len(matchings)
            try:
                wanted = resolve_wanted_indices(
                    indices=args.indices, ranges=args.ranges, max_count=max_count
                )
            except ValueError as e:
                raise SystemExit(str(e)) from e
            indexed = select_from_sequence(matchings, wanted)
        elif args.in_txt is not None:
            matchings = list(read_matchings_txt(args.in_txt))
            max_count = len(matchings)
            try:
                wanted = resolve_wanted_indices(
                    indices=args.indices, ranges=args.ranges, max_count=max_count
                )
            except ValueError as e:
                raise SystemExit(str(e)) from e
            indexed = select_from_sequence(matchings, wanted)
        else:
            if args.n is None:
                raise SystemExit("Provide --n when not using --in-json/--in-txt")
            n: int = args.n
            max_count = catalan_number(n)
            try:
                wanted = resolve_wanted_indices(
                    indices=args.indices, ranges=args.ranges, max_count=max_count
                )
            except ValueError as e:
                raise SystemExit(str(e)) from e
            indexed = select_from_iter(iter_non_crossing_matchings(n), wanted)

        opts = ManimGridRenderOptions(
            out=args.out,
            cols=args.cols,
            style=args.style,
            show_point_labels=show_point_labels,
            show_titles=show_titles,
            quality=args.quality,
            pixel_width=args.pixel_width,
            pixel_height=args.pixel_height,
        )
        try:
            render_grid_matchings(indexed, options=opts)
        except ImportError as e:
            raise SystemExit(str(e)) from e
        return

    raise SystemExit("Unknown command")
