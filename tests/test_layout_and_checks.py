import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_render  # noqa: E402
import layout  # noqa: E402
import make_preview  # noqa: E402


def test_ebu_r95_margins_at_1080p():
    assert layout.safe_rect(1920, 1080) == {"x": 96, "y": 54, "width": 1728, "height": 972}
    action = layout.safe_rect(1920, 1080, "ebu-r95-action")
    assert (action["x"], action["y"]) == (68, 38)  # 67.2 and 37.8, rounded inwards


def test_vertical_working_preset():
    rect = layout.safe_rect(1080, 1920, "social-9x16-working")
    assert rect == {"x": 65, "y": 269, "width": 950, "height": 979}


def test_grid_fills_the_rectangle_exactly():
    safe = layout.safe_rect(1920, 1080)
    cells = layout.grid(safe, 12, 3, 24)
    assert len(cells) == 36
    assert cells[0]["x"] == safe["x"]
    assert cells[11]["x"] + cells[11]["width"] == safe["x"] + safe["width"]
    assert cells[-1]["y"] + cells[-1]["height"] == safe["y"] + safe["height"]
    assert max(c["width"] for c in cells) - min(c["width"] for c in cells) <= 1
    assert layout.outside(cells, safe) == []


def test_outside_and_errors():
    safe = layout.safe_rect(1920, 1080)
    message = layout.outside([{"id": "logo", "x": 0, "y": 54, "width": 100, "height": 40}], safe)
    assert message == ["logo: outside the safe area (left by 96px)"]
    with pytest.raises(ValueError):
        layout.grid(safe, 4000, 1, 0)
    with pytest.raises(ValueError):
        layout.safe_rect(1920, 1080, "nope")


def test_content_box():
    width, height = 6, 4
    clear = bytearray(width * height * 4)
    assert check_render.content_box(bytes(clear), width, height) is None
    for x, y in ((2, 1), (4, 2)):
        clear[(y * width + x) * 4:(y * width + x) * 4 + 4] = b"\xff\xff\xff\xff"
    assert check_render.content_box(bytes(clear), width, height) == {"x": 2, "y": 1, "width": 3, "height": 2}
    flat = bytearray(b"\x10\x20\x30\xff" * (width * height))
    flat[-4:] = b"\xf0\x20\x30\xff"
    assert check_render.content_box(bytes(flat), width, height) == {"x": 5, "y": 3, "width": 1, "height": 1}


def test_contrast_known_answers():
    # Black on white is 21:1 by definition; #767676 on white is the well-known 4.54:1 grey.
    white, half = b"\xff\xff\xff\xff" * 4, b"\x00\x00\x00\xff" * 2 + b"\xff\xff\xff\xff" * 2
    assert check_render.worst_contrast(white, 2, 2, (0, 0, 2, 2), (0, 0, 0))["ratio"] == 21
    assert check_render.worst_contrast(white, 2, 2, (0, 0, 2, 2), (0x76, 0x76, 0x76))["ratio"] == 4.54
    assert check_render.worst_contrast(half, 2, 2, (0, 0, 2, 2), (255, 255, 255)) == {
        "ratio": 1.0, "worstBackground": "#ffffff"}
    assert check_render.worst_contrast(half, 2, 2, (0, 0, 2, 1), (255, 255, 255))["ratio"] == 21
    with pytest.raises(ValueError):
        check_render.worst_contrast(white, 2, 2, (1, 1, 2, 2), (0, 0, 0))
    with pytest.raises(ValueError):
        check_render.worst_contrast(b"\0" * 16, 2, 2, (0, 0, 2, 2), (0, 0, 0))


def test_probe_comparison():
    info = {"width": 960, "height": 540, "r_frame_rate": "30000/1001", "nb_read_frames": "150"}
    assert check_render.compare_probe(info, width=960, fps="30000/1001", frames=150) == []
    problems = check_render.compare_probe(info, height=1080, fps="30", bt709=True)
    assert len(problems) == 5


def test_sheet_frames_cover_both_ends():
    assert make_preview.sheet_frames(150, 6) == [0, 30, 60, 89, 119, 149]
    assert make_preview.sheet_frames(3, 9) == [0, 1, 2]
    assert make_preview.sheet_frames(10, 1) == [0]


@pytest.mark.parametrize("script", ["choreography.py", "layout.py", "check_render.py", "make_preview.py"])
def test_help(script):
    done = subprocess.run([sys.executable, str(ROOT / "scripts" / script), "--help"], capture_output=True)
    assert done.returncode == 0


@pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="FFmpeg not on PATH")
def test_ffmpeg_round_trip(tmp_path):
    video = tmp_path / "a.mkv"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=30:duration=1",
                    "-c:v", "ffv1", str(video)], check=True)
    assert check_render.main(["probe", str(video), "--width", "160", "--fps", "30", "--frames", "30"]) == 0
    assert check_render.main(["determinism", str(video), str(video)]) == 0
    other = tmp_path / "b.mkv"
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "negate", "-c:v", "ffv1", str(other)], check=True)
    assert check_render.main(["determinism", str(video), str(other)]) == 1
    still = tmp_path / "still.png"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:size=200x100",
                    "-vf", "drawbox=x=20:y=20:w=50:h=30:color=white:t=fill", "-frames:v", "1", str(still)], check=True)
    assert check_render.main(["safe", str(still)]) == 0
    assert check_render.main(["safe", str(still), "--insets", "0.3,0.1,0.1,0.1"]) == 1
    assert check_render.main(["contrast", str(still), "--text", "ffffff", "--box", "100,10,50,50"]) == 0
    assert check_render.main(["contrast", str(still), "--text", "ffffff", "--box", "10,10,50,50"]) == 1
    for name in ("gif", "sheet"):
        out = tmp_path / f"{name}.{'gif' if name == 'gif' else 'jpg'}"
        assert make_preview.main([name, str(video), str(out), "--width", "80"]) == 0
        assert out.stat().st_size > 0


def test_preset_output_is_json(capsys):
    assert layout.main(["presets"]) == 0
    assert "ebu-r95-graphics" in json.loads(capsys.readouterr().out)
