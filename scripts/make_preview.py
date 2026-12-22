#!/usr/bin/env python3
"""Turn a render into a small review file with FFmpeg.

  gif    animated GIF with a per-clip palette
  sheet  contact sheet of evenly spaced frames, to review choreography at a glance

FFmpeg and ffprobe come from PATH or the FFMPEG and FFPROBE environment variables.
Exit codes: 0 ok, 2 cannot run.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from check_render import ToolError, find_tool, probe, run


def sheet_frames(total: int, count: int) -> list[int]:
    """Evenly spaced frame numbers, always including the first and last."""
    if total < 1 or count < 1:
        raise ValueError("total and count must be positive")
    count = min(count, total)
    if count == 1:
        return [0]
    return [(i * (total - 1) + (count - 1) // 2) // (count - 1) for i in range(count)]


def gif_filter(width: int, fps: float, colours: int) -> str:
    return (f"fps={fps:g},scale={width}:-2:flags=lanczos,split[a][b];"
            f"[a]palettegen=max_colors={colours}:stats_mode=diff[p];"
            f"[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("gif", "sheet"):
        item = sub.add_parser(name)
        item.add_argument("video", type=Path)
        item.add_argument("output", type=Path)
        item.add_argument("--width", type=int, default=480, help="width of the GIF, or of one sheet tile")
    sub.choices["gif"].add_argument("--fps", type=float, default=15)
    sub.choices["gif"].add_argument("--colours", type=int, default=128)
    sub.choices["sheet"].add_argument("--count", type=int, default=9)
    sub.choices["sheet"].add_argument("--columns", type=int, default=3)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        ffmpeg = find_tool("ffmpeg", None)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        base = [ffmpeg, "-v", "error", "-y", "-i", str(args.video)]
        if args.command == "gif":
            run(base + ["-filter_complex", gif_filter(args.width, args.fps, args.colours), "-loop", "0",
                        str(args.output)])
        else:
            total = int(probe(find_tool("ffprobe", None), args.video)["nb_read_frames"])
            frames = sheet_frames(total, args.count)
            picks = "+".join(f"eq(n\\,{n})" for n in frames)
            rows = -(-len(frames) // args.columns)
            run(base + ["-vf", f"select='{picks}',scale={args.width}:-2,"
                               f"tile={args.columns}x{rows}:padding=4:margin=4:color=0x808080",
                        "-frames:v", "1", "-update", "1", "-q:v", "3", str(args.output)])
            print("frames: " + " ".join(map(str, frames)))
    except (ToolError, ValueError, KeyError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    print(f"wrote {args.output.as_posix()} ({args.output.stat().st_size / 1024:.0f} kB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
