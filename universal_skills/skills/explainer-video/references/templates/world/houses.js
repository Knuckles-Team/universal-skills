// houses.js - a house per connector kind: an outside that swings open and a room that is really inside.
import { leafPath, P, g, el, set, path, line, rect, circle, ellipse, text, move, at, lit, fall, veil, dark, pale, mix, glow, shadow, show, fade, rng, clip, lerp, clamp } from './kit.js';
import { wall as wallOf } from './records.js';
import { symbol, keycase, page, lamp, lampLight, pot, tray, parcel, envelope } from './things.js';

const ROOF = {
  gable: (w, h) => `M${-w / 2 - 44} 0L0 ${-h}L${w / 2 + 44} 0Z`,
  barn: (w, h) => `M${-w / 2 - 40} 0L${-w / 2 + 46} ${-h * 0.66}L0 ${-h}L${w / 2 - 46} ${-h * 0.66}L${w / 2 + 40} 0Z`,
  round: (w, h) => `M${-w / 2 - 36} 0C${-w / 2 - 20} ${-h * 1.05} ${w / 2 + 20} ${-h * 1.05} ${w / 2 + 36} 0Z`,
  hip: (w, h) => `M${-w / 2 - 50} 0L${-w / 2 + 120} ${-h}L${w / 2 - 120} ${-h}L${w / 2 + 50} 0Z`,
};
function shingles(w, h, color, chance) {
  const rows = [];
  for (let y = 22, r = 0; y < h; y += 34, r += 1) {
    let d = '';
    for (let x = -w / 2 - 60 + (r % 2) * 27; x < w / 2 + 60; x += 54) d += `M${x} ${-y}q27 22 54 0`;
    rows.push(line(d, dark(color, 0.34), 4, { opacity: 0.5 }));
    if (chance() > 0.3) rows.push(rect(chance(-w / 2, w / 2 - 54), -y - 30, 50, 30, pale(color, 0.3), 6, { opacity: 0.25 }));
  }
  return rows;
}
function windowPane(w, h, frame) {
  return g(rect(-7, -7, w + 14, h + 14, lit(frame, 0.2, 0.25), 8), rect(0, 0, w, h, fall('#ffe6a3', '#f3a83f'), 4), path(`M${w * 0.08} ${h}L${w * 0.5} 0L${w * 0.72} 0L${w * 0.3} ${h}Z`, '#fff', { opacity: 0.22 }),
    line(`M${w / 2} 0L${w / 2} ${h}M0 ${h * 0.45}L${w} ${h * 0.45}`, frame, 7), rect(-16, h + 4, w + 32, 14, lit(pale(frame, 0.2)), 4));
}

/**
 * o: { w, h, wall, roof, roofColor, trim, sign, icon, room(w,h) -> node, seed }
 * .open(0..1) swings the front away; .lights belongs into the light layer.
 */
export function house(o) {
  const { w = 760, h = 640, wall = '#e8d9b8', roof = 'gable', roofColor = '#b5533c', trim = '#5a3a28', sign = '', icon = null, room = null, seed = 1, roofH = 330, chimney = true, shop = false, inside = shop, cellar = 0 } = o;
  const chance = rng(seed);
  const boards = []; for (let y = -h + 40; y < 0; y += 40) boards.push(line(`M${-w / 2} ${y}L${w / 2} ${y}`, dark(wall, 0.3), 2.5, { opacity: 0.32 }));
  for (let i = 0; i < 16; i += 1) { const y = -h + 40 * Math.floor(chance(1, h / 40)); const x = chance(-w / 2 + 20, w / 2 - 80); boards.push(rect(x, y, chance(40, 90), 38, chance() > 0.5 ? pale(wall, 0.4) : dark(wall, 0.2), 2, { opacity: 0.25 })); }
  const windows = []; const spots = [];
  const addWindow = (x, y, ww, hh) => { windows.push(at(windowPane(ww, hh, trim), x, y)); spots.push(glow(x + ww / 2, y + hh / 2, ww * 1.5, P.mangoLight, 0.55)); };
  const doorX = shop ? w * 0.29 : -65;
  if (shop) { addWindow(-w * 0.43, -h * 0.64, w * 0.62, h * 0.42); } else { addWindow(-w * 0.41, -h * 0.66, w * 0.19, h * 0.28); addWindow(w * 0.22, -h * 0.66, w * 0.19, h * 0.28); }
  const door = at(g(rect(-12, -302, 154, 302, lit(trim, 0.2, 0.3), 12), rect(0, -290, 130, 290, lit(shop ? P.lagoon : roofColor, 0.15, 0.3), 8), rect(18, -268, 94, 104, fall('#ffe0a0', '#eda040'), 6), rect(18, -140, 94, 112, dark(shop ? P.lagoon : roofColor, 0.25), 6, { opacity: 0.55 }), circle(112, -150, 8, P.mangoLight)), doorX, 0);
  spots.push(glow(doorX + 65, -215, 150, P.mangoLight, 0.5));
  const awning = shop ? at(g(...Array.from({ length: 9 }, (_, i) => path(`M${i * 66} 0L${i * 66 + 66} 0L${i * 72 + 66} 74q-35 30 -70 0Z`, i % 2 ? P.paper : P.leaf)), rect(0, 0, 598, 12, dark(P.leaf, 0.3))), -w * 0.46, -h * 0.72) : null;
  const front = () => g(rect(-w / 2, -h, w, h, lit(wall, 0.3, 0.22)), ...boards.map((b) => b.cloneNode(true)), rect(-w / 2, -h, w, 90, veil('#0a2233', 0.38, 0)), rect(-w / 2, -40, w, 40, lit('#8c8577', 0.2, 0.3)),
    rect(-w / 2, -h, 20, h, lit(trim)), rect(w / 2 - 20, -h, 20, h, lit(trim)));
  const faces = []; // windows and door shut before the wall folds away: always solid, and no strip of them stays
  const half = (side) => { const face = g(...windows.map((n) => n.cloneNode(true)), door.cloneNode(true), awning && awning.cloneNode(true)); faces.push(face); const node = g(front(), face); set(node, { 'clip-path': clip(rect(side < 0 ? -w / 2 - 30 : -1, -h - 10, w / 2 + 31, h + 30, '#000')) }); return g(node); };
  const [left, right] = [half(-1), half(1)];
  const roofNode = at(g(path(ROOF[roof](w, roofH), lit(roofColor, 0.26, 0.36)), set(g(...shingles(w + 90, roofH, roofColor, chance)), { 'clip-path': clip(path(ROOF[roof](w, roofH), '#000')) }),
    line(ROOF[roof](w, roofH).replace('Z', ''), pale(roofColor, 0.32), 12), rect(-w / 2 - 50, -6, w + 100, 24, lit(trim, 0.3, 0.3), 8)), 0, -h);
  const stack = chimney ? at(g(rect(0, -150, 74, 190, lit('#9c6a55')), rect(-10, -166, 94, 26, lit('#7f5444'), 5), ...[0, 1, 2, 3].map((i) => line(`M6 ${-120 + i * 34}l62 0`, '#6f4637', 4, { opacity: 0.6 }))), w * 0.2, -h - roofH * 0.52) : null;
  const inner = room ? room(w - 40, h - 16) : null;
  const shell = g(rect(-w / 2, -h, w, h, dark(wall, 0.55)), inner && at(inner, 0, -8));
  const board = Math.max(156, (sign.length * 52 * (sign.length > 8 ? 0.56 : 0.5) + (icon ? 150 : 60)) / 2); // a long name gets a wider board
  const plate = sign ? at(g(at(g(line('M-70 -52L-70 -18M70 -52L70 -18', '#1c2b2b', 6), rect(-board + 6, -20, board * 2 - 12, 104, '#04181c', 20, { opacity: 0.25 }), rect(-board, -28, board * 2, 104, lit(dark(roofColor, 0.45), 0.2, 0.3), 20), rect(8 - board, -20, board * 2 - 16, 88, 'none', 15, { stroke: P.mangoLight, 'stroke-width': 3, opacity: 0.8 }), icon && at(symbol(icon, P.cream), 58 - board, 24, 0.66), text(sign, !icon ? 0 : sign.length > 6 ? 42 : 28 + (board - 156) * 0.18, 42, 52, P.cream, { 'text-anchor': 'middle' })), 0, 52)), 0, -h - 48) : null;
  const edge = g(rect(-w / 2 - 14, -h, 18, h, lit(trim)), rect(w / 2 - 4, -h, 18, h, lit(dark(trim, 0.2))));
  // a stone base, where roots grow out below a house
  const base = cellar ? g(rect(-w / 2 + 14, -10, w - 28, cellar + 10, lit('#857d70', 0.15, 0.35), 10), ...Array.from({ length: Math.floor(w / 90) * 2 }, (_, i) => rect(-w / 2 + 26 + (i >> 1) * 88 + (i % 2) * 34, 8 + (i % 2) * (cellar / 2), 78, cellar / 2 - 8, i % 3 ? '#948b7c' : '#7a7266', 8)).filter((n) => Number(n.getAttribute('x')) + 78 < w / 2 - 20)) : null;
  const node = g(shadow(40, 4, w * 0.66, 44, 0.6), base, stack, shell, left, right, edge, roofNode, plate);
  /** Signs grow when the camera is far. The sign of the shop leaves when the camera is inside. */
  node.sign = (z) => { if (!plate) return; at(plate, 0, -h + 4 - 52, clamp(34 / (52 * z), 1, 1.9)); if (inside) fade(plate, 1 - clamp((z - 0.9) / 0.2)); }; node.inner = inner; node.w = w; node.h = h;
  node.lights = g(g(...spots), inner && inner.lights ? at(inner.lights, 0, -8) : null);
  node.open = (k) => {
    const s = lerp(1, 0.07, k);
    set(left, { transform: `translate(${(-w / 2) * (1 - s)} 0) scale(${s} 1)` }); set(right, { transform: `translate(${(w / 2) * (1 - s)} 0) scale(${s} 1)` });
    show(shell, k > 0.002); faces.forEach((f) => { const up = 1 - clamp(k * 6); show(f, up > 0.01); set(f, { transform: `translate(0 ${-h * 0.46 * (1 - up)}) scale(1 ${Math.max(0.01, up)})` }); }); fade(node.lights.firstChild, 1 - k); if (inner && inner.lights) fade(node.lights.lastChild, k);
    if (inner) show(inner, k > 0.002);
  };
  node.open(0);
  return node;
}

/** Walls, floor and ceiling of a room; origin at the middle of the floor. */
/** A twig of three leaves: the quiet ornament on walls and counters. */
const twig = (size, color, opacity) => g(line(`M0 ${size * 0.9}L0 ${-size * 0.2}`, color, size * 0.09, { opacity }), ...[[0, -90, 1], [0.3, -28, 0.85], [0.3, 208, 0.85]].map(([y, turn, s]) => at(path(leafPath(size * s, size * 0.34), color, { opacity }), 0, size * y, 1, turn)));

export function roomShell(w, h, o = {}) {
  const { wall = '#31565a', floor = '#8a5a38', pattern = true, seed = 4 } = o; const chance = rng(seed); const deco = [];
  if (pattern) for (let x = -w / 2 + 34; x < w / 2; x += 68) deco.push(line(`M${x} ${-h + 20}L${x} -150`, pale(wall, 0.16), 3, { opacity: 0.35 }));
  if (pattern) for (let y = -h + 110, row = 0; y < -220; y += 104, row += 1) for (let x = -w / 2 + 68 + (row % 2) * 68; x < w / 2 - 30; x += 136) deco.push(at(twig(26, pale(wall, 0.2), 0.5), x, y));
  const planks = []; for (let i = 0; i < 7; i += 1) planks.push(line(`M${-w / 2 + (i * w) / 6} 0L${-w * 0.36 + (i * w * 0.72) / 6} -92`, dark(floor, 0.3), 3, { opacity: 0.5 }));
  for (let i = 0; i < 9; i += 1) { const x = chance(-w * 0.34, w * 0.3); planks.push(line(`M${x} ${chance(-80, -12)}l${chance(40, 110)} 0`, pale(floor, 0.25), 3, { opacity: 0.35 })); }
  return g(rect(-w / 2, -h, w, h, lit(wall, 0.14, 0.3)), ...deco, rect(-w / 2, -h, w, 140, veil('#04181c', 0.5, 0)), rect(-w / 2, -178, w, 90, lit(dark(wall, 0.22), 0.1, 0.2)), rect(-w / 2, -186, w, 12, pale(wall, 0.18)),
    path(`M${-w / 2} 0L${-w * 0.4} -92L${w * 0.4} -92L${w / 2} 0Z`, lit(floor, 0.16, 0.3)), rect(-w / 2, -92, w * 0.1 + 2, 92, 'none'), ...planks,
    path(`M${-w / 2} 0L${-w / 2} -92L${-w * 0.4} -92Z`, dark(floor, 0.35)), path(`M${w / 2} 0L${w / 2} -92L${w * 0.4} -92Z`, dark(floor, 0.5)), rect(-w / 2, -h, 70, h, veil('#04181c', 0.4, 0, true)));
}
export function counter(w, h = 190, color = P.wood) {
  const n = Math.max(2, Math.round(w / 190)); const panel = w / n;
  return g(ellipse(w / 2 + 16, 2, w * 0.55, 18, '#04181c', { opacity: 0.35 }), rect(0, -h, w, h, lit(color, 0.14, 0.34), 6), ...Array.from({ length: n }, (_, i) => g(rect(i * panel + 18, -h + 46, panel - 36, h - 72, dark(color, 0.22), 8), rect(i * panel + 24, -h + 52, panel - 48, h - 84, lit(dark(color, 0.06), 0.1, 0.2), 6), at(twig(Math.min(46, h * 0.24), dark(color, 0.3), 0.75), (i + 0.5) * panel, -h / 2 + 6))), rect(-20, -h - 22, w + 40, 30, lit(pale(color, 0.16), 0.3, 0.2), 9), rect(0, -h + 8, w, 20, veil('#04181c', 0.4, 0)), rect(0, -18, w, 18, dark(color, 0.45), 4));
}

// What stands at the back of a connector's room: this is where a kind gets its own face.
const BACK = {
  book: (w, h, c) => { const out = []; const n = Math.floor((w - 110) / 74); for (let r = 0; r < 4; r += 1) for (let i = 0; i < n; i += 1) { const x = -w / 2 + 56 + i * 74; const y = -h + 92 + r * 82; out.push(rect(x, y, 66, 70, '#132f33', 5)); if (c() > 0.22) out.push(rect(x + 7 + c(0, 6), y + 14 + c(0, 10), 46, 58, pale(P.paper, c(0, 0.6)), 3), line(`M${x + 16} ${y + 36}l26 0M${x + 16} ${y + 48}l18 0`, '#b9ae92', 4)); } return [rect(-w / 2 + 40, -h + 78, n * 74 + 24, 344, lit(P.wood, 0.15, 0.35), 10), ...out]; },
  crate: (w, h, c) => [0, 1, 2].flatMap((r) => { const y = -h + 190 + r * 118; const items = []; for (let i = 0; i < 5; i += 1) { const x = -w / 2 + 82 + i * 118; if (r === 1 && i > 0 && i < 4) { continue; } items.push(c() > 0.45 ? at(parcel(Math.floor(c(0, 9)), 84, c(50, 78)), x, y) : at(tray(true, i + r), x + 40, y, 0.44)); } return [rect(-w / 2 + 44, y, w - 110, 16, lit(P.wood), 4), ...items]; }).concat([line(`M${-w / 2 + 50} ${-h + 80}L${-w / 2 + 50} -100M${w / 2 - 74} ${-h + 80}L${w / 2 - 74} -100`, P.woodDark, 16)]),
  letter: (w, h, c) => { const out = []; const n = Math.floor((w - 110) / 104); for (let r = 0; r < 4; r += 1) for (let i = 0; i < n; i += 1) { const x = -w / 2 + 54 + i * 104; const y = -h + 92 + r * 82; out.push(rect(x, y, 94, 70, '#20333f', 5)); const k = Math.floor(c(0, 4)); for (let j = 0; j < k; j += 1) out.push(at(rect(0, 0, 76, 46, [P.paper, '#dfeaf0', '#f6dcc4'][j % 3], 4), x + 8 + j * 3, y + 20 - j * 6, 1, c(-5, 5))); } return [rect(-w / 2 + 38, -h + 78, n * 104 + 26, 344, lit('#7c5a46', 0.15, 0.35), 10), ...out]; },
};
/** The room of a connector: its store, its counter, its key in a case, and a hatch that hands out one page. */
export function connectorRoom(o) {
  return (w, h) => {
    const { icon = 'book', wall = '#31565a', seed = 5, keyAt = null } = o; const chance = rng(seed);
    const kx = keyAt ? keyAt[0] : w / 2 - 292; const ky = keyAt ? keyAt[1] : -h + 110;
    const counterW = w * 0.46; const cx = -w / 2 + 40;
    const sheet = at(page({ w: 190, h: 236, title: '', fact: o.fact, icon: o.factIcon || icon, draws: o.draws, color: o.color || P.lagoon, seed, size: o.factSize || 36 }), 0, 0);
    const ready = circle(104, -1, 9, P.leafLight); const slot = g(rect(-122, -12, 244, 22, '#0b1c1e', 8), circle(104, -1, 9, '#3d1a1e'), ready); const safe = keycase(); const bell = g(ellipse(0, 0, 30, 6, '#3b2a20'), path('M-26 -2C-26 -36 26 -36 26 -2Z', lit(P.mango, 0.5, 0.3)), circle(0, -32, 6, P.mangoLight));
    const sheetWrap = g(sheet); set(sheetWrap, { 'clip-path': clip(rect(-140, -700, 560, 700, '#000')) });
    const node = g(roomShell(w, h, { wall, seed }), ...(o.draws ? wallOf(o.draws, w, h, seed, o.color) : (BACK[o.back] || BACK[icon] || BACK.book)(w, h, chance)), ...(o.open ? [] : [rect(kx - 14, ky - 14, 268, 172, dark(wall, 0.35), 20, { opacity: 0.55 }), at(safe, kx, ky)]), at(lamp(70, o.lamp || P.mango), -20, -h), at(pot(seed + 2, '#c4693f', 'tall'), w / 2 - 64, -26, 0.95),
      at(sheetWrap, cx + counterW * 0.55, -204), at(counter(counterW, 176, o.wood || P.wood), cx, -12), at(slot, cx + counterW * 0.55 + 0, -208), at(bell, cx + counterW - 44, -212));
    set(sheet, { 'data-rest': 1 });
    /** the key turns in its case and the hatch opens: the key itself never leaves */
    node.unlock = (k) => { safe.turn(k); fade(ready, k > 0.8 ? 1 : 0); }; node.unlock(0); node.ring = (a) => move(bell, cx + counterW - 44, -212, 1, a); node.bell = [cx + counterW - 44, -250];
    /** the page rises out of the hatch, 0..1; taken hides it */
    node.hand = (k, taken = false) => { move(sheet, -95, lerp(10, -232, k)); show(sheet, k > 0.01 && !taken); };
    node.spot = [cx + counterW * 0.55, -204 - 120]; node.keySpot = [kx + 118, ky + 70]; node.sheet = sheet;
    node.lights = g(at(lampLight(70, 560), -20, -h), o.open ? null : glow(kx + 118, ky + 70, 170, P.mangoLight, 0.55)); node.hand(0);
    return node;
  };
}
