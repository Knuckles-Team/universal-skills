// things.js - things with a form of their own: papers, letters, devices, keys, parcels, plants.
import { record } from './records.js';
import { P, g, el, set, path, line, rect, circle, ellipse, text, move, at, lit, fall, veil, ball, dark, pale, mix, glow, shadow, show, fade, leafPath, rng, clamp, clip, drawn } from './kit.js';

// -- small drawn symbols, all inside a 100 x 100 field around 0,0 --------------
export const SYMBOL = {
  book: (c) => g(path('M-44 -30C-28 -40 -10 -38 0 -28L0 36C-10 26 -28 24 -44 32Z', c), path('M44 -30C28 -40 10 -38 0 -28L0 36C10 26 28 24 44 32Z', dark(c, 0.18))),
  crate: (c) => g(path('M-40 -20L0 -38L40 -20L40 26L0 44L-40 26Z', c), path('M0 -2L40 -20L40 26L0 44Z', dark(c, 0.25)), path('M-40 -20L0 -38L40 -20L0 -2Z', pale(c, 0.35))),
  letter: (c) => g(rect(-44, -30, 88, 60, c, 8), line('M-40 -24L0 8L40 -24', dark(c, 0.35), 7)),
  tray: (c) => g(path('M-46 0L46 0L36 30L-36 30Z', c), ...[-27, 0, 27].map((x) => g(line(`M${x} 0L${x} -18`, P.leaf, 6), at(path(leafPath(20, 9), P.leafLight), x, -16, 1, -35), at(path(leafPath(20, 9), P.leaf), x, -16, 1, -145)))),
  calendar: (c) => g(rect(-38, -32, 76, 70, P.paper, 10), path('M-38 -12L-38 -22C-38 -29 -33 -32 -28 -32L28 -32C33 -32 38 -29 38 -22L38 -12Z', c), line('M-18 -40L-18 -26M18 -40L18 -26', dark(c, 0.3), 7), ...[0, 1, 2, 3, 4, 5].map((i) => circle(-20 + (i % 3) * 20, 4 + Math.floor(i / 3) * 19, 5, mix(c, P.paper, 0.45)))),
  parcel: (c) => g(rect(-38, -28, 76, 62, c, 7), rect(-9, -28, 18, 62, dark(c, 0.22)), line('M0 -28C-22 -52 -32 -30 0 -28C32 -30 22 -52 0 -28', P.pink, 7)),
  person: (c) => g(circle(0, -16, 19, c), path('M-36 38C-36 10 -20 6 0 6C20 6 36 10 36 38Z', c)),
  shelf: (c) => g(line('M-42 -32L-42 36M42 -32L42 36M-42 2L42 2M-42 34L42 34', c, 8)),
  flame: (c) => g(path('M0 -44C32 -12 38 8 26 28C14 46 -14 46 -26 28C-38 8 -18 -8 0 -44Z', c), path('M0 -6C14 8 14 22 6 30C0 36 -8 34 -12 26C-16 14 -6 6 0 -6Z', dark(c, 0.3))),
  wrench: (c) => at(g(rect(-8, -14, 16, 58, c, 7), path('M-24 -44C-34 -22 -18 -8 0 -8C18 -8 34 -22 24 -44L12 -36L12 -24L-12 -24L-12 -36Z', c)), 0, 0, 1, 38),
  shield: (c) => g(path('M0 -42L38 -28C40 6 26 32 0 44C-26 32 -40 6 -38 -28Z', c), line('M-16 0L-3 13L18 -13', dark(c, 0.45), 9)),
  coin: (c) => g(circle(0, 0, 38, c), circle(0, 0, 28, 'none', { stroke: dark(c, 0.3), 'stroke-width': 5 }), line('M0 -16L0 16M-10 -8L10 -8M-10 8L10 8', dark(c, 0.35), 6)),
  headphones: (c) => g(path('M-42 14C-42 -58 42 -58 42 14', 'none', { stroke: c, 'stroke-width': 11, 'stroke-linecap': 'round' }), rect(-54, 4, 24, 44, c, 10), rect(30, 4, 24, 44, c, 10)),
  play: (c) => g(rect(-52, -40, 104, 80, 'none', 16, { stroke: c, 'stroke-width': 10 }), path('M-14 -22L24 0L-14 22Z', c)),
  tick: (c) => line('M-26 2L-8 20L28 -20', c, 13),
  sprout: (c) => g(line('M0 34C0 14 0 4 0 -6', c, 8), at(path(leafPath(42, 17), c), 0, -2, 1, -35), at(path(leafPath(36, 15), c), 0, 4, 1, -148)),
  truck: (c) => g(rect(-46, -26, 54, 46, c, 6), path('M12 -12L30 -12L46 4L46 20L12 20Z', dark(c, 0.2)), circle(-24, 24, 11, P.ink), circle(28, 24, 11, P.ink)),
  chat: (c) => g(path('M-46 -34L22 -34Q30 -34 30 -26L30 2Q30 10 22 10L-14 10L-32 28L-32 10L-46 10Q-52 10 -52 2L-52 -26Q-52 -34 -46 -34Z', c), path('M36 -14L44 -14Q52 -14 52 -6L52 22Q52 30 44 30L36 30L36 44L20 30L-2 30L8 20L30 18Q36 16 36 8Z', dark(c, 0.2))),
  globe: (c) => g(circle(0, 0, 38, 'none', { stroke: c, 'stroke-width': 8 }), ellipse(0, 0, 17, 38, 'none', { stroke: c, 'stroke-width': 6 }), line('M-36 0L36 0', c, 6)),
  camera: (c) => g(path('M-18 -24L-10 -38L14 -38L22 -24Z', dark(c, 0.15)), rect(-46, -25, 92, 60, c, 11), circle(2, 5, 21, dark(c, 0.45)), circle(2, 5, 12, pale(c, 0.3))),
  bread: (c) => g(path('M-46 30L-46 2C-58 -22 -30 -36 0 -36C30 -36 58 -22 46 2L46 30Q46 36 40 36L-40 36Q-46 36 -46 30Z', c), line('M-20 -18L-10 2M4 -20L14 0M28 -16L36 2', dark(c, 0.35), 7)),
  film: (c) => g(rect(-42, -36, 84, 72, c, 7), ...[-26, -6, 14].flatMap((y) => [rect(-36, y - 4, 11, 12, dark(c, 0.55), 2), rect(25, y - 4, 11, 12, dark(c, 0.55), 2)]), path('M-10 -16L16 1L-10 18Z', dark(c, 0.45))),
  bell: (c) => g(path('M-34 22C-22 10 -28 -36 0 -38C28 -36 22 10 34 22Z', c), circle(0, 31, 10, dark(c, 0.15)), circle(0, -39, 6, c)),
  chart: (c) => g(line('M-42 -36L-42 36L44 36', c, 8), line('M-26 16L-8 -8L10 6L38 -28', c, 9)),
  train: (c) => g(rect(-34, -40, 68, 66, c, 16), rect(-23, -28, 46, 26, dark(c, 0.5), 6), circle(-18, 12, 6, dark(c, 0.5)), circle(18, 12, 6, dark(c, 0.5)), line('M-22 30L-34 44M22 30L34 44', c, 8)),
  ship: (c) => g(path('M-50 10L50 10L34 38L-34 38Z', c), path('M-4 -44L-4 2L-38 2Z', c), path('M6 -32L6 2L34 2Z', dark(c, 0.2))),
  map: (c) => g(path('M-46 -30L-16 -38L-16 28L-46 36Z', c), path('M-16 -38L16 -28L16 38L-16 28Z', dark(c, 0.22)), path('M16 -28L46 -38L46 28L16 38Z', c), circle(2, -4, 8, dark(c, 0.6))),
  lock: (c) => g(path('M-22 -4L-22 -18C-22 -50 22 -50 22 -18L22 -4', 'none', { stroke: c, 'stroke-width': 11 }), rect(-36, -8, 72, 52, c, 10), circle(0, 12, 8, dark(c, 0.6)), line('M0 14L0 28', dark(c, 0.6), 7)),
  drop: (c) => g(path('M0 -46C10 -24 32 -6 32 14C32 32 18 44 0 44C-18 44 -32 32 -32 14C-32 -6 -10 -24 0 -46Z', c), line('M-16 16C-16 24 -10 30 -2 31', pale(c, 0.55), 6)),
  lift: (c) => g(rect(-34, -42, 68, 86, c, 7), rect(-25, -14, 23, 58, dark(c, 0.5), 2), rect(2, -14, 23, 58, dark(c, 0.5), 2), path('M-14 -20L-5 -34L4 -20Z', dark(c, 0.6)), path('M4 -34L20 -34L12 -20Z', dark(c, 0.6))),
  computer: (c) => g(rect(-46, -38, 92, 62, c, 8), rect(-37, -29, 74, 44, dark(c, 0.55), 4), line('M-18 36L18 36M0 24L0 34', c, 9)),
  bird: (c) => g(path('M-44 4C-30 -6 -24 -28 2 -28C24 -28 28 -10 26 2C22 24 -14 34 -44 4Z', c), path('M24 -16L46 -8L25 -2Z', dark(c, 0.3)), circle(10, -12, 5, dark(c, 0.65)), path('M-18 -2C-8 -10 6 -6 8 4C-2 14 -14 10 -18 -2Z', dark(c, 0.25)), line('M-4 24L-4 40M8 22L8 40', dark(c, 0.2), 5)),
  yarn: (c) => g(circle(-4, 2, 34, c), line('M-32 -10C-14 -22 8 -20 26 -8M-36 6C-14 -8 10 -6 29 8M-28 24C-12 12 8 12 20 24', dark(c, 0.35), 5), line('M28 16C44 24 40 40 50 40', c, 6), line('M-34 -42L26 36', pale(c, 0.55), 6)),
  shoe: (c) => g(path('M-44 -26L-14 -26C-8 -6 16 0 38 6C48 10 48 24 46 26L-46 26Z', c), rect(-47, 26, 95, 12, dark(c, 0.45), 4), line('M-10 -10L2 -16M2 -2L14 -9', dark(c, 0.5), 5)),
  mask: (c) => g(path('M-42 -34C-16 -24 16 -24 42 -34C46 10 26 40 0 44C-26 40 -46 10 -42 -34Z', c), path('M-28 -8Q-18 -18 -8 -8Q-18 -2 -28 -8ZM8 -8Q18 -18 28 -8Q18 -2 8 -8ZM-20 12Q0 34 20 12Q0 22 -20 12Z', dark(c, 0.65))),
  waves: (c) => g(circle(18, -24, 11, c), line('M-46 2L-20 -18L6 2', c, 11), line('M-48 18C-36 8 -28 8 -16 18C-4 28 4 28 16 18C28 8 36 8 48 18M-48 36C-36 26 -28 26 -16 36C-4 46 4 46 16 36C28 26 36 26 48 36', c, 7)),
  cup: (c) => g(path('M-36 -12L26 -12L20 34Q19 40 12 40L-22 40Q-29 40 -30 34Z', c), path('M25 -2C48 -4 46 26 22 24', 'none', { stroke: c, 'stroke-width': 8 }), line('M-18 -24C-24 -32 -12 -36 -18 -44M6 -24C0 -32 12 -36 6 -44', c, 6)),
  dress: (c) => g(path('M-18 -42L-8 -42Q0 -30 8 -42L18 -42L22 -18L12 -6L38 40L-38 40L-12 -6L-22 -18Z', c), line('M-13 -6L13 -6', dark(c, 0.45), 7)),
  skate: (c) => g(path('M-32 -40L-2 -40C0 -20 10 -10 32 -4C40 0 40 14 38 18L-34 18Z', c), line('M-24 18L-24 32M22 18L22 32M-40 34L38 34Q46 34 48 26', pale(c, 0.35), 7)),
  cart: (c) => g(line('M-48 -32L-34 -32L-20 16L30 16', c, 8), path('M-30 -20L44 -20L34 8L-22 8Z', c), circle(-14, 32, 9, c), circle(26, 32, 9, c)),
  list: (c) => g(rect(-34, -42, 68, 84, c, 8), line('M-4 -20L20 -20M-4 2L20 2M-4 24L20 24', dark(c, 0.55), 7), line('M-24 -20L-20 -16L-13 -25M-24 2L-20 6L-13 -3', dark(c, 0.55), 5), circle(-18, 24, 4, dark(c, 0.55))),
  key: (c) => at(g(circle(0, -26, 17, 'none', { stroke: c, 'stroke-width': 11 }), line('M0 -8L0 42M0 22L16 22M0 38L13 38', c, 11)), 0, 0, 1, 32),
  house: (c) => g(path('M-46 -2L0 -42L46 -2L36 -2L36 40L-36 40L-36 -2Z', c), rect(-11, 10, 22, 30, dark(c, 0.5), 3)),
  glass: (c) => g(circle(-8, -8, 27, 'none', { stroke: c, 'stroke-width': 10 }), line('M13 13L40 40', c, 14)),
  door: (c) => g(rect(-30, -44, 60, 88, c, 5), rect(-20, -33, 40, 28, dark(c, 0.3), 3), rect(-20, 4, 40, 30, dark(c, 0.3), 3), circle(19, 1, 5, dark(c, 0.65))),
};
export const symbol = (name, color = P.cream) => (SYMBOL[name] || SYMBOL.sprout)(color);

/** Tell the gates what a drawn thing is: nothing may float beside a hand or cover a face. */
export const thing = (kind, node) => set(node, { 'data-thing': kind });

/** A page of paper: a heading, drawn lines, one marked fact. */
export function page(o = {}) {
  const { w = 260, h = 330, title = '', fact = '', icon = null, color = P.lagoon, seed = 1 } = o; const { draws = null } = o; const size = Math.min(o.size || 40, (w - 40) / (Math.max(1, fact.length) * 0.56));
  const chance = rng(seed);
  const rows = [];
  if (!draws) for (let y = 112; y < h - 128; y += 30) rows.push(line(`M28 ${y}L${28 + chance(0.45, 0.95) * (w - 62)} ${y}`, '#c9c2ab', 9));
  return thing('page', g(rect(8, 12, w, h, '#04181c', 12, { opacity: 0.18 }),
    path(`M0 12C0 4 4 0 12 0L${w - 44} 0L${w} 44L${w} ${h - 12}C${w} ${h - 4} ${w - 4} ${h} ${w - 12} ${h}L12 ${h}C4 ${h} 0 ${h - 4} 0 ${h - 12}Z`, lit(P.paper, 0.4, 0.08)),
    path(`M${w - 44} 0L${w - 44} 32C${w - 44} 40 ${w - 40} 44 ${w - 32} 44L${w} 44Z`, '#d8cfb6'),
    draws && at(record(draws, color, seed), w / 2, o.plain ? h * 0.46 : o.says ? 154 : title ? 146 : (h - 108) / 2, Math.min((w - 24) / 240, (o.plain ? h - 40 : o.says ? h - 234 : title ? h - 218 : h - 128) / 150)),
    draws && o.says && text(o.says, 24, 104, Math.min(38, (w - 44) / (o.says.length * 0.53)), dark(color, 0.2)),
    icon && !draws && (o.plain ? at(symbol(icon, color), w / 2, h * 0.42, 1.35) : at(symbol(icon, color), 58, 62, 0.7)), title && text(title, draws ? 24 : o.inset || (icon ? 100 : 28), draws ? 58 : 76, draws ? Math.min(40, (w - 84) / (title.length * 0.5)) : 34, P.ink, draws ? { 'font-weight': 700 } : {}),
    ...(o.plain ? [] : rows), fact && !o.plain && g(rect(10, h - 108, w - 20, 78, mix(color, P.paper, 0.8), 14), text(fact, w / 2, h - 55, size, dark(color, 0.35), { 'text-anchor': 'middle' }))));
}

/** An envelope with a flap and a seal; .open(0..1) lifts the flap. */
/** A letter. With a `name` it shows its front: the name is written on it, beside a stamp in the colour of the seal. */
export function envelope(seal = P.mango, paper = P.paper, name = null) {
  if (name) {
    const stamp = g(rect(54, -54, 36, 42, seal, 4, { stroke: pale(seal, 0.5), 'stroke-width': 3 }), at(symbol('sprout', P.cream), 72, -33, 0.3));
    return thing('letter', g(rect(-94, -56, 200, 130, '#04181c', 12, { opacity: 0.2 }), rect(-100, -65, 200, 130, lit(paper, 0.35, 0.12), 10, { stroke: dark(paper, 0.16), 'stroke-width': 2 }), stamp, text(name, -16, 30, 56, P.ink, { 'text-anchor': 'middle', 'font-weight': 700 }), line('M-70 48L38 48', dark(paper, 0.25), 3)));
  }
  const flap = path('', lit(paper, 0.35, 0.16), { stroke: dark(paper, 0.16), 'stroke-width': 2 });
  const wax = g(circle(0, 0, 25, ball(seal)), circle(0, 0, 18, 'none', { stroke: pale(seal, 0.4), 'stroke-width': 3, opacity: 0.7 }), at(symbol('sprout', P.cream), 0, 1, 0.3));
  const node = g(rect(-94, -56, 200, 130, '#04181c', 12, { opacity: 0.2 }), rect(-100, -65, 200, 130, lit(paper, 0.35, 0.12), 10),
    line('M-96 60L-18 0M96 60L18 0', dark(paper, 0.2), 3), flap, wax);
  node.open = (k) => { set(flap, { d: `M-98 -60L0 ${20 - 110 * k}L98 -60Z` }); move(wax, 0, 14 - 70 * k); show(wax, k < 0.5); };
  node.open(0);
  return thing('letter', node);
}
/** A phone as a hand holds it. */
export const handset = () => thing('phone', g(rect(-22, -70, 44, 84, '#12292b', 8, { stroke: '#4d6b6c', 'stroke-width': 2 }), rect(-17, -63, 34, 68, '#a8f0e6', 4), line('M-10 -50L8 -50M-10 -38L11 -38M-10 -26L3 -26', '#3c8a86', 4)));

/** A glowing trail behind something that flies along a curve. */
export function trail(color = P.mangoLight, count = 14) {
  const dots = Array.from({ length: count }, (_, i) => glow(0, 0, 46 * (1 - i / count) + 8, color, 0.75 * (1 - i / count)));
  const node = g(...dots);
  node.follow = (where, k) => dots.forEach((dot, i) => {
    const back = k - (i + 1) * 0.022;
    show(dot, back > 0 && k < 1);
    if (back > 0) { const q = where(back); set(dot, { cx: q.x, cy: q.y }); }
  });
  return node;
}

/**
 * A real screen, cut to `crop` [x0, y0, x1, y1] and scaled to `w`. `picture` = {src, size, smallest, words, patches}.
 * A patch sets one line of the screen again in the same place, so that made-up data fits the story:
 * {cover: [x, y, w, h], fill, text, x, y, px, color, weight, family}.
 */
export function screen(picture, w, crop) {
  const [x0, y0, x1, y1] = crop; const k = w / (x1 - x0); const h = (y1 - y0) * k;
  const shot = el('image', { href: picture.src, width: picture.size[0], height: picture.size[1], 'data-smallest': picture.smallest, 'data-words': picture.words });
  const patches = (picture.patches || []).map((p) => g(rect(...p.cover, p.fill || '#ffffff'), p.text && text(p.text, p.x, p.y, p.px, p.color || P.ink, { 'font-weight': p.weight || 400, 'letter-spacing': 0, 'font-family': p.family, 'data-screen': 1 })));
  const inside = g(shot, ...patches); set(inside, { transform: `scale(${k}) translate(${-x0} ${-y0})` });
  const node = g(rect(0, 0, w, h, '#f5f9f8'), inside); node.h = h; node.k = k; return node;
}

/** A drawn phone with a real picture on its screen. `crop` = [y0, y1] of the picture in its pixels. */
export function phone(o = {}) {
  const { w = 360, picture, crop = [0, 1410], body = '#16302f' } = o;
  const view = screen(picture, w - 28, [0, crop[0], picture.size[0], crop[1]]); const k = view.k; const inner = view.h; const h = inner + 64;
  const mask = clip(rect(0, 0, w - 28, inner, '#000', 22));
  const glass = g(view);
  set(glass, { 'clip-path': mask });
  const node = g(rect(10, 16, w, h, '#04181c', 46, { opacity: 0.32 }), rect(0, 0, w, h, lit(body, 0.3, 0.5), 44),
    rect(3, 3, w - 6, h - 6, 'none', 42, { stroke: pale(body, 0.35), 'stroke-width': 2, opacity: 0.6 }),
    at(glass, 14, 32), circle(w / 2, 17, 5, '#050f10'));
  thing('screen', node); node.glass = glass; node.w = w; node.h = h; node.unit = k; node.point = (x, y) => [14 + x * k, 32 + (y - crop[0]) * k];
  return node;
}
/** A laptop with a real picture; the base is drawn in perspective. */
export function laptop(o = {}) {
  const { w = 900, picture } = o; const view = screen(picture, w, picture.crop); const h = view.h;
  const mask = clip(rect(0, 0, w, h, '#000', 10));
  return thing('screen', g(ellipse(w / 2 + 20, h + 74, w * 0.66, 26, '#04181c', { opacity: 0.35 }),
    rect(-20, -20, w + 40, h + 46, lit('#2c4446', 0.3, 0.4), 24), set(g(view), { 'clip-path': mask }),
    path(`M-20 ${h + 22}L${w + 20} ${h + 22}L${w + 92} ${h + 66}C${w + 94} ${h + 76} ${w + 86} ${h + 80} ${w + 76} ${h + 80}L-76 ${h + 80}C-86 ${h + 80} -94 ${h + 76} -92 ${h + 66}Z`, lit('#8fa3a1', 0.4, 0.35)),
    path(`M${w * 0.4} ${h + 58}L${w * 0.6} ${h + 58}L${w * 0.62} ${h + 72}L${w * 0.38} ${h + 72}Z`, '#6d8381')));
}
/** A round coin with a question mark: somebody wants to know something. */
export const doubtCoin = () => g(glow(0, 0, 130, P.mangoLight, 0.7), circle(0, 0, 40, lit(P.mango)), text('?', 0, 21, 60, P.ink, { 'text-anchor': 'middle' }));
/** A bar that fills and ends in a tick: .fill(0..1) */
export function progress(w = 600) {
  const bar = rect(0, 0, 1, 26, lit(P.leafLight), 13); const mark = g(circle(0, 0, 34, ball(P.leaf)), at(symbol('tick', '#fff'), 0, 0, 0.62)); const node = g(rect(0, 0, w, 26, '#1d4045', 13), bar, at(mark, w + 62, 13));
  node.fill = (k) => { set(bar, { width: Math.max(26, w * clamp(k)) }); show(bar, k > 0.01); const s = clamp((k - 0.96) * 25); show(mark, s > 0.01); move(mark, w + 62, 13, Math.max(0.01, s)); }; node.fill(0); return node;
}
/** A terminal window; lines = [[text, colour], ...]; .type(k) types the first line. */
export function terminal(o = {}) {
  const { w = 760, h = 420, lines = [], size = 34 } = o;
  const top = 64 + size * 1.05;
  const rows = lines.map(([words, color], i) => text(words, 34, top + i * size * 1.45, size, color || P.cream, { 'font-family': 'Code, DejaVu Sans Mono, monospace', 'font-weight': 500, 'xml:space': 'preserve' }));
  const cursor = rect(0, 0, size * 0.55, size * 1.05, P.mangoLight, 3);
  const node = g(rect(12, 18, w, h, '#04181c', 24, { opacity: 0.35 }), rect(0, 0, w, h, lit('#0e2b31', 0.1, 0.4), 22), rect(0, 0, w, 54, lit('#21464b', 0.1, 0.2), 22), rect(0, 32, w, 22, '#1d4045'),
    circle(32, 27, 8, P.berry), circle(60, 27, 8, P.mango), circle(88, 27, 8, P.leafLight), ...rows, cursor);
  node.type = (k) => {
    const words = lines[0][0]; const n = Math.round(words.length * clamp(k)); rows[0].textContent = words.slice(0, n);
    set(cursor, { x: 38 + n * size * 0.602, y: top - size * 0.84 });
    rows.slice(1).forEach((row) => show(row, k >= 1));
  };
  node.type(1); return thing('screen', node);
}
/** A speech bubble; the tail points down at `tail` (a share of the width). */
export function bubble(words, o = {}) {
  const { size = 40, color = P.paper, ink = P.ink, w = 400, tail = 0.2, pad = 30, from = '' } = o;
  const rows = Array.isArray(words) ? words : [words]; const top = from ? size * 0.95 : 0; const h = pad * 1.6 + top + rows.length * size * 1.25; const x = w * tail;
  const shape = (dx, dy) => `M${26 + dx} ${dy}L${w - 26 + dx} ${dy}Q${w + dx} ${dy} ${w + dx} ${26 + dy}L${w + dx} ${h - 26 + dy}Q${w + dx} ${h + dy} ${w - 26 + dx} ${h + dy}L${x + 44 + dx} ${h + dy}L${x + dx} ${h + 38 + dy}L${x + 6 + dx} ${h + dy}L${26 + dx} ${h + dy}Q${dx} ${h + dy} ${dx} ${h - 26 + dy}L${dx} ${26 + dy}Q${dx} ${dy} ${26 + dx} ${dy}Z`;
  const node = g(path(shape(7, 10), '#04181c', { opacity: 0.24 }), path(shape(0, 0), lit(color, 0.35, 0.06)),
    from && text(from, pad, pad * 0.8 + size * 0.68, size * 0.8, mix(ink, color, 0.3)),
    ...rows.map((row, i) => text(row, pad, pad * 0.8 + top + size * (0.95 + i * 1.25), size, ink)));
  const said = [...node.children].slice(from ? 3 : 2); const all = rows.join('').length;
  /** the words arrive one letter after the other, 0..1 */
  node.type = (k) => { let left = Math.round(all * clamp(k)); said.forEach((row, i) => { row.textContent = rows[i].slice(0, left); left = Math.max(0, left - rows[i].length); }); };
  node.w = w; node.h = h; node.tip = [x, h + 38]; return thing('bubble', node);
}
export function key(color = P.mango) {
  return g(path('M0 -14A34 34 0 1 0 0 14L82 14L82 34L100 34L100 14L118 14L118 40L138 40L138 -14ZM-32 -15A15 15 0 1 1 -32 15A15 15 0 1 1 -32 -15Z', lit(color, 0.45, 0.25), { 'fill-rule': 'evenodd' }), line('M4 -8L134 -8', pale(color, 0.6), 4, { opacity: 0.8 }));
}
/** A key in a glass case on the wall: it is looked at, it never leaves. */
export function keycase(color = P.mango) {
  const inside = at(key(color), 74, 66, 0.92); const node = g(rect(8, 10, 236, 140, '#04181c', 18, { opacity: 0.3 }), rect(0, 0, 236, 140, lit(P.woodDark, 0.2, 0.3), 18), rect(14, 14, 208, 112, lit('#123f45', 0.1, 0.3), 10),
    glow(118, 70, 110, P.mangoLight, 0.5), inside, path('M28 118L92 22L128 22L64 118Z', '#ffffff', { opacity: 0.16 }), path('M142 118L206 22L218 22L154 118Z', '#ffffff', { opacity: 0.12 }), rect(214, 54, 12, 32, lit('#c8d2cc'), 4));
  /** the key turns where it is, 0..1 */
  node.turn = (k) => move(inside, 74 + 44 * k, 66 - 24 * k, 0.92 - 0.4 * k, 90 * k); return node;
}
export function pot(seed = 1, color = '#c4693f', kind = 'bush') {
  const c = rng(seed); const leaves = [];
  const n = kind === 'tall' ? 9 : 13;
  for (let i = 0; i < n; i += 1) { const a = -90 + (i / (n - 1) - 0.5) * (kind === 'tall' ? 70 : 170); const l = kind === 'tall' ? c(90, 150) : c(50, 82); leaves.push(at(path(leafPath(l, l * 0.17), lit(mix(P.leaf, P.leafLight, c(0, 0.9)))), 0, -66, 1, a + c(-9, 9))); }
  return g(shadow(0, 0, 54), ...leaves, path('M-38 -72L38 -72L28 0L-28 0Z', lit(color)), rect(-44, -80, 88, 20, lit(pale(color, 0.1)), 6));
}
/** One seed tray, full or empty. */
export function tray(full = true, seed = 3) {
  const c = rng(seed); const sprouts = [];
  if (full) for (let i = 0; i < 6; i += 1) { const x = -75 + i * 30; const l = c(24, 36); sprouts.push(line(`M${x} -34L${x} -50`, P.leaf, 5), at(path(leafPath(l, 10), lit(P.leafLight)), x, -48, 1, -35), at(path(leafPath(l, 10), lit(P.leaf)), x, -48, 1, -145)); }
  return g(shadow(0, 0, 100, 12), ...sprouts, path('M-100 -38L100 -38L86 0L-86 0Z', lit('#37565a')), rect(-106, -46, 212, 14, lit('#4c7074'), 5), ...[-50, 0, 50].map((x) => line(`M${x} -30L${x * 0.9} -4`, '#223d41', 4)));
}
export function parcel(seed = 1, w = 130, h = 92) {
  const color = ['#c99457', '#b87f45', '#d3a468'][seed % 3];
  return g(shadow(w / 2, 0, w * 0.56, 12), rect(0, -h, w, h, lit(color), 6), rect(w * 0.42, -h, w * 0.16, h, dark(color, 0.16)), path(`M0 ${-h}L${w * 0.14} ${-h - 22}L${w * 1.1} ${-h - 22}L${w} ${-h}Z`, pale(color, 0.22)), path(`M${w} ${-h}L${w * 1.1} ${-h - 22}L${w * 1.1} -14L${w} 0Z`, dark(color, 0.32)), rect(w * 0.08, -h * 0.5, w * 0.28, h * 0.3, P.paper, 3));
}
export function lamp(length = 120, color = P.mango) {
  return g(line(`M0 0L0 ${length}`, '#1b2f30', 5), path(`M-62 ${length + 54}C-60 ${length + 12} -30 ${length} 0 ${length}C30 ${length} 60 ${length + 12} 62 ${length + 54}Z`, lit(color, 0.35, 0.35)), ellipse(0, length + 54, 62, 9, pale(color, 0.75)));
}
export const lampLight = (length = 120, reach = 620, strong = 1) => g(glow(0, length + 60, reach * 0.62, P.mangoLight, 0.5 * strong), path(`M-56 ${length + 56}L56 ${length + 56}L${reach * 0.55} ${length + reach}L${-reach * 0.55} ${length + reach}Z`, veil(P.mangoLight, 0.26 * strong, 0)));
/** A round badge with a symbol that earns a tick: .done(0..1) */
export function badge(icon, color = P.lagoon) {
  const mark = drawn('M-20 2L-6 16L22 -16', '#fff', 11);
  const ring = drawn('M0 -66A66 66 0 1 1 -0.1 -66', P.leafLight, 11);
  const tickDot = g(circle(0, 0, 32, ball(P.leaf)), mark); const inner = g(circle(0, 0, 58, ball(color)), at(symbol(icon, P.cream), 0, 2, 0.74));
  const node = g(ellipse(8, 14, 66, 62, '#04181c', { opacity: 0.28 }), circle(0, 0, 66, lit(P.paper)), inner, ring, at(tickDot, 46, 46));
  node.done = (k) => { ring.draw(clamp(k * 1.6)); mark.draw(clamp(k * 2 - 1)); fade(tickDot, k > 0.45 ? 1 : 0); move(tickDot, 46, 46, clamp(k * 3 - 1.3, 0.01, 1)); };
  node.done(0); return node;
}
/** A box of tools, and a lamp, as a hand carries them. */
export const toolbox = () => thing('tools', g(line('M-26 2C-26 -22 26 -22 26 2', '#3a4a4c', 8), rect(-52, 2, 104, 58, lit('#c9462f'), 8), rect(-52, 20, 104, 9, dark('#c9462f', 0.35)), rect(-10, 14, 20, 20, P.mangoLight, 4)));
export const handLamp = () => thing('lamp', g(line('M-16 8C-16 -12 16 -12 16 8', '#3a2a1c', 6), rect(-22, 8, 44, 10, '#3a2a1c', 4), rect(-18, 18, 36, 46, lit(P.mangoLight), 8), rect(-22, 62, 44, 10, '#3a2a1c', 4)));

/** A wrench to hold: the hand grips the lower end. */
export const wrench = () => thing('tools', g(rect(-8, -84, 16, 104, lit('#aeb9b8'), 7, { stroke: '#6d7a7a', 'stroke-width': 2 }), path('M-26 -128C-38 -102 -20 -82 0 -82C20 -82 38 -102 26 -128L13 -118L13 -104L-13 -104L-13 -118Z', lit('#aeb9b8'), { stroke: '#6d7a7a', 'stroke-width': 2 })));
