#!/usr/bin/env python3
"""Safe areas and layout grids for video frames, in pixels.

  grid    print the safe rectangle and the column/row cells, optionally as an SVG overlay
  check   fail if any rectangle in a JSON file leaves the safe rectangle
  presets list the built-in safe-area presets and where each figure comes from

Standard library only. Exit codes: 0 ok, 1 a rectangle is outside, 2 bad input.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

# Insets are fractions of the frame: top and bottom of the height, left and right of the width.
PRESETS = {
    "ebu-r95-graphics": {"top": 0.05, "right": 0.05, "bottom": 0.05, "left": 0.05,
                         "source": "EBU R 95 v1.1 graphics safe area, 16:9 broadcast"},
    "ebu-r95-action": {"top": 0.035, "right": 0.035, "bottom": 0.035, "left": 0.035,
                       "source": "EBU R 95 v1.1 action safe area, 16:9 broadcast"},
    "social-9x16-working": {"top": 0.14, "right": 0.06, "bottom": 0.35, "left": 0.06,
                            "source": "working margins widely reported for 9:16 Reels ads; not confirmed "
                                      "against a platform document, so check the current ad preview"},
}


def safe_rect(width: int, height: int, preset: str = "ebu-r95-graphics",
              insets: tuple[float, float, float, float] | None = None) -> dict:
    """Whole-pixel safe rectangle. Insets round up, so the rectangle never exceeds the limit."""
    if width < 1 or height < 1:
        raise ValueError("width and height must be positive")
    if insets is None:
        if preset not in PRESETS:
            raise ValueError(f"unknown preset {preset!r}; choose from {', '.join(PRESETS)}")
        chosen = PRESETS[preset]
        insets = (chosen["top"], chosen["right"], chosen["bottom"], chosen["left"])
    top, right, bottom, left = insets
    if min(insets) < 0 or top + bottom >= 1 or left + right >= 1:
        raise ValueError("insets must be fractions that leave some space")

    def pixels(fraction: float, size: int) -> int:
        return math.ceil(fraction * size - 1e-9)

    x, y = pixels(left, width), pixels(top, height)
    return {"x": x, "y": y, "width": width - x - pixels(right, width),
            "height": height - y - pixels(bottom, height)}


def split(start: int, length: int, parts: int, gutter: int) -> list[tuple[int, int]]:
    """Divide a length into equal whole-pixel tracks; leftover pixels go to the first tracks."""
    if parts < 1 or gutter < 0:
        raise ValueError("track count must be at least 1 and the gutter 0 or more")
    usable = length - gutter * (parts - 1)
    if usable < parts:
        raise ValueError(f"{parts} tracks with a {gutter}px gutter do not fit in {length}px")
    base, extra = divmod(usable, parts)
    tracks, position = [], start
    for index in range(parts):
        size = base + (1 if index < extra else 0)
        tracks.append((position, size))
        position += size + gutter
    return tracks


def grid(rect: dict, columns: int, rows: int, gutter: int) -> list[dict]:
    """Cells in reading order."""
    xs = split(rect["x"], rect["width"], columns, gutter)
    ys = split(rect["y"], rect["height"], rows, gutter)
    return [{"column": c, "row": r, "x": x, "y": y, "width": w, "height": h}
            for r, (y, h) in enumerate(ys) for c, (x, w) in enumerate(xs)]


def outside(rects: list[dict], safe: dict) -> list[str]:
    """One message per rectangle that leaves the safe area."""
    messages = []
    for index, item in enumerate(rects):
        name = item.get("id", index)
        over = {
            "left": safe["x"] - item["x"],
            "top": safe["y"] - item["y"],
            "right": item["x"] + item["width"] - (safe["x"] + safe["width"]),
            "bottom": item["y"] + item["height"] - (safe["y"] + safe["height"]),
        }
        bad = [f"{side} by {value:g}px" for side, value in over.items() if value > 0]
        if bad:
            messages.append(f"{name}: outside the safe area ({', '.join(bad)})")
    return messages


def overlay_svg(width: int, height: int, safe: dict, cells: list[dict]) -> str:
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'viewBox="0 0 {width} {height}">',
             f'<rect width="{width}" height="{height}" fill="#101418"/>']
    for cell in cells:
        lines.append(f'<rect x="{cell["x"]}" y="{cell["y"]}" width="{cell["width"]}" height="{cell["height"]}" '
                     'fill="#5ad1c4" fill-opacity="0.16" stroke="#5ad1c4" stroke-width="2"/>')
    lines.append(f'<rect x="{safe["x"]}" y="{safe["y"]}" width="{safe["width"]}" height="{safe["height"]}" '
                 'fill="none" stroke="#ff7a59" stroke-width="4" stroke-dasharray="16 10"/>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def parse_insets(text: str) -> tuple[float, ...]:
    parts = text.split(",")
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("insets are top,right,bottom,left fractions, for example 0.1,0.05,0.2,0.05")
    return tuple(float(p) for p in parts)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    frame = argparse.ArgumentParser(add_help=False)
    frame.add_argument("--width", type=int, required=True)
    frame.add_argument("--height", type=int, required=True)
    frame.add_argument("--preset", default="ebu-r95-graphics", choices=sorted(PRESETS))
    frame.add_argument("--insets", type=parse_insets, help="override the preset: top,right,bottom,left fractions")
    g = sub.add_parser("grid", parents=[frame], help="safe rectangle and grid cells as JSON")
    g.add_argument("--columns", type=int, default=12)
    g.add_argument("--rows", type=int, default=1)
    g.add_argument("--gutter", type=int, default=24)
    g.add_argument("--svg", type=Path, help="also write an overlay to lay over a still")
    c = sub.add_parser("check", parents=[frame], help="check rectangles against the safe area")
    c.add_argument("rects", type=Path, help='JSON list of {"id","x","y","width","height"}')
    sub.add_parser("presets", help="list presets and their sources")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "presets":
        print(json.dumps(PRESETS, indent=2))
        return 0
    try:
        safe = safe_rect(args.width, args.height, args.preset, args.insets)
        if args.command == "grid":
            cells = grid(safe, args.columns, args.rows, args.gutter)
            if args.svg:
                args.svg.parent.mkdir(parents=True, exist_ok=True)
                args.svg.write_text(overlay_svg(args.width, args.height, safe, cells),
                                    encoding="utf-8", newline="\n")
            print(json.dumps({"safe": safe, "cells": cells}, indent=2))
            return 0
        rects = json.loads(args.rects.read_text(encoding="utf-8"))
        messages = outside(rects, safe)
    except (ValueError, KeyError, TypeError, OSError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    for message in messages:
        print(message)
    print(f"{len(rects) - len(messages)} of {len(rects)} rectangles inside the safe area")
    return 1 if messages else 0


if __name__ == "__main__":
    sys.exit(main())
