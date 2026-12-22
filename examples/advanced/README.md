# Advanced: cue-sheet-driven spot in two formats

A five-second spot for a fictional trail trust: headline, twelve tiles revealing from the centre, one tile taking focus, a stat plate, then a coordinated exit. One component (`GridSpot.jsx`) renders 16:9 and 9:16 with different grids and safe areas and the same timing.

`grid-reveal.html` is the tile stagger written directly in GSAP with `stagger: {grid: [3, 4], from: 'center', amount}`, using the numbers from `landscape.cues.json`.

## Commands

From `examples/` after `npm install`:

```bash
python ../scripts/choreography.py schedule advanced/landscape.cues.json --out advanced/landscape.resolved.json
python ../scripts/choreography.py schedule advanced/portrait.cues.json --out advanced/portrait.resolved.json
npx remotion render remotion/index.jsx GridSpot out/grid-spot.mp4 --scale=0.5 --color-space=bt709 --image-format=png
npx remotion render remotion/index.jsx GridSpotVertical out/grid-spot-vertical.mp4 --scale=0.5 --color-space=bt709 --image-format=png
node ../scripts/capture_timeline.mjs advanced/grid-reveal.html out/grid-reveal-gsap.mp4 --scale 0.5
```

Safe-area check, on full-size transparent stills. Put `{"transparent": true}` in `out/transparent.json`:

```bash
npx remotion still remotion/index.jsx GridSpotVertical out/v.png --frame=90 --props=out/transparent.json
python ../scripts/check_render.py safe out/v.png --preset social-9x16-working
npx remotion still remotion/index.jsx GridSpot out/l.png --frame=90 --props=out/transparent.json
python ../scripts/check_render.py safe out/l.png --preset ebu-r95-graphics
```

## Expected result

A 960x540 and a 540x960 video of 150 frames, a 60-frame GSAP capture, and both safe-area checks passing. The bottom third of the vertical version is empty by design: platform interface sits there.

## Status

Tested: Remotion 4.0.551, GSAP 3.15.1, FFmpeg 9.1, Windows 11, installed Chrome.
