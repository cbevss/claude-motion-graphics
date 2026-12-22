# Basic: lower third

A name and role over a procedural background, built twice from one cue sheet: as a Remotion composition (`LowerThird.jsx`) and as a plain GSAP page (`lower-third.html`).

Demonstrates: safe-area anchoring, plate wipe, type rising out of a mask, reversed exit order, and a hold long enough for two readings (98 settled frames or more per line, against 40 required).

## Commands

Run from `examples/` after `npm install`. `python` needs no packages; FFmpeg must be on PATH for the capture.

```bash
python ../scripts/choreography.py schedule basic/cues.json --out basic/cues.resolved.json
npx remotion render remotion/index.jsx LowerThird out/lower-third.mp4 --scale=0.5 --color-space=bt709 --image-format=png
node ../scripts/capture_timeline.mjs basic/lower-third.html out/lower-third-gsap.mp4 --scale 0.5
python ../scripts/check_render.py probe out/lower-third.mp4 --width 960 --height 540 --fps 30 --frames 150 --bt709
```

## Expected result

Two 960x540, 30 fps, 150-frame H.264 files, tagged bt709. Layout and timing match; anti-aliasing at text edges differs (PSNR between the two was about 36 dB here).

## Status

Tested: Remotion 4.0.551, GSAP 3.15.1, Node 26.15.1, FFmpeg 9.1, Windows 11, rendering with an installed Chrome (`--browser-executable` and `--chrome-mode=chrome-for-testing` added to the commands above). Renders with `--concurrency=1` and `2` were frame-identical; the GSAP capture was identical forwards and reversed.
