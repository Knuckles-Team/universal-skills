// ask.js - the promise, the question on its way, and the check at the door.
import { P, g, el, set, path, line, rect, circle, text, at, move, lit, pale, dark, glow, halo, veil, show, fade, ramp, span, keys, lerp, ease, clamp, onCurve } from '../kit.js';
import { envelope, trail, phone, badge, bubble, doubtCoin } from '../things.js';
import { fitted } from '../net.js';
import { blinkAt, greeting } from '../people.js';
import { PLACES } from '../village.js';

export function villageScene(S, C, V, film) {
  const t0 = C.start('place'); const named = C.at('name', film.title); const next = C.start('ask') - 0.3;
  const logo = g(el('image', { href: film.logo, x: -120, y: -120, width: 240, height: 240 })); const word = text(film.title, 150, 62, fitted(film.title, 190), P.cream, { 'font-weight': 760, 'letter-spacing': '-0.03em' }); const sign = g(logo, word); S.over.append(sign);
  const run = C.at('running', 'agents'); const coins = [[-2600, -700], [-2300, -1750], [-1500, -2350], [-2700, -1200], [1500, -2300], [2500, -1500]].map(([x, y]) => { const n = doubtCoin(); S.top.append(n); return { n, way: [x, y, x * 0.6, y - 300, x * 0.2, -500, 0, -190] }; });
  return {
    camera: [{ t: t0 + 2.4, take: 2.5, x: 60, y: -980, z: 0.35 }, { t: named + 0.9, take: 2.6, x: 1480, y: -1000, z: 0.355 }],
    hour: [[t0 + 2, 1.08], [next, 1.2]], tint: [[t0 + 0.4, 0.2], [t0 + 2, 1], [next, 1]], sounds: [{ kind: 'chime', t: named }],
    update(t) { coins.forEach(({ n, way }, i) => { const k = clamp((t - t0 - 1.5 - i * 0.42) / 2.1); show(n, k > 0 && k < 1); const q = onCurve(way, ease.io(k)); move(n, q.x, q.y, 2.6 * (1 - 0.75 * k * k * k)); });
      V.tree.open(keys(t, [[t0 + 1.2, 0], [t0 + 2.4, 1], [next, 1], [next + 0.8, 0], [C.at('agent', 'then') - 0.3, 0], [C.at('agent', 'agent'), 1]])); const k = ramp(t, named - 0.1, 0.7, ease.out) * (1 - ramp(t, next - 0.3, 0.4)); fade(sign, k); move(sign, 1130, 225 + (1 - k) * 30);
      V.helpers.forEach((n, i) => { const to = V.houses[i].x; const k2 = ramp(t, run - 0.25 + (V.helpers.length - 1 - i) * 0.55, to / 1000, ease.line); const on = k2 > 0 && t < next + 1; show(n.spot, on); if (!on) return; const x = lerp(0, to, k2); move(n.spot, x, 40, 1.5); n.pose(k2 < 1 ? { walk: x * 0.5, gaze: [0.9, 0], right: [96, -96], left: [-76, -66], mood: 0.7, blink: blinkAt(t, i) } : { gaze: [-0.4, 0], ...greeting(i, t, clamp((t - run + 0.25 - (V.helpers.length - 1 - i) * 0.55 - to / 1000) / 0.4)), blink: blinkAt(t, i) }); }); },
  };
}

export function askScene(S, C, V, film) {
  const t0 = C.start('ask'); const words = film.case.question; const type0 = C.at('ask', 'which'); const type1 = C.end('ask') - 0.15; const X = PLACES.shop; const go = type1 + 0.25;
  const unit = phone({ w: 852, picture: film.pictures.ask, crop: [396, 1170] }); const at1 = (x, y) => unit.point(x, y);
  const [fx, fy] = at1(58, 1129); const [sx, sy] = at1(652, 1118); const field = sx - fx - 70; const typed = text('', fx, fy, Math.min(38, (field - 10) / (words.length * 0.5)), P.ink, { 'font-weight': 500 }); const cover = rect(fx - 6, fy - 42, field, 62, '#ffffff'); const send = g(circle(sx, sy, 46, lit(P.lagoon)), line(`M${sx} ${sy + 17}L${sx} ${sy - 17}M${sx - 15} ${sy - 3}L${sx} ${sy - 18}L${sx + 15} ${sy - 3}`, '#fff', 6)); const front = g(unit, cover, typed, send); S.over.append(front);
  return {
    camera: [{ t: t0 + 1.0, take: 1.9, x: X + 215, y: -420, z: 1.55 }], room: [[t0 - 0.2, go + 0.7, [0, 980]]], hour: [[t0, 1.3]], tint: [[t0 - 0.3, 0.9], [t0 + 0.8, 0.25]], sounds: [{ kind: 'whoosh', t: go }],
    update(t) {
      const inside = span(t, t0 - 0.4, go + 0.4, 0.9); if (t > t0 - 1 && t < go + 2) V.shop.open(inside);
      const k = ramp(t, t0 + 0.2, 0.8, ease.out); const leave = ramp(t, go + 0.15, 0.55, ease.in); show(front, t > t0 - 0.2 && leave < 1); move(front, 966, 22 + (1 - k) * 1050 + leave * 1100, 1, 4 * (1 - k) + 2);
      const n = Math.round(words.length * clamp((t - type0) / (type1 - type0))); typed.textContent = words.slice(0, n); show(cover, n > 0); const press = span(t, type1 + 0.05, type1 + 0.2, 0.08); fade(send, n > 0 ? 1 : 0); set(send, { transform: `translate(${sx * press * 0.12} ${sy * press * 0.12}) scale(${1 - press * 0.12})` });
      if (t > t0 - 0.5 && t < C.start('yes')) { show(V.shop.inner.phone, false); const sent = ramp(t, go, 0.4); V.keeper(-60, { mood: keys(t, [[t0, 0], [type1, 0.7]]), look: [lerp(0.3, 0.9, sent), lerp(0.9, -0.6, sent)], tilt: 5 - 8 * sent, hold: { right: 'phone' }, right: [lerp(54, 66, sent), lerp(-258, -268, sent)], handL: sent < 0.5 ? 'point' : 'open', left: [lerp(-4, -84, sent), lerp(-268, -236, sent) + Math.sin(t * 17) * 5 * span(t, type0, type1, 0.1)], blink: blinkAt(t, 2), bob: Math.sin(t * 1.9) * 2.5 }); }
    },
  };
}

/** The answer comes back to the person, on the same real screen, and the person gives the next word. */
export function answerScene(S, C, V, film) {
  const t0 = C.start('answer'); const reply = C.at('answer2', 'write'); const end = C.start('draft') - 0.25; const X = PLACES.shop; const unit = phone({ w: 748, picture: film.pictures.answer, crop: [196, 442] }); const say = bubble(film.case.reply, { w: 560, size: 48, tail: 0.28, color: '#d6f4f1' }); S.over.append(unit); S.over.append(say);
  return {
    camera: [{ t: t0 + 0.25, take: 1.8, x: X + 215, y: -420, z: 1.55 }], hour: [[t0, 1.75]], tint: [[t0 - 0.2, 0.9], [t0 + 1.0, 0.3], [end, 0.3]],
    update(t) {
      if (t < t0 - 1 || t > end + 2) { show(unit, false); show(say, false); return; } V.shop.open(span(t, t0 - 0.9, end, 0.9)); const out = ramp(t, end - 0.1, 0.5, ease.in);
      const k = ramp(t, t0 + 0.05, 0.7, ease.out); show(unit, k > 0 && out < 1); move(unit, 1010, 190 + (1 - k) * 1050 + out * 1100, 1, 2); const s = ramp(t, reply - 0.15, 0.5, ease.back) * (1 - out); show(say, s > 0.01); move(say, 405 + 157 * (1 - s), 232 + (say.h + 38) * (1 - s), Math.max(0.01, s));
      const glad = ramp(t, C.at('answer', 'answer'), 0.5); const rest = ramp(t, C.at('answer', 'reason') - 0.2, 0.7); const talk = ramp(t, reply - 0.3, 0.4); show(V.shop.inner.phone, false);
      // reads, leans back with relief, then speaks with an open hand
      V.keeper(-60, { mood: lerp(-0.1, 0.95, glad), look: [lerp(0.4, 0.9, talk), lerp(0.9, 0, rest)], tilt: 3 + Math.sin(t * 0.9) * 2 - rest * 6, lean: -7 * rest + 9 * talk, hold: { left: 'phone' }, left: [-58, lerp(-268, -250, rest)], right: [lerp(lerp(40, 84, rest), 146, talk), lerp(lerp(-262, -236, rest), -292, talk) + Math.sin(t * 5) * 7 * talk], handR: rest < 0.5 ? 'point' : 'open', blink: blinkAt(t, 5), bob: Math.sin(t * 1.9) * 2.5 });
    },
  };
}

export function doorScene(S, C, V, film) {
  const sent = C.end('ask') + 0.3; const t0 = C.start('door'); const arrive = C.at('door', film.title); const who = C.at('door', 'who'); const may = C.at('door', 'may'); const agent = C.at('agent', 'agent'); const takes = C.at('agent', 'takes'); const off = C.at('agent', 'sets');
  const letter = envelope(P.mango); const tail = trail(P.mangoLight, 18); S.lights.append(tail); S.world.append(letter);
  const way = [PLACES.shop + 260, -420, PLACES.shop + 900, -1500, -1700, -1250, -360, -286]; const beam = path('M-16 0L16 0L150 420L-150 420Z', veil('#b9ffe0', 0.75, 0.05)); const eyeLight = glow(0, 0, 120, '#b9ffe0', 0.9); S.lights.append(beam, eyeLight);
  const eye = g(circle(0, 0, 36, lit('#3b2415')), circle(0, 0, 25, lit('#bff5dc'))); const arm = line('M0 0', '#3b2415', 10); S.world.insertBefore(g(arm, eye), V.agentSpot);
  const plates = film.case.checks.map((c, i) => { const b = badge(c.icon, i ? P.violet : P.sky); const size = 42; const w = c.label.length * size * 0.57 + 118; const n = g(rect(8, -36, w, 92, '#04181c', 46, { opacity: 0.25 }), rect(0, -46, w, 92, lit(P.paper), 46), text(c.label, 86, 15, size, P.ink), at(b, 0, 0)); n.badge = b; S.top.append(n); return n; });
  const marks = [who, may];
  return {
    camera: [{ t: lerp(sent, arrive, 0.62), take: 1.0, x: -1500, y: -1050, z: 0.72 }, { t: arrive + 0.35, take: 0.8, x: 20, y: -318, z: 1.24 }, { t: agent + 0.5, take: 1.1, x: 30, y: -250, z: 1.3 }], hour: [[t0, 1.5]], tint: [[sent + 0.6, 0.85], [t0 + 1, 0.7]], sounds: [{ kind: 'thud', t: who + 0.5 }, { kind: 'chime', t: may + 0.6 }],
    update(t) {
      const k = ramp(t, sent, arrive - sent, ease.io); const q = onCurve(way, k); show(tail, k > 0 && k < 1); tail.follow((u) => onCurve(way, u), k);
      const hover = Math.sin(t * 2.2) * 8; const grab = ramp(t, takes, 0.45); show(letter, t > sent && grab < 1);
      letter.open(0); if (t < takes) move(letter, q.x, q.y + (k >= 1 ? hover : 0), lerp(2.6, 1.05, ramp(k, 0.35, 0.65)), k < 1 ? Math.sin(t * 5) * 8 : Math.sin(t * 1.4) * 2);
      const check = span(t, arrive - 0.2, may + 1.1, 0.35); const sweep = Math.sin((t - arrive) * 2.7) * 10; fade(beam, check); fade(eyeLight, check); set(beam, { transform: `translate(-300 -560) rotate(${8 + sweep})` }); move(eyeLight, -300, -560); move(eye, -300, -566); set(arm, { d: 'M-176 -470C-200 -560 -240 -590 -300 -566' });
      plates.forEach((n, i) => { const s = ramp(t, marks[i] - 0.25, 0.5, ease.back) * (1 - ramp(t, agent - 0.35, 0.3)); show(n, s > 0.01); move(n, 250, -440 + i * 172, Math.max(0.01, s)); n.badge.done(ramp(t, marks[i] + 0.15, 0.7, ease.line)); });
      const out = ramp(t, agent - 0.1, 0.75, ease.out); if (t < off - 0.05) { show(V.agentSpot, out > 0); const x = lerp(0, -120, out); const y = lerp(-24, 34, out); move(V.agentSpot, x, y, lerp(0.6, 1, out)); const reach = span(t, takes - 0.4, takes + 0.2, 0.3); const has = grab >= 1; const ready = ramp(t, off - 0.5, 0.35);
        V.agent.pose({ walk: out < 1 ? out * 150 : null, gaze: [lerp(-0.2, -1, out) * (1 - ramp(t, takes + 0.4, 0.3)) + 0.9 * ready, -0.6 * (1 - grab)], mood: 0.6 + 0.3 * grab, left: [lerp(-76, -120, reach), lerp(-66, -200, reach)], right: [lerp(80, 30, reach), lerp(-68, -190, reach)], hold: has ? { front: 'question' } : {}, lean: has ? ready * 7 : -5 * reach, wings: ready, beat: t * 20, blink: blinkAt(t, 3), bob: Math.sin(t * 3) * 3 });
        if (t >= takes) move(letter, lerp(-360, x, grab), lerp(-286 + hover, y - 62, grab) - Math.sin(grab * Math.PI) * 60, lerp(1.05, 0.62, grab), 0); }
    },
  };
}
