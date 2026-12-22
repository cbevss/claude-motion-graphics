"""The JavaScript modules and GSAP itself must agree with the Python planner.

The first two tests need Node. The GSAP comparisons also need the example
dependencies (npm install in examples/) and are skipped without them.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
sys.path.insert(0, str(ROOT / "scripts"))
import choreography as c  # noqa: E402
import layout  # noqa: E402

NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="Node is not installed")
needs_gsap = pytest.mark.skipif(NODE is None or not (EXAMPLES / "node_modules" / "gsap").is_dir(),
                                reason="run npm install in examples/ to compare against GSAP")


def node(script, data, module=False):
    command = [NODE] + (["--input-type=module"] if module else []) + ["-e", script]
    done = subprocess.run(command, input=json.dumps(data), capture_output=True, text=True, cwd=EXAMPLES)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


@needs_node
def test_layout_twin_matches_python():
    sizes = [(1920, 1080), (1080, 1920), (1080, 1080), (1281, 719)]
    cases = [[w, h, preset] for w, h in sizes for preset in layout.PRESETS]
    script = ("import {safeRect, grid} from './lib/layout.mjs'; import fs from 'node:fs';"
              "const cases = JSON.parse(fs.readFileSync(0, 'utf8'));"
              "console.log(JSON.stringify(cases.map(([w, h, p]) => {const r = safeRect(w, h, p);"
              "return [r, grid(r, 5, 3, 17)];})));")
    for (w, h, preset), (rect, cells) in zip(cases, node(script, cases, module=True)):
        expected = layout.safe_rect(w, h, preset)
        assert rect == expected
        assert cells == layout.grid(expected, 5, 3, 17)


EASES = ["none"] + [f"{f}{k}" for f in ("sine", "power1", "power2", "power3", "power4")
                    for k in ("", ".in", ".out", ".inOut")]
POINTS = [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]


@needs_node
def test_motion_eases_match_python():
    script = ("import {ease} from './lib/motion.mjs'; import fs from 'node:fs';"
              "const d = JSON.parse(fs.readFileSync(0, 'utf8'));"
              "console.log(JSON.stringify(d.eases.map((n) => d.points.map(ease(n)))));")
    for name, values in zip(EASES, node(script, {"eases": EASES, "points": POINTS}, module=True)):
        assert values == pytest.approx([c.ease_value(name, p) for p in POINTS], abs=1e-9), name


@needs_gsap
def test_eases_match_gsap():
    script = ("const {gsap} = require('gsap'); const d = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
              "console.log(JSON.stringify(d.eases.map((n) => d.points.map(gsap.parseEase(n)))));")
    for name, values in zip(EASES, node(script, {"eases": EASES, "points": POINTS})):
        assert values == pytest.approx([c.ease_value(name, p) for p in POINTS], abs=1e-9), name


@needs_gsap
def test_stagger_matches_gsap_distribute():
    cases = []
    for count, grid in [(1, None), (2, None), (7, None), (12, (3, 4)), (12, (4, 3)), (10, (3, 4)), (35, (5, 7))]:
        for origin in ["start", "center", "edges", "end", min(5, count - 1)]:
            for axis in [None, "x", "y"] if grid else [None]:
                for mode, value in [("each", 0.5), ("amount", 2.0)]:
                    for ease in [None, "power2.in", "sine.inOut"]:
                        cases.append({"count": count, "grid": grid, "origin": origin, "axis": axis,
                                      "mode": mode, "value": value, "ease": ease})
    script = ("const {gsap} = require('gsap'); const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
              "console.log(JSON.stringify(cases.map((c) => {const v = {[c.mode]: c.value, from: c.origin};"
              "if (c.grid) v.grid = c.grid; if (c.axis) v.axis = c.axis; if (c.ease) v.ease = c.ease;"
              "const t = Array.from({length: c.count}, (_, i) => ({i})); const f = gsap.utils.distribute(v);"
              "return t.map((x, i) => f(i, x, t));})));")
    for case, expected in zip(cases, node(script, cases)):
        mine = c.distribute(case["count"], grid=case["grid"], origin=case["origin"], axis=case["axis"],
                            ease=case["ease"], **{case["mode"]: case["value"]})
        assert mine == pytest.approx(expected, abs=2e-6), case


@needs_gsap
def test_positions_match_a_gsap_timeline():
    positions = [None, 0, 40, "+=6", "-=6", "+=50%", "-=25%", "<", ">", "<6", ">-4", "<+=6", ">-=3",
                 "<25%", ">50%", "<+=25%", ">-=50%", "<-5", ">+=2"]
    sequences = [[[4 + (i * 7 + j * 5) % 23, None if i == 0 else positions[(j + i * (j % 5 + 1)) % len(positions)]]
                  for i in range(6)] for j in range(120)]

    def mine(sequence):
        end, previous, starts = 0.0, None, []
        for duration, at in sequence:
            start = c.resolve_position(at, end, previous, duration)
            if start < 0:
                return None  # GSAP shifts the whole timeline here; the cue sheet rejects it
            previous, end = (start, start + duration), max(end, start + duration)
            starts.append(start)
        return starts

    usable = [(s, mine(s)) for s in sequences if mine(s) is not None]
    assert len(usable) > 60
    script = ("const {gsap} = require('gsap'); const all = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
              "console.log(JSON.stringify(all.map((s) => {const tl = gsap.timeline({paused: true});"
              "return s.map(([d, at]) => {const v = {x: 1, duration: d};"
              "if (at === null) tl.to({x: 0}, v); else tl.to({x: 0}, v, at);"
              "return tl.recent().startTime();});})));")
    for (sequence, starts), expected in zip(usable, node(script, [s for s, _ in usable])):
        assert starts == pytest.approx(expected, abs=1e-6), sequence


@needs_node
def test_capture_script_help():
    done = subprocess.run([NODE, str(ROOT / "scripts" / "capture_timeline.mjs"), "--help"], capture_output=True)
    assert done.returncode == 0


@needs_node
@pytest.mark.skipif(not (ROOT / "examples" / "node_modules" / "playwright-core").exists(),
                    reason="run npm install in examples/")
def test_capture_writes_frames_and_reports_missing_files(tmp_path):
    page = """<!doctype html><body>%s<script>
    window.composition = {width: 64, height: 36, fps: 25, durationInFrames: 5, seek: (f) => { document.body.style.margin = f + 'px'; }};
    </script></body>"""
    (tmp_path / "good.html").write_text(page % "<p>x</p>", encoding="utf-8")
    (tmp_path / "bad.html").write_text(page % '<img src="gone.png">', encoding="utf-8")

    def capture(name):
        return subprocess.run([NODE, str(ROOT / "scripts" / "capture_timeline.mjs"), str(tmp_path / name),
                               str(tmp_path / "frames"), "--root", str(tmp_path), "--frames", "1-2"],
                              cwd=ROOT / "examples", capture_output=True, text=True, encoding="utf-8")

    done = capture("good.html")
    if "Chromium distribution" in done.stderr:
        pytest.skip("no installed Chrome")
    assert done.returncode == 0, done.stderr
    assert sorted(p.name for p in (tmp_path / "frames").iterdir()) == ["frame-00001.png", "frame-00002.png"]
    failed = capture("bad.html")
    assert failed.returncode == 1
    assert "404 /gone.png" in failed.stderr
