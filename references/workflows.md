# Workflows

- [Project setup](#project-setup)
- [Lower third](#lower-third)
- [Callout](#callout)
- [Stat counter and bars](#stat-counter-and-bars)
- [Grid reveal](#grid-reveal)
- [Lists, tables and leaderboards](#lists-tables-and-leaderboards)
- [GSAP inside Remotion](#gsap-inside-remotion)
- [Plain GSAP or HTML to video](#plain-gsap-or-html-to-video)
- [Alpha overlays](#alpha-overlays)
- [Variants from data](#variants-from-data)

## Project setup

Copy `examples/` out of the skill, `npm install`, then `npm run studio` for scrubbing. In an existing Remotion project add only what you need and keep every `remotion` and `@remotion/*` package on the **same exact version** (check with `npx remotion versions`).

Structure that scales:

```text
src/lib/       motion.mjs, layout.mjs, theme, fonts
src/<piece>/   Component.jsx, piece.cues.json, piece.resolved.json
src/index.jsx  registerRoot with one <Composition> per deliverable
```

Take `fps` and `durationInFrames` for each `<Composition>` from the resolved cue sheet so they cannot drift apart.

## Lower third

1. Content: name, role. Two lines, no more; cut the role down before shrinking type.
2. Anchor to the bottom-left of the safe rectangle. Move it if it covers a face, hands or on-screen text in the footage.
3. Order: accent and plate (12 frames), name (+4 frames, 14), role (+4, 14).
4. Text rises out of an `overflow: hidden` mask. The plate wipes with `clip-path: inset(0 X% 0 0)`; do not scale a plate that contains text.
5. Hold for two readings, then exit in reverse order: role, name, plate. Exits 9-10 frames.
6. Decision: over footage, keep the plate. Over a flat brand colour, the accent bar alone is enough.

See `examples/basic/`.

## Callout

1. Fix the anchor in frame coordinates. If the target moves, track it first (one `{x, y}` per frame in JSON) and interpolate the anchor; never eyeball keyframes against footage.
2. Marker ring (10 frames), leader line (14), title (12), detail (+4).
3. Route the leader as a 45-degree run plus a horizontal shelf (`calloutGeometry.mjs`), away from the subject and never across a face.
4. Draw the line with `pathLength="1"`, `stroke-dasharray="1 1"` and `stroke-dashoffset = 1 - progress`. The dash values are then independent of the real length. Do not render the path at progress 0; some renderers leave a dot with round caps.
5. One callout at a time. Retract the previous one (label first, then line, then marker) before opening the next.

## Stat counter and bars

1. Get the data as JSON with unit and locale. Sum and maximum are computed in the component, not typed.
2. Size the headline figure from the **final** string so it cannot grow into the chart.
3. `font-variant-numeric: tabular-nums` and a fixed-width box, so digits do not shuffle.
4. Count with `Math.round(total * progress)` and format with `Intl.NumberFormat(locale)`. Pass the locale explicitly; the default follows the machine.
5. Bars start at zero height and share one scale. Stagger 4-6 frames; end the counter on the frame the last bar lands.
6. Highlight one bar with the accent colour. The rest share one colour.
7. Verify the settled frame against the source figures.

See `examples/intermediate/StatCounter.jsx`; swap data with `--props=intermediate/alt.data.json`.

## Grid reveal

1. Build cells with `grid(safeRect(...), columns, rows, gutter)`. For 9:16 use fewer columns and the vertical preset.
2. Stagger with `amount` (18 frames for 12 tiles), `from: center` when the grid is the subject, `from: <index>` when one tile is.
3. Scale from 0.86, not from 0: large tiles popping from nothing look like errors.
4. After the reveal, give one tile focus: dim the others to about 35%, outline the chosen one. Colour change alone is too weak.
5. Exit with a shorter spread (`from: edges`, 6 frames).

See `examples/advanced/`.

## Lists, tables and leaderboards

1. One cue for the rows, with `count` and `stagger: {"amount": 12-18}`; read each row's start from the resolved `delays` (GSAP: `stagger: (i) => cue.delays[i] / fps`), so the planner stays the only source of timing.
2. Put all the row text in that cue's `text`. The planner then measures the hold from the landing of the **last** row, which is strict but right for a table people compare. Five rows of rank, name and gap are 15 words: 150 frames at 25 fps and 2.5 words per second. If that is too long, cut columns or rows before cutting the hold.
3. Names left-aligned, numbers right-aligned in `tabular-nums`, one fixed number of decimals and the same sign convention in every row.
4. Mark the leader with one accent after the rows have landed, not during.

## GSAP inside Remotion

```jsx
const scope = useGsapTimeline(({timeline, selector}) => {
  timeline.fromTo(selector('[data-title]'), {yPercent: 105}, {yPercent: 0, duration: 14 / fps, ease: 'power3.out'}, 10 / fps);
}, {dependencies: [fps]});
return <AbsoluteFill ref={scope}>...</AbsoluteFill>;
```

The hook (Remotion 4.0.517 and later, `gsap >=3.12 <4`) creates a paused timeline and seeks it from the frame. It throws on playback or seek calls, callbacks, async builders, plain-object tween targets, `stagger: {from: 'random'}`, `"random(...)"` strings, `repeatRefresh`, and tweens created outside the given timeline; its documentation says GSAP plugins are not supported. For numbers (counters), use `interpolate` with `useCurrentFrame()` instead.

GSAP durations are seconds: divide frames by `fps`.

## Plain GSAP or HTML to video

The page contract:

```js
window.composition = {
  width: 1920, height: 1080, fps: 30, durationInFrames: 150,
  ready: document.fonts.load('800 68px InterLocal'),   // optional promise
  seek: (frame) => { tl.seek(frame / 30); },            // braces: do not return the timeline
};
```

Then, from a folder where `playwright-core` is installed and that contains the page's assets:

```bash
node "${CLAUDE_SKILL_DIR}/scripts/capture_timeline.mjs" basic/lower-third.html out/third.mp4 --scale 0.5
```

The script serves the folder on 127.0.0.1 (file URLs block web fonts and modules), screenshots each frame in headless Chrome and pipes PNGs to FFmpeg. `--reverse` captures backwards; the result must be identical, which catches `seek` functions that depend on the previous frame.

Capture takes several times real time. It disables the GPU because GPU-rasterised gradients differed by one level between runs on the test machine. It does not capture audio, `<video>` seeking or WebGL; use Remotion for those.

## Alpha overlays

Render with a transparent background (`transparent: true` prop in the examples):

| Target | Flags | Result checked here |
|---|---|---|
| Editors (Premiere, Resolve, Final Cut) | `--codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png --color-space=bt709` | `prores`, ffprobe reports `yuva444p12le` |
| Web | `--codec=vp9 --pixel-format=yuva420p --image-format=png --color-space=bt709` | `vp9`, `yuv420p` with `ALPHA_MODE=1` (alpha is carried separately) |
| GSAP page | `capture_timeline.mjs page.html out.mov` with no page background | `prores`, `yuva444p12le` |

Without `--color-space=bt709` both Remotion exports came out with the matrix untagged here. A VP9 file that ffprobe shows as `yuv420p` can still carry alpha; look for the `ALPHA_MODE` tag. A contact sheet of an alpha file from `make_preview.py` shows the transparent area as black. Test the file over a checkerboard in the target editor before sending it on.

## Variants from data

Keep wording and figures in props. Render variants with `--props=file.json` (a file path works in every shell; inline JSON does not in Windows shells). Use `calculateMetadata` when length or size depends on the data. For each variant, re-run the hold-time check with that variant's text: a longer name can fail a timing that passed.
