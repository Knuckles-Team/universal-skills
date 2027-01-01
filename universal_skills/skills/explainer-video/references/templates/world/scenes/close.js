// close.js - many doors to one conversation, and how to begin.
import { P, g, el, set, rect, path, line, circle, text, at, move, lit, pale, glow, show, fade, ramp, span, keys, lerp, ease, clamp, onCurve, drawn, cubicD } from '../kit.js';
import { laptop, terminal, bubble, progress } from '../things.js';
import { fitted } from '../net.js';
import { blinkAt, gazeAt, greeting } from '../people.js';

export function doorsScene(S, C, V, film) {
  const t0 = C.start('doors'); const end = C.start('start') - 0.3; const hold = g(); S.top.append(hold); const shine = g(); S.lights.append(shine);
  const make = { computer: () => at(laptop({ w: 1130, picture: film.pictures.computer }), -565, -270), terminal: () => at(terminal({ w: 900, h: 290, size: 60, lines: film.case.terminal }), -430, -145), chat: () => at(bubble(film.case.chat, { w: 680, size: 64, tail: 0.04, color: '#dff3fb' }), -340, -140), program: () => g(rect(-250, -120, 500, 250, '#04181c', 40, { opacity: 0.3 }), rect(-260, -130, 520, 250, lit(P.violet), 40), ...[-1, 1].map((k) => circle(k * 60, -30, 20, P.cream)), line('M-44 20L44 20', P.cream, 12), line('M0 -130L0 -190', pale(P.violet, 0.3), 12), circle(0, -200, 20, lit(P.mango)), text(film.case.programName, 0, 86, 60, P.cream, { 'text-anchor': 'middle' })) };
  const items = film.case.doors.map((d) => { const n = make[d.kind](); const wrap = g(n); hold.append(wrap); const q = [d.x, d.y, d.x * 0.55, d.y + 100, d.x * 0.35, -220, d.x > 0 ? 150 : -150, -230]; const color = d.kind === 'program' ? P.leafLight : P.skyLight; const under = drawn(cubicD(q), color, 30, { opacity: 0.35 }); const core = drawn(cubicD(q), '#eafcff', 9); const bead = glow(0, 0, 60, '#ffffff', 1); shine.append(under, core, bead); return { d, wrap, q, under, core, bead }; });
  // The first doors come one after the other, each large on its word; then they stand together, small, and are joined up.
  const first = items.filter((i) => i.d.kind !== 'program'); first.forEach((i, n) => { i.from = n ? C.at(...i.d.cue) - 0.35 : t0 - 0.1; }); first.forEach((i, n) => { i.rest = first[n + 1] ? first[n + 1].from - 0.1 : C.start('same') - 0.25; }); const joined = C.start('same') + 0.2;
  const place = (i, t) => { if (!i.from) return [i.d.x, i.d.y, i.d.s || 1]; const k = ramp(t, i.rest, 0.45); const [x, y, s] = i.d.large || [0, -600, 1.4]; return [lerp(x, i.d.x, k), lerp(y, i.d.y, k), lerp(s, i.d.s || 1, k)]; };
  return {
    camera: [{ t: t0 + 0.35, take: 1.3, x: 0, y: -480, z: 0.64 }], hour: [[t0 - 0.2, 1.85], [t0 + 1.6, 0.35], [end, 0.3]], tint: [[t0 + 1.4, 0.4], [end, 0.4]], sounds: items.map((i) => ({ kind: 'thud', t: i.from ?? C.at(...i.d.cue) })),
    update(t) { if (t > t0 - 0.4) V.tree.open(1); const gone = ramp(t, end, 0.5, ease.in); for (const [n, i] of items.entries()) { const c = i.from ?? C.at(...i.d.cue) - 0.5; const k = ramp(t, c, 0.45, ease.back) * (1 - gone); const [x, y, s] = place(i, t); show(i.wrap, k > 0.01); move(i.wrap, x, y + Math.sin(t * 1.2 + i.d.x) * 9, Math.max(0.01, k) * s); const l = ramp(t, i.from ? joined + n * 0.3 : c + 0.45, 0.6) * (1 - gone); i.under.draw(l); i.core.draw(l); show(i.bead, l >= 1); const q = onCurve(i.q, (t * 0.55 + Math.abs(i.d.x) / 900) % 1); set(i.bead, { cx: q.x, cy: q.y }); }
      const out = t > t0 - 0.6; show(V.post, t < t0 - 0.9); show(V.post.lights, t < t0 - 0.9); show(V.guestSpot, out); const seat = film.case.guest || [-1180, 30];
      if (out) { const chat = ramp(t, C.at(...(film.case.doors.find((d) => d.kind === 'chat') || film.case.doors[0]).cue) - 0.5, 0.5); const bye = ramp(t, C.start('close') + 0.2, 0.6); const look = gazeAt(seat[0], seat[1] - 390, place(items[0], t)); const go = ramp(t, end + 0.1, 1.7); const gx = lerp(seat[0], seat[0] * 0.47, go); move(V.guestSpot, gx, seat[1], 1.05); // on to the door, so the last picture holds the whole person

        V.guest.pose({ walk: go > 0 && go < 1 ? gx - seat[0] : null, hold: { right: 'phone' }, right: [lerp(72, 64, chat), lerp(-206, -268, chat)], left: [lerp(lerp(-88, -2, chat), -150, bye), lerp(lerp(-178, -262, chat), -384 + Math.sin(t * 8) * 22, bye)], handL: chat > 0.5 && bye < 0.5 ? 'point' : 'open', turn: 0.5 * (1 - chat), look: [lerp(look[0], 0.5, chat), lerp(lerp(look[1], lerp(0.9, -0.5, span(t, C.start('same') + 0.2, C.start('same2') + 1.6, 0.4)), chat), 0, bye)], mood: 0.7 + 0.3 * bye, tilt: 4 * chat, lean: 5 * Math.sin(t * 0.7) * (1 - bye), blink: blinkAt(t, 11), bob: Math.sin(t * 1.9) * 2 }); }
      if (t > t0 + 0.2) {
        // the agent turns to every door that opens, then sits down on the step, and cheers when all is ready
        show(V.agentSpot, true); const open = items.filter((i) => t > (i.from ?? C.at(...i.d.cue) - 0.5)); const now = open[open.length - 1]; const since = now ? t - (now.from ?? C.at(...now.d.cue) - 0.5) : 0; const eye = now ? gazeAt(0, -140, [now.d.x, now.d.y]) : [0, 0]; const point = now ? span(since, 0, 1.5, 0.3) : 0; const sit = span(t, C.start('same') + 0.9, C.start('same2') - 0.1, 0.4) + span(t, end + 0.8, C.at('start', 'own') + 0.6, 0.4); const l = eye[0] < 0 ? point : 0; const r1 = eye[0] > 0 ? point : 0;
        const cheer = ramp(t, C.at('start', 'own') + 1.0, 0.4) * (1 - span(t, C.start('close') + 0.2, C.start('close') + 2.2, 0.5));
        move(V.agentSpot, 0, 30, 1.1); V.agent.pose({ sit, gaze: t > end ? [0.9 * (1 - cheer), -0.8 * (1 - cheer)] : eye, left: [lerp(lerp(-76, -112, l), -98, cheer), lerp(lerp(-66, -180, l), -200 + Math.sin(t * 8) * 16, cheer)], right: [lerp(lerp(80, 114, r1), 100, cheer), lerp(lerp(-68, -180, r1), -196 - Math.sin(t * 8) * 16, cheer)], mood: 0.6 + 0.4 * cheer, joy: cheer > 0.5, awe: point > 0.6 && now && now.d.kind === 'program' ? 1 : 0, blink: blinkAt(t, 9), bob: Math.sin(t * 2.4) * 3 - Math.abs(Math.sin(t * 5)) * 14 * cheer });
      }
    },
  };
}

export function startScene(S, C, V, film) {
  const t0 = C.start('start'); const type = C.at('start', 'one'); const close = C.start('close'); const box = terminal({ w: 1180, h: 230, size: 50, lines: [[film.case.start, P.cream]] }); const bar = progress(960); box.append(at(bar, 40, 170)); S.over.append(box); const sign = g(el('image', { href: film.logo, x: -130, y: -130, width: 260, height: 260 }), text(film.title, 160, 66, fitted(film.title, 200), P.cream, { 'font-weight': 760, 'letter-spacing': '-0.03em' })); S.over.append(sign);
  return {
    camera: [{ t: t0 + 1.2, take: 1.8, x: 900, y: -760, z: 0.46 }, { t: close + 6, take: 7, x: 1500, y: -1000, z: 0.355 }], hour: [[t0, 0.35], [close, 0.9], [close + 3, 1.05]], tint: [[t0, 0.5], [close, 0.8]], sounds: [{ kind: 'chime', t: close }],
    update(t) { const k = ramp(t, t0 + 0.1, 0.7, ease.out) * (1 - ramp(t, close - 0.35, 0.3, ease.in)); show(box, k > 0.001); move(box, 660, lerp(1100, 190, k)); box.type(clamp((t - type) / 1.5)); bar.fill(ramp(t, type + 1.7, 1.6, ease.line)); const s = ramp(t, close - 0.05, 0.8, ease.out); V.helpers.forEach((n, i) => { const up = ramp(t, close + 0.1 + i * 0.3, 0.5, ease.back); if (t < close) return; show(n.spot, true); move(n.spot, V.houses[i].x, 40, 1.5); n.pose({ gaze: [-0.8, 0], ...greeting(i, t, clamp(up)), blink: blinkAt(t, i) }); }); fade(sign, s); move(sign, 1130, 262 - (200 - fitted(film.title, 200)) * 1.2 + (1 - s) * 36, 0.88); },
  };
}
