<p align="center">
  <img src="assets/banner.svg" alt="Motion Graphics: Code-driven motion graphics with real timing, hierarchy and rhythm" width="100%">
</p>

# Motion Graphics

> With this skill installed, Claude plans 2D motion graphics as a frame-accurate cue sheet, builds them in Remotion or GSAP, and checks the rendered file.

[![Validate](https://github.com/cbevss/claude-motion-graphics/actions/workflows/validate.yml/badge.svg)](https://github.com/cbevss/claude-motion-graphics/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/cbevss/claude-motion-graphics?sort=semver)](https://github.com/cbevss/claude-motion-graphics/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-informational)](https://agentskills.io)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-8A63D2)](https://code.claude.com/docs/en/skills)

Lower thirds, callouts, counters and grid reveals go wrong in predictable ways: timing scattered through components, renders that flicker, text that leaves before it can be read, colour that shifts in the delivered file. The skill gives Claude a working method and tools that test for each of these.

Remotion has its own licence: it is free for individuals and for organisations of up to three employees, and paid for larger companies ([details](references/compatibility.md)). The plain GSAP path does not use it.

![A 16:9 spot: a headline, twelve tiles revealing from the centre, one tile taking focus and a figure plate](assets/previews/grid-spot.gif)

`examples/advanced/GridSpot.jsx` rendered with Remotion 4.0.551, converted to GIF (480 px, 15 fps) by `scripts/make_preview.py` with FFmpeg 9.1.

## What it does

- Turns a brief into a cue sheet in frames, with GSAP-style position strings and staggers, and reports text that cannot be read in time, exits slower than entrances and too many things moving at once.
- Computes stagger delays with the same rules as `gsap.utils.distribute`, so Remotion and GSAP versions agree.
- Lays out safe areas and grids for 16:9 and 9:16.
- Builds Remotion compositions and GSAP timelines, including `useGsapTimeline` from `@remotion/gsap`.
- Renders plain GSAP or HTML pages to video frame by frame, without Remotion.
- Verifies renders: stream properties and colour tags, frame-for-frame determinism, safe areas, text contrast.

## Use cases

- Name straps and speaker identification for interviews and event recordings.
- Feature callouts over product footage in a commercial.
- Quarterly or impact figures animated from a JSON file, re-rendered per region.
- A square, vertical and widescreen set of the same social spot.
- Transparent overlays handed to an editor as ProRes 4444.
- Turning an existing GSAP web animation into a video file.

## Install

Requires [Claude Code](https://code.claude.com/docs/en/setup). The commands use the [`skills` CLI](https://github.com/vercel-labs/skills), which needs Node.js 22.20 or newer.

Every project on this machine:

```bash
npx skills add cbevss/claude-motion-graphics --agent claude-code --global --yes
```

One project (run in the project root):

```bash
npx skills add cbevss/claude-motion-graphics --agent claude-code --yes
```

Without Node.js, clone the repository into your skills folder under the skill's name:

```bash
git clone https://github.com/cbevss/claude-motion-graphics.git ~/.claude/skills/motion-graphics
```

On Windows PowerShell use `git clone https://github.com/cbevss/claude-motion-graphics.git "$HOME\.claude\skills\motion-graphics"`. For a single project, clone into `.claude/skills/motion-graphics` inside it.

Start a new Claude Code session, or run `/reload-skills`, then type `/motion-graphics`.

To update: `npx skills update motion-graphics --global`. To remove: `npx skills remove motion-graphics --global --agent claude-code`.

To install the whole collection, see [Cinematic Production Director](https://github.com/cbevss/claude-cinematic-production-director).

## Use

The skill loads when a request matches its description, or call it with `/motion-graphics`.

```text
/motion-graphics Make a lower third for an interview: name, job title, our orange accent, 1080p at 25 fps.
Animate these quarterly figures as a counter and bar chart, 6 seconds, from data.json.
Add a callout with a leader line to the lens in this product shot.
My Remotion render flickers but the preview looks fine. Find out why.
Turn this GSAP hero animation into a 1080x1920 MP4.
The stagger on the feature grid feels slow with 24 items. Retime it.
Export the title card as a transparent overlay for the editor.
Check that every graphic in this spot is inside the safe area for vertical ads.
```

## Example output

A cue from `examples/basic/cues.json`:

```json
{"id": "name", "group": "type", "at": "<4", "duration": 14, "ease": "power3.out", "text": "Mara Ellison"}
```

`choreography.py stagger --grid 3x4 --amount 18 --from center` prints:

```json
{"delaysInFrames": [18, 9, 9, 18, 14, 0, 0, 14, 18, 9, 9, 18], "spreadInFrames": 18}
```

![Lower third wiping on, holding and leaving](assets/previews/lower-third.gif)

`examples/basic/LowerThird.jsx`, Remotion 4.0.551.

![Stat counter counting to 160 kilometres beside four bars](assets/previews/stat-counter.gif)

`examples/intermediate/StatCounter.jsx`, Remotion 4.0.551. Invented data.

![Six frames of a callout: ring, leader line, label, retraction](assets/previews/callout-sheet.jpg)

`examples/intermediate/Callout.jsx`, contact sheet by `scripts/make_preview.py`.

![Six frames of the vertical version of the grid spot](assets/previews/grid-spot-vertical-sheet.jpg)

`GridSpotVertical` from `examples/advanced/`, the same component in 9:16.

![Six frames of a grid revealing from the centre](assets/previews/grid-reveal-gsap-sheet.jpg)

`examples/advanced/grid-reveal.html`, GSAP 3.15.1, captured by `scripts/capture_timeline.mjs`.

## Compatibility

| Item | Status |
|---|---|
| Remotion 4.0.551 with React 19.3.1, installed Chrome, Windows 11 | Tested |
| GSAP 3.15.1; `capture_timeline.mjs` with playwright-core 1.66.1 | Tested |
| FFmpeg 9.1, Python 3.13, Node.js 26.15.1 | Tested |
| macOS, Linux, Edge, Remotion's downloaded Headless Shell | Documented, not tested |
| Motion blur and transition packages | Documented, not tested |
| 9:16 social margins | Conceptual: widely reported, not confirmed by a platform |

Full matrix: [references/compatibility.md](references/compatibility.md).

## Requirements

To use the guidance: Claude Code.

To run the scripts:

- Python 3.10 or newer (standard library only; tested on 3.13).
- FFmpeg and ffprobe on PATH, or `FFMPEG` and `FFPROBE` set, for capture, checks and previews.
- Node.js for the examples and capture: run `npm install` in `examples/` (pinned versions, about 280 MB).
- Chrome or Edge for `capture_timeline.mjs`.

## Repository structure

```text
SKILL.md          instructions Claude follows
references/       fundamentals, workflows, advanced techniques, compatibility, troubleshooting, QC, sources
scripts/          choreography.py, layout.py, capture_timeline.mjs, check_render.py, make_preview.py, validate.py
examples/         package.json, shared lib/, Remotion entry, and basic, intermediate, advanced tiers
templates/        cue-sheet schema, starter cue sheet, motion brief
tests/            planner, layout, check and GSAP parity tests
assets/           banner and rendered previews
```

## Testing and validation

```bash
python -m pip install -r tests/requirements.txt
python scripts/validate.py
python -m pytest tests -q
```

The tests cover stagger and position maths, hold-time and overlap checks, safe areas, the schema and templates, that committed resolved cue sheets match their sources, and `--help` for each script. With Node installed they compare the JavaScript layout and ease modules with Python; with `npm install` done in `examples/` they also compare the planner against GSAP's own `distribute`, eases and timeline. FFmpeg tests exercise probe, determinism, safe-area, contrast and preview commands. With Chrome and the example packages present, one test captures a page and checks that a missing file fails the capture.

Local result (Python 3.13, FFmpeg 9.1, Node 26.15.1, GSAP installed): 67 passed, 0 failed, 0 skipped. CI runs the validator and tests on Ubuntu; without `npm install` and FFmpeg the dependent tests skip.

Renders are not part of the automated tests. They were run by hand: every composition and HTML page, determinism comparisons with different concurrency or capture order, safe-area stills and three alpha exports. Not tested: playback of the alpha files in an editing application.

## Troubleshooting

- **Flicker only in the render:** something runs on wall-clock time. Drive it from the frame.
- **Colour differs from the preview:** render with `--color-space=bt709`.
- **Capture hangs:** `seek` returns the GSAP timeline and it is awaited. Give it a block body.
- **`playwright-core is not installed here`:** run the capture from the folder where you ran `npm install`.

More in [references/troubleshooting.md](references/troubleshooting.md).

## FAQ

**Do I need Remotion?** No. A paused GSAP timeline and `capture_timeline.mjs` produce video too, without audio or video-element support.

**Is Remotion free for my company?** Only up to three employees (and for individuals and many non-profits). Check its current licence.

**Why resolve timing in Python rather than in the component?** The cue sheet can be checked before anything is rendered, and the same numbers drive both Remotion and GSAP.

**Can it use our brand fonts?** Yes; load them from your project. The examples use Inter from a package.

## Known limitations

- 2D only. No tracking or rotoscoping of footage.
- The hold-time check counts words and knows nothing about word difficulty.
- The stagger planner's `random` order is seeded but differs from GSAP's.
- Flash rate is not measured; that check is by eye.
- `check_render.py safe` needs a transparent or flat background and judges the whole drawn area, not individual elements.
- The capture script has no audio, `<video>` seeking or WebGL support, and is several times slower than real time.
- The 9:16 margins are a working assumption.

## Related skills

- [kinetic-typography](https://github.com/cbevss/claude-kinetic-typography): animated type as the subject.
- [advanced-animation-easing](https://github.com/cbevss/claude-advanced-animation-easing): curve and spring mathematics.
- [ui-motion-design](https://github.com/cbevss/claude-ui-motion-design): product interface animation.
- [seamless-transitions](https://github.com/cbevss/claude-seamless-transitions): transitions between shots.
- [audio-reactive-animation](https://github.com/cbevss/claude-audio-reactive-animation): animation driven by audio.
- [product-visualisation](https://github.com/cbevss/claude-product-visualisation): 3D product scenes.

The whole collection: [Cinematic Production Director](https://github.com/cbevss/claude-cinematic-production-director).

## Contributing

Corrections and tested examples are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

If this skill saves you time, a star helps other people find it.

## License

[MIT](LICENSE). The examples install third-party packages under their own terms, including Remotion (Remotion License), GSAP (GreenSock standard licence) and Inter (SIL OFL 1.1); none is bundled in this repository.
