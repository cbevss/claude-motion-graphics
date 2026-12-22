// Seeded contour-line artwork for each tile; `random` is passed in so the module stays pure.
export const contourPaths = (random, seed, width, height, lines = 7) =>
  Array.from({length: lines}, (_, line) => {
    const base = ((line + 1) / (lines + 1)) * height;
    const points = Array.from({length: 7}, (_, i) => {
      const wobble = (random(`${seed}-${line}-${i}`) - 0.5) * (height / (lines + 1)) * 2.2;
      return {x: (i / 6) * width, y: base + wobble};
    });
    return points.reduce((path, p, i) => {
      if (i === 0) return `M ${p.x.toFixed(1)} ${p.y.toFixed(1)}`;
      const previous = points[i - 1];
      const mid = ((previous.x + p.x) / 2).toFixed(1);
      return `${path} C ${mid} ${previous.y.toFixed(1)} ${mid} ${p.y.toFixed(1)} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`;
    }, '');
  });
