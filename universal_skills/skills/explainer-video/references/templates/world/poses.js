// poses.js - every pose that the scenes use, on one large sheet. Look at it after any change of people.js:
// world_film.py poses --out poses.png
import { P, el, g, rect, text, at, startDefs, set } from './kit.js';
import { person, agent, throwing, greeting } from './people.js';
import { envelope, page, handset } from './things.js';

const LOOK = { skin: '#c98a5e', hair: 'bun', hairColor: '#3a2320', top: '#e39a2d', apron: '#2f7d5b', legs: '#2f4d50' };
export const PERSON = {
  stands: { left: [-84, -176], right: [88, -176], mood: 0.6 }, greets: { left: [-84, -236], right: [150, -388], mood: 0.9 }, phone: { left: [-84, -236], right: [62, -264], hold: { right: 'phone' }, look: [0.5, 0.8], mood: 0 },
  types: { left: [-4, -268], right: [54, -258], hold: { right: 'phone' }, handL: 'point', look: [0.3, 0.9], tilt: 5, mood: 0.5 }, reads: { left: [-150, -250], right: [-74, -246], turn: -0.8, lean: -4, look: [-0.7, 0.9], mood: -0.1 }, points: { left: [-84, -236], right: [118, -380], handR: 'point', turn: 0.9, lean: 2, look: [0.9, -0.3], mood: -0.2 },
  computer: { left: [72, -240], right: [138, -246], turn: 0.8, lean: 3, look: [0.9, 0.6], mood: -0.3 }, thinks: { left: [-80, -392], right: [88, -236], mood: -1, tilt: -8, lean: -4, look: [0.2, -0.6] }, relieved: { left: [-58, -250], right: [84, -236], hold: { left: 'phone' }, lean: -7, look: [0.4, 0], mood: 0.95 },
  speaks: { left: [-58, -250], right: [146, -292], hold: { left: 'phone' }, lean: 2, look: [0.9, 0], mood: 0.9 }, cheers: { left: [-150, -384], right: [66, -272], hold: { right: 'phone' }, look: [0.5, 0.3], mood: 1 }, walks: { left: [-70, -180], right: [96, -190], turn: 0.5, look: [0.8, 0], mood: 0.3 },
  sits: { sit: 1, left: [-36, -204], right: [36, -204], mood: 0.8 }, listens: { sit: 1, wear: true, left: [-64, -392], right: [64, -392], mood: 1 },
};
export const AGENT = {
  shows: { hold: { front: 'fact' }, lift: [0, -330, 4, 1], joy: true, mood: 1 }, stands: { mood: 0.5 }, looksup: { left: [-120, -200], right: [30, -190], gaze: [-0.9, -0.6], mood: 0.6 }, wonders: { awe: 1, gaze: [0.9, -0.9], left: [-76, -66], right: [104, -196] }, rings: { left: [-98, -236], gaze: [-0.8, 0.1], lean: -4, mood: 0.5 },
  carries: { hold: { front: 'question' }, mood: 0.9 }, flies: { hold: { front: 'question' }, wings: 1, beat: 1, lean: 10, gaze: [1, 0], mood: 0.6 }, pages: { hold: { front: 'page' }, lift: [0, -44, 0, 0.45], mood: 0.6 }, throws: { ...throwing(0.9), mood: 0.6 }, bows: greeting(2, 0),
  pointsleft: { left: [-120, -170], right: [80, -68], gaze: [-0.95, -0.3], lean: -5, mood: 0.5 }, pointsright: { left: [-76, -66], right: [122, -185], gaze: [0.9, -0.5], lean: 5, mood: 0.5 }, pointsup: { left: [-62, -220], right: [80, -68], gaze: [-0.1, -1], mood: 0.5 }, sad: { left: [-20, -68], right: [22, -68], gaze: [0, 0.9], mood: -1 }, cheers: { left: [-98, -214], right: [100, -214], joy: true, mood: 1 },
  letters: { left: [-116, -92], right: [118, -94], hold: { left: 'letter', right: 'letter' }, mood: 0.5 }, offers: { left: [-116, -92], right: [138, -176], hold: { left: 'letter', right: 'letter' }, lean: 9, awe: 1, gaze: [1, 0] }, runs: { walk: 46, gaze: [0.9, 0], left: [-76, -66], right: [96, -96], mood: 0.7 }, waits: { sit: 1, left: [-84, -46], right: [102, -46], hold: { left: 'letter', right: 'letter' }, gaze: [-0.7, 0.6], mood: 0 },
};
/** Paint the sheet into `host`; it needs nothing but this folder. */
export function sheet(host) {
  const svg = el('svg', { width: 1920, height: 2500, viewBox: '0 0 1920 2500', 'font-family': 'Inter, Helvetica, Arial, sans-serif' }); host.append(svg); startDefs(svg); svg.append(rect(0, 0, 1920, 2500, '#3f6f67'));
  const name = (word, x, y) => text(word, x, y, 24, P.cream, { 'text-anchor': 'middle' });
  Object.entries(PERSON).forEach(([word, s], i) => { const n = person({ ...LOOK, hair: ['long', 'bun', 'crop', 'curly', 'long'][i % 5] }); ['left', 'right'].forEach((k) => n.give(k, 'phone', handset())); n.pose(s); const x = 145 + (i % 7) * 272; const y = 480 + Math.floor(i / 7) * 520; svg.append(at(n, x, y, 0.92), name(word, x, y + 34)); });
  const sheetOf = (plain) => g(at(page({ w: 190, h: 236, plain, fact: 'Tuesday', icon: 'truck', color: P.sky, size: 36 }), -95, -118));
  Object.entries(AGENT).forEach(([word, s], i) => { const n = agent(P.lagoon); n.give('front', 'question', envelope(P.mango), 0.62, 0, 0, 0, 62); n.give('front', 'page', sheetOf(true), 1, 0, 0, 0, 98, 60); n.give('front', 'fact', sheetOf(false), 1, 0, 0, 0, 98, 84); ['left', 'right'].forEach((k) => n.give(k, 'letter', envelope(P.pink, P.paper, k === 'left' ? 'One' : 'Two'), 0.72, 0, k === 'left' ? -80 : 80, -14));
    n.pose(s); const x = 240 + (i % 5) * 360; const y = 1480 + Math.floor(i / 5) * 320; svg.append(at(n, x, y, 0.88), name(word, x, y + 32)); });
  set(svg, { 'data-ready': 1 }); return svg;
}
