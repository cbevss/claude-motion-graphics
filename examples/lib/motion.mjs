// Frame maths shared by the Remotion components and the plain GSAP pages.
// No React, Remotion or GSAP imports, so Node can test it directly.

/** GSAP-named eases: none, sine, power1..power4 with .in, .out (default) or .inOut. */
export const ease = (name) => {
  if (!name || name === 'none' || name === 'linear') return (p) => p;
  const match = /^(sine|power[1-4])(?:\.(in|out|inOut))?$/.exec(name);
  if (!match) throw new Error(`unsupported ease "${name}"`);
  const [, family, kind = 'out'] = match;
  const easeIn = family === 'sine'
    ? (t) => (t === 1 ? 1 : 1 - Math.cos((t * Math.PI) / 2))
    : (t) => t ** (Number(family.at(-1)) + 1);
  if (kind === 'in') return easeIn;
  if (kind === 'out') return (p) => 1 - easeIn(1 - p);
  return (p) => (p < 0.5 ? easeIn(p * 2) / 2 : 1 - easeIn((1 - p) * 2) / 2);
};

/** Eased 0..1 progress of item `index` of a resolved cue (see scripts/choreography.py). */
export const progress = (frame, cue, index = 0) => {
  const start = cue.start + (cue.delays[index] ?? 0);
  const raw = cue.duration > 0 ? (frame - start) / cue.duration : frame >= start ? 1 : 0;
  return ease(cue.ease)(Math.min(1, Math.max(0, raw)));
};

/** Look cues up by id and fail loudly on a typo. */
export const cuesById = (resolved) => {
  const map = new Map(resolved.cues.map((cue) => [cue.id, cue]));
  return (id) => {
    const cue = map.get(id);
    if (!cue) throw new Error(`no cue "${id}" in the resolved cue sheet`);
    return cue;
  };
};
