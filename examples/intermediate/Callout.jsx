import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Backdrop} from '../lib/Backdrop.jsx';
import {FONT} from '../lib/fonts.js';
import {cuesById, progress} from '../lib/motion.mjs';
import {THEME} from '../lib/theme.mjs';
import {ANCHOR, Device, LABEL, RADIUS} from './CalloutScene.jsx';
import {leaderPath} from './calloutGeometry.mjs';
import resolved from './callout.resolved.json';

const cue = cuesById(resolved);

export const Callout = ({title, detail, transparent}) => {
  const frame = useCurrentFrame();
  const at = (id) => progress(frame, cue(id));
  const ring = at('ring') * (1 - at('leader-out'));
  const draw = at('leader') * (1 - at('leader-out'));
  const out = at('label-out');

  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Backdrop transparent={transparent} />
      {transparent ? null : <Device />}
      <svg width="1920" height="1080" style={{position: 'absolute'}}>
        <circle cx={ANCHOR.x} cy={ANCHOR.y} r={RADIUS * ring} fill="none" stroke={THEME.accent} strokeWidth={5} opacity={ring > 0 ? 1 : 0} />
        {/* pathLength=1 makes the dash values fractions of the line, whatever its real length. */}
        {draw > 0 ? (
          <path d={leaderPath(ANCHOR, LABEL, RADIUS)} fill="none" stroke={THEME.ink} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} />
        ) : null}
      </svg>
      <div style={{position: 'absolute', left: LABEL.x + 24, top: LABEL.y - 52, clipPath: `inset(-10px ${out * 100}% -10px 0)`}}>
        <div style={{overflow: 'hidden'}}>
          <div style={{fontSize: 60, fontWeight: 800, color: THEME.ink, transform: `translateY(${(1 - at('title')) * 105}%)`}}>{title}</div>
        </div>
        <div style={{fontSize: 38, color: THEME.muted, marginTop: 12, opacity: at('detail'), transform: `translateX(${(1 - at('detail')) * -24}px)`}}>{detail}</div>
      </div>
    </AbsoluteFill>
  );
};
