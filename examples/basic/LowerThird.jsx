import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {Backdrop} from '../lib/Backdrop.jsx';
import {FONT} from '../lib/fonts.js';
import {safeRect} from '../lib/layout.mjs';
import {cuesById, progress} from '../lib/motion.mjs';
import {THEME} from '../lib/theme.mjs';
import resolved from './cues.resolved.json';

const cue = cuesById(resolved);

// A line of type that rises out of its own mask and drops back into it.
const Line = ({enter, exit, style, children}) => (
  <div style={{overflow: 'hidden'}}>
    <div style={{...style, transform: `translateY(${(1 - enter + exit) * 105}%)`}}>{children}</div>
  </div>
);

export const LowerThird = ({name, role, preset, transparent}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const safe = safeRect(width, height, preset);
  const at = (id) => progress(frame, cue(id));
  const wipe = at('plate') * (1 - at('plate-out'));

  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Backdrop transparent={transparent} />
      <div style={{position: 'absolute', left: safe.x, bottom: height - safe.y - safe.height, display: 'flex'}}>
        <div style={{width: 12, background: THEME.accent, transform: `scaleY(${wipe})`, transformOrigin: 'bottom'}} />
        <div
          style={{
            background: THEME.plate,
            padding: '22px 48px 24px 32px',
            clipPath: `inset(0 ${(1 - wipe) * 100}% 0 0)`,
          }}
        >
          <Line enter={at('name')} exit={at('name-out')} style={{fontSize: 68, fontWeight: 800, color: THEME.ink, lineHeight: 1.2}}>
            {name}
          </Line>
          <Line enter={at('role')} exit={at('role-out')} style={{fontSize: 40, fontWeight: 400, color: THEME.muted, lineHeight: 1.3}}>
            {role}
          </Line>
        </div>
      </div>
    </AbsoluteFill>
  );
};
