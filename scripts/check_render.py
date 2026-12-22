#!/usr/bin/env python3
"""Quality checks on rendered motion graphics, using FFmpeg and ffprobe.

  probe        compare size, frame rate, frame count and colour tags with what you expect
  determinism  decode two renders of the same composition and compare every frame
  safe         find the bounding box of the drawn pixels in a still and test it
               against a safe area (render the still on a transparent or flat background)
  contrast     WCAG contrast of a text colour against the worst background pixel
               in a box (give a frame of the background and plate without the text)

FFmpeg and ffprobe are found on PATH, or through --ffmpeg/--ffprobe or the FFMPEG
and FFPROBE environment variables. Exit codes: 0 pass, 1 fail, 2 cannot run.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from layout import PRESETS, outside, parse_insets, safe_rect


class ToolError(RuntimeError):
    pass


def find_tool(name: str, explicit: str | None) -> str:
    wanted = explicit or os.environ.get(name.upper()) or name
    found = shutil.which(wanted)
    if not found:
        raise ToolError(f"{name} not found; put it on PATH, pass --{name} or set {name.upper()}")
    return found


def run(command: list[str]) -> bytes:
    done = subprocess.run(command, capture_output=True)
    if done.returncode:
        raise ToolError(done.stderr.decode("utf-8", "replace").strip() or f"{command[0]} failed")
    return done.stdout


def probe(ffprobe: str, path: Path) -> dict:
    out = run([ffprobe, "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
               "stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_read_frames,color_space,"
               "color_primaries,color_transfer,color_range", "-of", "json", str(path)])
    streams = json.loads(out).get("streams")
    if not streams:
        raise ToolError(f"{path.name} has no video stream")
    return streams[0]


def compare_probe(info: dict, *, width=None, height=None, fps=None, frames=None, bt709=False) -> list[str]:
    """Pure comparison, so it can be tested without ffprobe."""
    problems = []
    if width is not None and info.get("width") != width:
        problems.append(f"width is {info.get('width')}, expected {width}")
    if height is not None and info.get("height") != height:
        problems.append(f"height is {info.get('height')}, expected {height}")
    if fps is not None and Fraction(info.get("r_frame_rate", "0/1")) != Fraction(fps):
        problems.append(f"frame rate is {info.get('r_frame_rate')}, expected {fps}")
    if frames is not None and int(info.get("nb_read_frames", 0)) != frames:
        problems.append(f"{info.get('nb_read_frames')} frames, expected {frames}")
    if bt709:
        for key in ("color_space", "color_primaries", "color_transfer"):
            if info.get(key) != "bt709":
                problems.append(f"{key} is {info.get(key, 'untagged')}, expected bt709")
    return problems


def frame_hashes(ffmpeg: str, path: Path) -> list[str]:
    out = run([ffmpeg, "-v", "error", "-i", str(path), "-map", "0:v:0", "-f", "framemd5", "-"])
    return [line.rsplit(",", 1)[1].strip() for line in out.decode().splitlines()
            if line and not line.startswith("#")]


def content_box(rgba: bytes, width: int, height: int, tolerance: int = 8) -> dict | None:
    """Bounding box of pixels that differ from the background.

    If the top-left pixel is transparent, anything with alpha above the tolerance
    counts; otherwise anything whose RGB differs from the top-left pixel.
    """
    if len(rgba) != width * height * 4:
        raise ValueError("pixel buffer does not match the frame size")
    background = rgba[:4]
    transparent = background[3] <= tolerance
    left, top, right, bottom = width, height, -1, -1
    stride = width * 4
    flat_row = background * width
    for y in range(height):
        row = rgba[y * stride:(y + 1) * stride]
        if row == flat_row:
            continue
        for x in range(width):
            pixel = row[x * 4:x * 4 + 4]
            if transparent:
                drawn = pixel[3] > tolerance
            else:
                drawn = any(abs(pixel[i] - background[i]) > tolerance for i in range(3))
            if drawn:
                left, right = min(left, x), max(right, x)
                top, bottom = min(top, y), max(bottom, y)
    if right < 0:
        return None
    return {"x": left, "y": top, "width": right - left + 1, "height": bottom - top + 1}


def luminance(rgb) -> float:
    """WCAG relative luminance of 8-bit sRGB."""
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb)]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def worst_contrast(rgba: bytes, width: int, height: int, box: tuple[int, int, int, int], text) -> dict:
    """Lowest contrast ratio between a text colour and any pixel in the box."""
    x, y, w, h = box
    if w < 1 or h < 1 or x < 0 or y < 0 or x + w > width or y + h > height:
        raise ValueError(f"box {x},{y},{w},{h} does not fit in a {width}x{height} frame")
    pixels = set()
    for row in range(y, y + h):
        line = rgba[(row * width + x) * 4:(row * width + x + w) * 4]
        pixels.update(line[i:i + 4] for i in range(0, len(line), 4))
    if any(p[3] < 255 for p in pixels):
        raise ValueError("the box has transparent pixels; composite the graphic over its background first")
    own = luminance(text)

    def ratio(pixel) -> float:
        other = luminance(pixel[:3])
        return (max(own, other) + 0.05) / (min(own, other) + 0.05)

    worst = min(sorted(pixels), key=ratio)
    return {"ratio": round(ratio(worst), 2), "worstBackground": "#" + worst[:3].hex()}


def parse_colour(text: str) -> tuple[int, ...]:
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", text):
        raise argparse.ArgumentTypeError("colour is RRGGBB in hex, for example f4f1ea")
    return tuple(bytes.fromhex(text.lstrip("#")))


def parse_box(text: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d+,\d+,\d+,\d+", text):
        raise argparse.ArgumentTypeError("box is x,y,width,height in whole pixels")
    return tuple(int(n) for n in text.split(","))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--ffmpeg", help="path to ffmpeg")
    parser.add_argument("--ffprobe", help="path to ffprobe")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("probe", help="check stream properties")
    p.add_argument("video", type=Path)
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--fps", help="for example 30 or 30000/1001")
    p.add_argument("--frames", type=int)
    p.add_argument("--bt709", action="store_true", help="require bt709 matrix, primaries and transfer tags")
    d = sub.add_parser("determinism", help="compare two renders frame by frame")
    d.add_argument("first", type=Path)
    d.add_argument("second", type=Path)
    s = sub.add_parser("safe", help="test a still against a safe area")
    s.add_argument("still", type=Path)
    s.add_argument("--preset", default="ebu-r95-graphics", choices=sorted(PRESETS))
    s.add_argument("--insets", type=parse_insets, help="override the preset: top,right,bottom,left fractions")
    s.add_argument("--tolerance", type=int, default=8, help="0-255 difference treated as background")
    k = sub.add_parser("contrast", help="contrast of a text colour against a background frame")
    k.add_argument("still", type=Path)
    k.add_argument("--text", type=parse_colour, required=True, help="text colour, RRGGBB")
    k.add_argument("--box", type=parse_box, required=True, help="x,y,width,height the text will cover")
    k.add_argument("--minimum", type=float, default=4.5, help="4.5 for normal text (default), 3 for large text")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "probe":
            info = probe(find_tool("ffprobe", args.ffprobe), args.video)
            problems = compare_probe(info, width=args.width, height=args.height, fps=args.fps,
                                     frames=args.frames, bt709=args.bt709)
            print(json.dumps({"stream": info, "problems": problems}, indent=2))
            return 1 if problems else 0
        if args.command == "determinism":
            ffmpeg = find_tool("ffmpeg", args.ffmpeg)
            first, second = frame_hashes(ffmpeg, args.first), frame_hashes(ffmpeg, args.second)
            differing = [i for i, (a, b) in enumerate(zip(first, second)) if a != b]
            same = len(first) == len(second) and not differing and bool(first)
            print(json.dumps({"framesFirst": len(first), "framesSecond": len(second),
                              "differingFrames": differing[:20], "identical": same}))
            return 0 if same else 1
        ffmpeg = find_tool("ffmpeg", args.ffmpeg)
        info = probe(find_tool("ffprobe", args.ffprobe), args.still)
        width, height = info["width"], info["height"]
        rgba = run([ffmpeg, "-v", "error", "-i", str(args.still), "-frames:v", "1",
                    "-f", "rawvideo", "-pix_fmt", "rgba", "-"])
        if args.command == "contrast":
            result = worst_contrast(rgba, width, height, args.box, args.text)
            failed = result["ratio"] < args.minimum
            print(json.dumps({**result, "minimum": args.minimum, "pass": not failed}))
            return 1 if failed else 0
        box = content_box(rgba, width, height, args.tolerance)
        safe = safe_rect(width, height, args.preset, args.insets)
        problems = ["nothing is drawn in this still"] if box is None else outside([{"id": "content", **box}], safe)
        print(json.dumps({"content": box, "safe": safe, "problems": problems}))
        return 1 if problems else 0
    except (ToolError, ValueError, ZeroDivisionError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
