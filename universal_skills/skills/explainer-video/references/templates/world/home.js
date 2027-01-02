// home.js - the living room of a connector film. It holds only what the case names, each piece at its own place.
import { P, g, set, path, line, rect, circle, ellipse, at, lit, fall, dark, pale, glow, show, rng } from './kit.js';
import { lamp, lampLight, pot } from './things.js';
import { roomShell, counter } from './houses.js';

/** Where somebody sits down, and where the small table stands. */
export const SEAT = [-436, -24]; const TABLE = -262;

/** Each piece with its place: the wall first, then what stands before it. `h` is the height of the room, `color` that of the thing the film is about. */
export const FURNITURE = {
  picture: () => at(g(rect(-92, -72, 184, 144, lit(P.wood), 8), rect(-78, -58, 156, 116, fall('#a9dcf0', '#f4ead0'), 3), path('M-78 22C-40 -14 -8 10 20 -6C46 -20 62 -10 78 -16L78 58L-78 58Z', '#6fa08e'), circle(40, -30, 13, P.mangoLight), path('M-58 58L-40 8L-22 58ZM-34 58L-18 20L-2 58Z', P.leaf)), 548, -396),
  shelf: (h) => { const c = rng(44); let x = -128; return at(g(rect(-150, 0, 300, 18, lit(P.wood), 4), line('M-120 18L-120 54M120 18L120 54', P.woodDark, 10), ...Array.from({ length: 9 }, (_, i) => { const w = c(18, 32); const tall = c(70, 112); const b = rect(x, -tall, w, tall, lit([P.berry, P.lagoon, P.mango, P.violet, '#d9ccaa'][i % 5], 0.25, 0.3), 3); x += w + 2; return b; })), 130, -h + 372); },
  sideboard: () => at(counter(330, 168, '#a9683a'), 300, -20),
  plant: () => at(pot(21, '#c4693f', 'tall'), 610, -22, 1.25),
  armchair: () => at(g(ellipse(10, 2, 196, 20, '#04181c', { opacity: 0.35 }), rect(-116, -22, 22, 22, '#3a2a1c', 4), rect(94, -22, 22, 22, '#3a2a1c', 4), rect(-122, -338, 244, 290, lit('#2f7f7a', 0.25, 0.3), 52), rect(-98, -314, 196, 200, lit('#3b918b', 0.2, 0.2), 40), ...[-1, 0, 1].flatMap((x) => [0, 1, 2].map((y) => g(path(`M${x * 52 - 26} ${-262 + y * 46}L${x * 52} ${-285 + y * 46}L${x * 52 + 26} ${-262 + y * 46}L${x * 52} ${-239 + y * 46}Z`, 'none', { stroke: '#2a726e', 'stroke-width': 4 }), circle(x * 52, -285 + y * 46, 5, '#235f5b')))), rect(-112, -128, 224, 106, lit('#2a726e', 0.15, 0.3), 16), rect(-104, -144, 208, 52, lit('#46a19a', 0.3, 0.2), 22), rect(-168, -194, 62, 176, lit('#2f7f7a', 0.3, 0.3), 28), rect(106, -194, 62, 176, lit('#2a726e', 0.25, 0.3), 28)), SEAT[0], -20),
  lamp: () => at(g(ellipse(0, 0, 62, 11, '#04181c', { opacity: 0.35 }), rect(-44, -12, 88, 13, lit('#6b3d22'), 6), line('M0 -10L0 -430', '#3a2a1c', 9), path('M-66 -412L-40 -508L40 -508L66 -412Z', lit(P.mangoLight, 0.4, 0.25))), -630, -16),
  table: (h, color) => {
    const open = g(path('M-62 0C-38 -13 -12 -11 0 -3C12 -11 38 -13 62 0L60 11C38 2 13 3 0 10C-13 3 -38 2 -60 11Z', lit(P.paper, 0.3, 0.16)), path('M-66 5L-60 15C-38 5 -14 7 0 15C14 7 38 5 60 15L66 5L66 12L60 20L-60 20L-66 12Z', lit(color)));
    const shut = g(rect(-56, -8, 112, 9, lit(color), 3), rect(-52, 0, 104, 15, P.paper, 2), rect(-56, 14, 112, 9, lit(dark(color, 0.1)), 3), path('M-56 -8Q-66 8 -56 23Z', dark(color, 0.25)));
    const node = at(g(ellipse(6, 0, 70, 11, '#04181c', { opacity: 0.35 }), line('M-38 -2L-26 -140M38 -2L26 -140', P.woodDark, 10), rect(-76, -156, 152, 18, lit(pale(P.wood, 0.1)), 9), at(open, 0, -176), at(shut, 0, -179)), TABLE, -18); node.book = (k) => { show(open, k > 0.5); show(shut, k <= 0.5); }; node.book(1); return node;
  },
  desk: () => at(g(ellipse(160, 2, 180, 16, '#04181c', { opacity: 0.35 }), rect(8, -138, 16, 138, P.woodDark, 3), rect(306, -138, 16, 138, P.woodDark, 3), rect(200, -126, 112, 100, lit('#8d5a34', 0.15, 0.3), 5), line('M238 -92L274 -92M238 -56L274 -56', P.woodDark, 7), rect(-12, -158, 354, 24, lit('#b07a48', 0.3, 0.2), 8), rect(78, -272, 132, 90, '#1c2f38', 9), rect(86, -264, 116, 74, fall('#7fd0dd', '#2c6d84'), 4), line('M98 -246L160 -246M98 -228L184 -228M98 -210L142 -210', '#eafaf7', 6), rect(134, -184, 20, 18, '#1c2f38'), rect(112, -168, 64, 10, '#1c2f38', 4)), 300, -20),
  board: () => at(g(rect(-96, -84, 192, 168, lit(P.woodDark), 8), rect(-86, -74, 172, 148, lit('#c79a63', 0.2, 0.2), 4), ...[[-66, -58, '#fffaf0', -5], [4, -62, '#ffd983', 4], [-58, 8, '#bfe3ef', 4], [14, 4, '#f5c3cf', -4]].map(([x, y, c, a]) => at(g(rect(0, 0, 54, 54, c, 3), line('M10 18L42 18M10 32L32 32', '#7c7462', 4), circle(27, 3, 5, P.berry)), x, y, 1, a))), 548, -396),
  stove: () => at(g(ellipse(165, 2, 186, 16, '#04181c', { opacity: 0.35 }), rect(0, -168, 150, 168, lit('#d9dcd2', 0.3, 0.2), 8), rect(20, -118, 110, 84, '#27383c', 8), rect(30, -108, 90, 62, '#f0a13c', 5, { opacity: 0.55 }), ...[32, 62, 92, 122].map((x) => circle(x, -142, 8, '#52686a')), rect(150, -168, 180, 168, lit('#5f8a7c', 0.2, 0.3), 6), line('M240 -150L240 -16', dark('#5f8a7c', 0.3), 5), rect(-10, -184, 350, 20, lit(P.wood, 0.3, 0.2), 6), rect(30, -236, 84, 52, lit('#c3423f', 0.35, 0.3), 9), line('M18 -222L30 -222M114 -222L126 -222', '#7d2a28', 9), rect(24, -244, 96, 11, lit('#d5544b'), 5), at(pot(9, '#d8a25c'), 268, -184, 0.55)), 300, -20),
  bench: () => at(g(ellipse(165, 2, 186, 16, '#04181c', { opacity: 0.35 }), rect(10, -132, 26, 132, lit(P.woodDark), 3), rect(294, -132, 26, 132, lit(P.woodDark), 3), rect(28, -54, 276, 16, lit(P.wood), 3), rect(66, -102, 84, 48, lit('#3f7f8c', 0.25, 0.3), 5), rect(176, -96, 96, 42, lit('#c98a4b', 0.25, 0.3), 4), rect(-12, -156, 354, 26, lit('#b98352', 0.3, 0.2), 5), path('M236 -156L236 -186L214 -186L214 -206L252 -206L252 -186L286 -186L286 -206L306 -206L306 -156Z', lit('#6d7f86', 0.3, 0.3)), line('M40 -162L118 -162', '#d0a468', 12), rect(108, -178, 34, 26, '#51626a', 4)), 300, -20),
  rack: () => at(g(ellipse(4, 2, 86, 14, '#04181c', { opacity: 0.35 }), rect(-66, -322, 132, 322, lit('#2b3c45', 0.2, 0.25), 8), ...[0, 1, 2, 3, 4].map((i) => g(rect(-54, -308 + i * 58, 108, 46, '#14232a', 4), line(`M-42 ${-285 + i * 58}L6 ${-285 + i * 58}`, '#4f6a76', 6), circle(26, -285 + i * 58, 6, P.leafLight), circle(42, -285 + i * 58, 6, i % 2 ? P.mangoLight : P.leafLight)))), 612, -20),
  clock: () => at(g(circle(4, 6, 62, '#04181c', { opacity: 0.25 }), circle(0, 0, 60, lit(P.woodDark)), circle(0, 0, 49, P.paper), line('M0 -40L0 -34M40 0L34 0M0 40L0 34M-40 0L-34 0', P.ink, 6), line('M0 0L0 -27M0 0L20 11', P.ink, 7), circle(0, 0, 5, P.berry)), 548, -540),
  bookcase: () => at(g(ellipse(4, 2, 168, 16, '#04181c', { opacity: 0.35 }), rect(-150, -424, 300, 424, lit(P.woodDark, 0.2, 0.25), 8), ...[0, 1, 2, 3].flatMap((r) => { const c = rng(61 + r); const y = -410 + r * 101; const row = [rect(-138, y, 276, 90, '#2b1c14', 3)]; let x = -130; while (x < 100) { const w = c(16, 30); const tall = c(50, 80); row.push(rect(x, y + 90 - tall, w, tall, lit([P.berry, P.lagoon, P.mango, P.violet, '#d9ccaa', P.leaf][Math.floor(c(0, 5.99))], 0.25, 0.3), 3), line(`M${x + 5} ${y + 104 - tall}l${w - 10} 0`, '#fff3d6', 4, { opacity: 0.6 })); x += w + (c() > 0.85 ? 24 : 3); } return row; })), -560, -18),
  coats: () => at(g(ellipse(0, 0, 92, 12, '#04181c', { opacity: 0.35 }), line('M0 -6L0 -430M-56 -4L0 -44L56 -4', P.woodDark, 13), line('M-74 -404Q-60 -372 0 -388Q60 -372 74 -404M-40 -438Q-30 -402 0 -408Q30 -402 40 -438', P.woodDark, 10), path('M-74 -384C-112 -350 -118 -210 -110 -152L-30 -152C-26 -230 -34 -350 -52 -384Z', lit('#3f6f86', 0.25, 0.3)), line('M-72 -350L-74 -160M-94 -236L-84 -236', '#2a4d5e', 5), path('M72 -384C112 -344 112 -250 106 -192L34 -192C30 -270 34 -350 50 -384Z', lit('#b5553d', 0.25, 0.3)), line('M70 -346L70 -200M84 -262L96 -262', '#7d3526', 5), path('M-26 -398C-12 -340 -18 -270 -28 -232L8 -232C14 -290 14 -350 2 -398Z', lit(P.mango, 0.2, 0.3)), ...[0, 1, 2, 3].map((i) => line(`M-20 ${-362 + i * 32}l28 0`, '#fff0c8', 7)), ellipse(0, -434, 46, 11, lit('#5b4636')), path('M-28 -438C-28 -474 28 -474 28 -438Z', lit('#5b4636'))), -560, -18),
  bike: () => at(g(ellipse(0, 2, 200, 13, '#04181c', { opacity: 0.35 }), ...[-108, 108].flatMap((x) => [circle(x, -78, 74, 'none', { stroke: '#1b2b33', 'stroke-width': 12 }), circle(x, -78, 64, 'none', { stroke: '#c9d3d0', 'stroke-width': 4 }), ...Array.from({ length: 8 }, (_, i) => line(`M${x} -78L${(x + 62 * Math.cos(i * 0.785)).toFixed(1)} ${(-78 + 62 * Math.sin(i * 0.785)).toFixed(1)}`, '#c9d3d0', 2.5)), circle(x, -78, 9, '#1b2b33')]), line('M-108 -78L-44 -204L76 -204L4 -78L-108 -78M4 -78L-52 -226M76 -204L108 -78M76 -204L66 -254', '#d5544b', 12), line('M66 -254L104 -262M66 -254L46 -240', '#1b2b33', 11), rect(-84, -240, 62, 15, '#3a2a1c', 7), circle(4, -78, 18, '#c9d3d0'), line('M4 -78L20 -50M10 -48L32 -48', '#1b2b33', 8), g(rect(76, -256, 84, 60, lit('#c98a4b'), 8), line('M82 -240L154 -240M82 -224L154 -224M82 -210L154 -210M100 -254L100 -198M118 -254L118 -198M136 -254L136 -198', '#8c5a2b', 4))), -548, -18),
  boxes: () => at(g(ellipse(4, 2, 172, 15, '#04181c', { opacity: 0.35 }), ...[[-150, -142, 148, 142, '#c08a55'], [8, -122, 142, 122, '#b27a48'], [-112, -262, 158, 118, '#cc9a63'], [-58, -358, 110, 94, '#b9834f']].map(([x, y, w, h, c]) => g(rect(x, y, w, h, lit(c, 0.25, 0.3), 5), rect(x + w / 2 - 12, y, 24, h, '#e6cf9e', 0, { opacity: 0.75 }), line(`M${x + 12} ${y + h - 20}l30 0M${x + 12} ${y + h - 34}l20 0`, '#6d4526', 5)))), -560, -18),
};
export const DEFAULT = ['picture', 'shelf', 'sideboard', 'plant'];

/** What makes one home differ from the next: wall, floor, rug and curtains. */
export const ROOMS = {
  slate: { wall: '#4f6a78', floor: '#8a5c40', rug: ['#9c4f47', '#b4645a', '#e0b483'], cloth: '#c98a4b' },
  moss: { wall: '#5c7458', floor: '#7a5238', rug: ['#3f6f86', '#5588a0', '#d8e0c8'], cloth: '#e0c27a' },
  brick: { wall: '#8a5548', floor: '#6b4630', rug: ['#2f6f6a', '#47908a', '#e8d2a0'], cloth: '#e6d3b0' },
  plum: { wall: '#66527c', floor: '#8a6244', rug: ['#b0763a', '#c9924f', '#f2dcae'], cloth: '#8fb7a8' },
  honey: { wall: '#9a7a45', floor: '#6d4a34', rug: ['#70486e', '#8c618a', '#ecd9b8'], cloth: '#3f7d80' },
  harbour: { wall: '#356a72', floor: '#94704e', rug: ['#a8642f', '#c17d45', '#f3dfb4'], cloth: '#d66f5c' },
};

/** What the card stands on: nothing but the wall, a screen on its foot, or an easel. Its middle is where the card hangs. */
export const PLACE = {
  wall: () => null,
  screen: () => g(ellipse(0, 440, 120, 13, '#04181c', { opacity: 0.35 }), rect(-11, 160, 22, 276, lit('#2b3c45')), rect(-84, 424, 168, 16, lit('#2b3c45'), 8), rect(-152, -180, 304, 366, '#14232a', 18), rect(-138, -166, 276, 338, fall('#2f6474', '#1d3f4c'), 8)),
  easel: () => g(ellipse(0, 442, 150, 13, '#04181c', { opacity: 0.3 }), line('M0 -190L8 420', dark(P.wood, 0.45), 12), line('M-14 -196L-124 440M14 -196L124 440', P.wood, 16), line('M-76 236L76 236', dark(P.wood, 0.25), 12), rect(-150, 150, 300, 20, lit(P.wood, 0.3, 0.2), 6)),
};
/** What light and weather paint behind the glass. */
const OUTSIDE = {
  evening: ['#a9dcf0', '#f4ead0', '#6fa08e'],
  morning: ['#8fd0ee', '#fff6d8', '#7fbf8c'],
  rain: ['#7f97a6', '#b9c8cc', '#5d8580'],
  snow: ['#a9bccb', '#e8eef2', '#f2f6f8'],
};
/** How one looks out. `high` is the height of the sill above the floor. */
export const VIEW = {
  window: (h, c, cloth) => { const curtain = (s) => g(path(`M${s * 128} -18L${s * 196} -18C${s * 190} 70 ${s * 204} 160 ${s * 198} 330L${s * 118} 330C${s * 128} 220 ${s * 150} 120 ${s * 128} -18Z`, lit(cloth, 0.25, 0.3)), line(`M${s * 150} -14C${s * 166} 90 ${s * 148} 210 ${s * 142} 326M${s * 174} -14C${s * 182} 100 ${s * 174} 220 ${s * 172} 326`, dark(cloth, 0.25), 4)); return g(at(g(rect(-12, -12, 254, 224, lit(P.woodDark), 10), rect(0, 0, 230, 200, fall(c[0], c[1]), 4), path('M0 160C60 128 120 150 230 122L230 200L0 200Z', c[2]), line('M115 0L115 200M0 88L230 88', P.woodDark, 10), rect(-24, 208, 278, 18, lit(P.wood), 5)), -290, -h + 130), at(g(curtain(-1), curtain(1), line('M-214 -24L214 -24', P.woodDark, 11)), -175, -h + 126)); },
  door: (h, c, cloth) => { const high = h - 190; const leaf = (x) => g(rect(x, 0, 128, high, lit(P.woodDark), 6), rect(x + 14, 16, 100, high - 120, fall(c[0], c[1]), 4), path(`M${x + 14} ${high - 210}Q${x + 60} ${high - 240} ${x + 114} ${high - 216}L${x + 114} ${high - 104}L${x + 14} ${high - 104}Z`, c[2]), line(`M${x + 14} ${high * 0.36}L${x + 114} ${high * 0.36}`, P.woodDark, 9), rect(x + 14, high - 88, 100, 72, dark(P.woodDark, 0.25), 5)); return at(g(rect(-14, -14, 288, high + 14, lit(P.wood), 8), leaf(0), leaf(132), circle(118, high * 0.56, 8, P.mangoLight), circle(142, high * 0.56, 8, P.mangoLight), path('M-34 -34L294 -34L282 20Q130 40 -22 20Z', lit(cloth, 0.25, 0.3))), -305, -h + 98); },
  round: (h, c) => at(g(circle(0, 0, 132, lit(P.woodDark)), circle(0, 0, 114, fall(c[0], c[1])), path('M-106 42C-60 14 10 44 106 20A114 114 0 0 1 -106 42Z', c[2]), line('M0 -114L0 114M-114 0L114 0', P.woodDark, 10), circle(0, 0, 123, 'none', { stroke: pale(P.wood, 0.1), 'stroke-width': 7 })), -175, -h + 236),
};

/** A quiet room; `furniture` names its pieces, `room` its colours, `stage` how it is set: mirrored, what the card stands on, the view and the weather. */
export function livingRoom(w, h, furniture = DEFAULT, color = P.violet, room = 'slate', stage = {}) {
  const look = ROOMS[room] || ROOMS.slate; const { cloth } = look; const f = stage.mirror ? -1 : 1;
  const view = (VIEW[stage.view] || VIEW.window)(h, OUTSIDE[stage.sky] || OUTSIDE.evening, cloth); const stand = (PLACE[stage.place] || PLACE.wall)();
  const rug = at(g(ellipse(0, 0, 560, 40, lit(look.rug[0], 0.2, 0.2)), ellipse(0, 0, 500, 32, 'none', { stroke: look.rug[2], 'stroke-width': 5 }), ellipse(0, 0, 380, 22, lit(look.rug[1], 0.2, 0.1))), -60, -42);
  const placed = Object.keys(FURNITURE).filter((name) => furniture.includes(name)).map((name) => [name, FURNITURE[name](h, color)]); const piece = Object.fromEntries(placed);
  const all = g(roomShell(w, h, { wall: look.wall, floor: look.floor, seed: 23 }), view, rug, at(lamp(60, P.mango), 130, -h), ...placed.map(([, n]) => n), stand && at(stand, 330, -462)); const node = g(all); node.people = g(); all.append(node.people); set(all, { transform: `scale(${f} 1)` }); // the card hangs at 330, -470 of the house
  node.piece = piece; node.lights = g(at(lampLight(60, 640, 0.6), f * 130, -h), piece.lamp ? glow(f * -630, -470, 300, P.mangoLight, 0.6) : null); return node;
}
