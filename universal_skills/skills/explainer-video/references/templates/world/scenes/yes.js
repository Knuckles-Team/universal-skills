// yes.js - a change is ready, a person decides, and only then does it happen.
import { P, g, set, path, rect, circle, line, text, at, move, lit, dark, pale, glow, show, fade, ramp, span, keys, lerp, ease, clamp, onCurve } from '../kit.js';
import { phone, trail, bubble } from '../things.js';
import { blinkAt } from '../people.js';
import { PLACES } from '../village.js';

/** A pointing hand, close up. The tip of the finger is at 0, 0. */
function hand(skin, sleeve) {
  const edge = { stroke: dark(skin, 0.3), 'stroke-width': 3, 'stroke-linejoin': 'round' }; const fill = lit(skin, 0.2, 0.2); const curl = (x, y, w) => g(rect(x, y, w, 76, fill, 17, edge), line(`M${x + 9} ${y + 40}q${w / 2 - 9} 7 ${w - 18} 0`, dark(skin, 0.25), 3));
  const node = g(path('M-22 300L104 300L136 660L-46 660Z', lit(sleeve)), path('M-26 288L108 288L110 330L-28 330Z', dark(sleeve, 0.15)), path('M-22 130C-10 112 60 110 96 128C118 142 120 190 114 226C108 262 100 282 98 300L-14 300C-20 272 -38 246 -36 206C-34 170 -30 150 -22 130Z', fill, edge),
    path('M-21 152L-18 20C-17 -7 17 -7 19 20L24 152Z', fill, edge), path('M-10 9C-10 0 11 0 11 9L11 24C11 30 -10 30 -10 24Z', pale(skin, 0.5)), line('M-14 62q14 6 30 0M-13 72q14 5 28 0', dark(skin, 0.25), 3), curl(25, 104, 33), curl(56, 112, 31), curl(85, 124, 27), path('M-30 236C-66 214 -74 178 -56 158C-42 146 -30 158 -24 176C-14 196 10 196 34 192C50 190 54 212 38 220C16 232 -8 240 -30 236Z', fill, edge));
  return g(at(node, 0, 0, 1, -24));
}

export function yesScene(S, C, V, film) {
  const X = PLACES.post; const t0 = C.start('draft'); const stop = C.at('draft2', 'not'); const wait = C.at('wait', 'waits'); const yes = C.at('yes', 'yes'); const gone = C.start('leave');
  const letters = film.case.letters.map((name) => { const n = V.named(name); S.top.append(n); show(n, false); return n; }); const x0 = X - 318; const big = 1.15;
  const unit = phone({ w: 988, picture: film.pictures.approve, crop: [314, 1050] }); const finger = hand(film.case.look.skin, film.case.look.top); const ring = circle(0, 0, 60, 'none', { stroke: P.lagoonLight, 'stroke-width': 9 }); const [bx, by] = unit.point(180, 994); const front = g(unit, ring, finger); S.over.append(front); V.letters = letters;
  return {
    camera: [{ t: t0 + 1.0, take: 1.7, x: X - 130, y: -330, z: 1.16 }, { t: wait + 0.5, take: 1.4, x: X + 222, y: -248, z: 1.08 }, { t: gone - 0.1, take: 1.2, x: X + 60, y: -360, z: 1.1 }], room: [[wait - 0.9, gone - 0.1, [0, 900]]], hour: [[t0, 1.75], [gone, 1.8]], tint: [[t0 + 0.5, 0.7], [gone, 0.7]], sounds: [{ kind: 'thud', t: stop + 0.1 }, { kind: 'chime', t: yes }],
    update(t) {
      const out = ramp(t, yes + 0.55, 0.5); const here = t > t0 - 0.2 && t < gone + 3; if (t <= t0 || t > gone + 4) letters.forEach((n) => show(n, false)); V.post.state({ wait: ramp(t, stop, 0.3), yes: ramp(t, yes + 0.15, 0.35), shut: ramp(t, stop - 0.1, 0.22, ease.in) * (1 - out) });
      if (here) {
        // writes both, steps up, is stopped, sits down to wait, stands up when the person reads, and lets go at the yes
        const wrote = ramp(t, t0 + 1.25, 0.4); const step = span(t, stop - 0.75, stop + 0.15, 0.3); const sad = span(t, stop + 0.2, wait + 0.5, 0.35); const sit = span(t, wait + 0.5, C.at('yes', 'reads') - 0.3, 0.5); const hope = span(t, C.at('yes', 'reads') - 0.2, yes, 0.3); const glad = ramp(t, yes + 0.3, 0.35) * (1 - ramp(t, gone + 1.1, 0.5)); const drop = yes + 0.75; const empty = t >= drop;
        const x = x0 + step * 62; const swing = Math.sin(t * 1.7) * 5; show(V.agentSpot, true); move(V.agentSpot, x, 24, big);
        let left = [lerp(-58, -116, wrote), lerp(-74, -92, wrote) + swing]; let right = [lerp(56, 118, wrote) + Math.sin(t * 24) * 7 * (1 - wrote), lerp(-84, -94, wrote) - swing]; right = [lerp(right[0], 138, step), lerp(right[1], -176, step)]; left = [lerp(left[0], -84, sit), lerp(left[1], -46, sit)]; right = [lerp(right[0], 102, sit), lerp(right[1], -46, sit)]; left = [lerp(left[0], -100, glad), lerp(left[1], -206, glad)]; right = [lerp(right[0], 106, glad), lerp(right[1], -206, glad)];
        V.agent.pose({ left, right, sit, hold: empty ? {} : { left: 'letter', right: 'letter' }, mood: keys(t, [[t0, 0.5], [stop - 0.1, 0.6], [stop + 0.3, -0.9], [wait + 0.4, -0.5], [wait + 1.6, 0.1], [yes, 0.4], [yes + 0.3, 1]]), awe: span(t, stop, stop + 0.6, 0.1) + hope > 0.5 ? 1 : 0, joy: glad > 0.5,
          gaze: [keys(t, [[t0, 0], [t0 + 1.2, 0.1], [t0 + 1.7, 1], [wait, 1], [wait + 1.3, 0.9], [wait + 2.4, -0.7], [wait + 3.4, -0.7], [wait + 4.0, 1]]), keys(t, [[t0, 1], [t0 + 1.2, 1], [t0 + 1.7, 0], [stop + 0.3, -0.6], [wait + 0.5, -0.5], [wait + 2.4, 0.6], [wait + 3.4, 0.6], [wait + 4.0, -0.6]])], lean: step * 9 - sad * 5 + Math.sin(t * 2.2) * 3 * sit, bob: -Math.abs(Math.sin((t - yes) * 7)) * 30 * glad, blink: blinkAt(t, 6) });
        letters.forEach((n, i) => { const k = ramp(t, drop + i * 0.14, 0.5); const h = V.agent.held[i ? 'right' : 'left']; if (t < gone - 0.05) { show(n, empty && k < 1); move(n, lerp(x + big * (h[0] + (i ? 80 : -80)), X, k), lerp(24 + big * (h[1] - 14), -264, k) - Math.sin(k * Math.PI) * 150, lerp(0.83, 0.3, k), 20 * k); } });
      }
      const k = ramp(t, wait - 0.1, 0.8, ease.out) * (1 - ramp(t, yes + 0.75, 0.5, ease.in)); show(front, k > 0.001); move(front, 892, 14 + (1 - k) * 1080, 1, 1.5); const near = ramp(t, C.at('yes', 'reads') + 0.3, yes - C.at('yes', 'reads') - 0.55); const tap = span(t, yes - 0.06, yes + 0.12, 0.08); move(finger, lerp(640, bx + 30, near), lerp(930, by + 34 - tap * 10, near), 0.8); const r = clamp((t - yes) / 0.5); show(ring, r > 0 && r < 1); set(ring, { cx: bx, cy: by, r: 40 + r * 120, opacity: 1 - r });
    },
  };
}

export function afterScene(S, C, V, film) {
  const t0 = C.start('leave'); const X = PLACES.post; const H = PLACES.home; const land = t0 + 1.6; const tails = V.letters.map(() => { const n = trail('#ffd7ea', 16); S.lights.append(n); return n; }); const ways = [[X, -270, X + 1100, -1650, H - 1500, -1500, H + 40, -300], [X, -270, X + 1300, -2050, H - 900, -2100, H + 2200, -900]];
  const say = bubble(film.case.news, { w: 470, size: 46, tail: 0.1, pad: 32 }); S.top.append(say);
  return {
    camera: [{ t: land + 0.15, take: 1.8, x: H + 40, y: -300, z: 1.2 }], hour: [[land, 1.85]], tint: [[t0 + 0.6, 0.8], [land, 0.3]], sounds: [{ kind: 'whoosh', t: t0 }, { kind: 'chime', t: land + 0.2 }],
    update(t) {
      V.home.open(ramp(t, t0 + 0.9, 0.9) * (1 - ramp(t, C.start('doors') + 0.3, 0.8))); V.letters.forEach((n, i) => { const k = ramp(t, t0 - 0.05 + i * 0.16, land - t0, ease.io); tails[i].follow((u) => onCurve(ways[i], clamp(u)), k); if (t >= t0 - 0.05) { const q = onCurve(ways[i], k); show(n, k < 1); move(n, q.x, q.y, lerp(0.84, 0.6, k), Math.sin(t * 6 + i) * 9); } });
      const k = ramp(t, land, 0.5, ease.back) * (1 - ramp(t, C.start('doors') + 0.1, 0.3)); show(say, k > 0.01); move(say, H - 20 - 470 * 0.1 * k, -362 - (say.h + 40) * k, Math.max(0.01, k)); const glad = ramp(t, land + 0.1, 0.5); V.customer.pose({ mood: lerp(-0.5, 1, glad), look: [0.5, lerp(0.9, 0.3, glad)], tilt: 4, left: [lerp(-84, -150, glad), lerp(-176, -384, glad)], right: [lerp(58, 66, glad), lerp(-246, -272, glad)], hold: { right: 'phone' }, blink: blinkAt(t, 8), bob: -Math.abs(Math.sin(t * 5)) * 7 * glad });
    },
  };
}
