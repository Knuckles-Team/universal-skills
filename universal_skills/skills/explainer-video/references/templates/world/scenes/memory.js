// memory.js - a house, one question, and the memory below it that can say why.
import { P, g, el, set, path, rect, circle, ellipse, line, text, at, move, lit, dark, pale, glow, show, fade, ramp, span, keys, lerp, ease, clamp, onCurve } from '../kit.js';
import { bubble, symbol, doubtCoin, page, trail } from '../things.js';
import { net, widthOf, fitted } from '../net.js';
import { blinkAt, gazeAt } from '../people.js';
import { piece } from './problem.js';
import { DEEP, FLOOR, TALL, ledge, shoots } from './below.js';

const mix2 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
const WIDE = { x: 60, y: 612, z: 0.46 };

/** A home goes cold, and the papers about it lie in three places. */
export function coldScene(S, C, V, film) {
  const stops = C.at('cold', 'stops'); const asks = C.at('cost', 'pays'); const looks = [C.at('papers2', 'boiler'), C.at('papers3', 'guarantee'), C.at('papers4', 'bill')]; const down = C.start('under'); const p = V.family.inner.spots;
  const cards = film.case.papers.map((s, i) => { const n = piece(s.piece, s.icon, P[s.color] || s.color, i > 0, i < 2); S.top.append(n); return n; }); const doubt = doubtCoin(); S.top.append(doubt); V.cards = cards;
  const stand = [-250, 20, 330]; const walk = [[0, -200], [looks[0] - 0.75, -200], [looks[0] - 0.15, stand[0]], [looks[1] - 0.85, stand[0]], [looks[1] - 0.05, stand[1]], [looks[2] - 0.85, stand[1]], [looks[2] - 0.05, stand[2]]];
  const from = [[p.boiler[0], -560], [p.folder[0] + 125, -585], [p.bills[0] + 75, -570]];
  const puffs = [0, 1, 2].map(() => { const n = ellipse(0, 0, 26, 17, '#dff3ff'); set(n, { 'data-light': 1, 'pointer-events': 'none' }); S.top.append(n); return n; });
  return {
    camera: [{ t: 0, x: 40, y: -520, z: 0.66 }, { t: C.end('house') + 0.5, take: 2.2, x: -130, y: -400, z: 1.24 }, { t: looks[0] + 0.2, take: 1.1, x: -290, y: -390, z: 1.5 }, { t: looks[1] + 0.2, take: 1.1, x: 22, y: -390, z: 1.5 }, { t: looks[2] + 0.2, take: 1.1, x: 330, y: -390, z: 1.5 }],
    hour: [[0, 0.95], [down, 1.1]], tint: [[0, 0.5], [stops, 0.2], [stops + 1, 0.55], [down, 0.5]], sounds: [{ kind: 'thud', t: stops }],
    update(t) {
      const gone = t > down + 1.2; V.family.open(V.shut ? V.shut(t) : ramp(t, 0.5, 1.5)); if (gone) { [...cards, doubt, ...puffs].forEach((n) => show(n, false)); return; }
      const cold = ramp(t, stops, 0.9); V.family.inner.boiler(1 - ramp(t, stops - 0.2, 0.5), t); V.family.inner.chill(cold);
      const d = span(t, asks - 0.1, looks[0] - 0.6, 0.35); show(doubt, d > 0.01); move(doubt, -60, -520 + Math.sin(t * 2) * 6, Math.max(0.01, d));
      cards.forEach((n, i) => { const k = ramp(t, looks[i] + 0.05, 0.5, ease.back); const sink = ramp(t, down - 0.1 + i * 0.1, 0.8, ease.in); show(n, k > 0.01 && sink < 1); const [x, y] = from[i]; const hang = Math.sin(t * 1.4 + i * 2) * 6; move(n, x, y + hang + sink * 900, Math.max(0.01, 0.72 * k * (1 - 0.5 * sink)), [-3, 2, 3][i]); });
      const x = keys(t, walk); const going = Math.abs(keys(t + 0.05, walk) - keys(t - 0.05, walk)) > 1.5; const wrap = ramp(t, stops + 0.9, 0.6); V.blanket(wrap);
      const at0 = span(t, looks[0] - 0.1, looks[1] - 0.9, 0.3); const at1 = span(t, looks[1], looks[2] - 0.9, 0.3); const at2 = span(t, looks[2], down + 2, 0.3); const think = span(t, asks - 0.2, looks[0] - 0.9, 0.4); const greet = span(t, C.start('house') + 0.5, stops - 0.9, 0.4); const shiver = wrap * (1 - at0 - at1 - at2) * Math.sin(t * 38) * 2.2;
      let left = [-84, -180]; let right = [86, -180]; right = mix2(right, [146, -386 + Math.sin(t * 9) * 24], greet); left = mix2(left, [20, -238], wrap); right = mix2(right, [-16, -262], wrap); right = mix2(right, [74, -398], think); left = mix2(left, [-132, -330], at0); right = mix2(right, [132, -300], at1); left = mix2(left, [72, -252], at2); right = mix2(right, [136, -262], at2);
      const scared = span(t, stops, stops + 0.9, 0.2); left = mix2(left, [-120, -250], scared);
      V.asker(x + shiver, { left, right, walk: going ? x : null, turn: -0.8 * at0 + 0.7 * at1 + 0.6 * at2, lean: -3 * at0 + 3 * at2, mood: keys(t, [[0, 0.9], [stops, 0.7], [stops + 0.4, -0.7], [asks, -0.8], [looks[0], -0.2], [down, -0.1]]), look: [keys(t, [[0, 0.1], [stops, 0], [stops + 0.25, -0.9], [stops + 1.2, -0.6], [asks, 0.3], [looks[0] - 0.5, -0.9], [looks[1] - 0.7, -0.8], [looks[1] - 0.2, 0.9], [looks[2], 0.9]]), keys(t, [[0, 0], [asks - 0.2, 0], [asks + 0.3, -0.8], [looks[0] - 0.4, -0.1], [looks[1], 0.1], [looks[2], 0.7], [down, 0.9]])], blink: blinkAt(t, 2), bob: Math.sin(t * 2) * 2 });
      puffs.forEach((n, i) => { const u = ((t + i * 0.9) % 2.7) / 1.3; const on = cold > 0.6 && u < 1 && !going; show(n, on); if (on) { const way = at0 > 0.5 ? -1 : 1; move(n, x + way * (86 + u * 70), -392 - u * 46, 0.5 + u); fade(n, 0.5 * (1 - u)); } });
    },
  };
}

const nameTag = (words) => { const w = widthOf(words, 44) + 84; return g(rect(-w / 2 + 4, -32, w, 74, '#02090b', 20, { opacity: 0.4 }), rect(-w / 2, -38, w, 74, lit(P.paper, 0.3, 0.08), 20), at(symbol('person', P.lagoon), -w / 2 + 34, 0, 0.5), text(words, 22, 16, 44, P.ink, { 'text-anchor': 'middle' })); };

/**
 * Under the floor somebody works with the memory. She carries the pages down and hangs them on the roots,
 * lays the two with the same number on each other, and shoots grow where they touch. The signs come after.
 */
export function memoryScene(S, C, V, film) {
  const plan = film.case.net; const tone = (c) => P[c] || c; const node = Object.fromEntries(plan.nodes.map((n) => [n.id, n])); node.law = { x: plan.law[0], y: plan.law[1] };
  const down = C.start('under'); const mem = C.start('memory'); const named = C.at('name', film.title); const bring = C.at('page', 'brings'); const number = C.at('same', 'same'); const J = C.at('join', 'join'); const E = C.end('join'); const rule = C.at('rule', 'rule'); const runs = C.at('rule', 'guarantee'); const maker = C.at('rule', 'maker'); const fresh = C.at('new', 'grows');
  const ask = C.start('ask'); const q0 = C.at('ask', 'once'); const q1 = C.at('ask', 'who'); const said = C.at('answer', 'maker'); const why = C.start('why'); const visit = C.start('guest'); const dive = C.end('guest') - 0.1; const see = C.start('see'); const swap = see - 0.75; const faults = C.at('see', 'faults'); const rise = C.end('bills') + 0.15; const warm = C.start('warm'); const fixed = C.at('warm', 'warm'); const keep = C.at('keep', 'memory'); const wide = C.start('firm'); const own = C.start('own');
  const floor = ledge(); S.world.append(floor);
  const other = film.case.others.map(([icon, x, y, color]) => { const n = g(circle(0, 0, 40, lit(tone(color), 0.2, 0.3)), at(symbol(icon, P.cream), 0, 0, 0.55)); const shine = glow(0, 0, 150, tone(color), 1); S.world.append(n); S.lights.append(shine); return { n, shine, x, y }; });
  const web = net({ nodes: plan.nodes.map((n) => ({ ...n, color: tone(n.color), fromColor: P.mangoLight })), links: plan.links, size: 42 }); S.lights.append(web.lights);
  const order = ['bill', 'cover', 'boiler']; const pages = order.map((id) => { const s = film.case.papers[['boiler', 'cover', 'bill'].indexOf(id)]; const color = tone(s.color); const strip = rect(-105, 35, 210, 78, 'none', 14, { stroke: P.mango, 'stroke-width': 9 }); const flag = g(circle(0, 0, 33, '#0a2b30', { stroke: P.mangoLight, 'stroke-width': 4 }), at(symbol(node[id].from, P.mangoLight), 0, 0, 0.42)); const n = g(at(page({ w: 230, h: 286, fact: s.fact, icon: s.icon, color, size: 42, seed: 3 + order.indexOf(id) * 4 }), -115, -143), strip, flag); set(n, { 'data-rest': 1 }); return { n, id, strip, flag }; });
  const sheets = g();
  const old = g(at(page({ w: 290, h: 330, title: film.case.oldPage[0], fact: film.case.oldPage[1], icon: 'wrench', color: P.leaf, size: 42, seed: 12 }), -145, -165)); set(old, { 'data-rest': 1 }); const oldShine = glow(0, 0, 420, P.mangoLight, 0.9); S.lights.append(oldShine);
  const name = text(film.case.memoryName, 0, 0, Math.min(230, 1610 / film.case.memoryName.length), P.cream, { 'font-weight': 760, 'letter-spacing': '-0.03em', 'text-anchor': 'middle' });
  const pill = (words, color, ink) => { const w = widthOf(words, 42) + 60; return g(rect(-w / 2 + 5, -30, w, 74, '#02090b', 37, { opacity: 0.4 }), rect(-w / 2, -37, w, 74, lit(color, 0.2, 0.1), 37), text(words, 0, 14, 42, ink, { 'text-anchor': 'middle' })); };
  // shoots between the two pages that touch
  const green = shoots(); const seam = [-30, 985]; const touch = glow(0, 0, 360, P.leafLight, 1); S.lights.append(touch);
  // the guarantee as a stretch of time, with the Sunday inside it
  const band = g(rect(-150, -16, 300, 44, '#08262b', 22), rect(-150, -16, 300, 44, lit(P.leaf), 22)); const fill = band.children[1]; const day = g(line('M0 -34L0 36', P.mangoLight, 9), circle(0, -34, 17, lit(P.mango)), text(film.case.band[2], 0, -60, 42, P.cream, { 'text-anchor': 'middle' })); band.append(text(film.case.band[0], -150, 78, 38, P.cream), text(film.case.band[1], 150, 78, 38, P.cream, { 'text-anchor': 'end' }), day);
  const law = pill(film.case.rule, P.mango, '#2b1a00'); const over = widthOf(film.case.ruleName, 38) + 36; law.prepend(rect(-over / 2, -84, over, 60, '#08262b', 16, { stroke: P.mango, 'stroke-width': 4 }), text(film.case.ruleName, 0, -46, 38, P.mangoLight, { 'text-anchor': 'middle' }));
  const halo = Object.fromEntries(['rule', 'cover', 'fault', 'boiler', 'bill'].map((id) => { const n = glow(0, 0, 330, id === 'rule' ? P.mangoLight : '#bff5ff', 1); S.lights.append(n); return [id, n]; }));
  const beam = glow(0, 0, 620, '#ffe7a8', 0.5); S.lights.append(beam);
  const ray = trail(P.mangoLight, 20); const back = trail('#bff5ff', 20); S.lights.append(ray, back); const answer = bubble(film.case.answer, { w: 540, size: 92, tail: 0.08, color: '#d6f4f1' }); const asked = bubble(film.case.question, { w: 520, size: 92, tail: 0.08 });
  const names = { asker: nameTag(film.case.family.asks.name), helper: nameTag(film.case.family.helps.name) }; const tagUp = { asker: nameTag(film.case.family.asks.name), helper: nameTag(film.case.family.helps.name) };
  S.top.append(web.under, band, web.over, name, old, green, sheets, law, V.below.asker, V.below.helper, names.asker, names.helper, tagUp.asker, tagUp.helper, answer, asked);
  const hops = ['boiler', 'cover', 'bill']; const route = [[V.askAt[0], V.askAt[1]], ...hops.map((id) => [node[id].x, node[id].y])]; const along = (u) => { const k = clamp(u) * (route.length - 1); const i = Math.min(route.length - 2, Math.floor(k)); const f = k - i; return { x: lerp(route[i][0], route[i + 1][0], f), y: lerp(route[i][1], route[i + 1][1], f) + Math.sin(f * Math.PI) * (i ? 90 : 0) }; }; const up = [node.pays.x, node.pays.y, node.pays.x + 120, 700, 300, 300, V.askAt[0] + 60, V.askAt[1]];
  // where she walks: in with the pages, along the three places, back to the guarantee, aside
  const hang = [bring - 0.25, bring + 1.45, bring + 3.15]; const take = C.end('same') + 0.1; const lay = J - 0.1; const part = E + 0.7; const fold = part + 0.95;
  const walk = [[down + 1.0, 1100], [down + 2.5, 745], [hang[0] + 0.4, 745], [hang[1] - 0.1, 105], [hang[1] + 0.4, 105], [hang[2] - 0.1, -535], [take, -535], [lay + 0.15, -13], [lay + 1.1, 345], [part, 345], [part + 1.5, 430], [swap, 430], [swap + 0.9, 1120]];
  const visitWalk = [[see - 0.5, 1120], [see + 0.7, 430], [faults - 0.5, 430], [faults + 0.9, -400], [C.at('bills', 'stay'), -400], [C.at('bills', 'stay') + 1.1, 120]];
  return {
    camera: [{ t: down + 1.9, take: 2.3, ...DEEP }, { t: ask + 0.9, take: 1.8, ...WIDE }, { t: said + 0.35, take: 1.0, x: 120, y: -400, z: 1.16 }, { t: why + 1.0, take: 1.6, x: 0, y: 1245, z: 1.0 }, { t: visit + 0.9, take: 1.7, x: -60, y: -390, z: 1.16 }, { t: dive + 1.25, take: 1.25, x: 0, y: 1245, z: 1.0 }, { t: rise + 1.3, take: 1.3, x: -190, y: -360, z: 1.3 }, { t: C.start('keep') + 1.1, take: 1.6, ...WIDE }],
    hour: [[ask, 1.3], [ask + 2, 1.35], [visit - 0.4, 1.3], [visit + 0.8, 0.45], [warm, 0.5], [wide, 0.8]], tint: [[down + 1, 0.2], [ask, 0.2], [ask + 1, 0.4], [why + 1, 0.15], [visit + 0.6, 0.35], [dive + 1.2, 0.1], [rise + 1.2, 0.2], [wide, 0.4]],
    sounds: [{ kind: 'whoosh', t: down }, { kind: 'chime', t: named }, { kind: 'chime', t: J }, { kind: 'chime', t: fresh + 0.3 }, { kind: 'whoosh', t: q0 }, { kind: 'chime', t: said }, { kind: 'chime', t: fixed }],
    update(t) {
      V.roots.pulse(t < ask ? ramp(t, down + 0.8, 2.4, ease.line) : ((t - ask) * 0.45) % 1); const live = t > down - 0.5; const deep = (t > down && t < ask + 0.5) || (t > why - 0.6 && t < visit + 0.6) || (t > dive && t < rise + 1.2); const far = clamp(1 - (span(t, ask + 0.1, why + 0.2, 0.5) + ramp(t, C.start('keep') - 0.3, 0.5)));
      const guest = span(t, swap + 0.35, C.start('keep') - 0.3, 0.45); web.tags(far); const shown = (id) => (['boiler', 'fault', 'done'].includes(id) ? 1 : 1 - guest);
      // who stands on the long root, where, and what the left hand does (the right one has the lamp)
      show(floor, deep); const mine = t < see - 0.5; const on = deep && t > down + 0.9 && !(mine && t > swap + 0.95); show(V.below.asker, on && mine); show(V.below.helper, on && !mine); show(beam, on); const who = mine ? V.below.asker : V.below.helper; const path0 = mine ? walk : visitWalk; const x = keys(t, path0); const going = Math.abs(keys(t + 0.05, path0) - keys(t - 0.05, path0)) > 1.5; const dir = Math.sign(keys(t + 0.05, path0) - keys(t - 0.05, path0)); let hand = [0, 0];
      const hold3 = span(t, down + 0.5, hang[2] + 0.2, 0.3); const reach = Math.max(...hang.map((h) => span(t, h - 0.45, h + 0.3, 0.3))); const carry = span(t, take - 0.35, lay + 0.3, 0.25);
      if (on) {
        const aims = mine ? [[0, [0, 1000]], [mem, [0, 1000]], [named - 0.2, [0, 1100]], [bring - 0.8, node.bill], [hang[0] + 0.5, node.cover], [hang[1] + 0.5, node.boiler], [number + 0.5, node.cover], [number + 1.3, node.boiler], [lay - 0.5, [-30, 985]], [part + 0.3, [-400, 985]], [fold + 0.5, node.fault], [runs, node.cover], [maker, node.law], [fresh, node.pays], [C.at('why2', 'rule') - 0.1, node.law], [C.at('why2', 'guarantee') - 0.1, node.cover], [C.at('why2', 'fault') - 0.1, node.fault], [swap, [1400, 1300]]] : [[0, node.boiler], [faults - 0.5, node.fault], [C.at('bills', 'stay'), [700, 1250]], [C.at('bills', 'sight') - 0.1, node.boiler]];
        const list = aims.filter((a) => a[0] <= t); const now = list[list.length - 1]; const prev = list[Math.max(0, list.length - 2)]; const p = (v) => (Array.isArray(v) ? v : [v.x, v.y]); const aim = mix2(p(prev[1]), p(now[1]), ramp(t, now[0], 0.35)); const eye = gazeAt(x, FLOOR - 390 * TALL, aim);
        const far1 = Math.hypot(aim[0] - x + 46, aim[1] - FLOOR + 304) || 1; const toward = [-46 + ((aim[0] - x + 46) / far1) * 158, -304 + ((aim[1] - FLOOR + 304) / far1) * 158];
        const wow = mine ? Math.max(span(t, mem + 0.5, named - 0.8, 0.4), span(t, J + 0.2, part, 0.35), span(t, fresh + 0.5, ask + 1, 0.4)) : 0; const point = mine ? Math.max(span(t, number + 0.2, take - 0.4, 0.3), span(t, rule + 0.2, fresh + 0.4, 0.35), span(t, why - 0.5, swap - 0.2, 0.3)) : Math.max(span(t, see + 0.5, faults - 0.4, 0.3), span(t, faults + 0.7, C.at('bills', 'stay') - 0.1, 0.3));
        let left = [-92, -214]; left = mix2(left, [-104, -262], hold3); left = mix2(left, [-100, -462], Math.max(reach, carry)); left = mix2(left, aim[0] < x ? toward : [-92, -214], point); left = mix2(left, [-144, -396 + Math.sin(t * 8) * 16], wow * (1 - hold3 * (1 - reach)));
        const lampHand = mix2([98, -262 + Math.sin(t * 1.7) * 6], [132, -372], mine ? Math.max(span(t, mem + 0.5, named + 1.2, 0.5), span(t, J, part, 0.4)) : span(t, C.at('bills', 'stay') + 0.9, rise + 1, 0.4));
        const grip = Math.max(hold3, carry) > 0.5; move(who, x, FLOOR, TALL); who.pose({ walk: going ? x : null, hold: { right: 'lamp' }, right: lampHand, left, handL: grip ? 'grip' : point > 0.5 && aim[0] < x - 2 * Math.abs(aim[1] - FLOOR + 304) ? 'point' : 'open', turn: going ? 0.8 * dir : clamp(eye[0], -0.6, 0.6), look: eye, mood: mine ? 0.3 + 0.7 * wow : 0.6, lean: going ? 3 * dir : 0, tilt: -3 * eye[0], blink: blinkAt(t, 9), bob: Math.sin(t * 2) * 2 - Math.abs(Math.sin(t * 6)) * 10 * wow * (1 - hold3) });
        hand = [x + who.handL[0] * TALL, FLOOR + who.handL[1] * TALL]; move(beam, x + 90, FLOOR - 250, 1 + Math.sin(t * 5) * 0.03); fade(beam, 1 - span(t, swap + 0.1, see - 0.1, 0.25));
      }
      Object.entries(names).forEach(([id, n]) => { const k = id === 'asker' ? span(t, dive + 0.7, swap, 0.3) : span(t, see + 0.5, rise + 0.6, 0.3); const nx = keys(t, id === 'asker' ? walk : visitWalk); show(n, k > 0.01); move(n, nx + 212, FLOOR - 430, Math.max(0.01, k)); });
      // the roots remember: small lights wake one after the other, and an older page shines again
      other.forEach(({ n, shine, x: ox, y }, i) => { const k = ramp(t, mem - 0.5 + i * 0.13, 0.5, ease.back); const wake = span(t, mem + 0.1 + i * 0.3, mem + 1.3 + i * 0.3, 0.35); show(n, k > 0.01); move(n, ox, y + Math.sin(t + i) * 5, Math.max(0.01, k) * (1 + 0.25 * wake)); fade(n, (0.55 + 0.45 * wake) * (1 - guest)); fade(shine, wake); move(shine, ox, y); });
      const ok0 = C.at('memory', 'everything') - 0.9; const o = span(t, ok0, named - 0.55, 0.7); show(old, o > 0.01); move(old, lerp(film.case.others[1][1], -40, o), lerp(film.case.others[1][2], 1080, o) + Math.sin(t * 1.3) * 6, Math.max(0.01, 1.12 * o), -3 + 8 * (1 - o)); fade(oldShine, o); move(oldShine, -40, 1080);
      const nk = ramp(t, named - 0.15, 0.7, ease.out) * (1 - ramp(t, C.start('page') - 0.35, 0.3)); show(name, nk > 0.01); fade(name, nk); move(name, -60, 1180 + (1 - nk) * 50);
      // the pages: in her hand, on the roots, on each other, and at last folded into signs
      // the next page to hang lies on top of the others; later the boiler's page lies on the guarantee's
      (t > take ? pages : [...pages].reverse()).forEach((p) => sheets.append(p.n));
      const q = (part0) => ramp(t, part0, 0.9, ease.io); pages.forEach(({ n, id, strip, flag }, i) => {
        const hung = ramp(t, hang[i] - 0.05, 0.45, ease.out); const spot = [node[id].x, 985]; const fan = pages.length - 1 - i; const inHand = [hand[0] - 62 + fan * 10, hand[1] - 126 - fan * 6]; let pos = mix2(inHand, spot, hung); let turn = lerp(-8 + fan * 7, [3, 2, -3][i] + Math.sin(t * 1.2 + i) * 1.4, hung); let size = lerp(0.86, 1, hung);
        if (id === 'boiler' && t > take) { const late = ramp(t, lay - 0.3, 0.35); const held = ramp(t, take - 0.1, 0.2); pos = [lerp(lerp(-640, keys(Math.min(t, lay), walk) - 105, held) + 56 * late, -640, q(part)), 985 + 14 * held * (1 - late) - 98 * late * (1 - q(part))]; turn = lerp(-3, -2, late) * (1 - q(part)); }
        const away = ramp(t, fold + [0.24, 0.12, 0][i], 0.3, ease.in); const seenIt = t > down + 0.9 && away < 1; show(n, seenIt); move(n, pos[0], pos[1] - 35 * away, Math.max(0.01, size * (1 - away)), turn);
        n.querySelectorAll('[data-thing] text').forEach((words) => show(words, i === 0 || t > hang[i - 1] + 0.1)); // a page under another one shows no words
        const s = ramp(t, hang[i] + 0.45, 0.4, ease.back); show(flag, s > 0.01); move(flag, 100, -128, Math.max(0.01, s)); const glowing = id === 'bill' ? 0 : ramp(t, number + (id === 'cover' ? 0.25 : 0), 0.3); show(strip, glowing > 0.01); set(strip, { opacity: glowing * (0.75 + 0.25 * Math.sin(t * 6)) });
      });
      const grown = (1 - ramp(t, part + 0.1, 0.6)); move(green, seam[0], seam[1]); green.grow((i) => ramp(t, J + i * 0.07, 0.8, ease.out) * grown); fade(green, t > J ? clamp(grown * 1.6 - 0.6) : 0); fade(touch, ramp(t, J - 0.1, 0.3) * grown); move(touch, seam[0], seam[1]);
      for (const n of plan.nodes) { const born = { pays: fresh + 0.1, done: keep - 0.1, fault: fold + 0.55, bill: fold + 0.4, cover: fold + 0.28, boiler: fold + 0.16 }[n.id]; web.node[n.id].grow(live ? ramp(t, born, 0.5, ease.line) * shown(n.id) : 0, t); }
      for (const l of plan.links) { const id = `${l.a}-${l.b}`; const k = id === 'cover-pays' ? 0.62 * ramp(t, maker - 0.7, 0.5) + 0.38 * ramp(t, fresh - 0.5, 0.6) : ramp(t, { 'boiler-fault': fold + 0.35, 'cover-boiler': part, 'fault-pays': fresh - 0.3, 'fault-done': keep - 0.2 }[id], id === 'cover-boiler' ? 0.9 : 0.6); web.link[id].grow(live ? k * Math.min(shown(l.a), shown(l.b)) : 0, t); }
      const b = ramp(t, runs - 0.1, 0.5) * (1 - guest) * far; fade(band, b); show(band, b > 0.01); move(band, node.cover.x + 280, node.cover.y); set(fill, { width: 300 * ramp(t, runs, 0.9) }); const dk = ramp(t, runs + 0.8, 0.4, ease.back); show(day, dk > 0.01); move(day, 55, 0, Math.max(0.01, dk));
      const lk = ramp(t, maker - 0.25, 0.5, ease.back) * (1 - guest) * far; show(law, lk > 0.01); move(law, node.law.x, node.law.y, Math.max(0.01, lk));
      const mark = { rule: span(t, C.at('why2', 'rule') - 0.1, visit, 0.3), cover: span(t, C.at('why2', 'guarantee') - 0.1, visit, 0.3), fault: span(t, C.at('why2', 'fault') - 0.1, visit, 0.3), boiler: 0, bill: 0 }; hops.forEach((id, i) => { mark[id] = Math.max(mark[id], span(t, q0 + 0.25 + (i + 1) * 0.36, said + 0.6, 0.25)); }); Object.entries(halo).forEach(([id, n]) => { fade(n, mark[id]); const spot = id === 'rule' ? node.law : node[id]; move(n, spot.x, spot.y, 1 + Math.sin(t * 4) * 0.06); });
      ray.follow((u) => along(u), ease.io(clamp((t - q0) / 1.35))); show(ray, t > q0 && t < q0 + 1.9); back.follow((u) => onCurve(up, clamp(u)), ramp(t, said - 0.65, 0.65)); show(back, t > said - 0.65 && t < said + 0.4);
      const qk = ramp(t, q1 - 0.2, 0.4, ease.back) * (1 - ramp(t, said - 0.35, 0.25)); show(asked, qk > 0.01); move(asked, V.askAt[0] + 92, V.askAt[1] - 92 * qk, Math.max(0.01, qk)); const ak = ramp(t, said - 0.05, 0.45, ease.back) * (1 - ramp(t, why - 0.2, 0.3)); show(answer, ak > 0.01); move(answer, V.askAt[0] + 62, V.askAt[1] - 168 * ak, Math.max(0.01, ak));
      const comes = lerp(-1000, -262, ramp(t, visit + 0.1, 1.5)); const tk = span(t, visit + 1.2, dive + 0.3, 0.3); show(tagUp.helper, tk > 0.01); move(tagUp.helper, comes + 10, -536, Math.max(0.01, tk)); show(tagUp.asker, tk > 0.01); move(tagUp.asker, 122, -536, Math.max(0.01, tk));
      // above: one asks; later another opens the boiler and repairs it
      if (t > down + 1.3) {
        const come = ramp(t, visit + 0.1, 1.5); const nx = comes; const inHouse = t > visit - 0.5; const heat = ramp(t, fixed - 0.1, 0.5); V.family.inner.boiler(heat, t); V.family.inner.chill(1 - heat); V.blanket(1 - ramp(t, fixed + 0.3, 0.5)); V.family.inner.day(inHouse ? 1 : 0); const ok = ramp(t, said, 0.4) * (1 - ramp(t, visit - 0.6, 0.3)); const there = span(t, wide + 0.3, own + 0.4, 0.5); const shows = span(t, own + 0.5, C.start('close') - 0.2, 0.5); const joy = ramp(t, fixed + 0.2, 0.4) * (1 - span(t, C.start('keep') + 0.6, C.start('close') + 0.4, 0.6)); const low = span(t, q0 - 0.3, said - 0.2, 0.4);
        const askX = inHouse ? keys(t, [[own, 120], [own + 1, 150]]) : V.askAt[0]; const step = inHouse && t > own && t < own + 1 ? askX : null; const hello = span(t, visit + 0.2, visit + 1.5, 0.3);
        V.asker(askX, { walk: step, left: mix2(mix2([-20, -250], [-136, -372], ok), [-146, -388 + Math.sin(t * 9) * 20], joy), right: mix2(mix2(mix2(mix2(mix2([30, -250], [130, -330], low), [40, -240], ok), [134, -306], there), [168, -292], shows), [136, -384 + Math.sin(t * 9 + 1) * 24], Math.max(hello, joy)), turn: 0.7 * shows - 0.6 * span(t, visit + 1.6, fixed, 0.4), look: [inHouse ? lerp(lerp(-0.8, 0.9, Math.max(there, shows)), 0, joy) : 0.2, lerp(0.1, 0.9, Math.max(low, 0.5 * shows))], mood: lerp(inHouse ? 0.1 : -0.3, 1, Math.max(ok, joy, shows)), lean: 2 * low, blink: blinkAt(t, 4), bob: Math.sin(t * 2) * 2 - Math.abs(Math.sin(t * 6)) * 16 * joy });
        const work = span(t, visit + 1.7, fixed - 0.15, 0.35); const spin = Math.sin(t * 5); show(V.helper, inHouse); show(V.box, t > visit + 1.55); move(V.box, -128, -90); V.family.inner.works(span(t, visit + 1.5, fixed - 0.1, 0.25), t * 70 + spin * 30);
        if (inHouse) { const done = Math.max(ramp(t, fixed + 0.1, 0.4) * (1 - ramp(t, C.start('keep') + 0.4, 0.5)), ramp(t, C.start('close') + 0.8, 0.5)); move(V.helper, nx, -24); V.helper.pose({ walk: come > 0 && come < 1 ? nx : null, hold: { right: t < visit + 1.55 ? 'tools' : null, left: work > 0.3 ? 'wrench' : null }, left: mix2(mix2([-80, -190], [-150 + spin * 10, -214 + Math.cos(t * 5) * 20], work), [-92, -398 + Math.sin(t * 8) * 18], done), right: mix2(mix2([80, -196], [-60, -208], work), [84, -214], done), turn: come < 1 ? 0.8 : lerp(-0.8 * (1 - done), 0.6, there), look: [come < 1 ? 0.7 : lerp(-0.8 + done, 0.9, there), lerp(0.7 * work, -0.1, done)], mood: 0.4 + 0.6 * done, lean: -9 * work, tilt: -4 * work, blink: blinkAt(t, 7), bob: Math.sin(t * 2.2) * 2 }); }
      }
    },
  };
}

/** The same for a firm, then on the family's own computer, and the name. */
export function ownScene(S, C, V, film) {
  const firm = C.start('firm'); const own = C.start('own'); const comp = C.at('own', 'computer'); const mem = C.at('own', 'memory'); const close = C.start('close'); V.shop.inner.querySelectorAll('text').forEach((n) => n.remove()); // a firm of any kind, seen from far
  const sign = g(el('image', { href: film.logo, x: -130, y: -130, width: 260, height: 260 }), text(film.title, 160, 66, fitted(film.title, 200), P.cream, { 'font-weight': 760, 'letter-spacing': '-0.03em' })); S.over.append(sign);
  return {
    camera: [{ t: firm + 1.2, take: 1.9, x: film.case.shopAt / 2, y: 420, z: 0.35 }, { t: comp + 0.1, take: 2.2, x: 356, y: -322, z: 2.3 }, { t: close + 0.9, take: 2.2, x: 440, y: 622, z: 0.46 }, { t: close + 7, take: 6, x: 430, y: 640, z: 0.475 }], hour: [[firm, 0.8], [close, 1.05]], tint: [[firm, 0.4], [own, 0.3], [close, 0.5]], sounds: [{ kind: 'chime', t: mem }, { kind: 'chime', t: close }],
    update(t) {
      const k = ramp(t, firm + 0.2, 1.1); V.shop.open(k); V.firmRoots.pulse(t > firm ? ((t - firm) * 0.5) % 1 : 0); if (t > firm - 0.3) V.keeper(-60, { left: [-84, -236], right: [146, -386 + Math.sin(t * 8) * 22], mood: 0.9, look: [-0.5, 0], blink: blinkAt(t, 3) });
      V.family.inner.computer(t > firm + 1 ? 1 : 0, ramp(t, mem - 0.6, 1.3), t);
      const s = ramp(t, close - 0.05, 0.8, ease.out); show(sign, s > 0); fade(sign, s); move(sign, 1262, 140 + (1 - s) * 36, 0.68);
    },
  };
}
