---
name: motion-graphics
description: "Build 2D motion graphics in code with Remotion or GSAP: lower thirds, callouts, stat counters, grid reveals, stagger and overlap timing, safe areas, alpha overlays. Use for flickering, mistimed or cluttered animated video, or graphics outside title safe. Not for animated type as the subject (kinetic-typography), easing maths (advanced-animation-easing), product UI (ui-motion-design) or 3D (product-visualisation)."
license: MIT
compatibility: "Python 3.10+ for the planners; Node.js with Remotion 4.0 or GSAP 3.12+ for rendering; FFmpeg for checks and capture. GSAP capture uses playwright-core and an installed Chrome or Edge."
metadata:
  author: cbevss
  version: "1.0.0"
  collection: cinematic-production-skills
  category: animation-motion
---

# Motion graphics

Build graphics that are planned in frames, read in order, and render the same way every time. The core principle: **every pixel is a pure function of the frame number, and every element's timing is decided in one cue sheet before any component is written.** Motion exists to direct the eye; if two things compete, one of them is wrong.

## Settle first

Inspect the project (`package.json` for `remotion` or `gsap` and their versions, existing compositions, brand tokens, fonts) and settle these. Ask only what you cannot find out.

1. Formats and frame rate (16:9, 9:16, 1:1), length, and where it plays (broadcast, social, slide, product).
2. Delivery: finished video, overlay with alpha, or live component.
3. Exact wording and data, with units and locale. Do not invent figures.
4. What sits behind the graphics: footage, flat colour, nothing.
5. If Remotion is wanted: the size of the organisation that will use it. Remotion is free for individuals, non-profits (with exceptions) and for-profit organisations of up to 3 employees; larger ones need a paid Company License. Say this before building, and read `references/compatibility.md`.

`templates/motion-brief.md` is the fill-in version.

## Choose the approach

| Need | Use | Avoid |
|---|---|---|
| Video from data, many variants, team already in React | Remotion, `interpolate`/`spring` off `useCurrentFrame()` | CSS transitions, `setTimeout`, `Math.random()` |
| Existing GSAP timeline inside a Remotion video | `useGsapTimeline` from `@remotion/gsap` | `gsap.to()` outside the hook's timeline |
| No Remotion (licence, plain HTML, designer-authored GSAP) | Paused GSAP timeline plus `scripts/capture_timeline.mjs` | Screen recording a playing page |
| Live on a web page | GSAP or CSS with a reduced-motion path | A video where DOM text would do |
| Overlay for an editor | ProRes 4444 `.mov` with alpha | H.264 (no alpha) |
| Bouncy, physical settle | `spring()` with its duration measured | A spring of unknown length before a cut |

## Workflow

1. **Rank the content.** One primary element, at most two secondary. Exit check: a written order 1-2-3.
2. **Lay out the resting frame.** Safe area and grid first (`python "${CLAUDE_SKILL_DIR}/scripts/layout.py" grid --width 1920 --height 1080 --columns 12 --svg grid.svg`). Build the fully settled state with no animation and render one still. Exit check: the still reads in the ranked order, and the safe-area test passes.
3. **Write the cue sheet** (copy `templates/starter.cues.json`): id, group, start position, duration in frames, stagger, on-screen text. An exit is paired with its entrance by `group`; `"group": "*"` on an exit takes everything off. Then `python "${CLAUDE_SKILL_DIR}/scripts/choreography.py" schedule cues.json --out resolved.json`. Exit check: exit code 0 and every warning either fixed or explained.
4. **Implement** by importing the resolved JSON; no magic frame numbers in components. Copy `examples/lib/motion.mjs` for `progress(frame, cue, index)`. Animate from the resting layout: entrances start offset and end at zero.
5. **Review motion** with a contact sheet (`scripts/make_preview.py sheet`), then at full speed. Exit check: at no frame can you not say where to look.
6. **Render and verify** (commands below). Exit check: size, fps, frame count and bt709 tags match; two renders are frame-identical; safe-area still passes.

## Timing defaults (30 fps; scale by fps/30)

| Item | Frames | Note |
|---|---|---|
| Small accent (dot, rule, icon) | 6-10 | |
| Standard entrance | 10-18 | `power3.out`: arrive fast, settle |
| Full-frame move | 18-30 | |
| Exit | 60-80% of the entrance | `power2.in` |
| Stagger step | 2-4 per item | cap the whole spread near 30; switch from `each` to `amount` for long lists |
| Overlap between dependent steps | start 2-6 frames before the previous ends | `">-4"` |
| Settled text | max(1 s, words / 3 per second) | two read-throughs for lower thirds |

These are working defaults, not a standard. Reasons and variants: `references/fundamentals.md`.

## Rules and reasons

- **One clock.** Remotion renders frames out of order in several tabs, so anything driven by wall time flickers. Use the frame, `random('seed')`, and `delayRender` for assets.
- **Clamp every `interpolate`.** The default extrapolation is `extend`, so opacity 1.33 and elements drifting past their mark are the default, not the exception. `progress()` in `motion.mjs` clamps.
- **Inside `<Sequence from={n}>` the frame restarts at 0.** Do not subtract `n` again.
- **Pass `--color-space=bt709`.** Without it, a Remotion 4.0.551 test render here came out full-range `yuvj420p`, BT.601 matrix (`bt470bg`), primaries unknown.
- **Render with `--image-format=png`** for flat colour and type; the default frames are JPEG.
- **Never await a GSAP timeline.** `tl.seek()` returns the timeline, which is thenable, so `await tl.seek(t)` waits for playback that never happens.
- **Later `fromTo` tweens on the same property need `immediateRender: false`**, or the exit's start state is applied at build and the entrance breaks.
- **Self-host fonts** and load them before measuring or rendering text.
- **Group what reads as one object** (plate, bar, name) and move groups, not parts; no more than two groups moving at once.
- **One primary direction** per piece. Elements leave the way they came, or follow the next shot's motion.
- **Data is drawn honestly:** bars start at zero; intermediate counting values are allowed only in motion, and the exact figure must then hold.
- **Keep flashes to three per second or fewer** (WCAG 2.3.1), especially with stagger strobes.

## Failure, cause, fix

| Failure | Cause | Fix |
|---|---|---|
| Flicker or elements jumping in the render only | CSS animation, timer, `Math.random`, unloaded asset | Drive from the frame; seeded random; `delayRender` |
| Washed-out or shifted colour | Untagged or BT.601 full-range output | `--color-space=bt709`, then `check_render.py probe --bt709` |
| Animation feels floaty | Long ease-out, or default spring (damping 10, 16% overshoot) | Shorten; `damping: 200` for no overshoot |
| Animation feels busy | Everything staggers, many directions | Cut to one stagger per beat, one axis |
| Text jitters while counting | Proportional figures | `fontVariantNumeric: 'tabular-nums'`, size from the final value |
| Lower third unreadable over footage | No plate or scrim | Solid or 80-90% plate; check contrast on the brightest frame |
| Graphics covered on social | 16:9 safe areas reused on 9:16 | Re-lay out per format with its own preset |
| GSAP capture hangs | `seek` returns the timeline and it is awaited | `seek(f) { tl.seek(f / fps); }` |

More: `references/troubleshooting.md`.

## Acceptance criteria

- Frame count, size and fps equal the brief; stream tagged bt709 (`check_render.py probe`).
- Two renders decode to identical frames (`check_render.py determinism`).
- Every text and logo inside the chosen safe area (`check_render.py safe`, on a transparent still at full size).
- Every text settled for at least its reading time; `choreography.py schedule` reports no errors.
- Text contrast 4.5:1 or better (3:1 for large text) against the worst background frame (`check_render.py contrast`).
- No more than 3 flashes in any second (counted by eye, no script here); at most 2 groups moving at once unless intentional.
- The first and last frames are intentional (empty or complete), never half-drawn.

## Commands

```bash
# stagger delays in frames (same maths as GSAP)
python "${CLAUDE_SKILL_DIR}/scripts/choreography.py" stagger --grid 3x4 --amount 18 --from center
# safe rectangle, grid cells, overlay
python "${CLAUDE_SKILL_DIR}/scripts/layout.py" grid --width 1080 --height 1920 --preset social-9x16-working --columns 6
# Remotion render
npx remotion render src/index.jsx MyComp out/a.mp4 --color-space=bt709 --image-format=png
# Remotion overlay with alpha
npx remotion render src/index.jsx MyComp out/a.mov --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png --color-space=bt709
# GSAP or HTML page (page defines window.composition; run where playwright-core is installed)
node "${CLAUDE_SKILL_DIR}/scripts/capture_timeline.mjs" page.html out/a.mp4
# verify
python "${CLAUDE_SKILL_DIR}/scripts/check_render.py" probe out/a.mp4 --width 1920 --height 1080 --fps 30 --frames 150 --bt709
python "${CLAUDE_SKILL_DIR}/scripts/check_render.py" determinism out/a.mp4 out/b.mp4
# full-size transparent still: Remotion (the composition needs a prop that hides its background), then an HTML page
npx remotion still src/index.jsx MyComp still.png --frame=90 --props=transparent.json
node "${CLAUDE_SKILL_DIR}/scripts/capture_timeline.mjs" page.html out/stills --frames 90-90
python "${CLAUDE_SKILL_DIR}/scripts/check_render.py" safe still.png --preset ebu-r95-graphics
# text colour against the brightest pixel of footage plus plate, in a frame without the text
python "${CLAUDE_SKILL_DIR}/scripts/check_render.py" contrast plate.png --text f4f1ea --box 96,850,600,170
# review files
python "${CLAUDE_SKILL_DIR}/scripts/make_preview.py" sheet out/a.mp4 out/sheet.jpg --count 9
```

## Read when

| File | Open it when |
|---|---|
| `references/fundamentals.md` | Deciding hierarchy, layout, type size, durations, springs or stagger maths |
| `references/workflows.md` | Building a lower third, callout, counter, grid reveal, GSAP capture or alpha delivery |
| `references/advanced-techniques.md` | Making competent work look finished: overlap, masks, lines, transitions, variants |
| `references/compatibility.md` | Versions, licences, what was tested |
| `references/troubleshooting.md` | A render or preview misbehaves |
| `references/quality-control.md` | Signing off a delivery |
| `references/sources.md` | Checking where a figure comes from |
| `examples/basic/README.md` | Lower third, Remotion and plain GSAP |
| `examples/intermediate/README.md` | Callout (both ways) and data-driven counter |
| `examples/advanced/README.md` | Cue-sheet-driven spot in 16:9 and 9:16 |
| `templates/cue-sheet.schema.json`, `templates/starter.cues.json` | Writing a cue sheet |
| `templates/motion-brief.md` | Taking a brief |

The examples share `examples/package.json`; copy the folder into the project and run `npm install` there rather than inside the installed skill.

## Related skills

State the boundary and continue with the basics if a neighbour is not installed.

- **kinetic-typography**: type is the subject (per-word or per-glyph animation, caption timing).
- **advanced-animation-easing**: curve maths, spring solving, converting eases between tools.
- **ui-motion-design**: cursors, clicks and product interface animation.
- **seamless-transitions**: shot-to-shot transitions, FFmpeg `xfade`, GLSL wipes.
- **audio-reactive-animation**: timing driven by the audio signal.
- **product-visualisation**: 3D scenes.
