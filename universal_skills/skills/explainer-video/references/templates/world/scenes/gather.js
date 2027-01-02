// gather.js - one question, several houses, one page from each; the keys stay where they are.
import { P, g, line, circle, at, move, glow, show, fade, ramp, span, keys, lerp, ease, clamp, onCurve } from '../kit.js';
import { page, trail, symbol } from '../things.js';
import { blinkAt } from '../people.js';

export function gatherScene(S, C, V, film) {
  const off = C.at('agent', 'sets'); const words = film.case.systems.map((s) => C.at('visit', s.said)); const key = C.at('key', 'key'); const keyStart = C.start('key'); const take = C.at('page', 'carries'); const leave = C.start('roots') - 0.15;
  const stand = V.houses.map((h) => h.x + 150); const jumps = [off - 0.05, ...words.slice(0, -1).map((w, i) => (w + words[i + 1]) / 2 - 0.12)]; const land = words.map((w) => w + 0.1);
  const stage = film.case.stage || {}; const early = stage.sky === 'morning' ? 0.9 : 0; const starts = [stage.mirror ? 250 : -120, ...stand]; const twin = V.houses.map((h, i) => { const s = film.case.systems[i]; const n = page({ w: 190, h: 236, fact: s.fact, icon: s.factIcon, draws: s.draws, color: P[s.color], size: s.factSize || 36, seed: 5 + i * 3 }); const holder = g(n); S.top.append(holder); return holder; }); const wake = trail(P.leafLight, 16); S.lights.append(wake);
  const dust = V.houses.map((h) => { const n = g(...[-1, -0.5, 0.5, 1].map((k) => circle(k * 60, 0, 16 - Math.abs(k) * 5, '#f3e6c6'))); S.world.append(n); return n; }); const gleam = g(glow(0, 0, 250, P.mangoLight, 1)); S.lights.append(gleam); const last = V.houses.length - 1; const room = V.houses[last];
  return {
    camera: [{ t: words[0] - 0.1, take: 1.5, x: V.houses[0].x + 420, y: -380, z: 0.8 }, { t: words[last] + 0.2, take: words[last] - words[0], curve: ease.line, x: V.houses[last].x - 330, y: -380, z: 0.84 }, { t: keyStart + 0.7, take: 1.2, x: room.x + 10, y: -290, z: 1.22 }, { t: key + 0.5, take: 1.0, x: room.x + 50, y: -300, z: 1.32 }, { t: take + 0.5, take: 1.2, x: room.x + 10, y: -300, z: 1.26 }],
    hour: [[off, 1.6 - early], [leave, 1.65 - early]], tint: [[off, 0.7 - early / 2], [words[0], 0.85 - early / 2], [keyStart + 0.4, 0.5], [leave, 0.5]], sounds: land.map((t) => ({ kind: 'thud', t })),
    update(t) {
      const fly = (i, k) => ({ x: lerp(starts[i], stand[i], ease.io(k) * 0.5 + k * 0.5), y: 22 - Math.sin(k * Math.PI) * (i ? 330 : 520) }); const final = room.x + room.inner.bell[0] + 100; const bell = keyStart + 0.95; const grabbed = take + 0.05; const down = ramp(t, take + 1.3, 0.5);
      let ax = starts[0]; let ay = 34; let leg = -1;
      if (t >= off - 0.05 && t < leave) {
        let lift = 0; let walk = null; let squash = 0;
        for (let i = 0; i < land.length; i += 1) { if (t > jumps[i]) { const k = clamp((t - jumps[i]) / (land[i] - jumps[i])); const q = fly(i, k); ax = q.x; ay = q.y; lift = 22 - q.y; if (k < 1) leg = i; squash = k >= 1 ? Math.max(0, 1 - (t - land[i]) / 0.25) * 0.16 : -0.06 * Math.sin(k * Math.PI); } }
        if (t > keyStart - 0.1) { const k = ramp(t, keyStart - 0.1, 0.8); ax = lerp(stand[last], final, k); walk = k < 1 && k > 0 ? -k * 250 : null; }
        show(V.agentSpot, true); move(V.agentSpot, ax, ay, 1 + squash * 0.5, 0, 1 - squash);
        const press = span(t, bell - 0.2, bell + 0.25, 0.16); const see = span(t, key - 0.6, take - 0.9, 0.35); const reach = span(t, take - 0.55, take, 0.3); const own = t >= grabbed + 0.35; const quick = land.some((l, i) => i < last && t > l && t < l + 0.5);
        V.agent.pose({ walk, hold: own ? { front: `${down < 0.5 ? 'fact' : 'page'}${last}` } : t < land[0] + 0.2 ? { front: 'question' } : {}, lift: own ? [0, lerp(-330, -44, down), lerp(4, 0, down) + Math.sin(t * 5) * 2, lerp(1, 0.45, down)] : undefined, wings: clamp(lift / 90), beat: t * 20, lean: clamp(lift / 90) * 10 - 4 * press,
          gaze: [lift > 5 ? 1 : lerp(-0.8, 0.9, see) * (own ? 0.2 : 1), see ? -see : own && down < 0.5 ? -1 : 0.1], mood: own ? 1 : 0.5, awe: see > 0.5 ? 1 : 0, joy: own && down < 0.5, left: quick || reach ? [-104, -150 - reach * 60] : [lerp(-76, -98, press), lerp(-66, -236 + Math.sin(t * 30) * 8, press)], right: see > 0.2 ? [lerp(80, 104, see), lerp(-68, -196, see)] : [80, -68], blink: blinkAt(t, 4), bob: Math.sin(t * 3) * 3 });
      }
      wake.follow((u) => { const q = fly(Math.max(0, leg), clamp(u)); return { x: q.x - 20, y: q.y - 120 }; }, leg >= 0 ? clamp((t - jumps[leg]) / (land[leg] - jumps[leg])) : 1);
      room.inner.ring(Math.sin(t * 40) * 12 * span(t, bell, bell + 0.5, 0.1)); room.inner.unlock(ramp(t, key - 0.1, 0.7));
      V.houses.forEach((h, i) => { h.open(ramp(t, land[i] - 0.28, 0.55, ease.out) * (1 - ramp(t, leave + 1.2, 0.5))); const mine = i < last ? ramp(t, land[i] + 0.06, 0.3, ease.back) : ramp(t, take - 0.75, 0.5, ease.back); const grab = i < last ? land[i] + 0.3 : grabbed; h.inner.hand(mine, t > grab); const n = twin[i]; const k = ramp(t, grab, i < last ? 0.45 : 0.35); show(n, t > grab && k < 1);
        const sx = h.x + h.inner.spot[0]; const sy = -8 + h.inner.spot[1] + 6; const s = i < last ? lerp(1, 0.14, k) : 1; const px = i < last ? lerp(sx, ax + 54, k) : lerp(sx, ax, k); const py = (i < last ? lerp(sy, ay - 76, k) : lerp(sy, ay - 330, k)) - Math.sin(k * Math.PI) * (i < last ? 110 : 20); move(n, px - 95 * s, py - 118 * s, s, i < last ? 30 * k : 4 * k); });
      dust.forEach((n, i) => { const k = clamp((t - land[i]) / 0.5); show(n, k > 0 && k < 1); move(n, stand[i], 24, 0.6 + k * 1.3); n.setAttribute('opacity', (1 - k) * 0.7); }); const shine = span(t, key - 0.15, key + 1.2, 0.35); fade(gleam, shine * (0.8 + Math.sin(t * 9) * 0.15)); move(gleam, room.x + room.inner.keySpot[0], -8 + room.inner.keySpot[1]);
    },
  };
}
