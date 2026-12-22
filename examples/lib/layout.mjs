// Runtime twin of scripts/layout.py; tests/test_node_parity.py keeps them in step.

export const PRESETS = {
  'ebu-r95-graphics': {top: 0.05, right: 0.05, bottom: 0.05, left: 0.05},
  'ebu-r95-action': {top: 0.035, right: 0.035, bottom: 0.035, left: 0.035},
  'social-9x16-working': {top: 0.14, right: 0.06, bottom: 0.35, left: 0.06},
};

export const safeRect = (width, height, preset = 'ebu-r95-graphics') => {
  const insets = PRESETS[preset];
  if (!insets) throw new Error(`unknown safe-area preset "${preset}"`);
  const px = (fraction, size) => Math.ceil(fraction * size - 1e-9);
  const x = px(insets.left, width);
  const y = px(insets.top, height);
  return {x, y, width: width - x - px(insets.right, width), height: height - y - px(insets.bottom, height)};
};

const split = (start, length, parts, gutter) => {
  const usable = length - gutter * (parts - 1);
  if (parts < 1 || usable < parts) throw new Error('tracks do not fit');
  const base = Math.floor(usable / parts);
  const extra = usable % parts;
  let position = start;
  return Array.from({length: parts}, (_, i) => {
    const size = base + (i < extra ? 1 : 0);
    const track = [position, size];
    position += size + gutter;
    return track;
  });
};

export const grid = (rect, columns, rows, gutter) => {
  const xs = split(rect.x, rect.width, columns, gutter);
  const ys = split(rect.y, rect.height, rows, gutter);
  return ys.flatMap(([y, height], row) => xs.map(([x, width], column) => ({column, row, x, y, width, height})));
};
