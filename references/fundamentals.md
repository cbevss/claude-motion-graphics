# Fundamentals

Figures marked "working default" are production judgement, not a standard. Change them for a reason.

## Time is counted in frames

- `frame / fps` gives seconds. A 5 s piece at 30 fps is frames 0-149; frame 150 does not exist.
- Author durations in frames. Converting a design spec in milliseconds: `frames = round(ms * fps / 1000)`. 250 ms is 7.5 frames at 30 fps, so say 8 and keep it consistent.
- Video is not UI. Interface motion guidance (Material's mobile transitions of about 300 ms) is tuned for a user who already knows the screen. A viewer of video does not, so entrances of 0.35-0.6 s read better (working default).
- At 24 or 25 fps, fast moves strobe more. Either lengthen them or add motion blur.

## Hierarchy

A viewer can follow one new thing at a time. Rank elements, then make the rank visible with at least two of these together: size (step ratio 1.4 or more), weight, contrast, position (top and left are read first in left-to-right scripts), and **arrival time**. Arrival order is the strongest of the five in motion: whatever moves is looked at, whether or not it matters.

Consequences:

- Do not animate the background while the primary element is arriving.
- Secondary elements start after the primary is mostly there (about 70% through, `">-4"` for a 14-frame move).
- After the last entrance, hold. A composition that never stops moving has no hierarchy.

## Composition and layout

### Safe areas

EBU R 95 (version 1.1, 2017) for 16:9 television: action safe is 3.5% and graphics safe is 5% on each of the four sides.

| Frame | Graphics safe inset (x, y) | Action safe inset (x, y) |
|---|---|---|
| 1280x720 | 64, 36 | 45, 26 |
| 1920x1080 | 96, 54 | 68, 38 |
| 3840x2160 | 192, 108 | 135, 76 |

(Fractional insets are rounded inwards by `scripts/layout.py`. At 1080p the EBU figure prints the horizontal action inset as 67 px, one less than the 68 here; its vertical 38 and its graphics insets of 96 and 54 are the same.)

Social vertical video has platform interface over the picture, and the margins are not equal. `social-9x16-working` (14% top, 35% bottom, 6% sides) reflects figures widely reported for Meta Reels ads. They were **not** confirmed against a platform document, so check the ad preview of the platform you deliver to.

### Grid

12 columns for 16:9, 6 for 9:16 and 1:1, gutter 24 px at 1080p (working default). Align every element's left edge to a column and its baseline to a row. `layout.py grid` distributes leftover pixels so the grid ends exactly on the safe edge.

Design at 1920x1080 (or 1080x1920) and scale at render (`--scale=0.5` for previews, `--scale=2` for UHD). One coordinate system, no rounding drift.

### Type on video (working defaults at 1080p)

| Role | Size | Weight |
|---|---|---|
| Headline | 64-120 px | 700-800 |
| Name in a lower third | 56-72 px | 700-800 |
| Role or descriptor | 36-44 px | 400-500 |
| Smallest text | 30 px on 16:9, 40 px on 9:16 | 400+ |

Thin strokes under 3 px shimmer after compression. Prefer 4 px leader lines at 1080p.

### Contrast

WCAG's ratio is `(L1 + 0.05) / (L2 + 0.05)` with relative luminance `L = 0.2126 R + 0.7152 G + 0.0722 B` on linearised sRGB (`c/12.92` below 0.04045, else `((c+0.055)/1.055)^2.4`). The minimums are 4.5:1 for normal text and 3:1 for large text. These are written for web pages; applying them to the brightest frame behind your text is a sound floor for video. `check_render.py contrast` computes the ratio against the worst pixel in a box.

## Motion values

### Eases

| Situation | Ease | Why |
|---|---|---|
| Entering | `power3.out` (quartic out) | Visible immediately, lands gently |
| Leaving | `power2.in` | Starts gently, is gone quickly, asks for no attention |
| Moving between two on-screen places | `power2.inOut` | Both ends are seen |
| Counting, progress | `power2.out` | Settles on the value |
| Constant mechanical motion | `none` | Loops, scrolls |

GSAP's numbering is offset from the usual names: `power1` is quadratic, `power2` cubic, `power3` quartic, `power4` quintic. In Remotion, `power3.out` is `Easing.out(Easing.poly(4))`. Deeper curve work belongs to `advanced-animation-easing`.

### Springs in Remotion

Defaults are mass 1, damping 10, stiffness 100. Damping ratio is `c / (2 * sqrt(k * m))`, here 0.5, which overshoots by 16%. Measured here with Remotion 4.0.551 `measureSpring` (default threshold 0.005):

| Config | Frames at 30 fps | Frames at 60 fps | Peak | Use for |
|---|---|---|---|---|
| default | 28 | 56 | 1.163 | Playful accents only |
| `{damping: 14}` | 21 | 42 | 1.046 | A small, visible settle |
| `{damping: 20, stiffness: 180}` | 17 | 33 | 1.030 | Snappy UI-like pop |
| `{damping: 200}` | 23 | 45 | 1.000 | Smooth, no overshoot |

`spring()` also takes `durationInFrames` to stretch the curve to an exact length, and `delay`. Never scale text past 1.0 with a bouncy spring if it sits against the safe edge.

## Choreography

### Stagger

Two ways to say it, and they behave differently as the list changes:

- `each`: fixed gap. Total grows with the count. Good for 3-6 items.
- `amount`: fixed total. Gap shrinks as items are added. Right for data-driven lists.

`from` sets the order: `start`, `end`, `center` (draws the eye to the middle), `edges` (closes inward; good for exits), an index (radiate from the chosen item), `random` (texture only, never for content with an order).

The delay of item `i` is `amount * ease((d_i - d_min) / (d_max - d_min))`, where `d_i` is the distance of the item from the origin: index distance in a row, Euclidean distance on a grid. With `each` on a grid, GSAP sets the total to `each * max(rows, columns)`, so `each: 2` on a 3x4 grid spreads over 8 frames, not 22. `choreography.py` reproduces this; the tests compare it with `gsap.utils.distribute`.

### Overlap

Sequences that wait for each step to finish feel mechanical. Overlap dependent steps by 2-6 frames and independent ones by about half. Position strings, shared with GSAP:

| String | Starts |
|---|---|
| omitted | at the end of the timeline |
| `40` | frame 40 |
| `"+=6"`, `"-=6"` | 6 after or before the timeline's end |
| `"<"`, `">"` | at the previous cue's start, end |
| `"<4"`, `">-2"` | 4 after its start, 2 before its end |
| `"-=25%"` | early by a quarter of the new cue's length |
| `"<25%"` | a quarter of the way into the previous cue |

### Reading time

`frames = max(1, words * passes / 3) * fps`, rounded up. Three words per second is a working figure; use 2-2.5 for unfamiliar terms, numbers or a second language. A lower third should allow two read-throughs. Count only the settled time: text that is still moving is not being read.

### Flashes

WCAG 2.3.1: no more than three general or red flashes in any one-second period (small-area exceptions apply). A staggered grid of bright tiles on black, or a strobing accent, can cross this.
