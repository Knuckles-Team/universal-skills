// records.js - what services really hold: one simple drawing of our own for each kind of record. No logo, no copied screen.
import { P, g, path, line, rect, circle, lit, dark, pale, mix, at, rng } from './kit.js';

// Each drawing fills a panel of 240 x 150 around 0,0. `c` is the colour of the place, `r` a seeded chance.
const GOOD = '#3cc46a'; const BAD = '#e0523f'; const SOFT = '#c9c2ab';
const panel = (...kids) => g(rect(-116, -69, 240, 150, '#04181c', 14, { opacity: 0.22 }), rect(-120, -75, 240, 150, lit(P.paper, 0.3, 0.06), 14), ...kids);
const night = (...kids) => g(rect(-116, -69, 240, 150, '#04181c', 14, { opacity: 0.22 }), rect(-120, -75, 240, 150, lit('#16363b', 0.1, 0.2), 14), ...kids);
const bar = (x, y, w, color = SOFT, h = 10) => rect(x, y, w, h, color, h / 2);
const head = (c, color = c) => rect(-120, -75, 240, 30, color, 14);
const rows = (r, n, draw) => Array.from({ length: n }, (_, i) => draw(-30 + i * 36, i, r));

export const RECORD = {
  /** uptime monitors: a lamp, a name, and a beat for each check */
  monitor: (c, r) => night(...rows(r, 3, (y, i) => g(circle(-98, y - 14, 9, i === 1 ? BAD : GOOD), bar(-80, y - 19, 44, '#7fa3a5'), ...Array.from({ length: 9 }, (_, k) => rect(-22 + k * 14, y - 27, 9, 26, i === 1 && k > 5 ? BAD : GOOD, 4))))),
  /** tickets: a number, a mark of its weight, a few words */
  ticket: (c, r) => panel(head(c), ...rows(r, 3, (y, i) => g(rect(-104, y - 10, 14, 24, [BAD, P.mango, GOOD][i], 4), bar(-80, y - 8, r(60, 90), dark(c, 0.1)), bar(20, y - 8, r(50, 80))))),
  service: (c, r) => panel(head(c), rect(-28, -32, 56, 32, c, 7), ...[-74, 0, 74].map((x) => g(line(`M0 0L0 18L${x} 18L${x} 30`, SOFT, 6), rect(x - 26, 30, 52, 28, pale(c, 0.45), 7)))),
  change: (c, r) => panel(head(c), bar(-100, -28, 120, dark(c, 0.1)), ...[0, 1, 2, 3].map((i) => g(i < 3 ? line(`M${-78 + i * 54} 26L${-46 + i * 54} 26`, i < 1 ? GOOD : SOFT, 7) : null, circle(-90 + i * 56, 26, 14, i < 2 ? GOOD : SOFT)))),
  dashboard: (c, r) => night(rect(-106, -61, 130, 72, '#1f4a50', 8), line(`M-96 -4L-72 ${r(-30, -12)}L-48 -14L-24 ${r(-48, -30)}L-4 -20L14 -44`, P.mangoLight, 7), rect(34, -61, 72, 72, '#1f4a50', 8), path('M50 -14A22 22 0 1 1 90 -14', 'none', { stroke: GOOD, 'stroke-width': 10 }), ...Array.from({ length: 11 }, (_, i) => { const h = r(12, 42); return rect(-104 + i * 19, 64 - h, 13, h, i % 4 ? c : P.skyLight, 3); })),
  /** names that lead to addresses */
  dns: (c, r) => panel(head(c), ...rows(r, 3, (y) => g(bar(-104, y - 8, r(60, 78), dark(c, 0.1), 13), line(`M-16 ${y - 2}L12 ${y - 2}M4 ${y - 10}L13 ${y - 2}L4 ${y + 6}`, P.mango, 6), bar(28, y - 8, r(60, 76), SOFT, 13)))),
  container: (c, r) => night(...[0, 1].flatMap((row) => [0, 1, 2].map((i) => { const on = row + i !== 3; return g(rect(-106 + i * 74, -58 + row * 62, 64, 50, on ? c : '#55686a', 7), ...[0, 1, 2, 3].map((k) => line(`M${-95 + i * 74 + k * 14} ${-46 + row * 62}l0 26`, dark(on ? c : '#55686a', 0.35), 5)), circle(-50 + i * 74, -52 + row * 62, 6, on ? GOOD : BAD)); }))),
  host: (c, r) => night(...[0, 1, 2].map((i) => g(rect(-100, -62 + i * 43, 200, 36, '#2d555a', 7), circle(-82, -44 + i * 43, 6, i === 1 ? c : GOOD), circle(-64, -44 + i * 43, 6, GOOD), ...[0, 1, 2, 3, 4, 5].map((k) => line(`M${-20 + k * 19} ${-54 + i * 43}l0 20`, '#16363b', 7))))),
  process: (c, r) => panel(circle(-98, -20, 13, 'none', { stroke: GOOD, 'stroke-width': 6 }), line('M-84 -20L-66 -20M-10 -20L8 -20M58 -20L82 -20M33 4L33 30L82 30', SOFT, 6), rect(-66, -42, 56, 44, c, 9), path('M33 -46L60 -20L33 6L6 -20Z', P.mango), circle(97, -20, 13, 'none', { stroke: dark(c, 0.2), 'stroke-width': 9 }), rect(82, 14, 30, 32, pale(c, 0.35), 7)),
  sheet: (c, r) => panel(head(c), rect(-104, -32, 74, 92, pale(c, 0.5), 8), bar(-94, -18, 50, c), bar(-94, 0, 36), bar(-94, 18, 46), ...[0, 1].flatMap((i) => [0, 1].map((k) => rect(-16 + i * 62, -32 + k * 49, 54, 42, [c, P.mango, GOOD, pale(c, 0.35)][i * 2 + k], 7)))),
  /** saved pages: a browser window with a small seal */
  snapshot: (c, r) => panel(rect(-120, -75, 240, 28, SOFT, 14), circle(-102, -61, 5, BAD), circle(-86, -61, 5, P.mango), circle(-70, -61, 5, GOOD), rect(-104, -34, 92, 62, pale(P.sky, 0.45), 6), path('M-104 28L-78 -8L-58 14L-44 2L-12 28Z', P.leaf), bar(6, -30, 90, P.ink), bar(6, -10, 74), bar(6, 10, 86), bar(-104, 44, 150), circle(88, 46, 20, c), line('M78 46L86 54L99 38', P.paper, 6)),
  article: (c, r) => panel(...rows(r, 3, (y, i) => g(rect(-106, y - 32, 42, 30, [c, P.skyLight, P.mango][i], 5), bar(-54, y - 28, r(100, 150), P.ink), bar(-54, y - 11, r(70, 120))))),
  client: (c, r) => panel(head(c), circle(0, -18, 15, c), path('M-26 20C-26 2 -14 0 0 0C14 0 26 2 26 20Z', c), rect(-70, 28, 140, 15, '#e9e2cc', 5), ...[0, 1, 2, 3, 4].map((i) => circle(-54 + i * 15, 35.5, 4, P.ink)), rect(-70, 49, 140, 17, GOOD, 6)),
  channel: (c, r) => panel(rect(-120, -75, 62, 150, dark(c, 0.25), 14), ...[0, 1, 2, 3].map((i) => bar(-108, -54 + i * 28, 38, i === 1 ? P.paper : pale(c, 0.25))), ...[0, 1, 2].map((i) => g(circle(-36, -48 + i * 46, 12, [P.mango, P.skyLight, GOOD][i]), bar(-16, -57 + i * 46, r(70, 110), P.ink, 9), bar(-16, -41 + i * 46, r(60, 116), SOFT, 9)))),
  movie: (c, r) => night(...[0, 1, 2].map((i) => g(rect(-106 + i * 74, -62, 64, 86, [c, P.mango, P.skyLight][i], 7), path(`M${-84 + i * 74} -34L${-60 + i * 74} -19L${-84 + i * 74} -4Z`, '#16363b'), bar(-106 + i * 74, 36, 50, '#7fa3a5'), bar(-106 + i * 74, 52, 32, '#55797b')))),
  recording: (c, r) => night(...rows(r, 3, (y, i) => g(circle(-96, y - 8, 11, BAD), bar(-76, y - 14, r(56, 90), '#a9c3c4', 12), rect(28, y - 17, 78, 18, '#1f4a50', 8), rect(28, y - 17, [78, 60, 70][i], 18, c, 8)))),
  /** names are seen, a value never */
  secret: (c, r) => night(...rows(r, 3, (y) => g(rect(-106, y - 17, 24, 18, P.mangoLight, 5), path(`M${-101} ${y - 17}l0 -5a7 7 0 0 1 14 0l0 5`, 'none', { stroke: P.mangoLight, 'stroke-width': 5 }), bar(-70, y - 16, r(50, 76), '#a9c3c4', 12), ...[0, 1, 2, 3, 4, 5].map((k) => circle(26 + k * 15, y - 10, 5, '#7fa3a5'))))),
  repo: (c, r) => panel(head(c, dark(c, 0.15)), ...rows(r, 3, (y, i) => g(i < 2 ? path(`M-106 ${y - 14}l10 0l5 5l17 0l0 18l-32 0Z`, P.mango) : rect(-102, y - 16, 20, 25, SOFT, 3), bar(-64, y - 8, r(50, 80), P.ink), bar(40, y - 8, r(36, 64))))),
  insight: (c, r) => panel(rect(-106, -61, 130, 122, '#e9e2cc', 8), ...[[-70, -30, 20], [-20, 0, 28], [-62, 30, 13]].map(([x, y, s]) => g(circle(x, y, s, P.mangoLight, { opacity: 0.7 }), circle(x, y, s * 0.55, BAD))), path('M-16 4L-16 36L-8 28L0 42L8 38L0 24L12 24Z', P.ink), ...[0, 1, 2, 3].map((i) => bar(36, -54 + i * 32, [66, 40, 56, 30][i], i ? SOFT : c, 14))),
  /** a family tree with the papers that prove it */
  family: (c, r) => panel(line('M-62 -34L-62 -8M-10 -34L-10 -8M-62 -8L-10 -8M-36 -8L-36 22', SOFT, 6), circle(-62, -44, 17, c), circle(-10, -44, 17, P.mango), circle(-36, 38, 19, GOOD), rect(36, -52, 62, 82, '#f3e6c6', 5), bar(46, -40, 42, P.ink, 7), bar(46, -24, 34, SOFT, 7), bar(46, -8, 40, SOFT, 7), line('M-14 36C14 40 26 32 40 20', P.pink, 5)),
  campaign: (c, r) => panel(rect(-106, -50, 104, 72, c, 9), line('M-100 -42L-54 -8L-8 -42', P.paper, 7), ...[0, 1, 2, 3].map((i) => g(circle(22, -48 + i * 30, 8, i < 3 ? GOOD : SOFT), bar(38, -53 + i * 30, r(40, 66)))), rect(-106, 42, 212, 14, '#e9e2cc', 7), rect(-106, 42, 190, 14, GOOD, 7)),
  trace: (c, r) => night(...[[0, 200, c], [14, 70, P.skyLight], [84, 110, P.mango], [96, 60, '#7fa3a5'], [158, 40, GOOD]].map(([x, w, color], i) => rect(-100 + x, -58 + i * 25, w, 16, color, 6))),
  /** one front, several machines behind it */
  upstream: (c, r) => night(line('M-58 0L-20 0M-20 -44L-20 44M-20 -44L30 -44M-20 0L30 0M-20 44L30 44', '#7fa3a5', 6), rect(-106, -30, 50, 60, c, 8), ...[-44, 0, 44].map((y, i) => g(rect(30, y - 16, 76, 32, '#2d555a', 7), circle(46, y, 7, i === 1 ? BAD : GOOD), bar(60, y - 5, 34, '#7fa3a5')))),
  audiobook: (c, r) => night(rect(-104, -58, 86, 86, c, 8), path('M-84 -8C-84 -46 -38 -46 -38 -8', 'none', { stroke: P.cream, 'stroke-width': 7 }), rect(-90, -8, 13, 22, P.cream, 5), rect(-45, -8, 13, 22, P.cream, 5), ...Array.from({ length: 9 }, (_, i) => { const h = r(14, 66); return rect(0 + i * 12, -15 - h / 2, 7, h, i < 5 ? P.mangoLight : '#55797b', 3); }), bar(-104, 46, 208, '#2d555a'), bar(-104, 46, 110, P.mangoLight), circle(6, 51, 9, P.cream)),
  alert: (c, r) => night(rect(-106, -62, 212, 48, BAD, 9), path('M-82 -54L-62 -22L-102 -22Z', P.cream), line('M-82 -44L-82 -34', BAD, 5), bar(-46, -44, 120, P.cream, 12), ...[0, 1].map((i) => g(rect(-106, -4 + i * 36, 212, 28, '#2d555a', 7), circle(-88, 10 + i * 36, 7, [P.mango, GOOD][i]), bar(-70, 5 + i * 36, r(90, 130), '#7fa3a5')))),
  result: (c, r) => panel(rect(-106, -62, 212, 28, '#fff', 14, { stroke: c, 'stroke-width': 5 }), circle(84, -49, 7, 'none', { stroke: c, 'stroke-width': 5 }), bar(-92, -53, 80, P.ink), ...[0, 1].map((i) => g(bar(-104, -18 + i * 44, r(110, 160), P.sky, 12), bar(-104, 1 + i * 44, r(150, 200), SOFT, 9)))),
  store: (c, r) => night(...[-66, 8].map((x, k) => g(path(`M${x - 30} -46L${x + 30} -46L${x + 22} 48L${x - 22} 48Z`, k ? '#2d7f84' : c), path(`M${x - 34} -46A34 10 0 1 1 ${x + 34} -46A34 10 0 1 1 ${x - 34} -46Z`, pale(k ? '#2d7f84' : c, 0.35)))), ...[0, 1, 2, 3].map((i) => bar(58, -50 + i * 28, r(30, 48), '#7fa3a5', 12))),
  executor: (c, r) => night(...[0, 1, 2, 3].map((i) => g(bar(-106, -58 + i * 33, 34, '#7fa3a5', 12), rect(-62, -62 + i * 33, 168, 20, '#1f4a50', 6), rect(-62, -62 + i * 33, [150, 138, 52, 146][i], 20, i === 2 ? BAD : c, 6)))),
};

/** One record, drawn; `seed` varies what may differ. */
export const record = (kind, color = P.lagoon, seed = 1) => (RECORD[kind] || RECORD.sheet)(color, rng(seed * 7 + 3));
/** A wall of such records: what the place of a service is full of. */
export function wall(kind, w, h, seed, color = P.lagoon) {
  const cols = Math.floor((w - 70) / 168); const gap = (w - 90) / cols; const back = rect(-w / 2 + 34, -h + 62, w - 68, 366, mix('#0c2a2e', P.woodDark, 0.25), 16);
  return [back, ...Array.from({ length: cols * 3 }, (_, i) => at(record(kind, color, seed + i), -w / 2 + 45 + gap * ((i % cols) + 0.5), -h + 126 + Math.floor(i / cols) * 118, Math.min(0.68, (gap - 14) / 240)))];
}
