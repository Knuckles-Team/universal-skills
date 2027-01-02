// contents.js - the contents card of a walkthrough: one long root, and under it a sign for each chapter.
import { P, g, rect, circle, text, path, at, move, lit, fall, glow, show, fade, ramp, lerp, ease, onCurve, limb, leafPath, drawn, set } from '../kit.js';
import { symbol } from '../things.js';
import { roots } from '../land.js';
import { person, blinkAt } from '../people.js';

const SIZE = 44; const ROOT = '#5d9188'; const TALL = 0.37; const REST = 2.9; // seconds a card stays before its chapter

/** Where each sign hangs: left to right, and on the second row back again, as the root runs. */
export function places(count) {
  const rows = count > 4 ? 2 : 1; const first = Math.ceil(count / rows); const left = 960 - ((first - 1) * 410) / 2;
  return Array.from({ length: count }, (_, i) => (i < first ? [left + i * 410, rows === 1 ? 430 : 255] : [left + (2 * first - 1 - i) * 410, 690]));
}

/** The card rises from below: whole at the beginning, and for a moment before each later chapter. */
export function contentsScene(S, C, V, film) {
  const list = film.chapters || []; const spots = places(list.length); const first = Math.ceil(list.length / (list.length > 4 ? 2 : 1)); const [x0, y0] = spots[0]; const x1 = spots[first - 1][0];
  const card = g(rect(0, 0, 1920, 1080, fall('#3a2a20', '#0c2b31', '#1c3034'))); S.over.append(card); set(card, { 'data-rest': 1 }); show(card, false);
  const far = at(roots(11), 960, -60, 0.92); fade(far, 0.3); card.append(far);
  const turn = spots.length > first ? spots[spots.length - 1][0] : 0; const arm = (c, a, b) => card.append(path(limb(c, a, b), lit(ROOT, 0.25, 0.4)));
  if (turn) { arm([x1, 690, x1 - 300, 704, turn + 200, 680, turn - 150, 696], 32, 20); arm([x1 + 96, 250, x1 + 330, 250, x1 + 330, 700, x1, 690], 38, 32); } arm([-80, y0 - 70, x0 - 260, y0 + 30, x0 + 200, y0 - 14, x1 + 100, y0 - 4], 62, 38);
  const signs = list.map((c, i) => {
    const [x, y] = spots[i]; const cord = drawn(`M${x} ${y + 8}L${x} ${y + 34}`, ROOT, 10); const light = glow(0, 0, 200, P.mangoLight, 0.9);
    const face = g(circle(0, 0, 70, '#08262b'), circle(0, 0, 62, lit(P[c.color] || P.lagoon, 0.22, 0.3)), at(symbol(c.icon, P.cream), 0, 0, 0.88)); const leaves = g(at(path(leafPath(62, 25), lit(P.leafLight)), 48, -42, 1, -62), at(path(leafPath(50, 21), lit(P.leaf)), 54, -32, 1, -8));
    const sign = g(light, face, leaves, text(c.title, 0, 122, SIZE, P.cream, { 'text-anchor': 'middle', 'font-weight': 650 })); card.append(cord, sign); return { x, y: y + 98, cord, light, face, leaves, sign };
  });
  const guide = person(film.case.family ? film.case.family.asks : film.case.look); card.append(guide);
  const opens = C.start(film.case.contents); const ends = C.end(film.case.contents); const step = ((ends - opens) * 0.8) / list.length;
  const only = film.alone ? list.findIndex((c) => c.id === film.alone) : -1; // one chapter as a film of its own: the card stands from the first frame
  const cards = only >= 0 ? [[-1, ends + 0.3, only]] : [[opens - 0.6, ends + 0.3, -1], ...list.map((c, i) => [C.start(c.from) - REST, C.start(c.from) - 0.55, i]).slice(1)];
  return {
    camera: [], sounds: cards.flatMap(([t], i) => (i || only >= 0 ? [{ kind: 'chime', t: t + 1.5 }] : [{ kind: 'whoosh', t }])),
    update(t) {
      const now = cards.find(([a, b]) => t > a && t < b + 0.5); show(card, Boolean(now)); if (!now) return; const [from, to, chapter] = now; const whole = chapter < 0;
      move(card, 0, 1080 * (1 - ramp(t, from, 0.55, ease.out) + ramp(t, to, 0.45, ease.in)));
      signs.forEach((s, i) => {
        const born = whole ? ramp(t, opens + step * i, 0.5, ease.back) : 1; const here = chapter === i ? ramp(t, from + 1.4, 0.45, ease.back) : 0; const done = chapter - 1 === i ? ramp(t, from + 0.45, 0.4, ease.back) : Number(chapter > i);
        s.cord.draw(whole ? ramp(t, opens + step * i - 0.25, 0.3) : 1); show(s.sign, born > 0.01); move(s.sign, s.x, s.y + 14 * here, Math.max(0.01, born) * (1 + 0.16 * here), Math.sin(t * 1.6 + i) * 1.5); fade(s.light, here); fade(s.face, chapter > i ? 0.6 : 1); show(s.leaves, done > 0.01); move(s.leaves, 0, 0, Math.max(0.01, done));
      });
      // the guide walks in, or on to the next sign, looks down at it and points
      const to1 = spots[Math.max(0, chapter)]; const at0 = whole || !chapter ? [x0 - 420, y0] : spots[chapter - 1]; const k = ramp(t, whole ? opens + 0.2 : from + 0.5, whole ? 1.6 : 1.1); const bend = to1[1] !== at0[1]; const { x, y } = bend ? onCurve([x1, y0, x1 + 440, y0 - 6, x1 + 440, 700, x1, 690], k) : { x: lerp(at0[0], to1[0], k), y: at0[1] };
      const going = k > 0.01 && k < 0.99; const dir = bend ? (k < 0.5 ? 1 : -1) : Math.sign(to1[0] - at0[0]); const seen = going ? 0 : ramp(t, (whole ? opens + 1.8 : from + 1.6), 0.35); move(guide, x - (bend ? 96 * (2 * (k < 0.5 ? 0.5 - k : k - 0.5)) : 96), y - 14, TALL);
      guide.pose({ walk: going ? x / TALL : null, left: [-88, -190], right: [lerp(88, 130, seen), lerp(-190, -150 + Math.sin(t * 4) * 8, seen)], handR: seen > 0.5 ? 'point' : 'open', turn: going ? 0.8 * dir : 0.4, look: [going ? dir : 0.7, 0.8 * seen], mood: 0.4 + 0.5 * seen, lean: going ? 3 * dir : 0, blink: blinkAt(t, 5), bob: Math.sin(t * 2) * 2 });
    },
  };
}
