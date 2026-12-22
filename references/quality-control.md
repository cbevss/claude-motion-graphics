# Quality control

Run the automated checks, then watch the piece three times: once for reading, once for motion, once muted on a phone-sized window.

## Automated

| Check | Command | Pass |
|---|---|---|
| Schedule | `choreography.py schedule cues.json --strict` | exit 0 |
| Stream | `check_render.py probe file --width W --height H --fps F --frames N --bt709` | exit 0 |
| Determinism | render twice (vary `--concurrency`), `check_render.py determinism a b` | `identical: true` |
| Safe area | transparent still at full size, `check_render.py safe still.png --preset ...` | exit 0 |
| Contrast | opaque frame of background plus plate with the text removed, `check_render.py contrast frame.png --text RRGGBB --box x,y,w,h` (add `--minimum 3` for large text) | exit 0 |
| Order independence (GSAP capture) | capture again with `--reverse`, run determinism | identical |

Check a safe-area still at every hold, not only one.

## Reading pass

- [ ] Every word matches the approved copy, including capitalisation and units.
- [ ] Every figure traced to its source; totals add up; bars proportional from zero.
- [ ] Each text is fully readable for its whole hold, twice for names and roles.
- [ ] Contrast at least 4.5:1 (3:1 large) on the brightest background frame.
- [ ] Smallest text legible at the size it will be viewed (hold a phone at arm's length).

## Motion pass

- [ ] At any frame there is one obvious place to look.
- [ ] No more than two groups move at once, unless it is one deliberate burst.
- [ ] Exits are no longer than entrances.
- [ ] No element starts, stops or changes direction without easing, unless it is mechanical.
- [ ] No pop-in: nothing appears fully formed between two frames by accident.
- [ ] No strobing on fast moves at the delivery frame rate.
- [ ] No more than three flashes in any second.

## Muted phone pass

- [ ] Message understood without sound.
- [ ] Nothing important under platform interface (check the platform's ad preview).
- [ ] First frame works as a poster; last frame is intentional.

## Delivery

- [ ] Codec, container, resolution, frame rate and alpha as requested.
- [ ] Overlay checked over a checkerboard and over the real footage.
- [ ] Fonts and any assets licensed for this use; Remotion licence position confirmed for the organisation.
- [ ] Source, cue sheet and props committed, so the piece can be re-rendered.
