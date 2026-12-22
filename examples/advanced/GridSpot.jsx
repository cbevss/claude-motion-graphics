import {AbsoluteFill, random, useCurrentFrame, useVideoConfig} from 'remotion';
import {Backdrop} from '../lib/Backdrop.jsx';
import {FONT} from '../lib/fonts.js';
import {grid, safeRect} from '../lib/layout.mjs';
import {cuesById, progress} from '../lib/motion.mjs';
import {THEME} from '../lib/theme.mjs';
import {contourPaths} from './contours.mjs';
import landscape from './landscape.resolved.json';
import portrait from './portrait.resolved.json';

export const GridSpot = ({headline, stat, focusIndex, transparent}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const tall = height > width;
  const cue = cuesById(tall ? portrait : landscape);
  const safe = safeRect(width, height, tall ? 'social-9x16-working' : 'ebu-r95-graphics');
  const headSize = tall ? 64 : 76;
  const headBand = tall ? 96 : 120;
  const statBand = tall ? 100 : 110;
  const area = {x: safe.x, y: safe.y + headBand, width: safe.width, height: safe.height - headBand - statBand};
  const cells = grid(area, tall ? 3 : 4, tall ? 4 : 3, 20);
  const at = (id, i = 0) => progress(frame, cue(id), i);
  const focus = at('focus') * (1 - at('stat-out'));

  return (
    <AbsoluteFill style={{fontFamily: FONT, color: THEME.ink}}>
      <Backdrop transparent={transparent} />
      <div style={{position: 'absolute', left: safe.x, top: safe.y, width: safe.width, overflow: 'hidden', fontSize: headSize, fontWeight: 800, lineHeight: 1.25}}>
        <div style={{transform: `translateY(${(1 - at('headline') + at('headline-out')) * 105}%)`}}>{headline}</div>
      </div>
      {cells.map((cell, i) => {
        const shown = at('tiles', i) * (1 - at('tiles-out', i));
        const chosen = i === focusIndex;
        return (
          <div
            key={i}
            style={{
              position: 'absolute', left: cell.x, top: cell.y, width: cell.width, height: cell.height,
              background: '#0f171f', opacity: shown * (chosen ? 1 : 1 - 0.65 * focus),
              transform: `scale(${0.86 + 0.14 * shown})`,
              boxShadow: chosen ? `inset 0 0 0 ${8 * focus}px ${THEME.accent}` : 'none',
            }}
          >
            <svg width={cell.width} height={cell.height} style={{display: 'block'}}>
              {contourPaths(random, `tile-${i}`, cell.width, cell.height).map((d, line) => (
                <path key={line} d={d} fill="none" stroke={chosen && focus > 0.5 ? THEME.accent : THEME.cool} strokeWidth={3} opacity={0.55} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - at('tiles', i)} />
              ))}
            </svg>
            <div style={{position: 'absolute', left: 8, bottom: 8, padding: '4px 10px 2px 8px', background: '#0f171f', fontSize: tall ? 40 : 30, fontWeight: 600}}>{`Ridge ${String(i + 1).padStart(2, '0')}`}</div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: safe.x, bottom: height - safe.y - safe.height, display: 'flex', alignItems: 'stretch', opacity: at('stat') * (1 - at('stat-out')), transform: `translateY(${(1 - at('stat')) * 32 + at('stat-out') * 24}px)`}}>
        <div style={{width: 10, background: THEME.accent}} />
        <div style={{background: THEME.plate, padding: '14px 30px', fontSize: tall ? 40 : 46, fontWeight: 600}}>{stat}</div>
      </div>
    </AbsoluteFill>
  );
};
