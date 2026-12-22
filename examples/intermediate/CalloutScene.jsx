import {THEME} from '../lib/theme.mjs';

// The thing being pointed at: a procedural camera head, so no footage is needed.
export const Device = () => (
  <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{position: 'absolute'}}>
    <rect x="560" y="330" width="420" height="420" rx="96" fill="#1b2630" stroke="#4a6374" strokeWidth="6" />
    <circle cx="770" cy="540" r="140" fill="#0c1117" stroke="#6d8798" strokeWidth="10" />
    <circle cx="770" cy="540" r="66" fill="#16323a" />
    <circle cx="738" cy="508" r="16" fill={THEME.cool} opacity="0.8" />
    <rect x="730" y="750" width="80" height="200" fill="#1b2630" />
  </svg>
);

export const ANCHOR = {x: 910, y: 430};
export const LABEL = {x: 1180, y: 250};
export const RADIUS = 22;
