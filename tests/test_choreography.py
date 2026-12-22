import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import choreography as c  # noqa: E402


def test_row_each_and_amount():
    assert c.distribute(4, each=5) == [0, 5, 10, 15]
    assert c.distribute(5, amount=20) == [0, 5, 10, 15, 20]
    assert c.distribute(4, amount=12, origin="end") == [12, 8, 4, 0]


def test_center_and_edges_are_mirrored():
    assert c.distribute(5, amount=10, origin="center") == [10, 5, 0, 5, 10]
    assert c.distribute(5, amount=10, origin="edges") == [0, 5, 10, 5, 0]


def test_each_on_a_grid_is_scaled_by_the_longer_side():
    # GSAP's rule: total spread = each * max(rows, columns), not each * (count - 1).
    delays = c.distribute(12, each=2, grid=(3, 4))
    assert delays[0] == 0 and max(delays) == 8


def test_eased_distribution():
    assert c.distribute(3, amount=8, ease="power1.in") == [0, 2, 8]


@pytest.mark.parametrize("kwargs", [
    {"count": 0, "each": 1}, {"count": 3}, {"count": 3, "each": 1, "amount": 2},
    {"count": 3, "each": -1}, {"count": 9, "each": 1, "grid": (2, 2)},
    {"count": 3, "each": 1, "origin": "middle"}, {"count": 3, "each": 1, "ease": "bounce"},
])
def test_bad_stagger_input(kwargs):
    with pytest.raises(c.CueError):
        c.distribute(**kwargs)


def test_random_order_is_seeded():
    first = c.distribute(8, amount=14, origin="random", seed=3)
    assert first == c.distribute(8, amount=14, origin="random", seed=3)
    assert sorted(first) != first


@pytest.mark.parametrize("at, expected", [
    (None, 100), (30, 30), ("+=6", 106), ("-=6", 94), ("<", 40), (">", 70), ("<6", 46), (">-4", 66),
    ("<+=6", 46), ("-=50%", 90), ("<50%", 55), ("<+=50%", 50), ("+=50%", 110),
])
def test_position_parameter(at, expected):
    # timeline ends at 100, previous cue ran 40..70, the new cue lasts 20 frames
    assert c.resolve_position(at, 100, (40, 70), 20) == expected


@pytest.mark.parametrize("at", ["soon", "6", "+=", "<", "%"])
def test_bad_position(at):
    with pytest.raises(c.CueError):
        c.resolve_position(at, 100, None, 20)


def test_reading_frames():
    assert c.reading_frames("one two three four five six", 30, wps=3) == 60
    assert c.reading_frames("one", 30) == 30
    assert c.reading_frames("one two three", 30, wps=3, passes=2) == 60


def sheet(**extra):
    base = {"fps": 30, "durationInFrames": 90, "cues": [
        {"id": "a", "group": "t", "at": 0, "duration": 12, "text": "three short words"},
        {"id": "a-out", "group": "t", "kind": "exit", "at": 60, "duration": 9}]}
    base.update(extra)
    return base


def messages(result, level):
    return [p["message"] for p in result["problems"] if p["level"] == level]


def test_clean_sheet():
    result = c.schedule(sheet())
    assert result["problems"] == []
    assert result["lastMovingFrame"] == 69


def test_short_hold_is_an_error():
    broken = sheet()
    broken["cues"][1]["at"] = 30
    assert "needs 30" in messages(c.schedule(broken), "error")[0]


def test_misspelt_keys_are_rejected():
    for broken in (sheet(frames=90), sheet(rules={"wps": 2}), sheet(cues=[{"id": "a", "duration": 9, "txt": "hi"}])):
        with pytest.raises(c.CueError, match="unknown keys"):
            c.schedule(broken)


def test_exit_pairing():
    enter = {"id": "a", "at": 0, "duration": 12, "text": "three short words"}
    leave = {"id": "out", "kind": "exit", "at": 30, "duration": 8}
    unmatched = c.schedule(sheet(cues=[enter, {**leave, "group": "typo"}]))
    assert "matches no entrance" in messages(unmatched, "warn")[0]
    everything = c.schedule(sheet(cues=[enter, {**leave, "group": "*"}]))
    assert "settled for 18 frames" in messages(everything, "error")[0]
    early = c.schedule(sheet(cues=[{**enter, "text": None}, {**leave, "group": "a", "at": 6}]))
    assert "before the entrance has finished" in messages(early, "error")[0]


def test_a_group_can_enter_twice():
    result = c.schedule({"fps": 30, "durationInFrames": 200, "cues": [
        {"id": "one", "group": "g", "at": 0, "duration": 12, "text": "one"},
        {"id": "one-out", "group": "g", "kind": "exit", "at": 60, "duration": 8},
        {"id": "two", "group": "g", "at": 80, "duration": 12, "text": "two"},
        {"id": "two-out", "group": "g", "kind": "exit", "at": 150, "duration": 8}]})
    assert result["problems"] == []


def test_ease_unknown_to_the_runtime_is_reported():
    odd = sheet()
    odd["cues"][0]["ease"] = "back.out"
    assert "unsupported ease" in messages(c.schedule(odd), "warn")[0]


def test_overrun_slow_exit_and_crowding():
    result = c.schedule({"fps": 30, "durationInFrames": 20, "cues": [
        {"id": "a", "at": 0, "duration": 12},
        {"id": "b", "at": 0, "duration": 12},
        {"id": "c", "at": 0, "duration": 24},
        {"id": "a-out", "group": "a", "kind": "exit", "at": 0, "duration": 18}]})
    assert any("after the composition" in m for m in messages(result, "error"))
    assert any("slower than the entrance" in m for m in messages(result, "warn"))
    assert any("groups move at once" in m for m in messages(result, "warn"))


@pytest.mark.parametrize("path", sorted((ROOT / "examples").glob("*/*cues.json")), ids=lambda p: p.stem)
def test_committed_resolved_sheets_are_current(path):
    resolved = path.with_name(path.name.replace(".cues.json", ".resolved.json").replace("cues.json", "cues.resolved.json"))
    result = c.schedule(json.loads(path.read_text(encoding="utf-8")))
    assert result["problems"] == []
    assert json.loads(resolved.read_text(encoding="utf-8")) == result


def test_starter_template_schedules_cleanly():
    starter = json.loads((ROOT / "templates" / "starter.cues.json").read_text(encoding="utf-8"))
    assert c.schedule(starter)["problems"] == []


def test_schema_lists_exactly_the_keys_the_scheduler_reads():
    schema = json.loads((ROOT / "templates" / "cue-sheet.schema.json").read_text(encoding="utf-8"))
    cue_keys = set(schema["properties"]["cues"]["items"]["properties"])
    used = set()
    for path in [ROOT / "templates" / "starter.cues.json", *(ROOT / "examples").glob("*/*cues.json")]:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert set(data) <= set(schema["properties"])
        for cue in data["cues"]:
            used |= set(cue)
    assert used <= cue_keys


def test_cli_exit_codes(tmp_path, capsys):
    good = tmp_path / "good.json"
    good.write_text(json.dumps(sheet()), encoding="utf-8")
    assert c.main(["schedule", str(good), "--out", str(tmp_path / "out.json")]) == 0
    bad = sheet()
    bad["cues"][1]["at"] = 30
    good.write_text(json.dumps(bad), encoding="utf-8")
    assert c.main(["schedule", str(good)]) == 1
    good.write_text("{", encoding="utf-8")
    assert c.main(["schedule", str(good)]) == 2
    capsys.readouterr()
    assert c.main(["stagger", "--grid", "3x4", "--amount", "18", "--from", "center"]) == 0
    assert json.loads(capsys.readouterr().out)["spreadInFrames"] == 18
