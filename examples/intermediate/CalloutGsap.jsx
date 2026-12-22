import {useGsapTimeline} from '@remotion/gsap';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {Backdrop} from '../lib/Backdrop.jsx';
import {FONT} from '../lib/fonts.js';
import {cuesById} from '../lib/motion.mjs';
import {THEME} from '../lib/theme.mjs';
import {ANCHOR, Device, LABEL, RADIUS} from './CalloutScene.jsx';
import {leaderPath} from './calloutGeometry.mjs';
import resolved from './callout.resolved.json';

const cue = cuesById(resolved);

// The same callout as Callout.jsx, written as a GSAP timeline that Remotion seeks.
export const CalloutGsap = ({title, detail, transparent}) => {
  const {fps} = useVideoConfig();
  const scope = useGsapTimeline(({timeline, selector}) => {
    const add = (id, target, from, to) => {
      const c = cue(id);
      timeline.fromTo(selector(target), from,
        {...to, duration: c.duration / fps, ease: c.ease, immediateRender: c.kind !== 'exit'},
        c.start / fps);
    };
    add('ring', '[data-ring]', {attr: {r: 0}, autoAlpha: 0}, {attr: {r: RADIUS}, autoAlpha: 1});
    add('leader', '[data-leader]', {attr: {'stroke-dashoffset': 1}, autoAlpha: 0}, {attr: {'stroke-dashoffset': 0}, autoAlpha: 1});
    add('title', '[data-title]', {yPercent: 105}, {yPercent: 0});
    add('detail', '[data-detail]', {opacity: 0, x: -24}, {opacity: 1, x: 0});
    add('label-out', '[data-label]', {clipPath: 'inset(-10px 0% -10px 0)'}, {clipPath: 'inset(-10px 100% -10px 0)'});
    add('leader-out', '[data-ring]', {attr: {r: RADIUS}}, {attr: {r: 0}, autoAlpha: 0});
    add('leader-out', '[data-leader]', {attr: {'stroke-dashoffset': 0}}, {attr: {'stroke-dashoffset': 1}, autoAlpha: 0});
  }, {dependencies: [fps]});

  return (
    <AbsoluteFill ref={scope} style={{fontFamily: FONT}}>
      <Backdrop transparent={transparent} />
      {transparent ? null : <Device />}
      <svg width="1920" height="1080" style={{position: 'absolute'}}>
        <circle data-ring cx={ANCHOR.x} cy={ANCHOR.y} r={0} fill="none" stroke={THEME.accent} strokeWidth={5} />
        <path data-leader d={leaderPath(ANCHOR, LABEL, RADIUS)} fill="none" stroke={THEME.ink} strokeWidth={4} pathLength={1} strokeDasharray="1 1" />
      </svg>
      <div data-label style={{position: 'absolute', left: LABEL.x + 24, top: LABEL.y - 52}}>
        <div style={{overflow: 'hidden'}}>
          <div data-title style={{fontSize: 60, fontWeight: 800, color: THEME.ink}}>{title}</div>
        </div>
        <div data-detail style={{fontSize: 38, color: THEME.muted, marginTop: 12}}>{detail}</div>
      </div>
    </AbsoluteFill>
  );
};
