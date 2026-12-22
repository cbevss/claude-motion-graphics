#!/usr/bin/env python3
"""Frame-accurate stagger, overlap and hold timings for motion graphics.

Two commands:

  stagger   start delays for a row or grid of items, using the same distance rule
            as GSAP's distribute() so a Remotion version and a GSAP version agree
  schedule  resolve a cue sheet (JSON) with GSAP-style position strings into
            absolute frames, and report choreography problems

Standard library only. Exit codes: 0 ok, 1 the schedule has errors (or warnings
with --strict), 2 the input is invalid.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

SHEET_KEYS = {"fps", "durationInFrames", "rules", "cues"}
RULE_KEYS = {"wordsPerSecond", "readPasses", "maxMovingGroups"}
CUE_KEYS = {"id", "group", "kind", "at", "duration", "count", "ease", "text", "stagger"}
EVERY_GROUP = "*"  # an exit with this group takes everything off screen
DEFAULT_WPS = 3.0  # words per second; a working figure (180 wpm), lower it for slow audiences


class CueError(ValueError):
    """Raised for input that cannot be scheduled."""


def round_half_up(value: float) -> int:
    """Match JavaScript Math.round, so Python and JavaScript land on the same frame."""
    return math.floor(value + 0.5)


def ease_value(name: str | None, p: float) -> float:
    """GSAP ease names: none, sine, power1-power4, each with .in, .out (default) or .inOut."""
    if not name or name in ("none", "linear"):
        return p
    match = re.fullmatch(r"(sine|power[1-4])(?:\.(in|out|inOut))?", name)
    if not match:
        raise CueError(f"unsupported ease {name!r}; use none, sine or power1..power4 with .in/.out/.inOut")
    family, kind = match.group(1), match.group(2) or "out"

    def ease_in(t: float) -> float:
        if family == "sine":
            return 1.0 if t == 1 else 1 - math.cos(t * math.pi / 2)
        return t ** (int(family[-1]) + 1)

    if kind == "in":
        return ease_in(p)
    if kind == "out":
        return 1 - ease_in(1 - p)
    return ease_in(p * 2) / 2 if p < 0.5 else 1 - ease_in((1 - p) * 2) / 2


def distribute(count: int, *, each: float | None = None, amount: float | None = None,
               origin="start", grid: tuple[int, int] | None = None, axis: str | None = None,
               ease: str | None = None, seed: int = 0) -> list[float]:
    """Start offset for each item, in the same unit as `each` or `amount`.

    grid is (rows, columns), items in reading order. With `each` on a grid the total
    spread is each * max(rows, columns), which is what GSAP does: it is not the gap
    between consecutive items.
    """
    if count < 1:
        raise CueError("count must be at least 1")
    if (each is None) == (amount is None):
        raise CueError("give exactly one of each or amount")
    value = each if each is not None else amount
    if value < 0:
        raise CueError("each and amount must not be negative; use from=end to reverse the order")
    if axis not in (None, "x", "y"):
        raise CueError("axis must be x or y")
    big = 10 ** 8
    wrap = big
    if grid is not None:
        rows, wrap = int(grid[0]), int(grid[1])
        if rows < 1 or wrap < 1 or rows * wrap < count:
            raise CueError(f"grid {rows}x{wrap} cannot hold {count} items")
    if isinstance(origin, int):
        if not 0 <= origin < count:
            raise CueError(f"from index {origin} is outside 0..{count - 1}")
        origin_x = origin % wrap
        origin_y = 0 if wrap == big else origin // wrap
    else:
        ratios = {"start": 0.0, "center": 0.5, "edges": 0.5, "end": 1.0, "random": 0.0}
        if origin not in ratios:
            raise CueError("from must be start, center, edges, end, random or an item index")
        ratio = ratios[origin]
        origin_x = min(wrap, count) * ratio - 0.5
        origin_y = 0 if wrap == big else count * ratio / wrap - 0.5

    distances = []
    for index in range(count):
        x = (index % wrap) - origin_x
        y = origin_y - (index // wrap)
        distances.append(math.hypot(x, y) if axis is None else abs(y if axis == "y" else x))
    if origin == "random":
        random.Random(seed).shuffle(distances)

    if amount is not None:
        total = amount
    elif wrap > count:
        total = each * (count - 1)
    elif axis is None:
        total = each * max(wrap, count / wrap)
    else:
        total = each * (count / wrap if axis == "y" else wrap)

    low, spread = min(distances), max(distances) - min(distances)
    result = []
    for distance in distances:
        norm = (distance - low) / spread if spread else 0.0
        if origin == "edges":
            # GSAP negates the total and inverts the ease for "edges".
            value_at = total - total * (1 - ease_value(ease, 1 - norm))
        else:
            value_at = total * ease_value(ease, norm)
        result.append(round(value_at, 7))
    return result


POSITION = re.compile(r"^(?P<anchor>[<>])?(?P<sign>[+-]=)?(?P<number>-?\d+(?:\.\d+)?)?(?P<percent>%)?$")


def resolve_position(at, timeline_end: float, previous: tuple[float, float] | None, duration: float) -> float:
    """GSAP position parameter, in frames.

    None end of timeline; 40 absolute; "+=6"/"-=6" from the end; "<" start of the
    previous cue; ">" end of the previous cue; "<6", ">-6", "<+=6" offsets; a
    trailing % is a share of a duration (GSAP's rules: "<25%" uses the previous
    cue, "-=25%" and "<+=25%" use the cue being placed).
    """
    if at is None:
        return timeline_end
    if isinstance(at, (int, float)) and not isinstance(at, bool):
        return float(at)
    match = POSITION.match(str(at).replace(" ", ""))
    if not match or not (match["anchor"] or match["sign"]) or (match["sign"] and not match["number"]) \
            or (match["percent"] and not match["number"]):
        raise CueError(f"cannot read position {at!r}; use a number, +=n, -=n, <, >, <n or >n")
    anchor, sign = match["anchor"], match["sign"]
    number = float(match["number"] or 0)
    if sign == "-=":
        number = -number
    if anchor:
        if previous is None:
            raise CueError(f"position {at!r} refers to a previous cue, but this is the first one")
        base = previous[0] if anchor == "<" else previous[1]
    else:
        base = timeline_end
    if match["percent"]:
        share_of = duration if sign else previous[1] - previous[0]
        number = share_of * number / 100
    return base + number


def reading_frames(text: str, fps: float, wps: float = DEFAULT_WPS, passes: float = 1.0,
                   minimum_seconds: float = 1.0) -> int:
    """Frames a settled piece of text should stay on screen."""
    words = len(text.split())
    if wps <= 0:
        raise CueError("words per second must be positive")
    return math.ceil(max(minimum_seconds, words * passes / wps) * fps - 1e-9)


def check_keys(found: dict, allowed: set, where: str) -> None:
    """A misspelt key would otherwise switch a check off without a word."""
    unknown = set(found) - allowed
    if unknown:
        raise CueError(f"{where}: unknown keys {sorted(unknown)}; allowed are {sorted(allowed)}")


def schedule(sheet: dict) -> dict:
    """Resolve a cue sheet into absolute frames. See templates/cue-sheet.schema.json."""
    if not isinstance(sheet, dict) or not isinstance(sheet.get("cues"), list) or not sheet["cues"]:
        raise CueError("a cue sheet needs a non-empty 'cues' list")
    check_keys(sheet, SHEET_KEYS, "cue sheet")
    fps = sheet.get("fps")
    total = sheet.get("durationInFrames")
    if not isinstance(fps, (int, float)) or fps <= 0:
        raise CueError("fps must be a positive number")
    if not isinstance(total, int) or total < 1:
        raise CueError("durationInFrames must be a positive integer")
    rules = sheet.get("rules") or {}
    check_keys(rules, RULE_KEYS, "rules")
    wps = rules.get("wordsPerSecond", DEFAULT_WPS)
    max_movers = rules.get("maxMovingGroups", 2)

    cues, seen, problems = [], set(), []
    timeline_end, previous = 0.0, None
    for raw in sheet["cues"]:
        cue_id = raw.get("id")
        if not isinstance(cue_id, str) or not cue_id or cue_id in seen:
            raise CueError(f"every cue needs a unique string id (problem at {cue_id!r})")
        seen.add(cue_id)
        check_keys(raw, CUE_KEYS, cue_id)
        duration = raw.get("duration")
        if not isinstance(duration, (int, float)) or duration < 0:
            raise CueError(f"{cue_id}: duration must be a number of frames, 0 or more")
        delays = [0.0]
        stagger = raw.get("stagger")
        count = raw.get("count", 1)
        if stagger is not None:
            unknown = set(stagger) - {"each", "amount", "from", "grid", "axis", "ease", "seed"}
            if unknown:
                raise CueError(f"{cue_id}: unknown stagger keys {sorted(unknown)}")
            options = dict(stagger)
            options["origin"] = options.pop("from", "start")
            delays = distribute(count, **options)
        elif count != 1:
            raise CueError(f"{cue_id}: count {count} needs a stagger object (use each: 0 for unison)")
        span = duration + max(delays)
        start = resolve_position(raw.get("at"), timeline_end, previous, span)
        if start < 0:
            raise CueError(f"{cue_id}: starts before frame 0")
        previous = (start, start + span)
        timeline_end = max(timeline_end, start + span)
        cues.append({
            "id": cue_id,
            "kind": raw.get("kind", "enter"),
            "group": raw.get("group", cue_id),
            "start": round_half_up(start),
            "duration": round_half_up(duration),
            "delays": [round_half_up(d) for d in delays],
            "end": round_half_up(start) + round_half_up(duration) + max(round_half_up(d) for d in delays),
            "text": raw.get("text"),
            "ease": raw.get("ease"),
        })

    def report(level: str, cue_id: str, message: str) -> None:
        problems.append({"level": level, "cue": cue_id, "message": message})

    for cue in cues:
        if cue["kind"] not in ("enter", "exit", "emphasis"):
            raise CueError(f"{cue['id']}: kind must be enter, exit or emphasis")
        if cue["end"] > total:
            report("error", cue["id"], f"ends at frame {cue['end']}, after the composition's {total} frames")
        try:
            ease_value(cue["ease"], 0.5)
        except CueError as problem:
            report("warn", cue["id"], f"{problem} (GSAP may know it, but progress() in motion.mjs does not)")
        seconds = cue["duration"] / fps
        if cue["kind"] == "enter" and cue["duration"] and not 0.15 <= seconds <= 1.2:
            report("warn", cue["id"], f"entrance lasts {seconds:.2f} s; 0.3-0.8 s is the usual range on video")
        spread = max(cue["delays"]) / fps
        if spread > 1.0:
            report("warn", cue["id"], f"stagger spreads over {spread:.2f} s; above about 1 s the last item feels late")

    exits = sorted((c for c in cues if c["kind"] == "exit"), key=lambda c: c["start"])
    shown = {c["group"] for c in cues if c["kind"] != "exit"}
    for cue in exits:
        if cue["group"] != EVERY_GROUP and cue["group"] not in shown:
            report("warn", cue["id"], f"exit group {cue['group']!r} matches no entrance, so no hold is measured "
                                      'against it; use the entrance\'s group, or "*" to take everything off')
    for cue in cues:
        if cue["kind"] != "enter":
            continue
        # The first exit at or after this entrance, so a group may enter and leave more than once.
        leaving = next((e for e in exits if e["group"] in (cue["group"], EVERY_GROUP)
                        and e["start"] >= cue["start"]), None)
        if leaving and leaving["duration"] > cue["duration"]:
            report("warn", leaving["id"], f"exit ({leaving['duration']} f) is slower than the entrance ({cue['duration']} f)")
        if leaving and leaving["start"] < cue["end"]:
            report("error", cue["id"], f"exit {leaving['id']} starts before the entrance has finished")
        elif cue["text"]:
            off = leaving["start"] if leaving else total
            settled = off - cue["end"]
            needed = reading_frames(cue["text"], fps, wps, rules.get("readPasses", 1.0))
            if settled < needed:
                report("error", cue["id"], f"text is settled for {settled} frames but needs {needed}")

    for frame in range(total):
        moving = sorted({c["group"] for c in cues if c["start"] <= frame < c["end"]})
        if len(moving) > max_movers:
            report("warn", moving[0], f"{len(moving)} groups move at once from frame {frame} ({', '.join(moving)})")
            break

    return {
        "fps": fps,
        "durationInFrames": total,
        "lastMovingFrame": max(c["end"] for c in cues),
        "cues": cues,
        "problems": problems,
    }


def parse_grid(text: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d+)x(\d+)", text)
    if not match:
        raise argparse.ArgumentTypeError("grid is ROWSxCOLUMNS, for example 3x4")
    return int(match[1]), int(match[2])


def parse_from(text: str):
    return int(text) if text.isdigit() else text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    stagger = sub.add_parser("stagger", help="start delays, in frames, for a row or grid of items")
    stagger.add_argument("--count", type=int, help="number of items (default: rows x columns of --grid)")
    spread = stagger.add_mutually_exclusive_group(required=True)
    spread.add_argument("--each", type=float, help="GSAP 'each', in frames")
    spread.add_argument("--amount", type=float, help="total spread from first start to last start, in frames")
    stagger.add_argument("--from", dest="origin", type=parse_from, default="start",
                         help="start, center, edges, end, random or an index")
    stagger.add_argument("--grid", type=parse_grid, help="ROWSxCOLUMNS")
    stagger.add_argument("--axis", choices=["x", "y"])
    stagger.add_argument("--ease", help="distribution ease, for example power2.in")
    stagger.add_argument("--seed", type=int, default=0, help="seed for --from random")
    plan = sub.add_parser("schedule", help="resolve a cue sheet into frames and check it")
    plan.add_argument("sheet", type=Path, help="cue sheet JSON")
    plan.add_argument("--out", type=Path, help="write the resolved JSON here instead of printing it")
    plan.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "stagger":
            count = args.count if args.count is not None else (args.grid[0] * args.grid[1] if args.grid else None)
            if count is None:
                raise CueError("give --count or --grid")
            delays = distribute(count, each=args.each, amount=args.amount, origin=args.origin,
                                grid=args.grid, axis=args.axis, ease=args.ease, seed=args.seed)
            frames = [round_half_up(d) for d in delays]
            print(json.dumps({"delaysInFrames": frames, "spreadInFrames": max(frames)}))
            return 0
        sheet = json.loads(args.sheet.read_text(encoding="utf-8"))
        result = schedule(sheet)
    except (CueError, TypeError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError) as problem:
        print(f"error: cannot read the cue sheet: {problem}", file=sys.stderr)
        return 2
    text = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {args.out.as_posix()}: {len(result['cues'])} cues, last movement ends at frame "
              f"{result['lastMovingFrame']} of {result['durationInFrames']}")
    else:
        print(text, end="")
    for item in result["problems"]:
        print(f"{item['level']}: {item['cue']}: {item['message']}", file=sys.stderr)
    failed = any(p["level"] == "error" or args.strict for p in result["problems"])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
