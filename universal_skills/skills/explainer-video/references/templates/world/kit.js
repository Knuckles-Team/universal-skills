// kit.js - the drawing kit: SVG elements, easing, seeded chance and the one light.
// Everything here is a pure function of its arguments, so a frame depends on time only.
const NS = 'http://www.w3.org/2000/svg';

export const P = {
  ink: '#0b2a2c', deep: '#061b1f', cream: '#faf3de', paper: '#fffaf0', sage: '#b5c5ab',
  leaf: '#1b7a3e', leafLight: '#3cc46a', lagoon: '#087c80', lagoonLight: '#14c4be',
  sky: '#0b6fa8', skyLight: '#2ea8e6', mango: '#f6a21a', mangoLight: '#ffc24b',
  pink: '#c21e75', berry: '#b3202f', violet: '#6d3fd1',
  wood: '#a8673a', woodDark: '#6b3d22', soil: '#4a3327', stone: '#8f9c94',
};

export function setPalette(tokens = {}) {
  for (const [name, value] of Object.entries(tokens)) if (name in P) P[name] = value;
}

export function el(tag, attrs = {}, ...kids) {
  const node = document.createElementNS(NS, tag);
  set(node, attrs);
  for (const kid of kids.flat()) if (kid) node.append(kid);
  return node;
}
export function set(node, attrs) {
  for (const [key, value] of Object.entries(attrs)) {
    if (value === undefined || value === null) continue;
    const next = typeof value === 'number' ? String(Math.round(value * 1000) / 1000) : value;
    if (node.getAttribute(key) !== next) node.setAttribute(key, next);
  }
  return node;
}
export const g = (...kids) => el('g', {}, ...kids);
export const path = (d, fill, more = {}) => el('path', { d, fill, ...more });
export const line = (d, stroke, width, more = {}) => el('path', {
  d, stroke, 'stroke-width': width, fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', ...more });
export const rect = (x, y, width, height, fill, rx = 0, more = {}) =>
  el('rect', { x, y, width, height, fill, rx, ...more });
export const circle = (cx, cy, r, fill, more = {}) => el('circle', { cx, cy, r, fill, ...more });
export const ellipse = (cx, cy, rx, ry, fill, more = {}) => el('ellipse', { cx, cy, rx, ry, fill, ...more });
export const text = (words, x, y, size, fill, more = {}) => {
  const node = el('text', { x, y, 'font-size': size, fill, 'font-weight': 650, ...more });
  node.textContent = words;
  return node;
};
export const move = (node, x = 0, y = 0, scale = 1, turn = 0, scaleY = scale) => set(node, {
  transform: `translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${turn.toFixed(2)}) scale(${scale.toFixed(4)} ${scaleY.toFixed(4)})` });
export const at = (node, x, y, scale = 1, turn = 0) => { move(node, x, y, scale, turn); return node; };
export function show(node, on) { node.style.display = on ? '' : 'none'; return node; }
export function fade(node, amount) {
  show(node, amount > 0.003);
  return set(node, { opacity: amount >= 1 ? 1 : Math.max(0, amount) });
}

// -- time ------------------------------------------------------------------
export const clamp = (v, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, v));
export const lerp = (a, b, k) => a + (b - a) * k;
export const ease = {
  line: (k) => k,
  io: (k) => k * k * k * (k * (k * 6 - 15) + 10),
  out: (k) => 1 - (1 - k) ** 3,
  in: (k) => k * k * k,
  back: (k) => 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2,
};
/** 0 before `from`, 1 after `from + length`, eased between. */
export const ramp = (t, from, length = 0.6, curve = ease.io) => curve(clamp((t - from) / length));
/** Up at `from`, down at `to`. */
export const span = (t, from, to, edge = 0.4) => ramp(t, from, edge) * (1 - ramp(t, to, edge));
/** Keyframes [[time, value, easing?], ...]; the easing leads INTO its key. */
export function keys(t, list) {
  if (t <= list[0][0]) return list[0][1];
  for (let i = 1; i < list.length; i += 1) {
    const [t1, v1, curve = ease.io] = list[i];
    const [t0, v0] = list[i - 1];
    if (t <= t1) {
      const k = curve(clamp((t - t0) / (t1 - t0 || 1)));
      return Array.isArray(v0) ? v0.map((v, j) => lerp(v, v1[j], k)) : lerp(v0, v1, k);
    }
  }
  return list[list.length - 1][1];
}
export function rng(seed) {
  let s = seed >>> 0;
  return (lo = 0, hi = 1) => {
    s = (s + 0x6d2b79f5) >>> 0;
    let r = Math.imul(s ^ (s >>> 15), 1 | s);
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
    return lo + (((r ^ (r >>> 14)) >>> 0) / 4294967296) * (hi - lo);
  };
}
/** Point and heading on a cubic [x0,y0,x1,y1,x2,y2,x3,y3]. */
export function onCurve(c, k) {
  const u = 1 - k;
  const p = (i) => u * u * u * c[i] + 3 * u * u * k * c[i + 2] + 3 * u * k * k * c[i + 4] + k * k * k * c[i + 6];
  const d = (i) => 3 * u * u * (c[i + 2] - c[i]) + 6 * u * k * (c[i + 4] - c[i + 2]) + 3 * k * k * (c[i + 6] - c[i + 4]);
  return { x: p(0), y: p(1), turn: (Math.atan2(d(1), d(0)) * 180) / Math.PI };
}

// -- colour and light --------------------------------------------------------
const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
export const mix = (a, b, k) => {
  const [x, y] = [hex(a), hex(b)];
  return `#${x.map((v, i) => Math.round(lerp(v, y[i], clamp(k))).toString(16).padStart(2, '0')).join('')}`;
};
export const dark = (c, k = 0.3) => mix(c, '#0a2233', k);
export const pale = (c, k = 0.3) => mix(c, '#fff1cf', k);

let defs;
const made = new Map();
export function startDefs(svg) { defs = el('defs'); svg.append(defs); made.clear(); }
function once(key, build) {
  if (!made.has(key)) { const id = `d${made.size}`; defs.append(build(id)); made.set(key, `url(#${id})`); }
  return made.get(key);
}
/** The one light: it comes from the upper left. Every solid is filled through it. */
export const lit = (c, bright = 0.24, shadow = 0.3) => once(`lit${c}${bright}${shadow}`, (id) =>
  el('linearGradient', { id, x1: 0, y1: 0, x2: 1, y2: 0.75 },
    el('stop', { offset: 0, 'stop-color': pale(c, bright) }),
    el('stop', { offset: 0.45, 'stop-color': c }),
    el('stop', { offset: 1, 'stop-color': dark(c, shadow) })));
export const fall = (top, bottom, mid) => once(`fall${top}${bottom}${mid}`, (id) =>
  el('linearGradient', { id, x1: 0, y1: 0, x2: 0, y2: 1 },
    el('stop', { offset: 0, 'stop-color': top }),
    mid && el('stop', { offset: 0.5, 'stop-color': mid }),
    el('stop', { offset: 1, 'stop-color': bottom })));
/** A falling gradient that ends in nothing: soft shades under eaves and tables. */
export const veil = (c, from, to, across = false) => once(`veil${c}${from}${to}${across}`, (id) =>
  el('linearGradient', { id, x1: 0, y1: 0, x2: across ? 1 : 0, y2: across ? 0 : 1 },
    el('stop', { offset: 0, 'stop-color': c, 'stop-opacity': from }),
    el('stop', { offset: 1, 'stop-color': c, 'stop-opacity': to })));
export const halo = (c, strength = 0.8) => once(`halo${c}${strength}`, (id) =>
  el('radialGradient', { id },
    el('stop', { offset: 0, 'stop-color': c, 'stop-opacity': strength }),
    el('stop', { offset: 0.25, 'stop-color': c, 'stop-opacity': strength * 0.55 }),
    el('stop', { offset: 0.6, 'stop-color': c, 'stop-opacity': strength * 0.14 }),
    el('stop', { offset: 1, 'stop-color': c, 'stop-opacity': 0 })));
export const ball = (c) => once(`ball${c}`, (id) =>
  el('radialGradient', { id, cx: 0.34, cy: 0.28, r: 0.85 },
    el('stop', { offset: 0, 'stop-color': pale(c, 0.45) }),
    el('stop', { offset: 0.45, 'stop-color': c }),
    el('stop', { offset: 1, 'stop-color': dark(c, 0.38) })));
export const glow = (x, y, r, c, strength) => set(circle(x, y, r, halo(c, strength)), { 'data-light': 1 }); // light covers nothing
export const shadow = (x, y, rx, ry = rx * 0.16, strength = 0.42) => el('ellipse', {
  cx: x + rx * 0.16, cy: y, rx, ry, fill: halo('#04181c', strength) });
export function clip(shape) { const id = `c${made.size}x${defs.childNodes.length}`; defs.append(el('clipPath', { id }, shape)); return `url(#${id})`; }

// -- organic shapes ----------------------------------------------------------
/** A closed soft blob with bumps, for foliage, clouds and bushes. */
export function puff(rx, ry, bumps, chance, rough = 0.16) {
  const pts = [];
  for (let i = 0; i < bumps; i += 1) {
    const a = (i / bumps) * Math.PI * 2;
    const r = 1 + chance(-rough, rough) * 0.5;
    pts.push([Math.cos(a) * rx * r, Math.sin(a) * ry * r]);
  }
  let d = `M${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < bumps; i += 1) {
    const [a, b] = [pts[i], pts[(i + 1) % bumps]];
    const r = Math.hypot(b[0] - a[0], b[1] - a[1]) * 0.56;
    d += `A${r.toFixed(1)} ${r.toFixed(1)} 0 0 1 ${b[0].toFixed(1)} ${b[1].toFixed(1)}`;
  }
  return `${d}Z`;
}
export const leafPath = (length, width) =>
  `M0 0C${length * 0.25} ${-width} ${length * 0.75} ${-width} ${length} 0C${length * 0.75} ${width} ${length * 0.25} ${width} 0 0Z`;
/** A tapered limb along a cubic: roots, branches, trunks. */
export function limb(c, w0, w1, steps = 18) {
  const up = []; const down = [];
  for (let i = 0; i <= steps; i += 1) {
    const k = i / steps; const q = onCurve(c, k); const a = (q.turn * Math.PI) / 180;
    const w = lerp(w0, w1, k) / 2;
    up.push(`${(q.x - Math.sin(a) * w).toFixed(1)} ${(q.y + Math.cos(a) * w).toFixed(1)}`);
    down.unshift(`${(q.x + Math.sin(a) * w).toFixed(1)} ${(q.y - Math.cos(a) * w).toFixed(1)}`);
  }
  const end = (w) => `A${w / 2} ${w / 2} 0 0 0`; return `M${up.join('L')}${end(w1)} ${down.join('L')}${end(w0)} ${up[0]}Z`; // both ends are round
}
export const cubicD = (c) => `M${c[0]} ${c[1]}C${c[2]} ${c[3]} ${c[4]} ${c[5]} ${c[6]} ${c[7]}`;
/** A stroke that draws itself: returns the node with .draw(0..1). */
export function drawn(d, stroke, width, more = {}) {
  const node = line(d, stroke, width, { pathLength: 1, 'stroke-dasharray': '1 1', ...more });
  node.draw = (k) => { show(node, k > 0.002); set(node, { 'stroke-dashoffset': 1 - clamp(k) }); };
  return node;
}
