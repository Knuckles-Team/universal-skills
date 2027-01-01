// problem.js - one person, one question, and systems that each know only a piece.
import { P, g, path, rect, circle, text, at, move, lit, pale, dark, mix, glow, show, fade, ramp, span, keys, lerp, ease, clamp } from '../kit.js';
import { bubble, symbol, doubtCoin, thing } from '../things.js';
import { blinkAt } from '../people.js';
import { PLACES } from '../village.js';

/** One torn piece of an answer: a fact with ragged edges, so that it plainly belongs to others. */
export function piece(words, icon, color, left, right) {
  const w = 300; const h = 250; const rag = (x, dir) => Array.from({ length: 9 }, (_, i) => `L${(x + dir * ((i * 37) % 23) - dir * 10).toFixed(0)} ${(h / 2 - (i * h) / 8) * (dir > 0 ? -1 : 1) * 1}`).join('');
  const d = `M${-w / 2} ${-h / 2}L${w / 2} ${-h / 2}${right ? rag(w / 2, 1) : ''}L${w / 2} ${h / 2}L${-w / 2} ${h / 2}${left ? rag(-w / 2, -1) : ''}Z`;
  return thing('card', g(path(d, '#04181c', { transform: 'translate(8 12)', opacity: 0.28 }), path(d, lit(P.paper, 0.35, 0.1)), circle(0, -52, 50, mix(color, P.paper, 0.72)), at(symbol(icon, color), 0, -50, 0.78), ...words.map((row, i) => text(row, 0, 44 + i * 46, 40, P.ink, { 'text-anchor': 'middle' }))));
}

export function shopScene(S, C, V, film) {
  const inner = V.shop.inner; const X = PLACES.shop; const y0 = -8; const p = inner.spots;
  const t0 = C.start('shop'); const ring = C.start('asked') - 0.35; const writes = C.at('asked', 'writes') - 0.2; const q = C.at('asked', 'where'); const looks = [C.at('search', 'order'), C.at('search2', 'stock'), C.at('search3', 'mail')];
  const t1 = C.start('ask') - 0.5; const meet = C.start('pieces'); const none = C.at('pieces2', 'none'); const away = C.start('place') - 0.2;
  const layer = at(g(), X, -8); S.top.append(layer); const say = bubble(film.case.customerAsks, { w: 430, size: 42, tail: 0.05, from: film.case.customer }); layer.append(say);
  const facts = film.case.systems.map((s, i) => piece(s.piece, s.pieceIcon, P[s.color] || P.lagoon, i > 0, i < 2)); layer.append(...facts); const doubt = doubtCoin(); layer.append(doubt);
  // Three places: the book on the counter, the list on the wall, the computer. Facts go up and hang over the head.
  const from = [[p.book[0] - 70, -400], [p.stock[0] + 70, -352], [p.mail[0] + 50, -484]]; const home = [[-240, -625], [60, -632], [360, -625]]; const back = meet + 0.2;
  const walk = [[0, -60], [looks[0] - 1.1, -60], [looks[0] - 0.3, -88], [looks[1] - 1.1, -88], [looks[1] - 0.2, -44], [looks[2] - 1.2, -44], [looks[2] - 0.3, 212], [back - 0.5, 212], [back + 0.6, -40]];
  const camera = [{ t: 0, x: X + 60, y: -560, z: 0.62 }, { t: t0 + 2.1, take: 2.4, x: X + 10, y: -392, z: 1.3 }, { t: ring + 0.9, take: 1.3, x: X + 20, y: -410, z: 1.5 },
    { t: looks[0] + 0.1, take: 1.1, x: X - 232, y: -350, z: 1.72 }, { t: looks[1] + 0.15, take: 1.1, x: X + 90, y: -400, z: 1.72 }, { t: looks[2] + 0.15, take: 1.1, x: X + 360, y: -360, z: 1.72 }, { t: back + 0.6, take: 1.3, x: X + 60, y: -408, z: 1.3 }, { t: away, take: 1.8, x: X + 64, y: -414, z: 1.35 }];
  return {
    camera, hour: [[0, 1], [away, 1.1]], tint: [[0, 0.75], [t0 + 1.9, 0.2], [away, 0.2]],
    sounds: [{ kind: 'chime', t: ring }],
    update(t) {
      show(layer, t < away + 0.45); if (t < away + 0.45) layer.setAttribute('opacity', 1 - ramp(t, away, 0.4));
      V.shop.open(ramp(t, 0.5, 1.7) * (1 - ramp(t, away + 0.1, 1.2)));
      const buzz = span(t, ring - 0.1, ring + 0.8, 0.08); const held = t > ring + 0.5 && t < looks[0] - 0.9; show(inner.phone, !held && t < t1); move(inner.phone, p.phone[0] + Math.sin(t * 70) * 4 * buzz, p.phone[1] + 10, 1, Math.sin(t * 60) * 3 * buzz);
      const up = ramp(t, writes - 0.45, 0.5, ease.back); say.type((t - writes) / Math.max(1.0, C.end('asked') - writes)); show(say, up > 0.01 && t < looks[0] - 0.9); move(say, 24 - 430 * 0.05 * up, -350 - (say.h + 40) * up, Math.max(up, 0.01));
      facts.forEach((f, i) => { const k = ramp(t, looks[i] + 0.1, 0.6, ease.back); show(f, k > 0.01); const fly = ramp(t, i === 2 ? back - 0.75 : looks[i + 1] - 0.95, 0.65); const drop = ramp(t, back - 0.1 + i * 0.12, 0.75); const near = span(t, meet + 0.5, none + 0.25, 0.5); const shake = Math.sin(t * 34) * 5 * span(t, none - 0.1, none + 0.4, 0.1); const fall = ramp(t, none + 0.3, 0.9, ease.out);
        const gap = [14, 0, -14][i] * near + [-26, 0, 26][i] * fall; const scale = lerp(0.62, 0.88, fly) * k;
        move(f, lerp(from[i][0], home[i][0], fly) + gap + shake, lerp(lerp(from[i][1], -930, fly), home[i][1], drop) + Math.sin(t * 1.3 + i * 2) * 7 * fly + [10, -14, 18][i] * fall, Math.max(0.01, scale), [-3, 1.5, 3][i] * (1 - near) + [-4, 2, 4][i] * fall); });
      const d = ramp(t, none + 0.35, 0.5, ease.back); show(doubt, d > 0.01); move(doubt, -190, -440 + Math.sin(t * 2) * 6, Math.max(0.01, d));
      if (t >= t1) return;
      const x = keys(t, walk); const steps = Math.min(1, Math.abs(keys(t + 0.06, walk) - keys(t - 0.06, walk)) / 12); const in0 = span(t, looks[0] - 0.5, looks[1] - 1.0, 0.35); const in1 = span(t, looks[1] - 0.45, looks[2] - 1.15, 0.35); const in2 = span(t, looks[2] - 0.5, back - 0.45, 0.35); const think = ramp(t, none - 0.1, 0.5); const hello = span(t, t0 + 1.0, ring - 0.9, 0.5); const read = span(t, ring + 0.45, looks[0] - 0.9, 0.3);
      const mix2 = (list, k, to) => list.map((v, i) => lerp(v, to[i], k)); let left = [-84, -236]; let right = [88, -236];
      right = mix2(right, hello, [150, -388 + Math.sin(t * 9) * 26]); right = mix2(right, read, [62, -264]); left = mix2(left, in0, [-150 + Math.sin(t * 7) * 10, -250]); right = mix2(right, in0, [-74, -246]); right = mix2(right, in1, [118, -414 + ramp(t, looks[1], 0.5) * 40]); left = mix2(left, in2, [72, -240 + Math.sin(t * 21) * 4]); right = mix2(right, in2, [138, -246 + Math.sin(t * 21 + 2) * 4]); left = mix2(left, think, [-80, -392]);
      V.keeper(x, { left, right, handR: in1 > 0.5 ? 'point' : undefined, hold: held ? { right: 'phone' } : {}, turn: -0.8 * in0 + 0.9 * in1 + 0.8 * in2, lean: -4 * in0 + 2 * in1 + 3 * in2 - 4 * think,
        mood: keys(t, [[0, 0.8], [ring + 0.4, 0.6], [q + 0.8, 0], [looks[2], -0.35], [none + 0.2, -0.3], [none + 0.5, -1]]), look: [keys(t, [[0, 0.1], [ring, 0.3], [ring + 0.3, 0.6], [looks[0] - 0.7, 0.6], [looks[0] - 0.3, -0.7], [looks[1] - 0.8, -0.7], [looks[1] - 0.3, 0.9], [back, 0.9], [back + 0.5, -0.9], [none - 0.3, 0.9], [none + 0.4, 0.2]]), keys(t, [[0, 0], [ring, 0], [ring + 0.4, 0.8], [looks[0], 0.9], [looks[1] - 0.8, 0.9], [looks[1] - 0.2, -0.3], [looks[2] - 0.7, -0.3], [looks[2], 0.6], [back, 0.5], [back + 0.5, -0.9], [none + 0.3, -0.6]])],
        tilt: Math.sin(t * 0.9) * 2 - think * 8, blink: blinkAt(t, 3), bob: Math.sin(t * 1.9) * 2.5 }, steps);
    },
  };
}
