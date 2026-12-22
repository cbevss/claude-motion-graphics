import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {Backdrop} from '../lib/Backdrop.jsx';
import {FONT} from '../lib/fonts.js';
import {safeRect} from '../lib/layout.mjs';
import {cuesById, progress} from '../lib/motion.mjs';
import {THEME} from '../lib/theme.mjs';
import resolved from './stat.resolved.json';

const cue = cuesById(resolved);

export const StatCounter = ({heading, unit, locale, series, transparent}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const safe = safeRect(width, height);
  if (series.length !== cue('bars').delays.length) {
    throw new Error(`the cue sheet staggers ${cue('bars').delays.length} bars but the data has ${series.length}`);
  }
  const total = series.reduce((sum, item) => sum + item.value, 0);
  const peak = Math.max(...series.map((item) => item.value));
  const format = new Intl.NumberFormat(locale, {maximumFractionDigits: 0});
  const counted = Math.round(total * progress(frame, cue('total')));
  const enter = progress(frame, cue('heading'));
  const leave = progress(frame, cue('all-out'));
  const chartHeight = 520;
  // Size the headline figure from the final value, so a longer total cannot run into the chart.
  // 0.66 em per digit and 0.3 em per separator are generous for Inter ExtraBold tabular figures.
  const figure = format.format(total);
  const digits = figure.replace(/\D/g, '').length;
  const emWidth = digits * 0.66 + (figure.length - digits) * 0.3;
  const figureSize = Math.min(260, Math.floor((780 - 16 - unit.length * 0.6 * 90) / emWidth));

  return (
    <AbsoluteFill style={{fontFamily: FONT, color: THEME.ink}}>
      <Backdrop transparent={transparent} />
      <div style={{position: 'absolute', left: safe.x, top: safe.y, width: safe.width, height: safe.height, opacity: 1 - leave, transform: `translateY(${leave * 40}px)`}}>
        <div style={{position: 'absolute', left: 64, top: 220, width: 760}}>
          <div style={{fontSize: 52, fontWeight: 600, color: THEME.muted, opacity: enter, transform: `translateY(${(1 - enter) * 30}px)`}}>{heading}</div>
          {/* Tabular figures keep the digits from shifting sideways while they count. */}
          <div style={{fontSize: figureSize, fontWeight: 800, fontVariantNumeric: 'tabular-nums', lineHeight: 1.1, marginTop: 16, opacity: enter}}>
            {format.format(counted)}
            <span style={{fontSize: 90, color: THEME.accent, marginLeft: 16}}>{unit}</span>
          </div>
        </div>
        <div style={{position: 'absolute', right: 64, bottom: 100, height: chartHeight, display: 'flex', alignItems: 'flex-end', gap: 40}}>
          {series.map((item, index) => {
            const p = progress(frame, cue('bars'), index);
            const tall = (item.value / peak) * (chartHeight - 80);
            return (
              <div key={item.label} style={{width: 150, position: 'relative', height: chartHeight}}>
                <div style={{position: 'absolute', bottom: 0, width: '100%', height: tall * p, background: index === series.length - 1 ? THEME.accent : THEME.cool}} />
                <div style={{position: 'absolute', bottom: tall * p + 12, width: '100%', textAlign: 'center', fontSize: 48, fontWeight: 800, fontVariantNumeric: 'tabular-nums', opacity: p}}>
                  {format.format(Math.round(item.value * p))}
                </div>
                <div style={{position: 'absolute', top: chartHeight + 16, width: '100%', textAlign: 'center', fontSize: 34, color: THEME.muted, opacity: enter}}>{item.label}</div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
