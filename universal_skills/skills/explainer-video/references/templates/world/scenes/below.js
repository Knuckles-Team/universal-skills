// below.js - the set under a house that every film of a memory uses: the long root, and shoots that grow where two pages touch.
import { P, g, path, limb, at, move, lit, show, clamp, drawn, leafPath } from '../kit.js';

export const DEEP = { x: 0, y: 1240, z: 1 };
export const FLOOR = 1590; export const TALL = 0.95; // the long root below the floor, and how large a person stands on it

/** The long root she walks on, behind everything that hangs; `long` for a scene that walks on to the right. */
export const ledge = (long = false) => g(path(limb(long ? [-1500, FLOOR + 60, -300, FLOOR + 2, 1400, FLOOR + 40, 2900, FLOOR - 20] : [-1500, FLOOR + 60, -700, FLOOR + 6, 500, FLOOR + 40, 1500, FLOOR - 30], 62, 50), lit('#4f7f76', 0.25, 0.4)), ...[[-760, 1], [-300, -1], [250, 1], [700, -1]].map(([x, s]) => path(limb([x, FLOOR + 40, x + 40 * s, FLOOR + 90, x + 110 * s, FLOOR + 120, x + 150 * s, FLOOR + 220], 30, 8), lit('#457069', 0.25, 0.4))));

const TIPS = [[-150, -250, -40, -130, 1], [-70, -300, 10, -150, -1], [60, -290, -10, -150, 1], [150, -230, 40, -120, -1], [-130, 250, -40, 130, -1], [-20, 290, -10, 150, 1], [110, 260, 30, 140, -1], [-310, 70, -150, 0, -1], [290, 20, 160, 70, 1]];

/** Shoots from one point; `grow(i => 0..1)` draws each with its two leaves. */
export function shoots() {
  const node = g(); const sprigs = TIPS.map(([x, y, cx, cy, s]) => {
    const stem = drawn(`M0 0Q${cx} ${cy} ${x} ${y}`, P.leafLight, 11); const leaves = [[1, 1], [0.66, -1]].map(([k]) => at(path(leafPath(64, 24), lit(k === 1 ? P.leafLight : P.leaf, 0.3, 0.2)), 0, 0, 0.01)); node.append(stem, ...leaves); const on = (k) => [2 * (1 - k) * k * cx + k * k * x, 2 * (1 - k) * k * cy + k * k * y];
    return (g0) => { stem.draw(g0); leaves.forEach((leaf, i) => { const u = i ? 0.62 : 1; const k = clamp((g0 - u * 0.7) / 0.3); const p = on(u); const q = on(u - 0.08); show(leaf, k > 0.01); move(leaf, p[0], p[1], Math.max(0.01, k), (Math.atan2(p[1] - q[1], p[0] - q[0]) * 180) / Math.PI + (i ? 48 * s : 0)); }); };
  });
  node.grow = (amount) => sprigs.forEach((draw, i) => draw(amount(i))); return node;
}
