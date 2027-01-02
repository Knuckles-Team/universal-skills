// net.js - the knowledge graph as a growing net: seeds of light joined by tendrils.
import { P, g, set, path, line, rect, circle, text, at, move, lit, ball, dark, pale, mix, glow, show, fade, clamp, ramp, lerp, drawn, cubicD, onCurve } from './kit.js';
import { symbol } from './things.js';

const WIDE = 0.56; // mean glyph width of the film's face, as a share of its size
export const widthOf = (words, size) => words.length * size * WIDE;
/** The width of a few words by their letters, for a board that must fit: capitals and m are wide, i and l are narrow. */
export const inked = (words, size) => [...words].reduce((sum, c) => sum + (/[MWmw@]/.test(c) ? 0.88 : /[A-Z]/.test(c) ? 0.69 : /[iljtfrI.,:' ]/.test(c) ? 0.36 : 0.6), 0) * size;
/** The size of a large name beside the picture: a short name as wished, a longer one so that it stays inside. */
export const fitted = (name, size) => (name.length < 8 ? size : Math.min(size, 1060 / name.length));

/**
 * nodes: [{id, x, y, icon, label, color, from}]; links: [{a, b, label, rule}]
 * A node carries a small flag with the house its fact came from.
 */
export function net(o) {
  const { nodes, links, size = 40 } = o; const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
  let far = 1; const light = g(); const lines = g(); const seeds = g(); const api = { node: {}, link: {} };
  for (const l of links) {
    const [a, b] = [byId[l.a], byId[l.b]]; const dx = b.x - a.x; const sag = l.sag ?? 50;
    const q = [a.x, a.y, a.x + dx * 0.3, a.y + sag, a.x + dx * 0.7, b.y + sag, b.x, b.y]; const color = l.rule ? P.mangoLight : P.lagoonLight;
    const wide = drawn(cubicD(q), color, l.rule ? 30 : 24, { opacity: 0.2 }); const core = drawn(cubicD(q), pale(color, 0.35), l.rule ? 10 : 7);
    const beads = [0, 0.33, 0.66].map(() => circle(0, 0, l.rule ? 10 : 7, '#fff')); const mid = onCurve(q, l.at ?? 0.5); const w = widthOf(l.label || '', size) + 44;
    const tag = l.label ? at(g(rect(-w / 2, -size * 0.78, w, size * 1.5, l.rule ? P.mango : '#0d3a40', size * 0.75, { stroke: color, 'stroke-width': 2.5 }), text(l.label, 0, size * 0.3, size, l.rule ? '#2b1a00' : P.cream, { 'text-anchor': 'middle' })), 0, 0) : null; if (tag) tag.setAttribute('class', 'label');
    lines.append(wide, core, ...beads); if (tag) seeds.append(tag);
    let quiet = 0; api.link[`${l.a}-${l.b}`] = { q, hush: (k) => { quiet = k; }, grow: (k, t = 0) => { wide.draw(k); core.draw(k); if (tag) { const s = clamp(k * 2.5 - 1.5); fade(tag, s > 0.01 ? (1 - quiet) * far : 0); move(tag, mid.x + (l.dx || 0), mid.y + (l.dy || 0), 0.6 + 0.4 * s); } beads.forEach((bead, i) => { const u = (t * 0.34 + i * 0.33) % 1; show(bead, k >= 1); const p = onCurve(q, u); set(bead, { cx: p.x, cy: p.y, opacity: Math.sin(u * Math.PI) }); }); } };
  }
  for (const n of nodes) {
    const r = n.r || 74; const color = n.color || P.lagoon; const aura = glow(0, 0, r * 2.9, n.rule ? P.mangoLight : pale(color, 0.3), 0.75); const w = widthOf(n.label, size) + 48;
    const flag = n.from ? at(g(circle(0, 0, 33, '#0a2b30', { stroke: n.fromColor || P.mangoLight, 'stroke-width': 4 }), at(symbol(n.from, n.fromColor || P.mangoLight), 0, 0, 0.42)), r * 0.78, -r * 0.78) : null;
    const body = g(circle(5, 9, r, '#02090b', { opacity: 0.4 }), circle(0, 0, r, lit(pale(color, 0.25), 0.3, 0.3)), circle(0, 0, r - 9, ball(color)), at(symbol(n.icon, n.iconColor || P.cream), 0, 0, r / 74), flag,
      set(g(rect(-w / 2, r + 14, w, size * 1.5, n.rule ? P.mango : '#08262b', size * 0.75, { opacity: n.rule ? 1 : 0.94 }), text(n.label, 0, r + 14 + size * 1.07, size, n.rule ? '#2b1a00' : P.cream, { 'text-anchor': 'middle' })), { class: 'label' }));
    light.append(aura); seeds.append(body);
    api.node[n.id] = { x: n.x, y: n.y, grow: (k, t = 0) => { const s = k <= 0 ? 0 : 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2; show(body, k > 0.01); move(body, n.x, n.y + Math.sin(t * 1.1 + n.x) * 4, Math.max(0.01, s)); move(aura, n.x, n.y, Math.max(0.01, k) * (1 + Math.sin(t * 2 + n.y) * 0.05)); show(aura, k > 0.01); } };
  }
  api.tags = (k) => { far = k; seeds.querySelectorAll('.label').forEach((n) => fade(n, k)); };
  api.under = lines; api.over = seeds; api.lights = light; return api;
}
