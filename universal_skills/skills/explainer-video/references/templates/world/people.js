// people.js - people and the agent. One rig each, posed by numbers.
// What a figure carries is a child of its hand: give(slot, name, thing), then pose({ hold: { slot: name } }).
// The gates read `data-pose`, `data-face` and `data-thing`, see film_gates.py.
import { P, g, el, set, path, line, rect, circle, ellipse, move, lit, ball, dark, pale, shadow, show, clamp, lerp, leafPath, at } from './kit.js';

/**
 * Where the elbow goes: beside the middle of the line from shoulder to hand, on the side of `out`.
 * It slides through the straight arm when the hand points along `out`, so it never jumps and never turns inwards.
 */
function elbowAt(s, h, out, reach, most) {
  const d = Math.hypot(h[0] - s[0], h[1] - s[1]) || 1; const n = [-(h[1] - s[1]) / d, (h[0] - s[0]) / d];
  const side = clamp((n[0] * out[0] + n[1] * out[1]) * 2.2, -1, 1); const b = side * Math.min(Math.sqrt(Math.max(0, reach * reach - d * d)) / 2, d * most);
  return [(s[0] + h[0]) / 2 + n[0] * b, (s[1] + h[1]) / 2 + n[1] * b];
}
/** One line from `s` by a round elbow to `h`; `upTo` 0..1 ends it on the forearm. Stroked with one width it cannot tear. */
function armLine(s, e, h, upTo = 1) {
  const near = (p, k) => `${lerp(e[0], p[0], k).toFixed(1)} ${lerp(e[1], p[1], k).toFixed(1)}`; const soft = Math.min(0.62, upTo);
  return `M${s[0].toFixed(1)} ${s[1].toFixed(1)}L${near(s, 0.62)}Q${e[0].toFixed(1)} ${e[1].toFixed(1)} ${near(h, soft)}L${near(h, upTo)}`;
}
const at2 = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];
const limbLine = (color, width, cap = 'round') => line('', color, width, { 'stroke-linecap': cap, 'stroke-linejoin': 'round' });
/** A hand with a thumb. It points along +x from the wrist. Shapes: open, grip, point. What it holds lies under the fingers. */
function makeHand(skin) {
  const edge = dark(skin, 0.28); const more = { stroke: edge, 'stroke-width': 1.6, 'stroke-linejoin': 'round' };
  const shapes = {
    open: [g(path('M1 -8C2 -20 10 -27 16 -25C21 -22 18 -16 14 -12L8 -5Z', skin, more), path('M-9 -11C2 -14 11 -14 18 -11L31 -9C36 -8 36 -3 33 -2C37 -1 38 4 34 5C36 8 33 12 29 11L17 12C8 15 -2 13 -9 11Z', skin, more), line('M20 -3L32 -2M19 4L33 5', edge, 1.8)), null],
    grip: [path('M-9 -11C4 -15 19 -14 23 -8C26 -2 26 6 22 11C14 15 0 14 -9 11Z', skin, more), g(path('M2 -9C4 -20 14 -25 21 -21C25 -17 20 -13 15 -10L9 -4Z', skin, more), ...[-7, 1, 9].map((y) => rect(10, y - 4.5, 19, 9, skin, 4.5, more)))],
    point: [g(path('M1 -8C3 -19 12 -23 17 -20C20 -16 16 -13 12 -10Z', skin, more), path('M12 -11L39 -10C45 -9 45 -2 39 -2L14 0Z', skin, more), path('M-9 -11C4 -15 17 -13 20 -7C24 -2 24 7 20 11C12 15 0 14 -9 11Z', skin, more), line('M12 0L21 0M12 6L21 6', edge, 1.8)), null],
  };
  const under = g(...Object.values(shapes).map((s) => s[0])); const over = g(shapes.grip[1]); const slot = g(); const node = g(under, slot, over);
  node.palm = slot; node.shape = (name) => { Object.entries(shapes).forEach(([k, s]) => { show(s[0], k === name); if (s[1]) show(s[1], k === name); }); };
  node.shape('open'); return node;
}
/** The things a figure can carry. Only what the pose names is visible, and it is always in the hand. */
function holder(node, slots) {
  const things = {};
  node.give = (slot, name, thing, scale = 1, turn = 0, x = 0, y = 0) => { const wrap = at(g(thing), x, y, scale, turn); set(wrap, { 'data-thing': name, 'data-held': 1 }); things[`${slot}/${name}`] = wrap; slots[slot].append(wrap); show(wrap, false); return thing; };
  return (hold = {}) => Object.entries(things).forEach(([key, wrap]) => { const [slot, name] = key.split('/'); show(wrap, [hold[slot]].flat().includes(name)); });
}
const round = (list) => list.map((v) => Math.round(v)).join(',');

const HAIR = {
  bun: {
    back: 'M-52 -8C-58 -62 -22 -76 4 -74C40 -72 60 -46 54 -2C52 16 44 26 36 30L-38 28C-48 20 -50 8 -52 -8Z',
    front: 'M-50 -4C-52 -52 -18 -66 6 -64C36 -62 54 -40 51 -4C44 -22 30 -34 10 -40C-8 -22 -34 -20 -50 -4Z',
    extra: () => circle(20, -82, 25, null),
  },
  crop: {
    back: 'M-50 -4C-56 -56 -22 -70 2 -70C38 -70 56 -44 51 0Z',
    front: 'M-50 -2C-56 -54 -20 -72 8 -70C40 -66 56 -40 50 2C48 -16 42 -28 32 -34C8 -28 -20 -30 -36 -36C-44 -26 -48 -14 -50 -2Z',
  },
  long: {
    back: 'M-54 -6C-62 -62 -24 -78 2 -76C42 -74 62 -46 56 -2C56 30 64 62 56 92C30 104 -34 104 -56 90C-62 60 -50 30 -54 -6Z',
    front: 'M-51 2C-54 -50 -18 -68 6 -66C36 -64 54 -40 52 2C46 -20 30 -36 -4 -42C-18 -26 -40 -18 -51 2Z',
    // Hair that is longer than the face hangs behind the neck. Only these two locks lie on the shirt, so the throat stays free.
    locks: 'M-53 -20C-64 20 -66 62 -60 94C-54 102 -42 100 -37 92C-35 66 -38 44 -43 22Z M53 -20C64 20 68 62 62 94C56 102 46 100 41 92C38 66 41 44 45 20Z',
  },
  curly: {
    back: 'M-50 10C-74 0 -72 -30 -56 -38C-60 -62 -36 -78 -18 -72C-6 -90 28 -86 34 -70C58 -70 68 -44 58 -30C74 -14 66 10 50 14Z',
    front: 'M-50 0C-60 -18 -52 -36 -38 -38C-32 -56 -8 -60 2 -50C16 -62 40 -54 42 -38C56 -32 58 -12 50 0C46 -16 36 -24 24 -24C10 -14 -10 -14 -20 -24C-34 -26 -44 -14 -50 0Z',
  },
};

export function person(look = {}) {
  const o = { skin: '#c98a5e', hair: 'bun', hairColor: '#3a2320', top: P.mango, apron: null, legs: '#2f4d50', ...look };
  const skinShade = dark(o.skin, 0.2);
  const torso = path('M-60 -326C-44 -346 44 -346 60 -326C70 -290 62 -240 61 -190Q60 -172 42 -172L-42 -172Q-60 -172 -61 -190C-62 -240 -70 -290 -60 -326Z', lit(o.top));
  const legL = g(rect(-50, -190, 46, 182, lit(o.legs), 18), path('M-56 0C-58 -20 -44 -26 -26 -24C-8 -20 -2 -14 -2 0Z', '#3a2a26'));
  const legR = g(rect(6, -190, 46, 182, lit(dark(o.legs, 0.12)), 18), path('M4 0C2 -20 16 -26 32 -24C52 -20 60 -14 60 0Z', '#33241f'));
  const legs = g(legR, legL);
  const apron = o.apron ? g(
    path('M-36 -300L36 -300L46 -212L52 -110C30 -100 -30 -100 -52 -110L-46 -212Z', lit(o.apron)),
    line('M-36 -300C-34 -322 -28 -336 -22 -342M36 -300C34 -322 28 -336 22 -342', dark(o.apron, 0.15), 8),
    path('M-24 -196L24 -196L22 -158C10 -150 -10 -150 -22 -158Z', dark(o.apron, 0.2)),
    line('M-24 -196L24 -196', pale(o.apron, 0.35), 4)) : null;
  const hair = HAIR[o.hair];
  const bun = hair.extra ? set(hair.extra(), { fill: lit(o.hairColor) }) : null;
  const eyes = [-17, 21].map((x) => ellipse(x, -4, 5.2, 7, '#1c1512'));
  const glints = [-15.4, 22.6].map((x) => circle(x, -6.8, 1.9, '#fff'));
  const lids = [-17, 21].map((x) => line(`M${x - 7} -3Q${x} 3 ${x + 7} -3`, '#1c1512', 3.4));
  const brows = [line('', o.hairColor, 5), line('', o.hairColor, 5)];
  const mouth = line('', '#7c2f2a', 4.6);
  const blush = [ellipse(-28, 14, 9, 6, '#e4574d', { opacity: 0.22 }), ellipse(33, 14, 8, 6, '#e4574d', { opacity: 0.22 })];
  const face = g(...eyes, ...glints, ...lids, ...brows, line('M4 2C10 10 8 15 1 15', skinShade, 3.6), mouth, ...blush);
  const ear = ellipse(-46, 2, 10, 13, skinShade); const front = path(hair.front, lit(o.hairColor, 0.16));
  const back = path(hair.back, lit(dark(o.hairColor, hair.locks ? 0.28 : 0.15)), { 'data-hair': 1 }); const behind = hair.locks ? g(back) : null;
  const head = g(behind ? ear : null, behind ? path(hair.locks, lit(dark(o.hairColor, 0.1)), { 'data-hair': 1 }) : back, bun,
    behind ? null : ear,
    path('M-46 -18C-46 -54 -24 -62 2 -62C32 -62 48 -46 48 -12C48 24 30 46 4 46C-26 46 -46 20 -46 -18Z', lit(o.skin, 0.2, 0.2), { 'data-face': 1 }),
    face, front,
    o.glasses ? g(circle(-17, -3, 15, 'none', { stroke: o.glasses, 'stroke-width': 4 }), circle(21, -3, 15, 'none', { stroke: o.glasses, 'stroke-width': 4 }), line('M-2 -5L6 -5', o.glasses, 4)) : null);
  const arm = (shade) => {
    const cloth = dark(o.top, shade); const skin = dark(o.skin, shade * 0.45);
    // Edges first, then the fills: sleeve, forearm and wrist read as one limb. The rim starts past the shoulder, so the sleeve grows out of the shirt. The hand and what it holds lie on top.
    const rim = limbLine(dark(cloth, 0.26), 41, 'butt'); const sleeve = limbLine(cloth, 37.6); const under = limbLine(dark(skin, 0.28), 27.2, 'butt'); const lower = limbLine(skin, 24, 'butt');
    const cuff = limbLine(dark(cloth, 0.16), 41, 'butt'); const wrist = limbLine(skin, 21, 'butt'); const fold = limbLine(dark(cloth, 0.18), 3); const hand = makeHand(skin);
    return { node: g(under, lower, rim, sleeve, fold, cuff, hand, wrist), rim, wrist, sleeve, under, lower, cuff, fold, hand };
  };
  const armL = arm(0.02); const armR = arm(0.1); [armL, armR].forEach((a) => set(a.node, { 'data-limb': 1 }));
  // headphones, and the legs of somebody who sits and is seen from the front: the knees come forward and hide the thighs
  const phones = g(path('M-52 -2C-60 -92 62 -92 54 -2', 'none', { stroke: '#22333a', 'stroke-width': 11, 'stroke-linecap': 'round' }), rect(-66, -24, 26, 50, lit(P.berry), 12), rect(42, -24, 26, 50, lit(P.berry), 12)); head.append(phones); show(phones, false);
  const seated = g(...[[-58, 0], [6, 0.1]].map(([x, d]) => g(rect(x + 4, -84, 44, 78, lit(dark(o.legs, d + 0.16)), 14), path(`M${x - 4} 0C${x - 4} -20 ${x + 10} -26 ${x + 26} -25C${x + 44} -22 ${x + 52} -14 ${x + 52} 0Z`, '#3a2a26'), rect(x, -134, 52, 78, lit(pale(o.legs, 0.1 - d)), 24)))); show(seated, false);
  const neck = path('M-18 -366L18 -366L22 -330C10 -318 -10 -318 -22 -330Z', skinShade);
  const upper = g(behind, neck, torso, apron, head, armR.node, armL.node);
  const ground = shadow(0, 0, 96);
  const node = g(ground, legs, upper, seated); node.cover = (thing) => upper.append(thing); // a shawl or blanket over the shoulders
  const carry = holder(node, { left: armL.hand.palm, right: armR.hand.palm });
  const place = (a, sx, want, shape, side) => {
    const s = [sx, -304]; const far = Math.hypot(want[0] - s[0], want[1] - s[1]); const k = Math.min(1, 168 / (far || 1)); const h = [lerp(s[0], want[0], k), lerp(s[1], want[1], k)];
    const e = elbowAt(s, h, [-side * 0.78, 0.62], 174, lerp(lerp(0.4, 0.17, clamp((h[1] + 246) / 60)), 0.62, clamp((s[1] - h[1]) / 70))); const turn = (Math.atan2(h[1] - e[1], h[0] - e[0]) * 180) / Math.PI; const ux = Math.cos((turn * Math.PI) / 180); const uy = Math.sin((turn * Math.PI) / 180);
    const wrist = [h[0] - ux * 5, h[1] - uy * 5]; set(a.sleeve, { d: armLine(s, e, h, 0.3) }); set(a.rim, { d: armLine(at2(s, e, 0.42), e, h, 0.3) }); set(a.wrist, { d: `M${(h[0] - ux * 16).toFixed(1)} ${(h[1] - uy * 16).toFixed(1)}L${(h[0] - ux * 3).toFixed(1)} ${(h[1] - uy * 3).toFixed(1)}` }); set(a.under, { d: armLine(s, e, wrist, 1) }); set(a.lower, { d: armLine(s, e, wrist, 1) });
    const c = [lerp(e[0], h[0], 0.44), lerp(e[1], h[1], 0.44)]; set(a.cuff, { d: `M${(c[0] - ux * 5).toFixed(1)} ${(c[1] - uy * 5).toFixed(1)}L${(c[0] + ux * 5).toFixed(1)} ${(c[1] + uy * 5).toFixed(1)}` });
    const i = [e[0] - (e[0] - (s[0] + h[0]) / 2) * 0.35, e[1] - (e[1] - (s[1] + h[1]) / 2) * 0.35]; set(a.fold, { d: `M${i[0].toFixed(1)} ${i[1].toFixed(1)}l${((e[0] - i[0]) * 0.8).toFixed(1)} ${((e[1] - i[1]) * 0.8).toFixed(1)}` });
    // The thumb is on the side of the face: above when the hand points sideways.
    const flip = side * ux >= 0 ? 1 : -1; a.hand.shape(shape); show(a.wrist, shape !== 'grip'); set(a.hand, { transform: `translate(${h[0].toFixed(1)} ${h[1].toFixed(1)}) rotate(${turn.toFixed(1)}) scale(1 ${side * flip >= 0 ? 1 : -1})` });
    // The wrist keeps a thing nearly upright; the rest of the turn goes with the hand.
    const up = side * flip >= 0 ? 1 : -1; set(a.hand.palm, { transform: `translate(15 0) scale(1 ${up}) rotate(${(-turn + clamp(turn + 90, -60, 60) * 0.3).toFixed(1)})` });
    return [h[0] + ux * 15, h[1] + uy * 15];
  };
  /** sit 0..1, seen from the front; wear: headphones; walk: distance walked in units, the legs follow it; mood -1 worried .. 1 glad; look [-1..1,-1..1]; turn -1..1 turns head and chest; blink 0..1; hold { left, right } */
  node.pose = (s = {}) => {
    const { walk = null, mood = 0.3, look: eye = [0, 0], tilt = 0, lean = 0, blink = 0, left = [-78, -170], right = [78, -170], bob = 0, legsOn = true, sit = 0, wear = false, turn = 0, hold = {}, handL = hold.left ? 'grip' : 'open', handR = hold.right ? 'grip' : 'open' } = s;
    show(legs, legsOn && sit < 0.5); show(ground, legsOn && sit < 0.5); show(seated, sit >= 0.5); show(phones, wear);
    const stride = walk === null ? 0 : Math.sin((walk / 104) * Math.PI); [[legL, 1, -27], [legR, -1, 29]].forEach(([leg, k, x]) => set(leg, { transform: `rotate(${(-stride * k * 16).toFixed(2)} ${x} -186)` }));
    move(upper, 0, bob + Math.abs(stride) * 5 + sit * 68, 1, lean);
    move(torso, turn * 5, 0, 1 - Math.abs(turn) * 0.07, 0, 1); if (apron) move(apron, turn * 13, 0, 1 - Math.abs(turn) * 0.12, 0, 1);
    [head, behind].forEach((part) => part && move(part, eye[0] * 5 + turn * 13, -388 + eye[1] * 3, 1, tilt)); move(front, turn * 1.5, 0); move(ear, turn * -7, 0);
    move(face, eye[0] * 6 + turn * 9, eye[1] * 7); show(blush[1], turn < 0.4); show(blush[0], turn > -0.4);
    eyes.forEach((e) => show(e, blink < 0.5)); glints.forEach((e) => show(e, blink < 0.5)); lids.forEach((e) => show(e, blink >= 0.5));
    const worry = clamp(-mood); const lift = clamp(mood) * 3;
    set(brows[0], { d: `M-28 ${-20 + worry * 3 - lift}Q-18 ${-26 - lift} -8 ${-21 - worry * 7 - lift}` });
    set(brows[1], { d: `M12 ${-21 - worry * 7 - lift}Q22 ${-26 - lift} 32 ${-20 + worry * 3 - lift}` });
    set(mouth, { d: `M-11 ${27 - mood * 2}Q3 ${28 + mood * 11} 17 ${27 - mood * 2}` });
    carry(hold); node.handL = place(armL, -46 + turn * 8, left, handL, 1); node.handR = place(armR, 46 + turn * 8, right, handR, -1);
    set(node, { 'data-rig': 'person', 'data-pose': round([...left, ...right, lean * 4, tilt * 2, eye[0] * 18, eye[1] * 18, mood * 24, turn * 45, walk ? walk % 400 : 0, sit * 60]) });
  };
  node.front = upper; node.armL = armL.node;
  node.pose();
  return node;
}

/** The agent: a small courier grown from the tree. About 250 units tall. */
export function agent(color = P.lagoon) {
  const legL = line('', dark(color, 0.35), 17); const legR = line('', dark(color, 0.5), 17);
  const body = path('M-66 -112C-66 -172 -40 -206 0 -206C40 -206 66 -172 66 -112C66 -62 48 -40 0 -40C-48 -40 -66 -62 -66 -112Z', ball(color));
  const face = path('M-46 -138C-46 -170 -26 -182 4 -182C36 -182 52 -168 52 -138C52 -110 36 -100 4 -100C-28 -100 -46 -110 -46 -138Z', lit(P.cream, 0.3, 0.1), { 'data-face': 1 });
  const eyes = [ellipse(-14, -142, 7.5, 10, P.ink), ellipse(24, -142, 7.5, 10, P.ink)];
  const glints = [circle(-11.5, -146, 2.8, '#fff'), circle(26.5, -146, 2.8, '#fff')];
  const arcs = [line('M-23 -139Q-14 -151 -5 -139', P.ink, 4.6), line('M15 -139Q24 -151 33 -139', P.ink, 4.6)];
  const brows = [line('', dark(P.cream, 0.55), 4), line('', dark(P.cream, 0.55), 4)];
  const smile = path('', P.ink, { stroke: P.ink, 'stroke-width': 4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }); const cheeks = g(ellipse(-29, -126, 8, 5, '#e4574d', { opacity: 0.35 }), ellipse(39, -126, 8, 5, '#e4574d', { opacity: 0.35 }));
  const look = g(cheeks, ...eyes, ...glints, ...arcs, ...brows, smile);
  const sprouts = [at(path(leafPath(58, 18), lit(P.leafLight)), 0, 0, 1, -38), at(path(leafPath(50, 16), lit(P.leaf)), 0, 0, 1, -128)]; const leaves = g(...sprouts, line('M0 12L0 -4', dark(P.leaf, 0.2), 7));
  const wing = (k) => g(at(path(leafPath(150, 34), lit(P.leafLight, 0.3, 0.3)), 0, 0, 1, -24 * k), at(path(leafPath(112, 26), lit(P.leaf, 0.3, 0.3)), 0, 8, 1, 14 * k)); const wings = [wing(-1), wing(1)];
  const strap = line('M-56 -150C-20 -96 20 -78 60 -84', P.mango, 11);
  const bag = at(g(rect(-28, -4, 58, 46, lit(P.mango), 11), path('M-28 4C-28 -6 30 -6 30 4L26 20C12 28 -12 28 -24 20Z', lit(dark(P.mango, 0.12))), circle(1, 20, 5, P.cream)), 52, -92);
  const limbOf = (shade) => { const c = dark(color, shade); const edge = { stroke: dark(c, 0.3), 'stroke-width': 1.8, 'stroke-linejoin': 'round' }; const skin = pale(color, 0.3); const rim = limbLine(dark(c, 0.3), 24, 'butt'); const arm = limbLine(c, 21); const slot = g();
    const hand = g(path('M-7 -10C3 -15 18 -13 21 -3C22 8 13 13 0 12C-8 11 -10 -6 -7 -10Z', skin, edge), path('M1 -9C2 -19 10 -23 14 -19C17 -15 12 -11 8 -7Z', skin, edge)); return { node: set(g(rim, arm, slot, hand), { 'data-limb': 1 }), rim, arm, hand, slot }; };
  const armL = limbOf(0.06); const armR = limbOf(0.16); const front = g(); const back = g(...wings);
  const all = g(back, body, strap, face, look, at(leaves, 0, -204), bag, front, armR.node, armL.node); const ground = shadow(0, 0, 82); const node = g(ground, legL, legR, all);
  const carry = holder(node, { front, left: armL.slot, right: armR.slot }); const sizes = {};
  /** give('front', ...) is carried with both hands; `half` is half its drawn width, `low` how far below its middle the hands are. */
  const give = node.give; node.give = (slot, name, thing, scale = 1, turn = 0, x = 0, y = 0, half = 50, low = 12) => { sizes[name] = [half, low]; return give(slot, name, thing, scale, turn, x, y); };
  /**
   * walk: distance walked in units; the feet follow it, so they never slide. mood -1 sad .. 1 glad, awe 0..1 opens eyes and mouth,
   * joy closes the eyes in a laugh, sit 0..1, wings 0..1 with `beat` for the flap, hold { front, left, right }, lift [x, y, turn, scale] of what is held in front.
   */
  node.pose = (s = {}) => {
    const { walk = null, blink = 0, gaze = [0, 0], lean = 0, bob = 0, facing = 1, mood = 0.5, awe = 0, joy = false, sit = 0, wings: fly = 0, beat = 0, hold = {}, lift = [0, -62, 0], legs = 0 } = s; let { left = [-76, -66], right = [80, -68] } = s;
    // A raised hand stays outside the face, whatever a scene asks for.
    if (!hold.front) { const beside = (h, k) => (h[1] < -84 && h[1] > -214 ? [k * Math.max(84, k * h[0]), h[1]] : h); left = beside(left, -1); right = beside(right, 1); }
    const phase = walk === null ? 0 : (walk / 62) * Math.PI;
    const swing = walk === null ? 0 : Math.sin(phase);
    const hop = (walk === null ? bob : -Math.abs(Math.cos(phase)) * 9) + sit * 34;
    const foot = (x, k) => sit > 0.05 ? `M${x} ${-50 + hop}Q${x + k * 8} ${lerp(-26, -34, sit)} ${x + k * 30 * sit} ${-10 + sit * 2}l10 ${-10 * sit}` : `M${x} ${-50 + hop}Q${x + k * 8 - fly * 14} ${-28 + hop * 0.5} ${x + swing * k * 26 - fly * 30 - legs * k * 12} ${-8 + fly * (hop + 10) - Math.max(0, -Math.cos(phase) * k) * (walk === null ? 0 : 1) * 10}l12 2`;
    set(legL, { d: foot(-22, sit > 0.05 ? -1 : 1) }); set(legR, { d: foot(20, sit > 0.05 ? 1 : -1) }); show(ground, fly < 0.5);
    move(all, 0, hop, 1, lean + swing * 1.6); move(look, gaze[0] * 10, gaze[1] * 8);
    const droop = clamp(-mood) * 26 - clamp(mood - 0.6) * 12 - awe * 12; move(leaves, 0, -204, 1, swing * 7 - lean); move(sprouts[0], 0, 0, 1, -38 + droop); move(sprouts[1], 0, 0, 1, -128 - droop);
    wings.forEach((w, i) => { const k = i ? 1 : -1; show(w, fly > 0.02); move(w, k * 34, -138, Math.max(0.01, fly), i ? -18 + Math.sin(beat) * 26 : 198 - Math.sin(beat) * 26); });
    eyes.forEach((e) => { show(e, !joy); set(e, { ry: (10 + awe * 3) * (1 - blink * 0.9), rx: 7.5 + awe * 1.5 }); }); glints.forEach((e) => show(e, blink < 0.4 && !joy)); arcs.forEach((e) => show(e, Boolean(joy))); show(cheeks, mood > 0.7 || Boolean(joy));
    const sad = clamp(-mood); brows.forEach((e, i) => { show(e, sad > 0.15 || awe > 0.3); const k = i ? 1 : -1; const x = i ? 24 : -14; set(e, { d: `M${x - 9 * k} ${-158 - awe * 8 - sad * 6}Q${x} ${-163 - awe * 9} ${x + 9 * k} ${-159 - awe * 8 + sad * 3}` }); });
    set(smile, awe > 0.5 ? { d: 'M0 -119C0 -126 12 -126 12 -119C12 -111 0 -111 0 -119Z', fill: P.ink } : joy || mood > 0.85 ? { d: 'M-8 -123Q6 -119 20 -123Q17 -107 6 -107Q-5 -107 -8 -123Z', fill: '#8c2f2a' } : { d: `M-4 ${-120 - mood * 3}Q6 ${-120 + mood * 10} 16 ${-120 - mood * 3}`, fill: 'none' });
    carry(hold); if (hold.front) { const size = lift[3] ?? 1; const [half, low] = sizes[[hold.front].flat()[0]].map((v) => v * size); const a = (lift[2] * Math.PI) / 180; move(front, lift[0], lift[1], size, lift[2]); left = [lift[0] - Math.cos(a) * half, lift[1] - Math.sin(a) * half + low]; right = [lift[0] + Math.cos(a) * half, lift[1] + Math.sin(a) * half + low]; }
    const l = walk === null || hold.front ? left : [left[0] + swing * 14, left[1]]; const r = walk === null || hold.front ? right : [right[0] - swing * 14, right[1]];
    [[armL, -1, l], [armR, 1, r]].forEach(([arm, k, h]) => {
      // Arms start low on the side of the body and lift outwards: they pass beside the face, never over it.
      const s = [k * 57, -104]; const e = elbowAt(s, h, [k, 0.2], 1000, hold.front ? 0.3 : 0.26); if (!hold.front && h[1] < -84) e[0] = k * Math.max(74, k * e[0]);
      const d = armLine(s, e, h); set(arm.arm, { d }); set(arm.rim, { d: armLine(at2(s, e, 0.4), e, h) }); const a = hold.front ? (k < 0 ? 0 : Math.PI) : Math.atan2(h[1] - e[1], h[0] - e[0]); const turn = (a * 180) / Math.PI;
      set(arm.hand, { transform: `translate(${h[0].toFixed(1)} ${h[1].toFixed(1)}) rotate(${turn.toFixed(1)}) scale(1 ${-k * Math.cos(a) >= 0 ? 1 : -1})` }); move(arm.slot, h[0], h[1], 1, clamp(turn + 90, -50, 50) * 0.25); });
    const spin = ((lean + swing * 1.6) * Math.PI) / 180; const out = (p) => [p[0] * Math.cos(spin) - p[1] * Math.sin(spin), p[0] * Math.sin(spin) + p[1] * Math.cos(spin) + hop]; node.held = { front: out(lift), left: out(l), right: out(r) };
    node.facing = facing; set(node, { 'data-rig': 'agent', 'data-pose': round([...left, ...right, lean * 3, gaze[0] * 18, gaze[1] * 18, mood * 24, awe * 36, joy ? 36 : 0, sit * 60, fly * 90, walk ? walk % 400 : 0]) });
  };
  node.pose();
  return node;
}
/** Each helper greets in its own way: one waves, one jumps with both arms up, one bows with a hand on its heart. `up` 0..1 */
export function greeting(i, t, up = 1) {
  const go = (from, to) => from.map((v, j) => lerp(v, to[j], up)); const l = [-76, -66]; const r = [80, -68];
  if (i % 3 === 0) return { left: go(l, [-108, -204 + Math.sin(t * 8) * 16]), right: r, lean: -5 * up, mood: 1 };
  if (i % 3 === 1) { const hop = Math.abs(Math.sin(t * 5)); return { left: go(l, [-96, -222]), right: go(r, [98, -222]), joy: up > 0.5, bob: -26 * hop * up, mood: 1 }; }
  return { left: go(l, [-118, -112]), right: go(r, [20, -76]), lean: (8 + Math.sin(t * 2.6) * 5) * up, gaze: [-0.5, 0.5 * up], mood: 0.8 };
}
/** One throw, `k` 0..1: the arm is drawn back over the shoulder, then swings out to `side`; the body leans into it. */
export function throwing(k, side = -1) {
  const arm = [side * lerp(-20 + 112, 132, k), lerp(-226, -128, k)]; const other = [-side * 112, lerp(-96, -128, k)];
  return { left: side < 0 ? arm : other, right: side < 0 ? other : arm, lean: side * lerp(-9, 15, k), gaze: [side * 0.9, 0.1] };
}
/** The gaze of a figure at (x, y) that looks at a point of the world. */
export const gazeAt = (x, y, to) => { const dx = to[0] - x; const dy = to[1] - y; const d = Math.hypot(dx, dy) || 1; return [dx / d, dy / d]; };
/** A calm seeded blink: closes for a moment every few seconds. */
export const blinkAt = (t, seed = 0) => { const k = (t + seed * 1.37) % 3.7; return k < 0.13 ? 1 : 0; };
