// rooms.js - rooms that are not a connector's: the shop of the person, and a home.
import { P, g, set, fade, path, line, rect, circle, ellipse, text, at, move, lit, fall, veil, dark, pale, glow, shadow, show, leafPath, rng, lerp, clamp, mix, clip } from './kit.js';
import { symbol, lamp, lampLight, pot, tray, parcel, page } from './things.js';
import { roomShell, counter, house } from './houses.js';
import { roots } from './land.js';

function packet(seed) {
  const c = rng(seed); const color = ['#d8573f', '#e8a13a', '#4d9a63', '#2f8f9d', '#b9497f', '#7a62b8', '#e9dcb8'][Math.floor(c(0, 7))];
  const mark = Math.floor(c(0, 3)); const bloom = mark === 0 ? g(...[0, 1, 2, 3, 4, 5].map((i) => at(ellipse(0, -9, 5, 9, pale(color, 0.6)), 0, 0, 1, i * 60)), circle(0, 0, 5, P.mangoLight)) : mark === 1 ? at(symbol('sprout', dark(color, 0.45)), 0, 2, 0.36) : g(circle(0, 2, 12, pale(color, 0.5)), at(path(leafPath(16, 6), P.leaf), 0, -9, 1, -60));
  return g(rect(-22, -66, 44, 66, lit(color), 4), rect(-22, -66, 44, 13, pale(color, 0.45), 4), at(g(circle(0, 0, 17, dark(color, 0.12), { opacity: 0.45 }), bloom), 0, -29));
}
const shelf = (x, y, w, seed) => { const c = rng(seed); const n = Math.floor(w / 54); return g(rect(x - 8, y, w + 16, 15, lit(P.wood), 4), rect(x, y + 15, w, 18, veil('#04181c', 0.4, 0)), ...Array.from({ length: n }, (_, i) => c() > 0.1 ? at(packet(seed * 31 + i), x + 32 + i * 54, y, 1, c(-3, 3)) : null)); };
function drawers(w, h, cols, rows, seed) {
  const c = rng(seed); const cw = w / cols; const ch = h / rows;
  return g(rect(-12, -12, w + 24, h + 24, lit(P.woodDark, 0.15, 0.3), 8), ...Array.from({ length: cols * rows }, (_, i) => { const x = (i % cols) * cw; const y = Math.floor(i / cols) * ch; return g(rect(x + 3, y + 3, cw - 6, ch - 6, lit(mix(P.wood, '#c98d55', c(0, 0.7)), 0.2, 0.24), 5), rect(x + cw * 0.28, y + ch * 0.26, cw * 0.44, ch * 0.24, '#c9a678', 3), circle(x + cw / 2, y + ch * 0.74, 5, '#d8b25e')); }));
}

/** The seed shop. Places the scene needs are returned on the node. */
export function shopRoom(w, h) {
  const wall = '#3f6f67';
  const night = rect(0, 0, 290, 240, fall('#07182e', '#1d4a66'), 4);
  const pane = g(rect(-14, -14, 318, 268, lit(P.woodDark), 10), rect(0, 0, 290, 240, fall('#27546b', '#f0a468', '#c9826a'), 4), path('M0 190C60 150 110 168 160 178C210 150 250 160 290 148L290 240L0 240Z', '#274b50'), path('M40 190L58 128L76 190ZM86 186L100 142L114 186Z', '#1c3b42'), path('M30 240L150 0L196 0L76 240Z', '#fff', { opacity: 0.1 }), night, line('M145 0L145 240M0 104L290 104', P.woodDark, 11), rect(-26, 250, 342, 20, lit(P.wood), 5));
  const hanging = (x, seed) => { const c = rng(seed); return at(g(line('M0 0L0 84', '#1d3533', 4), ...Array.from({ length: 11 }, (_, i) => at(path(leafPath(c(56, 98), 12), lit(mix(P.leaf, P.leafLight, c(0, 0.8)))), 0, 96, 1, 15 + i * 15)), path('M-40 84L40 84L26 126L-26 126Z', lit('#d0c6a8'))), x, -h); };
  const clip = g(rect(6, 8, 176, 226, '#04181c', 10, { opacity: 0.3 }), rect(0, 0, 176, 226, lit('#9a6238'), 10), rect(12, 24, 152, 190, P.paper, 4), rect(54, -10, 68, 30, lit('#9fb0ae'), 7), text('Stock', 88, 68, 36, P.ink, { 'text-anchor': 'middle' }), line('M28 96L146 96M28 122L120 122M28 148L134 148M28 174L104 174', '#c9c2ab', 8));
  // Calm where facts will hang: the wall above is free, and nothing on it carries words but the list.
  const node = g(roomShell(w, h, { wall, floor: '#8c5b3a', seed: 12 }), at(pane, -w / 2 + 50, -h + 118), shelf(-300, -h + 292, 330, 3), at(drawers(170, 250, 2, 4, 6), w / 2 - 206, -h + 250),
    at(clip, 62, -h + 214), hanging(w / 2 - 60, 9), at(lamp(64, '#e98a2b'), -425, -h), at(pot(4, '#c4693f', 'tall'), -w / 2 + 70, -20, 1.5), at(pot(9, '#3f8f8b'), w / 2 - 56, -16, 1.2));
  node.night = night; node.people = g(); node.append(node.people);
  const desk = at(counter(1100, 206, '#a9683a'), -480, -6);
  const book = g(path('M-118 0C-70 -24 -20 -20 0 -6C20 -20 70 -24 118 0L112 20C70 2 24 4 0 18C-24 4 -70 2 -112 20Z', lit(P.paper, 0.3, 0.16)), path('M-122 8L-114 26C-70 8 -26 12 0 26C26 12 70 8 114 26L122 8L122 20L114 34L-114 34L-122 20Z', lit(P.berry)), line('M-92 -4C-66 -12 -44 -10 -22 -4M92 -4C66 -12 44 -10 22 -4', '#b9b095', 5));
  node.screen = rect(-112, -152, 224, 140, '#eaf6f4', 6);
  const mail = g(rect(-124, -164, 248, 162, lit('#26474a'), 12), node.screen, rect(-112, -152, 224, 30, lit(P.sky), 6), text('Mail', -96, -126, 30, '#fff'), ...[0, 1, 2].map((i) => g(circle(-90, -100 + i * 32, 9, [P.pink, P.leaf, P.violet][i]), line(`M-70 ${-100 + i * 32}L${60 - i * 22} ${-100 + i * 32}`, '#a9bfbd', 9))), path('M-150 0L150 0L164 14L-164 14Z', lit('#91a5a3')));
  node.phone = g(path('M-46 0L30 0L44 15L-36 15Z', '#0d2022'), path('M-40 2L28 2L38 11L-32 11Z', '#8fe3df'));
  node.append(desk, at(parcel(1, 84, 56), -470, -226), at(book, -270, -254), at(mail, 430, -232), at(node.phone, 20, -240)); node.list = g(); node.append(node.list);
  node.spots = { phone: [20, -250], book: [-270, -268], stock: [150, -h + 320], mail: [430, -310], keeper: [-60, 0] };
  node.lights = g(at(lampLight(64, 700), -425, -h), glow(-60, -430, 420, P.mangoLight, 0.3), glow(430, -310, 220, '#9fe8ef', 0.28), glow(-w / 2 + 215, -h + 240, 300, '#ffb070', 0.35));
  return node;
}

/** A home with a wide window: the place of the customer. */
export function homeRoom(w, h) {
  const books = (x, y) => { const c = rng(44); let at0 = x; return g(rect(x - 12, y, 300, 14, lit(P.wood), 4), ...Array.from({ length: 11 }, () => { const bw = c(14, 27); const bh = c(64, 98); const r = rect(at0, y - bh, bw, bh, lit([P.berry, P.lagoon, P.mango, P.violet, '#d9ccaa'][Math.floor(c(0, 5))]), 2); at0 += bw + 2; return r; })); };
  const sofa = g(shadow(0, 0, 230, 26), rect(-220, -210, 440, 190, lit('#b65a52'), 44), rect(-250, -140, 86, 130, lit('#c4675c'), 32), rect(164, -140, 86, 130, lit('#a34b47'), 32), rect(-170, -112, 340, 82, lit('#cb7264'), 24));
  const node = g(roomShell(w, h, { wall: '#5a5f86', floor: '#8a5c40', seed: 31 }), books(-w / 2 + 60, -h + 236), at(pot(21, '#e2c27c', 'tall'), -w / 2 + 90, -22, 1.35), at(pot(23, '#3f8f8b'), w / 2 - 80, -20, 1.3), at(lamp(60, P.pink), 60, -h), at(sofa, 40, -40));
  node.people = g(); node.append(node.people); node.lights = g(at(lampLight(60, 600, 0.45), 60, -h)); return node;
}

/** A family's home: the boiler, the folders and the book of bills. The places the scene needs are on the node. */
export function familyRoom(w, h) {
  const pane = g(rect(-12, -12, 254, 224, lit(P.woodDark), 10), rect(0, 0, 230, 200, fall('#35566b', '#b9a49a'), 4), path('M0 160C60 128 120 150 230 122L230 200L0 200Z', '#33525a'), line('M115 0L115 200M0 88L230 88', P.woodDark, 10), rect(-24, 208, 278, 18, lit(P.wood), 5));
  const flame = g(path('M0 -46C30 -14 34 6 22 26C12 42 -12 42 -22 26C-34 6 -16 -8 0 -46Z', P.mango), path('M0 -10C14 6 14 20 6 28C0 34 -8 32 -12 24C-16 12 -6 4 0 -10Z', P.mangoLight)); const ember = glow(0, 0, 230, P.mango, 0.9); const on = circle(64, -336, 9, P.leafLight); const off = circle(64, -336, 9, P.pink);
  // what is behind the round window: pipes and a wheel, seen while somebody repairs them
  const cog = g(...Array.from({ length: 8 }, (_, i) => at(rect(-7, -44, 14, 20, '#b98a3e', 3), 0, 0, 1, i * 45)), circle(0, 0, 32, lit('#b98a3e')), circle(0, 0, 11, '#3a2a14')); const works = g(line('M-62 -150L-30 -150Q-20 -150 -20 -165L-20 -232M64 -200L34 -200Q24 -200 24 -190L24 -118', '#8b5a3a', 13), at(cog, 4, -176));
  const dial = line('M0 0L0 -22', P.ink, 5); const boiler = g(shadow(0, 0, 150, 22), line(`M-60 -470L-60 ${20 - h}M60 -470L60 ${20 - h}`, '#a86a45', 20, { 'stroke-linecap': 'butt' }), rect(-120, -470, 240, 460, lit('#d9dcd4', 0.35, 0.3), 26, { stroke: '#8d958f', 'stroke-width': 3 }), rect(-92, -366, 184, 62, '#1d3538', 12), circle(-40, -430, 32, P.paper, { stroke: '#8d958f', 'stroke-width': 5 }), at(dial, -40, -430), on, off, rect(-70, -250, 140, 140, '#1a1513', 70), works, at(flame, 0, -172), rect(-90, -50, 180, 12, '#a9afa7', 6));
  const folder = (x, c, tall = 120) => g(rect(x, -tall, 40, tall, lit(c, 0.25, 0.3), 4), rect(x + 9, -tall + 18, 22, 40, P.paper, 3), circle(x + 20, -22, 7, dark(c, 0.4))); const shelf = g(rect(-150, 0, 300, 18, lit(P.wood), 4), line('M-120 18L-120 54M120 18L120 54', P.woodDark, 10), folder(-132, P.sky), folder(-88, P.berry, 108), folder(-44, P.leaf), folder(0, P.mango, 112), folder(44, P.violet), folder(88, P.lagoon, 106));
  const book = g(path('M-96 0C-58 -20 -18 -16 0 -5C18 -16 58 -20 96 0L92 17C58 2 20 4 0 15C-20 4 -58 2 -92 17Z', lit(P.paper, 0.3, 0.16)), path('M-100 7L-92 22C-58 7 -22 10 0 22C22 10 58 7 92 22L100 7L100 17L92 29L-92 29L-100 17Z', lit(P.violet)), line('M-76 -3C-54 -10 -36 -8 -18 -3M76 -3C54 -10 36 -8 18 -3', '#b9b095', 5));
  const heater = g(line('M-118 20L-118 46M118 20L118 46', P.woodDark, 9), ...Array.from({ length: 8 }, (_, i) => rect(-140 + i * 35, -160, 32, 184, lit('#d3d6cd', 0.3, 0.25), 13, { stroke: '#8d958f', 'stroke-width': 2 })), rect(-146, -136, 292, 12, '#b4bab1', 5), rect(-146, -8, 292, 12, '#b4bab1', 5), circle(154, -130, 15, lit(P.wood)));
  const portrait = g(rect(-92, -72, 184, 144, lit(P.wood), 8), rect(-78, -58, 156, 116, lit('#cfe0d8'), 3), circle(-34, -6, 20, '#a4552b'), circle(-34, -2, 15, '#eab793'), path('M-64 58Q-60 16 -34 16Q-8 16 -4 58Z', P.lagoon), circle(34, -14, 21, '#5a3a28'), circle(34, -9, 16, '#d9a07c'), path('M2 58Q6 10 34 10Q62 10 66 58Z', P.mango));
  // the family's computer: on its screen stands a house like this one, with its own roots
  const mini = house({ w: 620, h: 420, wall: '#dcd6c0', roof: 'gable', roofColor: '#51708a', trim: '#4a382c', seed: 9, roofH: 250, chimney: true }); const small = roots(5); const sw = 340; const sh = 236;
  const view = g(rect(0, 0, sw, sh, fall('#f6c9a0', '#9fc3c0')), path(`M0 118C90 78 170 108 240 92C300 80 340 96 ${sw} 84L${sw} 140L0 140Z`, '#6fa08e'), rect(0, 132, sw, sh - 132, fall('#4a3226', '#12323a')), rect(0, 126, sw, 12, P.leaf), at(small, sw / 2, 128, 0.088), at(mini, sw / 2, 130, 0.155)); set(view, { 'clip-path': clip(rect(0, 0, sw, sh, '#000', 6)) });
  const buds = [[66, 196, P.berry], [126, 214, P.leaf], [212, 214, P.sky], [276, 194, P.mango]].map(([x, y, c]) => { const n = g(glow(0, 0, 34, P.lagoonLight, 0.9), circle(0, 0, 9, c, { stroke: P.cream, 'stroke-width': 2.5 })); view.append(n); return { n, x, y }; });
  const computer = at(g(ellipse(8, 8, 226, 12, '#04181c', { opacity: 0.35 }), rect(-sw / 2 - 12, -sh - 34, sw + 24, sh + 26, lit('#2c4446', 0.3, 0.4), 14), at(view, -sw / 2, -sh - 22), path(`M${-sw / 2 - 14} -10L${sw / 2 + 14} -10L${sw / 2 + 44} 8Q${sw / 2 + 44} 14 ${sw / 2 + 36} 14L${-sw / 2 - 36} 14Q${-sw / 2 - 44} 14 ${-sw / 2 - 44} 8Z`, lit('#8fa3a1', 0.4, 0.35)), rect(-46, 4, 92, 6, '#6d8381', 3)), 466, -246, 0.76); show(computer, false); set(computer, { 'data-thing': 'screen' });
  const daylight = g(rect(-290, -h + 130, 230, 200, fall('#a9dcf0', '#f4ead0'), 4), path(`M-290 ${-h + 290}C-230 ${-h + 258} -170 ${-h + 280} -60 ${-h + 252}L-60 ${-h + 330}L-290 ${-h + 330}Z`, '#6fa08e'), line(`M-175 ${-h + 130}L-175 ${-h + 330}M-290 ${-h + 218}L-60 ${-h + 218}`, P.woodDark, 10));
  const node = g(roomShell(w, h, { wall: '#4f6a78', floor: '#8a5c40', seed: 23 }), at(pane, -290, -h + 130), daylight, at(heater, -175, -66), at(portrait, 548, -396), at(boiler, -490, -20), at(shelf, 130, -h + 372), at(pot(21, '#c4693f', 'tall'), w / 2 - 70, -22, 1.25), at(lamp(60, P.mango), 130, -h), at(counter(356, 190, '#a9683a'), 288, -20), at(book, 486, -236), computer);
  /** day 0..1 behind the window; open 0..1 shows the works of the boiler; the computer stands on the desk in place of the book */
  node.day = (k) => fade(daylight, k); node.day(0); node.works = (k, turn = 0) => { fade(works, k); set(cog, { transform: `translate(4 -176) rotate(${turn.toFixed(1)})` }); }; node.works(0);
  node.computer = (k, grown = 0, t = 0) => { show(computer, k > 0.01); show(book, k <= 0.01); show(portrait, k <= 0.01); small.pulse(grown); buds.forEach(({ n, x, y }, i) => { const b = clamp(grown * 4 - i); show(n, b > 0.01); move(n, x, y, Math.max(0.01, b) * (1 + Math.sin(t * 4 + i) * 0.08)); }); };
  node.people = g(); const chill = rect(-w / 2, -h, w, h, '#1d4f86', 0, { opacity: 0, 'pointer-events': 'none' }); set(chill, { 'data-light': 1 }); node.append(node.people, chill); node.chill = (k) => { fade(chill, k * 0.24); show(chill, k > 0.01); };
  /** heat 0..1: the flame, the needle and the small lamp of the boiler */
  node.boiler = (heat, t = 0) => { show(flame, heat > 0.02); move(flame, 0, -172 + 30 * (1 - heat), Math.max(0.01, heat) * (1 + Math.sin(t * 11) * 0.05), Math.sin(t * 7) * 3); fade(ember, heat * 0.9); move(ember, -490, -190); show(on, heat > 0.5); show(off, heat <= 0.5 && Math.sin(t * 6) > -0.4); set(dial, { transform: `translate(-40 -430) rotate(${lerp(-110, 60, heat)})` }); };
  node.spots = { boiler: [-490, -300], folder: [130, -h + 330], bills: [486, -260] }; node.lights = g(at(lampLight(60, 640, 0.6), 130, -h), ember); return node;
}
