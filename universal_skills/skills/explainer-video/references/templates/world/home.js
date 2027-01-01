// home.js - the living room of a connector film. It holds only what the case names, each piece at its own place.
import { P, g, path, line, rect, circle, ellipse, at, lit, fall, dark, pale, glow, show, rng } from './kit.js';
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
};
export const DEFAULT = ['picture', 'shelf', 'sideboard', 'plant'];

/** A quiet room with a window; `furniture` names its pieces. */
export function livingRoom(w, h, furniture = DEFAULT, color = P.violet) {
  const pane = g(rect(-12, -12, 254, 224, lit(P.woodDark), 10), rect(0, 0, 230, 200, fall('#a9dcf0', '#f4ead0'), 4), path('M0 160C60 128 120 150 230 122L230 200L0 200Z', '#6fa08e'), line('M115 0L115 200M0 88L230 88', P.woodDark, 10), rect(-24, 208, 278, 18, lit(P.wood), 5));
  const curtain = (s) => g(path(`M${s * 128} -18L${s * 196} -18C${s * 190} 70 ${s * 204} 160 ${s * 198} 330L${s * 118} 330C${s * 128} 220 ${s * 150} 120 ${s * 128} -18Z`, lit('#c98a4b', 0.25, 0.3)), line(`M${s * 150} -14C${s * 166} 90 ${s * 148} 210 ${s * 142} 326M${s * 174} -14C${s * 182} 100 ${s * 174} 220 ${s * 172} 326`, dark('#c98a4b', 0.25), 4)); const curtains = at(g(curtain(-1), curtain(1), line('M-214 -24L214 -24', P.woodDark, 11)), -175, -h + 126);
  const rug = at(g(ellipse(0, 0, 560, 40, lit('#9c4f47', 0.2, 0.2)), ellipse(0, 0, 500, 32, 'none', { stroke: '#e0b483', 'stroke-width': 5 }), ellipse(0, 0, 380, 22, lit('#b4645a', 0.2, 0.1))), -60, -42);
  const placed = Object.keys(FURNITURE).filter((name) => furniture.includes(name)).map((name) => [name, FURNITURE[name](h, color)]); const piece = Object.fromEntries(placed);
  const node = g(roomShell(w, h, { wall: '#4f6a78', floor: '#8a5c40', seed: 23 }), at(pane, -290, -h + 130), curtains, rug, at(lamp(60, P.mango), 130, -h), ...placed.map(([, n]) => n)); node.people = g(); node.append(node.people);
  node.piece = piece; node.lights = g(at(lampLight(60, 640, 0.6), 130, -h), piece.lamp ? glow(-630, -470, 300, P.mangoLight, 0.6) : null); return node;
}
