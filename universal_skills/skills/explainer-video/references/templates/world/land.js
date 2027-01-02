// land.js - sky, hills, the ground as a cut slab, the great tree and what grows beneath it.
import { P, g, el, set, path, line, rect, circle, ellipse, text, move, at, lit, fall, veil, ball, halo, dark, pale, mix, glow, shadow, show, fade, puff, leafPath, limb, rng, clamp, lerp, keys, cubicD, onCurve, drawn } from './kit.js';

/** The hour of the day: 0 day, 1 evening, 2 night. Sky, tint and hills follow it. */
const HOUR = [
  { top: '#6fb9cf', mid: '#bfe2e0', low: '#fff0cd', tint: '#ffffff', sun: [0.2, 0.28], star: 0 },
  { top: '#1d5270', mid: '#e9926c', low: '#ffdc96', tint: '#ffe2cc', sun: [0.2, 0.5], star: 0.2 },
  { top: '#081c38', mid: '#1c4a70', low: '#4b93a0', tint: '#8aa6d2', sun: [0.2, 1.3], star: 1 },
];
/** Three ridges, far to near, for each hour: the air between them is a colour, never grey. */
const RIDGES = [['#a9d3c4', '#7dbba0', '#539c77'], ['#b27f90', '#5b8790', '#2d705f'], ['#3b6a9c', '#25557c', '#174a55']];
const between = (hour, name) => { const i = Math.min(1, Math.floor(hour)); return mix(HOUR[i][name], HOUR[i + 1][name], hour - i); };

export function sky() {
  const stops = [0, 0.3, 0.52].map((offset) => el('stop', { offset }));
  const fill = el('linearGradient', { id: 'sky', x1: 0, y1: 0, x2: 0, y2: 1 }, ...stops);
  const c = rng(11);
  const stars = g(...Array.from({ length: 90 }, () => circle(c(0, 1920), c(0, 560) ** 1, c(1, 2.6), '#fff6dc', { opacity: c(0.3, 0.95) })));
  const sun = g(circle(0, 0, 420, halo('#fff0b8', 0.85)), circle(0, 0, 62, '#fff6d6'));
  const moon = g(circle(0, 0, 220, halo('#d9f2ff', 0.4)), path('M30 -50A58 58 0 1 0 50 34A48 48 0 1 1 30 -50Z', '#f3f6e4'));
  const cloud = (seed, s) => { const k = rng(seed); return at(g(...Array.from({ length: 6 }, (_, i) => path(puff(k(80, 150), k(30, 52), 11, k), '#fff8e8', { transform: `translate(${i * 78 - 200} ${k(-22, 18)})`, opacity: 0.5 })), rect(-280, 12, 560, 34, '#fff8e8', 17, { opacity: 0.5 })), 0, 0, s); };
  const clouds = [1, 2, 3, 4].map((i) => g(cloud(i * 7, 0.55 + i * 0.14)));
  const node = g(fill, rect(0, 0, 1920, 1080, 'url(#sky)'), stars, sun, moon, ...clouds);
  node.update = (t, hour, cam) => {
    set(stops[0], { 'stop-color': between(hour, 'top') }); set(stops[1], { 'stop-color': between(hour, 'mid') }); set(stops[2], { 'stop-color': between(hour, 'low') });
    const i = Math.min(1, Math.floor(hour)); const k = hour - i;
    fade(stars, lerp(HOUR[i].star, HOUR[i + 1].star, k));
    move(sun, 1920 * 0.2 - cam.x * 0.03, 1080 * lerp(HOUR[i].sun[1], HOUR[i + 1].sun[1], k) - cam.y * 0.05);
    move(moon, 1480 - cam.x * 0.03, lerp(620, 190, clamp(hour - 1)) - cam.y * 0.05); fade(moon, clamp(hour * 1.4 - 1.4));
    clouds.forEach((node2, j) => { move(node2, ((j * 560 + t * (5 + j * 2) - cam.x * (0.04 + j * 0.012)) % 2500 + 2500) % 2500 - 280, 130 + j * 78 - cam.y * 0.06); set(node2, { opacity: lerp(0.9, 0.22, clamp(hour / 2)) }); });
  };
  node.tint = (hour) => between(hour, 'tint');
  return node;
}

/** One ridge with small trees; `depth` 0 is the farthest. */
export function ridge(seed, height, depth) {
  const c = rng(seed); const pts = []; for (let x = -9000; x <= 9000; x += 600) pts.push([x, -height * c(0.5, 1)]);
  let d = `M-9000 900L${pts[0][0]} ${pts[0][1]}`; for (let i = 1; i < pts.length; i += 1) { const [a, b] = [pts[i - 1], pts[i]]; d += `C${a[0] + 300} ${a[1]} ${b[0] - 300} ${b[1]} ${b[0]} ${b[1]}`; } d += 'L9000 900Z';
  const trees = []; for (let i = 0; i < 90; i += 1) { const x = c(-8800, 8800); const j = Math.floor((x + 9000) / 600); const k = (x + 9000) / 600 - j; const s = k * k * (3 - 2 * k); const y = lerp(pts[j][1], pts[j + 1] ? pts[j + 1][1] : pts[j][1], s); const r = c(34, 84);
    trees.push(c() > 0.45 ? path(`M${x - r * 0.45} ${y + 14}L${x} ${y - r * 2.1}L${x + r * 0.45} ${y + 14}Z`, 'inherit') : path(puff(r * 0.8, r * 0.7, 9, c), 'inherit', { transform: `translate(${x.toFixed(0)} ${(y - r * 0.5).toFixed(0)})` })); }
  trees.forEach((n) => n.removeAttribute('fill'));
  const hills = path(d, null); hills.removeAttribute('fill'); const wood = g(...trees); const node = g(wood, hills);
  node.update = (hour) => { const i = Math.min(1, Math.floor(hour)); const base = mix(RIDGES[i][depth], RIDGES[i + 1][depth], hour - i); set(hills, { fill: fallFor(base) }); set(wood, { fill: mix(base, '#0a2a30', 0.16) }); };
  const fallFor = (base) => { const key = `ridge${seed}`; let grad = node.querySelector(`#${key}`); if (!grad) { grad = el('linearGradient', { id: key, x1: 0, y1: 0, x2: 0, y2: 1 }, el('stop', { offset: 0 }), el('stop', { offset: 0.6 })); node.prepend(grad); } set(grad.children[0], { 'stop-color': pale(base, 0.18) }); set(grad.children[1], { 'stop-color': mix(base, '#10343a', 0.25) }); return `url(#${key})`; };
  return node;
}

/** The slab: a meadow with a path on top, and the earth cut open below. */
export function ground(x0, x1, o = {}) {
  const c = rng(21); const w = x1 - x0;
  const edge = (y, rough, step, seed) => { const k = rng(seed); let d = `M${x0} ${y}`; for (let x = x0; x < x1; x += step) d += `Q${x + step / 2} ${y + k(-rough, rough)} ${x + step} ${y}`; return d; };
  const close = (d, y) => `${d}L${x1} ${y}L${x0} ${y}Z`;
  const grass = []; for (let i = 0; i < w / 26; i += 1) { const x = c(x0, x1); const y = c(6, 104); const s = c(0.5, 1.1); grass.push(path(`M${x} ${y}q${-7 * s} ${-20 * s} ${-15 * s} ${-25 * s}q${13 * s} ${4 * s} ${16 * s} ${20 * s}q${3 * s} ${-18 * s} ${13 * s} ${-27 * s}q${-2 * s} ${17 * s} ${-5 * s} ${32 * s}Z`, mix(P.leaf, P.leafLight, c(0, 0.8)), { opacity: 0.85 })); if (c() > 0.86) grass.push(circle(x + 16, y - 24, 6, [P.mangoLight, '#fff3e0', '#f08bb5'][Math.floor(c(0, 3))])); }
  const stones = []; for (let i = 0; i < w / 34; i += 1) { const y = 250 + c() ** 1.5 * 1900; const r = c(8, 30); stones.push(ellipse(c(x0, x1), y, r * 1.3, r, mix('#8a7462', '#2c5054', clamp(y / 1500)), { opacity: 0.5 })); }
  const pave = []; for (let x = x0 + 30; x < x1; x += 74) pave.push(ellipse(x + c(-8, 8), 62 + c(-5, 5), c(28, 36), c(9, 13), lit(mix('#d9c49a', '#b79d74', c(0, 1)), 0.3, 0.2)));
  const base = o.depth || 2600;
  return g(path(close(edge(150, 24, 260, 3), base), fall('#5b3c2b', '#06181c', '#14333a')), ...stones,
    line(edge(520, 60, 700, 8), '#7b5a41', 9, { opacity: 0.28 }), line(edge(900, 80, 900, 9), '#3c7274', 9, { opacity: 0.2 }),
    path(close(edge(160, 26, 180, 5), 168), '#2b4a2c'), path(`${edge(-4, 8, 220, 6)}L${x1} 148${[...Array(Math.ceil(w / 90))].map((_, i) => `q-22 ${24 + (i * 37) % 30} -45 0q-20 ${14 + (i * 53) % 22} -45 0`).join('')}L${x0} 148Z`, fall('#6fae5c', '#2d6b3c')), rect(x0, 44, w, 36, '#c8ad7d', 18, { opacity: 0.6 }), ...pave, ...grass);
}

export function bush(seed = 1, s = 1, flowers = null) {
  const c = rng(seed); const n = g(shadow(0, 4, 130 * s, 20 * s)); const base = mix(P.leaf, '#2b6d55', c(0, 0.7));
  for (let i = 0; i < 5; i += 1) n.append(path(puff(c(52, 84) * s, c(44, 66) * s, 10, c), lit(mix(base, P.leafLight, i * 0.07), 0.2, 0.34), { transform: `translate(${(-88 + i * 44) * s} ${-c(36, 62) * s})` }));
  if (flowers) for (let i = 0; i < 9; i += 1) n.append(circle(c(-110, 110) * s, -c(26, 104) * s, c(5, 9) * s, flowers));
  return n;
}
export function lantern(length = 150) { return g(line(`M0 0L0 ${length}`, '#15302f', 4), path(`M-20 ${length}L20 ${length}L28 ${length + 52}L-28 ${length + 52}Z`, fall('#fff0b5', '#f6a21a')), rect(-26, length - 8, 52, 12, '#3a2a20', 4), rect(-32, length + 50, 64, 11, '#3a2a20', 4)); }

/** The great tree with a door: the one place to ask. Origin at the middle of its foot. */
export function tree(o = {}) {
  const { seed = 9 } = o; const c = rng(seed); const bark = '#8a5a3b';
  const trunk = 'M-470 40C-360 10 -318 -80 -300 -240C-284 -420 -292 -620 -340 -860L-190 -900C-150 -820 -90 -780 -20 -780C60 -780 130 -830 170 -930L330 -880C276 -700 272 -470 290 -260C304 -90 352 6 480 40C380 62 300 30 226 62C150 30 60 74 -20 48C-110 74 -190 30 -260 62C-330 34 -400 60 -470 40Z';
  const grain = []; for (let i = 0; i < 46; i += 1) { const x = c(-280, 260); const y = c(-820, -20); const l = c(60, 190); if (Math.abs(x) < 190 && y + l > -460) continue; grain.push(line(`M${x} ${y}q${c(-14, 14)} ${l / 2} ${c(-8, 8) + x * 0.03} ${l}`, c() > 0.5 ? dark(bark, 0.42) : pale(bark, 0.34), c(4, 9), { opacity: 0.42 })); }
  const limbs = [[-250, -820, -420, -1040, -760, -1080, -1020, -1180], [-170, -850, -240, -1160, -360, -1400, -420, -1660], [210, -850, 340, -1100, 700, -1120, 980, -1240], [170, -850, 220, -1200, 330, -1420, 430, -1700], [0, -780, 10, -1100, -20, -1400, 20, -1800]].map((q, i) => path(limb(q, i === 4 ? 210 : 170, 36), lit(dark(bark, 0.14 + i * 0.03))));
  const spots = []; const ring = (n, rx, ry, cy, r, tone, jitter) => { for (let i = 0; i < n; i += 1) { const a = (i / n) * Math.PI * 2 + c(-0.2, 0.2); const k = c(0.55, 1); spots.push({ x: Math.cos(a) * rx * k, y: cy + Math.sin(a) * ry * k, r: r * c(0.8, 1.2), tone: tone + c(-jitter, jitter) }); } };
  ring(20, 1180, 640, -1560, 290, 0.02, 0.05); ring(16, 1000, 560, -1620, 250, 0.3, 0.08); ring(13, 760, 430, -1720, 210, 0.55, 0.09);
  ring(7, 420, 230, -1560, 270, 0.34, 0.06);
  const crown = g(...spots.map((s) => { const light = clamp(s.tone + (-s.x / 2600) + (-(s.y + 1560) / 2100)); return path(puff(s.r * 1.16, s.r * 0.86, 15, c, 0.12), lit(mix('#12523f', '#58b466', light), 0.2, 0.3), { transform: `translate(${s.x.toFixed(0)} ${s.y.toFixed(0)})` }); }));
  const leaves = []; for (let i = 0; i < 230; i += 1) { const s = spots[Math.floor(c(0, spots.length))]; const a = c(0, 6.28); const k = c(0.2, 0.96); const light = clamp(0.45 - s.x / 2600 - (s.y + 1560) / 1900); leaves.push(path(leafPath(c(34, 60), c(10, 17)), mix('#2a7d52', '#c3dd7c', clamp(light + c(-0.2, 0.3))), { transform: `translate(${(s.x + Math.cos(a) * s.r * k).toFixed(0)} ${(s.y + Math.sin(a) * s.r * 0.74 * k).toFixed(0)}) rotate(${c(0, 360).toFixed(0)})`, opacity: 0.85 })); }
  const lampsAt = [[-880, -1060, 120], [-610, -1010, 210], [-400, -940, 110], [430, -960, 130], [650, -1030, 220], [900, -1090, 130]];
  const hung = lampsAt.map(([x, y, l]) => { const n = lantern(l); n.home = [x, y, l]; return at(n, x, y); });
  // the door: a frame, two leaves and a warm hall behind them
  const arch = (w, h) => `M${-w / 2} 0L${-w / 2} ${-h + w / 2}A${w / 2} ${w / 2} 0 0 1 ${w / 2} ${-h + w / 2}L${w / 2} 0Z`;
  const hall = g(path(arch(250, 420), fall('#fff3c4', '#f2a93b')), path('M-125 0L-72 -60L72 -60L125 0Z', '#c98443'), line('M-72 -60L-72 -300M72 -60L72 -300', '#c77f36', 8, { opacity: 0.6 }), path('M-46 -60L-46 -84L0 -84L0 -108L46 -108L46 -60Z', '#a8642f'), line('M0 -410L0 -330', '#7a4a22', 6), path('M-30 -306C-28 -334 28 -334 30 -306Z', '#1fa97c'));
  const leafDoor = (side) => { const n = g(path(side < 0 ? 'M-125 0L-125 -295A125 125 0 0 1 0 -420L0 0Z' : 'M125 0L125 -295A125 125 0 0 0 0 -420L0 0Z', lit('#1fa97c', 0.24, 0.32)), ...[0, 1].map((i) => rect(side < 0 ? -98 : 26, -160 + i * -130, 72, 104, dark('#1fa97c', 0.25), 9, { opacity: 0.7 })), circle(side * 20, -170, 11, P.mangoLight)); return n; };
  const [dl, dr] = [leafDoor(-1), leafDoor(1)];
  const frame = g(path(arch(330, 462), lit('#4a2f1f', 0.25, 0.3)), path(arch(292, 442), lit('#6fd3a2', 0.3, 0.3)), path(arch(262, 426), '#3b2415'));
  const sill = g(rect(-200, -6, 400, 24, lit('#a9a08b'), 8), rect(-236, 14, 472, 26, lit('#8f8773'), 8));
  const doorNode = g(frame, hall, dl, dr, sill);
  const ports = [[-150, -610, 46], [96, -640, 38]].map(([x, y, r]) => g(circle(x, y, r + 11, lit('#4a2f1f')), circle(x, y, r, fall('#ffe9a8', '#f1a53c')), line(`M${x - r} ${y}L${x + r} ${y}M${x} ${y - r}L${x} ${y + r}`, '#4a2f1f', 6)));
  const node = g(shadow(60, 30, 760, 80, 0.7), ...limbs, path(trunk, lit(bark, 0.24, 0.42)), ...grain, path('M-300 -240C-284 -420 -292 -620 -340 -860L-190 -900C-150 -820 -90 -780 -20 -780C60 -780 130 -830 170 -930L330 -880L300 -700C100 -640 -140 -650 -310 -690Z', veil('#04181c', 0.55, 0)), ...ports, doorNode, ...hung, crown, g(...leaves));
  const hallGlow = g(glow(0, -210, 420, P.mangoLight, 0.62), path('M-120 0L120 0L340 170L-300 170Z', veil(P.mangoLight, 0.6, 0)));
  const doorGlow = glow(0, -230, 330, '#6ff0b8', 0.5); const lampGlow = lampsAt.map(([x, y, l]) => glow(x, y + l + 26, 190, P.mangoLight, 0.9));
  node.lights = g(doorGlow, hallGlow, ...lampGlow, ...[[-150, -610], [96, -640]].map(([x, y]) => glow(x, y, 120, P.mangoLight, 0.6)));
  node.open = (k) => { set(dl, { transform: `translate(${-125 * (1 - lerp(1, 0.16, k))} 0) scale(${lerp(1, 0.16, k)} 1)` }); set(dr, { transform: `translate(${125 * (1 - lerp(1, 0.16, k))} 0) scale(${lerp(1, 0.16, k)} 1)` }); fade(hallGlow, k); show(hall, k > 0.001); };
  node.sway = (t) => { hung.forEach((n, i) => { const a = Math.sin(t * 0.9 + i * 1.7) * 2.6; move(n, n.home[0], n.home[1], 1, a); const r = (a * Math.PI) / 180; set(lampGlow[i], { cx: n.home[0] - Math.sin(r) * (n.home[2] + 26), cy: n.home[1] + Math.cos(r) * (n.home[2] + 26) }); }); move(crown, Math.sin(t * 0.5) * 5, Math.sin(t * 0.7) * 3); };
  node.open(0); return node;
}

/** Roots that branch downwards; .pulse lights them from the top, 0..1. */
export function roots(seed = 5) {
  const c = rng(seed); const limbs = []; const veins = [];
  const grow = (x, y, a, l, w, depth) => { const bend = c(-0.45, 0.45); const x1 = x + Math.cos(a) * l; const y1 = y + Math.sin(a) * l; const q = [x, y, x + Math.cos(a - bend) * l * 0.35, y + Math.sin(a - bend) * l * 0.35, x + Math.cos(a + bend) * l * 0.7, y + Math.sin(a + bend) * l * 0.7, x1, y1];
    limbs.push(circle(x, y, w * 0.5, mix('#9a6a48', '#3f7a78', clamp(y / 1500)))); limbs.push(path(limb(q, w, w * 0.5), lit(mix('#9a6a48', '#3f7a78', clamp(y1 / 1500)), 0.25, 0.4))); veins.push({ node: drawn(cubicD(q), depth < 2 ? P.mangoLight : P.lagoonLight, Math.max(3, w * 0.11), { opacity: 0.5 }), depth });
    if (depth < 4) { const n = depth < 1 ? 3 : 2; for (let i = 0; i < n; i += 1) grow(x1, y1, a + (i - (n - 1) / 2) * c(0.5, 0.85) + c(-0.12, 0.12), l * c(0.6, 0.82), w * 0.5, depth + 1); } };
  [[-330, 60, 2.45, 420, 120], [-150, 70, 1.95, 400, 130], [20, 70, 1.57, 360, 140], [190, 70, 1.2, 400, 130], [350, 60, 0.7, 430, 120]].forEach((r) => grow(...r, 0));
  const node = g(...limbs, ...veins.map((v) => v.node)); node.pulse = (k) => veins.forEach((v) => v.node.draw(clamp(k * 5 - v.depth))); node.pulse(0); return node;
}

/** Weather between the hills and the houses; `update(t)` lets it fall. */
export const WEATHER = {
  rain: () => falling(150, 980, '#5d7280', 0.36, (c, x, y) => line(`M${x} ${y}l-7 ${c(34, 58)}`, '#dbe9ef', c(2.5, 4), { opacity: c(0.3, 0.6) })),
  snow: () => falling(130, 95, '#a9bccb', 0.3, (c, x, y) => circle(x, y, c(3, 8), '#ffffff', { opacity: c(0.5, 0.95) })),
};
function falling(count, speed, air, thick, drop) {
  const sheet = (seed) => { const c = rng(seed); return g(...Array.from({ length: count }, () => drop(c, c(0, 1960), c(0, 1080)))); };
  const two = [sheet(4), sheet(4)]; const node = g(rect(0, 0, 1920, 1080, air, 0, { opacity: thick }), ...two);
  node.update = (t) => { const y = (t * speed) % 1080; two.forEach((n, i) => move(n, 0, y - i * 1080)); }; node.update(0); return node;
}
