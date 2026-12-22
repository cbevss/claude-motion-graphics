# Intermediate: callout and data-driven counter

- `Callout.jsx`: marker ring, leader line drawn with a normalised dash, title and detail, retracted in reverse.
- `CalloutGsap.jsx`: the same callout as a GSAP timeline seeked by `useGsapTimeline` from `@remotion/gsap`.
- `StatCounter.jsx`: a total that counts up beside four staggered bars, all derived from JSON. The headline figure is sized from its final value.

## Commands

From `examples/` after `npm install`:

```bash
python ../scripts/choreography.py schedule intermediate/callout.cues.json --out intermediate/callout.resolved.json
python ../scripts/choreography.py schedule intermediate/stat.cues.json --out intermediate/stat.resolved.json
npx remotion render remotion/index.jsx Callout out/callout.mp4 --scale=0.5 --color-space=bt709 --image-format=png
npx remotion render remotion/index.jsx CalloutGsap out/callout-gsap.mp4 --scale=0.5 --color-space=bt709 --image-format=png
npx remotion render remotion/index.jsx StatCounter out/stat-counter.mp4 --scale=0.5 --color-space=bt709 --image-format=png
npx remotion still remotion/index.jsx StatCounter out/stat-alt.png --frame=90 --scale=0.5 --props=intermediate/alt.data.json
```

## Expected result

Three 120-frame videos at 960x540, and a still showing "2,730 days" with four seasonal bars. The two callout versions are visually the same (PSNR about 56 dB here). The counter settles on 160 km, the sum of 18, 31, 47 and 64.

The cue sheet staggers exactly four bars. For a different number, change `count` in `stat.cues.json`; the component throws otherwise. All data is invented.

## Status

Tested: Remotion 4.0.551, `@remotion/gsap` 4.0.551, GSAP 3.15.1, Windows 11, installed Chrome.
