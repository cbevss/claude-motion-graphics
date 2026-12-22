# Advanced techniques

What separates a finished package from a set of tweens.

## One motion idea per piece

Choose a behaviour and repeat it: "everything arrives from a mask moving up", or "lines draw, then type follows the line". A lower third, callout and end card built on the same idea read as one system. Write it in the brief, then reuse the same eases and frame counts as named tokens.

## Choreograph the eye, not the layers

- **Hand-off.** End one movement where the next begins: the leader line stops where the title appears; the last bar lands where the total sits. The eye is carried instead of jumping.
- **Lead and follow.** Containers lead content by 3-6 frames on the way in; content leaves before containers on the way out.
- **Weighting.** Big things move slower and overshoot less than small things. One accent may overshoot; a full-width panel should not.
- **Anticipation and settle** cost frames. Use them once per piece, on the hero element.
- **Stillness.** Plan at least one third of the duration with nothing moving except deliberate slow drift.

## Masks before fades

A fade is the weakest entrance: low-contrast text is unreadable for half of it, and video compression smears it. Prefer a clip or an overflow mask, which keeps full contrast from the first visible pixel. Use opacity for whole layers and for de-emphasis.

## Line animation

- `pathLength="1"` normalises any path. For several segments drawn as one, give one path rather than several with staggers.
- Draw and erase from the same end (`strokeDashoffset` 1 to 0 to 1) to retract, or continue to -1 to wipe through.
- Scaling a group scales its strokes. Animate the geometry (radius, path points) instead when line weight must stay constant.

## Cuts and scene changes

`<Sequence>` places scenes, `<Series>` runs them back to back (negative `offset` overlaps), and `@remotion/transitions` `<TransitionSeries>` overlaps with a transition: total length is the sum of sequences minus the sum of transitions, so a 60 + 90 frame pair with a 15-frame transition is 135 frames. Compute that total in `calculateMetadata`. Choosing and building transitions belongs to `seamless-transitions`.

Premount sequences that load heavy assets (`premountFor`) to avoid a blank first frame in preview.

## Motion blur

Code-drawn motion has none, which shows as strobing on fast moves at 24-30 fps. `@remotion/motion-blur` offers `<CameraMotionBlur shutterAngle={180} samples={10}>`; its documentation warns that averaging samples is destructive to colour and recommends keeping samples low (5-10) and checking the result. Render cost rises with the sample count. Cheaper: lengthen the move, or move less distance. Not exercised in this repository.

## Format variants are new layouts

Scaling a 16:9 composition into 9:16 leaves tiny type in a letterbox. Branch on `height > width`: change the grid (3x4 becomes 4x3), the safe preset, type sizes and sometimes the stagger geometry, while the cue timing stays. `examples/advanced/GridSpot.jsx` does this with one component and two cue sheets.

## Building for re-use

- Props for words, numbers, colours and accent; never for frame numbers. Timing lives in the cue sheet.
- Validate at the boundary: the examples throw if the cue sheet staggers a different number of bars than the data has.
- Keep geometry and easing in plain `.mjs` modules that Node can test without a browser.
- Commit the resolved cue sheet and test that it matches its source, so a timing edit cannot be half-applied.

## Frame-rate changes

Re-author for 60 fps by doubling every frame value (positions and durations), not by changing `fps` alone, which would halve the duration in seconds. Springs take `fps` and keep their real-time behaviour.

## Music and voice

Cut to a beat grid by putting beat frames in `at` as absolute numbers: `frame = round(beat_seconds * fps)`, then start the move early so it **lands** on the beat (`at = beat_frame - duration`). Timestamps come from `audio-beat-analysis`.
