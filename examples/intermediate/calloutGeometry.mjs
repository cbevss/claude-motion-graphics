// Leader line from a marker to a label: a 45-degree run, then a horizontal shelf.
export const leaderPath = (anchor, label, radius) => {
  const dx = label.x - anchor.x;
  const dy = label.y - anchor.y;
  const sx = Math.sign(dx) || 1;
  const sy = Math.sign(dy) || 1;
  const run = Math.min(Math.abs(dx), Math.abs(dy));
  const length = Math.hypot(dx, dy) || 1;
  // Start on the ring's edge, not at its centre.
  const elbow = {x: anchor.x + sx * run, y: anchor.y + sy * run};
  const toElbow = Math.hypot(elbow.x - anchor.x, elbow.y - anchor.y);
  const unit = toElbow > 0
    ? {x: (elbow.x - anchor.x) / toElbow, y: (elbow.y - anchor.y) / toElbow}
    : {x: dx / length, y: dy / length};
  const start = {x: anchor.x + unit.x * radius, y: anchor.y + unit.y * radius};
  const points = [start, elbow, label];
  return points.map((p, i) => `${i ? 'L' : 'M'} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(' ');
};
