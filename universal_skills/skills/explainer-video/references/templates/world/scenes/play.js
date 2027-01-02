// play.js - one chapter told by its data: somebody has a question at home, and below the house the memory answers it.
// Every time in `case.play` is a cue: "sentence", "sentence:end", "sentence:word", each with offsets such as "+0.4" or "-0.2" behind it.
import { P, g, set, rect, circle, line, path, text, at, move, lit, glow, show, fade, ramp, span, keys, lerp, ease, clamp, onCurve, limb } from '../kit.js';
import { bubble, symbol, doubtCoin, terminal, trail, envelope, page } from '../things.js';
import { net, widthOf } from '../net.js';
import { roots } from '../land.js';
import { blinkAt, gazeAt } from '../people.js';
import { DEEP, FLOOR, TALL, ledge } from './below.js';

const mix2 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k)); const EVER = 1e6;
const LOOKS = { calm: 0.3, glad: 0.95, wow: 1, worried: -0.6, cold: -0.7, shrug: 0.2, jolt: -0.5 };

/** "sentence:word#1+0.5" as a second of the film. */
export function cueOf(C, spec) {
  if (typeof spec === 'number') return spec; const [, id, word, nth, off] = /^(\w+)(?::([\w']+)(?:#(\d+))?)?((?:[+-][\d.]+)*)$/.exec(spec) || []; if (!id) throw new Error(`CUE_UNBOUND: "${spec}" is no cue`);
  return (word === 'end' ? C.end(id) : word ? C.at(id, word, Number(nth || 0)) : C.start(id)) + (off || '').split(/(?=[+-])/).reduce((sum, v) => sum + Number(v), 0);
}

/** A board: large lines of a query or an answer. `plain` says a line in everyday words, below it, while it is new. */
function board(o, when) {
  const { size = 46, w = 780 } = o; const talks = o.lines.some((l) => l.plain); const pitch = size * (talks ? 2.2 : 1.45); const h = o.h || 64 + size * 0.5 + o.lines.length * pitch; const top = 64 + size * 1.05;
  const node = terminal({ w, h, size, lines: [['']] }); show(node.lastElementChild, false); const words = Math.round(size * 0.86);
  const rows = o.lines.map((l, i) => {
    const y = top + i * pitch; const code = l.code.trimStart(); const x = 34 + (l.code.length - code.length) * size * 0.602; const bar = rect(14, y - size * 0.92, w - 28, size * 1.24, P.mango, 12); const row = text(code, x, y, size, P.cream, { 'font-family': 'Code, DejaVu Sans Mono, monospace', 'font-weight': 500, style: 'white-space: pre' });
    const plain = l.plain ? text(l.plain, x, y + size * 1.12, words, P.mangoLight, { 'font-weight': 600 }) : null; node.append(bar, row); if (plain) node.append(plain);
    const comes = when(l.at); const lights = (l.lit || [[comes, comes + 0.9]]).map(([a, b, tone]) => [when(a), when(b), P[tone] || P.mango]); const dims = (l.dim || []).map(([a, b]) => [when(a), when(b)]); const reads = Math.max(2, (l.plain || '').split(' ').length / 2.4);
    return (t) => {
      const k = ramp(t, comes - 0.1, 0.25); const dim = 1 - 0.45 * Math.max(0, ...dims.map(([a, b]) => span(t, a, b, 0.3))); show(row, k > 0.01); fade(row, k * dim); const on = lights.map(([a, b, c]) => [span(t, a, b, 0.2), c]).sort((a, b) => b[0] - a[0])[0]; set(bar, { fill: on[1] }); show(bar, on[0] > 0.01); fade(bar, on[0] * 0.42);
      if (plain) { const p = span(t, comes + 0.1, comes + 0.1 + reads, 0.3); show(plain, p > 0.01); fade(plain, p); }
    };
  });
  node.h = h; node.paint = (t) => rows.forEach((r) => r(t)); return node;
}

/** What somebody carries to its place: a page, a letter, or a seed that becomes a sign of the net. */
function token(o) {
  const color = P[o.color] || o.color || P.sky;
  const node = o.kind === 'letter' ? envelope(color) : o.kind === 'page' ? at(page({ w: 230, h: 250, fact: o.fact, icon: o.icon, color, size: 42, seed: 5 }), -115, -125) : g(circle(4, 7, 62, '#02090b', { opacity: 0.4 }), circle(0, 0, 62, lit(color, 0.3, 0.3)), at(symbol(o.icon, P.cream), 0, 0, 0.85));
  const held = g(node); set(held, { 'data-rest': 1 }); return held;
}

export function playScene(S, C, V, film) {
  const plan = film.case.play; const when = (spec) => cueOf(C, spec); const spans = (list) => (list || []).map(([a, b]) => [when(a), b === undefined ? EVER : when(b)]); const down = when(plan.down); const rise = plan.rise ? when(plan.rise) : EVER; const inside = (list, t, edge = 0.3) => Math.max(0, ...list.map(([a, b]) => span(t, a, b, edge)));
  S.world.append(ledge(Boolean(plan.long))); const further = plan.long ? at(roots(11), 1560, 20) : null; if (further) { S.world.append(further); set(further, { 'data-far': 1 }); } const behind = g(at(roots(23), 0, 260, 1.14), rect(-2400, 300, 4800, 1700, '#12292c', 0, { opacity: 0.6 })); V.roots.parentNode.insertBefore(behind, V.roots);
  const nodes = plan.nodes.map((n) => ({ r: 66, ...n, color: P[n.color] || n.color, seen: spans(Array.isArray(n.on) ? n.on : [[n.on, n.off]]) })); const spot = Object.fromEntries([...nodes, ...(plan.holes || [])].map((n) => [n.id, n])); const place = (v) => (Array.isArray(v) ? v : [spot[v].x, spot[v].y]);
  const links = (plan.links || []).map((l) => ({ ...l, id: `${l.a}-${l.b}`, seen: spans(Array.isArray(l.on) ? l.on : [[l.on, l.off]]), quiet: l.hush ? when(l.hush) : EVER })); const web = net({ nodes, links, size: 42 }); S.lights.append(web.lights);
  const gaps = (plan.gaps || []).map((o) => { const [a, b] = [place(o.a), place(o.b)]; const d = Math.hypot(b[0] - a[0], b[1] - a[1]); const u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d]; const n = g(line(`M${a[0] + u[0] * 84} ${a[1] + u[1] * 84}L${b[0] - u[0] * 84} ${b[1] - u[1] * 84}`, P[o.color] || P.cream, 7, { 'stroke-dasharray': '18 20', opacity: 0.7 })); const coin = o.coin === false ? null : doubtCoin(); return { n, coin, mid: mix2(a, b, 0.5), seen: spans([[o.on, o.off]]) }; });
  const holes = (plan.holes || []).map((o) => ({ ...o, n: g(circle(0, 0, 66, 'none', { stroke: P[o.color] || P.pink, 'stroke-width': 7, 'stroke-dasharray': '18 16' }), at(symbol(o.icon, P[o.color] || P.pink), 0, 0, 0.8), o.label ? text(o.label, 0, 128, 42, P.cream, { 'text-anchor': 'middle' }) : null), seen: spans([[o.on, o.off]]) }));
  const boards = (plan.boards || []).map((o) => { const n = board(o, when); const x = o.x ?? 120; const y = o.y ?? 730; const cords = g(...[90, (o.w || 780) - 90].map((dx) => path(limb([x + dx, y - 170, x + dx + 14, y - 110, x + dx - 12, y - 40, x + dx, y + 12], 20, 12), lit('#5d9188', 0.2, 0.4)))); S.world.append(cords); return { n, cords, x, y, seen: spans([[o.on, o.off]]) }; });
  const items = (plan.items || []).map((o) => ({ ...o, n: token(o), from: o.from ? place(o.from) : null, on: when(o.on ?? o.take ?? o.put), take: o.take ? when(o.take) : EVER, put: o.put ? when(o.put) : EVER, to: o.to ? place(o.to) : null, off: o.off ? when(o.off) : EVER, who: o.who || 'asks' }));
  const marks = (plan.lights || []).map((o) => ({ ids: o.ids, seen: spans([[o.on, o.off]]) })); const shine = Object.fromEntries(nodes.map((n) => { const light = glow(0, 0, 300, '#bff5ff', 1); S.lights.append(light); return [n.id, light]; }));
  const rays = (plan.rays || []).map((o) => { const n = trail('#bff5ff', 18); S.lights.append(n); return { n, q: web.link[o.link].q, back: o.back, t: when(o.at) }; }); const darks = spans(plan.dark);
  const tags = (plan.tags || []).map((o) => { const w = widthOf(o.words, o.size || 42) + 60; const tone = P[o.color] || P.mango; const n = g(rect(-w / 2 + 5, -30, w, 74, '#02090b', 37, { opacity: 0.4 }), rect(-w / 2, -37, w, 74, lit(tone, 0.2, 0.1), 37), text(o.words, 0, 14, o.size || 42, o.ink || (tone === P.mango || tone === P.stone ? P.ink : P.cream), { 'text-anchor': 'middle' })); return { n, to: o.to, seen: spans([[o.on, o.off]]) }; });
  // a line of time with a light that runs on it
  const times = (plan.times || []).map((o) => { const knob = g(glow(0, 0, 110, P.mangoLight, 0.9), circle(0, 0, 25, lit(P.mango)), circle(0, 0, 9, P.cream)); const step = o.w / (o.labels.length - 1); const n = g(rect(-16, -12, o.w + 32, 24, '#08262b', 12), line(`M0 0L${o.w} 0`, P.lagoonLight, 7), ...o.labels.flatMap((words, i) => [circle(i * step, 0, 14, P.lagoonLight), text(words, i * step, 66, 42, P.cream, { 'text-anchor': 'middle' })]), knob); return { n, knob, x: o.x, y: o.y, step, seen: spans([[o.on, o.off]]), run: o.run.flatMap(([c, v], i) => (i ? [[when(c), o.run[i - 1][1]], [when(c) + 0.8, v]] : [[when(c), v]])) }; });
  const people = plan.people.map((o) => {
    const who = o.who || 'asks'; const node = who === 'helps' ? V.below.helper : V.below.asker; const beam = glow(0, 0, 620, '#ffe7a8', 0.5); S.lights.append(beam); const walk = []; let x = o.walk[0][1]; let busy = 0;
    o.walk.forEach(([c, to], i) => { const t0 = Math.max(when(c), busy); if (!i) { walk.push([t0, to]); return; } const take = Math.max(0.55, Math.abs(to - x) / 440); walk.push([t0, x], [t0 + take, to]); x = to; busy = t0 + take + 0.02; });
    const tag = o.name ? (() => { const w = widthOf(o.name, 44) + 84; return g(rect(-w / 2 + 4, -32, w, 74, '#02090b', 20, { opacity: 0.4 }), rect(-w / 2, -38, w, 74, lit(P.paper, 0.3, 0.08), 20), at(symbol('person', P.lagoon), -w / 2 + 34, 0, 0.5), text(o.name, 22, 16, 44, P.ink, { 'text-anchor': 'middle' })); })() : null;
    return { who, node, beam, walk, tag, named: spans(o.named || [[o.walk[0][0], undefined]]), seen: spans([[o.on ?? o.walk[0][0], o.off]]), aims: [[0, null], ...(o.aims || []).map(([c, v, hand]) => [when(c), v && place(v), hand])], feel: [[0, 'calm'], ...(o.feel || []).map(([c, v]) => [when(c), v])] };
  });
  const says = (plan.says || []).map((o) => ({ ...o, n: o.doubt ? doubtCoin() : bubble(o.words, { w: o.w || Math.max(...[o.words].flat().map((v) => widthOf(v, o.size || 76))) + 70, size: o.size || 76, tail: o.tail ?? 0.1, color: o.answer ? '#d6f4f1' : P.paper }), seen: spans([[o.on, o.off]]) }));
  const home = { boiler: 0, cold: 1, blanket: true, day: 0, feel: [], x: -130, ...plan.home }; const heat = spans(home.warm ? [[home.warm]] : []); const moods = [[0, home.mood || 'cold'], ...home.feel.map(([c, v]) => [when(c), v])]; const helps = home.helps ? { x: home.helps.x ?? 190, seen: spans([[home.helps.on, home.helps.off]]), feel: [[0, 'calm'], ...(home.helps.feel || []).map(([c, v]) => [when(c), v])] } : null; const computer = home.computer ? when(home.computer) : EVER;
  const props = (home.things || []).map((o) => ({ ...o, n: token(o), t: when(o.on), seen: spans([[o.on, o.off]]) })); // what lies about at home
  S.top.append(...props.map((o) => o.n), web.under, ...gaps.map((o) => o.n), web.over, ...holes.map((o) => o.n), ...gaps.filter((o) => o.coin).map((o) => o.coin), ...times.map((o) => o.n), ...boards.map((o) => o.n), ...items.filter((o) => o.behind).map((o) => o.n), ...people.map((o) => o.node), ...items.filter((o) => !o.behind).map((o) => o.n), ...people.filter((o) => o.tag).map((o) => o.tag), ...tags.map((o) => o.n), ...says.map((o) => o.n));
  const last = (list, t) => { const past = list.filter((v) => v[0] <= t); return [past[past.length - 1] || list[0], past[past.length - 2] || past[0] || list[0]]; };
  const WIDE = { x: -130, y: -400, z: 1.2 }; const camera = [{ t: 0, ...WIDE, ...home.camera }, { t: down + 1.9, take: 2.2, ...DEEP }, ...(plan.camera || []).map(({ at: c, take = 1.4, ...to }) => ({ t: when(c) + take, take, ...DEEP, ...to })), ...(rise < EVER ? [{ t: rise + 1.5, take: 1.7, x: 60, y: -400, z: 1.24, ...home.after }] : [])].sort((a, b) => a.t - b.t);
  /** how a mood holds the arms: shared by the one at home and the one below */
  const arms = (mood, t) => ({ cold: [[20, -238], [-16, -262]], wonder: [[20, -238], [74, -398]], worried: [[-112, -250], [40, -252]], glad: [[-130, -366 + Math.sin(t * 6) * 12], [134, -330]], wave: [[-96, -214], [146, -386 + Math.sin(t * 9) * 22]], phone: [[-130, -350 + Math.sin(t * 3) * 22], [118, -352]], shrug: [[-150, -268], [146, -276]], points: [[-90, -210], [158, -330 + Math.sin(t * 3) * 8]], jolt: [[-116, -250], [134, -372]] }[mood] || [[-84, -196], [84, -200 + Math.sin(t * 1.7) * 6]]);
  const facing = { cold: [-0.7, 0], wonder: [0.3, -0.7], worried: [-0.5, 0.3], phone: [0.6, 0], points: [0.9, -0.1], glad: [0.5, -0.1] };
  const indoors = (place, x, feel, t, o = {}) => { const [now, prev] = last(feel, t); const k = ramp(t, now[0], 0.45); const [a, b] = [arms(prev[1], t), arms(now[1], t)]; const look = mix2(facing[prev[1]] || [0.1, 0], facing[now[1]] || [0.1, 0], k); const mood = lerp(LOOKS[prev[1]] ?? 0.4, LOOKS[now[1]] ?? 0.4, k); const chill = now[1] === 'cold' ? Math.sin(t * 38) * 2 : 0; place(x + chill, { hold: now[1] === 'phone' ? { right: 'phone' } : {}, left: mix2(a[0], b[0], k), right: mix2(a[1], b[1], k), look: [look[0] * (o.flip || 1), look[1]], turn: 0.5 * look[0] * (o.flip || 1), mood, lean: 2 * Math.sin(t * 1.3), blink: blinkAt(t, o.seed || 2), bob: Math.sin(t * 2 + (o.seed || 0)) * 2 }); };
  return {
    camera, hour: [[0, home.hour ?? 1.0], [down, 1.1], [rise < EVER ? rise : down + 1, 1.1]], tint: [[0, 0.45], [down + 1, 0.2], ...(rise < EVER ? [[rise, 0.2], [rise + 1, 0.4]] : [])],
    sounds: [{ kind: 'whoosh', t: down }, ...nodes.flatMap((n) => n.seen.slice(0, 1).filter(([a]) => a > down + 1).map(([a]) => ({ kind: 'chime', t: a }))), ...darks.map(([a]) => ({ kind: 'thud', t: a }))],
    update(t, cam) {
      const deep = t > down && t < rise + 1.3; const live = t > down - 0.3 && t < rise + 1.4; V.family.open(1); show(behind, live); V.roots.pulse(live ? ((t - down) * 0.35) % 1 : 0); if (further) { const near = clamp((cam.x - 250) / 400); show(further, near > 0.01 && live); fade(further, near); further.pulse((t * 0.35) % 1); }
      const warm = inside(heat, t, 0.5); V.family.inner.boiler(Math.max(warm, home.boiler), t); V.family.inner.chill(home.cold * (1 - warm)); V.family.inner.day(home.day); V.blanket(home.blanket && home.cold ? 1 - warm : 0); if (computer < EVER) V.family.inner.computer(ramp(t, computer, 0.4), ramp(t, computer + 0.3, 1.5), t); indoors(V.asker, home.x, moods, t);
      if (V.helper) { const there = helps ? inside(helps.seen, t, 0.01) > 0.5 : false; show(V.helper, there); if (there) indoors((x, pose) => { move(V.helper, x, -24); V.helper.pose(pose); }, helps.x, helps.feel, t, { flip: -1, seed: 6 }); }
      const dark = inside(darks, t, 0.25); const bright = 1 - 0.94 * dark; [web.over, web.under, web.lights].forEach((n) => fade(n, bright));
      const grown = Object.fromEntries(nodes.map((n) => [n.id, live ? inside(n.seen, t, 0.45) : 0])); nodes.forEach((n) => web.node[n.id].grow(grown[n.id], t));
      links.forEach((l) => { const k = live ? Math.max(0, ...l.seen.map(([a, b]) => ramp(t, a, 0.6) * (1 - ramp(t, b, 0.35)))) : 0; web.link[l.id].hush(ramp(t, l.quiet, 0.35)); web.link[l.id].grow(Math.min(k, grown[l.a] > 0.05 && grown[l.b] > 0.05 ? 1 : 0), t); });
      gaps.forEach((o) => { const k = live ? inside(o.seen, t, 0.35) * bright : 0; show(o.n, k > 0.01); fade(o.n, k * 0.85); if (o.coin) { show(o.coin, k > 0.01); move(o.coin, o.mid[0], o.mid[1] + Math.sin(t * 2.4) * 7, Math.max(0.01, 1.25 * k)); } });
      holes.forEach((o) => { const k = live ? inside(o.seen, t, 0.35) : 0; show(o.n, k > 0.01); move(o.n, o.x, o.y, Math.max(0.01, k), Math.sin(t * 2) * 2); });
      boards.forEach((o) => { const k = live ? inside(o.seen, t, 0.4) : 0; show(o.n, k > 0.01); show(o.cords, k > 0.01); fade(o.cords, k); move(o.n, o.x, o.y - 380 * (1 - k) ** 2, 1, Math.sin(t * 1.1) * 0.35); fade(o.n, clamp(k * 2)); o.n.paint(t); });
      tags.forEach((o) => { const k = live ? inside(o.seen, t, 0.3) : 0; const [x, y] = place(o.to); show(o.n, k > 0.01); move(o.n, x, y, Math.max(0.01, k)); });
      times.forEach((o) => { const k = live ? inside(o.seen, t, 0.4) : 0; show(o.n, k > 0.01); fade(o.n, k); move(o.n, o.x, o.y); move(o.knob, keys(t, o.run) * o.step, 0, 1 + Math.sin(t * 4) * 0.05); });
      nodes.forEach((n) => { const k = inside(marks.filter((m) => m.ids.includes(n.id)).flatMap((m) => m.seen), t, 0.25) * grown[n.id] * bright; fade(shine[n.id], k * 0.85); move(shine[n.id], n.x, n.y, 1 + Math.sin(t * 4 + n.x) * 0.06); });
      rays.forEach((o) => { const k = ease.io(clamp((t - o.t) / 0.8)); o.n.follow((u) => onCurve(o.q, o.back ? 1 - clamp(u) : clamp(u)), k); show(o.n, k > 0 && k < 1); });
      const hands = {};
      people.forEach((o) => {
        const there = deep && inside(o.seen, t, 0.01) > 0.5; show(o.node, there); show(o.beam, there); const x = keys(t, o.walk); if (o.tag) { const k = there ? inside(o.named, t, 0.3) : 0; show(o.tag, k > 0.01); move(o.tag, x + 212, FLOOR - 430, Math.max(0.01, k)); } hands[o.who] = null; if (!there) return;
        const step = keys(t + 0.05, o.walk) - keys(t - 0.05, o.walk); const going = Math.abs(step) > 1.5; const dir = Math.sign(step); const mine = items.filter((i) => i.who === o.who); const grip = mine.some((i) => t > i.take && t < i.put + 0.1);
        const reach = Math.max(0, ...mine.map((i) => span(t, i.put - 0.45, i.put + 0.3, 0.3))); const puts = mine.find((i) => t > i.put - 0.45 && t < i.put + 0.35); const lifts = Math.max(0, ...mine.filter((i) => i.take < EVER).map((i) => span(t, i.take - 0.35, i.take + 0.1, 0.25)));
        const [now, prev] = last(o.aims, t); const rest = [x + (dir || -1) * 300, FLOOR - 340]; const aim = mix2(prev[1] || rest, now[1] || rest, ramp(t, now[0], 0.35)); const eye = going ? [dir, 0.1] : gazeAt(x, FLOOR - 390 * TALL, aim); const side = aim[0] < x ? -1 : 1; const far = Math.hypot(aim[0] - x - side * 46, aim[1] - FLOOR + 304) || 1; const toward = [side * 46 + ((aim[0] - x - side * 46) / far) * 158, -304 + ((aim[1] - FLOOR + 304) / far) * 158];
        const points = now[1] && !going ? ramp(t, now[0], 0.3) : 0; const lamp = now[2] === 'lamp'; const [feel, was] = last(o.feel, t); const fk = ramp(t, feel[0], 0.35); const is = (name) => (feel[1] === name ? fk : was[1] === name ? 1 - fk : 0); const wow = Math.max(is('wow'), is('glad') * 0.6); const jolt = is('jolt'); const shrug = is('shrug');
        let left = [-92, -214]; let right = [98, -262 + Math.sin(t * 1.7) * 6]; if (lamp) right = mix2(right, [clamp(toward[0], 60, 196), toward[1]], points); else if (side < 0) left = mix2(left, toward, points); else right = mix2(right, [Math.min(toward[0], 196), toward[1]], points);
        left = mix2(left, [-104, -262], grip ? 1 : 0); left = mix2(left, [-112, -330], lifts); if (puts) { const p = gazeAt(x - 46, FLOOR - 304 * TALL, puts.to); left = mix2(left, [-46 + p[0] * 160, -304 + p[1] * 160], reach); }
        left = mix2(left, [-150, -268], shrug); right = mix2(right, [146, -276], shrug); left = mix2(left, [-142, -398 + Math.sin(t * 8) * 16], wow * (grip ? 0 : 1)); left = mix2(left, [-116, -240], jolt); right = mix2(right, [134, -392], jolt);
        const mood = lerp(LOOKS[was[1]] ?? 0.3, LOOKS[feel[1]] ?? 0.3, fk); move(o.node, x, FLOOR, TALL);
        o.node.pose({ walk: going ? x : null, hold: { right: 'lamp' }, left, right, handL: grip ? 'grip' : points > 0.5 && !lamp && side < 0 && toward[1] > -400 ? 'point' : 'open', turn: going ? 0.8 * dir : clamp(eye[0], -0.6, 0.6), look: eye, mood, tilt: -3 * eye[0] + 6 * shrug, lean: going ? 3 * dir : 0, blink: blinkAt(t, o.who === 'helps' ? 6 : 9), bob: Math.sin(t * 2) * 2 - 8 * shrug - Math.abs(Math.sin(t * 6)) * 9 * wow * (grip ? 0 : 1) });
        const glowAt = lamp && points > 0 ? mix2([x + 90, FLOOR - 250], aim, points * 0.8) : [x + 90, FLOOR - 250]; move(o.beam, ...glowAt, 1 + Math.sin(t * 5) * 0.03); hands[o.who] = [x + o.node.handL[0] * TALL, FLOOR + o.node.handL[1] * TALL];
      });
      props.forEach((o) => { const k = inside(o.seen, t, 0.2); show(o.n, k > 0.01); fade(o.n, k); move(o.n, o.x, lerp(o.y - 420, o.y, ramp(t, o.t, 0.6, ease.in)), o.scale || 0.5, o.turn || 0); });
      items.forEach((o) => {
        const gone = Math.max(ramp(t, o.off, 0.3), o.becomes ? ramp(t, o.put + 0.5, 0.25) : 0); const born = ramp(t, o.on - 0.05, 0.35, ease.back); const seen = live && born > 0.01 && gone < 1; show(o.n, seen); if (!seen) return; const hand = hands[o.who] ? [hands[o.who][0] - 12, hands[o.who][1] - 40] : o.from || o.to; let pos = o.from || hand; if (o.take < EVER) pos = mix2(pos, hand, ramp(t, o.take - 0.1, 0.25)); if (o.fall) pos = [pos[0], lerp(pos[1] - 520, pos[1], ramp(t, o.on, 0.9, ease.in))];
        if (o.to) pos = mix2(pos, o.to, ramp(t, o.put - 0.05, 0.5)); const size = (o.scale || 0.8) * born * (1 - gone) + 0.01; move(o.n, pos[0], pos[1], size, Math.sin(t * 1.6) * 3);
      });
      says.forEach((o) => { const k = inside(o.seen, t, 0.35); show(o.n, k > 0.01); const who = people.find((p) => p.who === (o.who || 'asks')); const [x, y] = Array.isArray(o.at) ? o.at : o.at === 'below' ? [keys(t, who.walk) + 74, FLOOR - 560 * TALL] : [home.x + 70, -560]; if (o.doubt) move(o.n, x, y + Math.sin(t * 2) * 6, Math.max(0.01, k)); else move(o.n, x, y - 20 * k - (o.at === 'below' ? 0 : 60), Math.max(0.01, k * 0.95)); });
    },
  };
}
