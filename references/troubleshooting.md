# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Studio preview is right, render flickers | Animation on a wall clock (CSS transition, `requestAnimationFrame`, GSAP ticker) | Derive from `useCurrentFrame()` or use `useGsapTimeline` |
| Different random layout on different frames | `Math.random()` runs separately in each render tab | `random('seed')` from `remotion` |
| First frames show a fallback font | Font not loaded when the frame was taken | `@remotion/fonts` `loadFont` or `@remotion/google-fonts`; in HTML, put `document.fonts.load(...)` in `ready` |
| `inputRange must be strictly monotonically increasing` | Two equal keyframes, often a zero-length duration | Guard zero durations (see `progress` in `motion.mjs`) |
| Opacity above 1, element keeps drifting | `interpolate` extrapolates by default | `extrapolateLeft: 'clamp', extrapolateRight: 'clamp'` |
| Animation starts late inside a `<Sequence>` | `from` subtracted twice | The child frame already starts at 0 |
| ffprobe shows `yuvj420p`, `bt470bg` | Remotion default colour handling with JPEG frames | `--color-space=bt709 --image-format=png` |
| `color_primaries` missing after your own FFmpeg encode from PNG | Output tag options did not reach the stream | Tag the frames: `-vf ...,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709` |
| `--props` rejected as invalid JSON | Inline JSON mangled by the shell, or a path that does not exist | Pass a file path |
| `useGsapTimeline` throws about plain objects | Tweening a JS object to drive a number | Use `interpolate` for numbers |
| Entrance is wrong or element visible at frame 0 (GSAP) | A later `fromTo` on the same property rendered immediately | `immediateRender: false` on the later tween |
| Capture never finishes | `seek` returned the timeline and it was awaited | Give `seek` a block body |
| `playwright-core is not installed here` | Run from a folder without the dependency | `cd` to the folder with `package.json`, `npm install` |
| Capture cannot find Chrome | No Chrome on the machine | `--channel msedge`, or install Chrome |
| `the page never set window.composition` | Script error, often a blocked path | The message includes page errors; serve from a `--root` that contains `node_modules` |
| Capture ends with `404 /path/to/file` | A font, image or script on the page is missing; the page would have rendered a fallback without complaint | Fix the path; it must be inside `--root` |
| `unknown keys` from `choreography.py` | A misspelt cue key, which would silently disable a check | Use the keys in `templates/cue-sheet.schema.json` |
| `exit group ... matches no entrance` | The exit has its own group name, so holds are measured to the end of the piece | Use the entrance's group, or `"*"` for an exit that takes everything off |
| `contrast` reports a ratio near 1 | The text itself is inside the box | Use a frame with the text removed |
| Capture differs between runs by one level | GPU gradient rasterisation | The script already passes `--disable-gpu`; keep it |
| `check_render.py safe` is 1 px over on a half-size still | Anti-aliasing and rounding at `--scale=0.5` | Test the full-size still |
| `safe` says nothing is wrong but content is huge | The still has a full-frame background, so every pixel is "content" or none differs | Render the still with a transparent background |
| Remotion downloads a browser on first render | It uses its own Chrome Headless Shell | Allow it, or pass `--browser-executable` with `--chrome-mode=chrome-for-testing` |
| Version mismatch warnings or odd errors | `remotion` packages on different versions | Pin them to one exact version; `npx remotion versions` |
| Fine lines shimmer in the H.264 file | 1-2 px strokes, 4:2:0 chroma on saturated thin shapes | 3 px or more; avoid thin saturated red on dark |
| Gradient banding | 8-bit delivery of a shallow gradient | Add fine grain, raise the contrast of the gradient, or deliver 10-bit |
