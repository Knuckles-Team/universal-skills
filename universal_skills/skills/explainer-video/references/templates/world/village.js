// village.js - the one world every film plays in, built from the case. Places have names.
import { P, g, set, path, line, rect, circle, ellipse, text, at, lit, ball, dark, pale, glow, shadow, show, fade, rng, lerp, move } from './kit.js';
import { sky, ridge, ground, bush, tree, roots, WEATHER } from './land.js';
import { house, connectorRoom } from './houses.js';
import { shopRoom, homeRoom, familyRoom } from './rooms.js';
import { livingRoom } from './home.js';
import { person, agent } from './people.js';
import { symbol, handset, envelope, page, toolbox, handLamp, wrench } from './things.js';

export const KIND = {
  book: { wall: '#ead7ae', roof: 'gable', roofColor: '#a8483b', trim: '#5b3524', room: '#3d5a66', h: 660, roofH: 360 },
  crate: { wall: '#c98a5a', roof: 'barn', roofColor: '#3f6d62', trim: '#3e2a20', room: '#5f5240', h: 620, roofH: 330 },
  letter: { wall: '#dfe3d2', roof: 'round', roofColor: '#2f6f93', trim: '#33444a', room: '#51506f', h: 640, roofH: 300 },
  headphones: { wall: '#ead7ae', roof: 'gable', roofColor: '#a8483b', trim: '#5b3524', room: '#3d5a66', h: 660, roofH: 360 },
  play: { wall: '#d9d2ea', roof: 'round', roofColor: '#5a4f9a', trim: '#3a3157', room: '#4b4a72', h: 640, roofH: 300 },
  mint: { wall: '#bcd8c6', roof: 'gable', roofColor: '#2f5f5c', trim: '#274844', room: '#3c6257', h: 650, roofH: 350, back: 'crate' },
  rose: { wall: '#e6bfae', roof: 'barn', roofColor: '#74465e', trim: '#4b2c3c', room: '#6a4a5c', h: 620, roofH: 330, back: 'letter' },
  stone: { wall: '#c3c6c4', roof: 'round', roofColor: '#4d5b68', trim: '#2f3a42', room: '#44525c', h: 650, roofH: 300 },
};
export const PLACES = { shop: -3300, tree: 0, post: 930, first: 1860, step: 930, home: 5650 };

/** The post that keeps a letter back until a person agrees. */
export function waitingPost() {
  const lampOff = circle(0, -474, 30, ball('#39544f')); const amber = circle(0, -474, 30, ball(P.mango)); const green = circle(0, -474, 30, ball(P.leafLight));
  const shutter = g(rect(-92, -296, 184, 66, lit('#e9b04a', 0.3, 0.3), 8), ...[-60, -20, 20, 60].map((x) => line(`M${x - 14} -234L${x + 14} -292`, '#1d3533', 13)));
  const shine = glow(0, -474, 250, P.mangoLight, 0.95); const shineGreen = glow(0, -474, 300, '#7dffae', 0.95);
  const node = g(shadow(10, 4, 190, 28, 0.6), rect(-26, -446, 52, 446, lit(P.woodDark), 8), rect(-150, -384, 300, 288, lit('#c3423f', 0.26, 0.34), 30), path('M-150 -330C-150 -412 -90 -440 0 -440C90 -440 150 -412 150 -330Z', lit('#d5544b', 0.3, 0.3)), rect(-108, -308, 216, 88, '#240f12', 12), shutter, rect(-112, -314, 224, 14, lit('#e7ddc4'), 6), at(symbol('letter', P.cream), 0, -158, 0.95), g(rect(-36, -446, 72, 14, lit('#2c4446'), 5), lampOff, amber, green));
  node.lights = g(shine, shineGreen); node.mouth = [0, -264];
  /** state: amber 0..1, green 0..1, shut 0..1 */
  node.state = ({ wait = 0, yes = 0, shut = 1 }) => { fade(amber, wait * (1 - yes)); fade(green, yes); fade(shine, wait * (1 - yes)); fade(shineGreen, yes); show(shutter, shut > 0.04); set(shutter, { transform: `translate(0 ${-296 * (1 - shut)}) scale(1 ${Math.max(0.01, shut)})` }); };
  node.state({}); return node;
}

export function village(S, film) {
  const V = {};
  V.sky = sky(); S.sky.append(V.sky);
  V.ridges = [ridge(3, 760, 0), ridge(6, 560, 1), ridge(9, 360, 2)];
  V.ridges.forEach((r, i) => S.parallax(r, [0.16, 0.3, 0.52][i], [-70, -30, 20][i]));
  const stage = film.case.stage || {}; if (WEATHER[stage.sky]) { V.weather = WEATHER[stage.sky](); S.far.append(V.weather); }
  S.add(ground(-6200, 8200), 0, 0);
  V.roots = roots(); S.add(V.roots, 0, 0, 1, [-1500, 0, 1500, 2000]);
  const green = (x, s, f) => S.add(bush(Math.round(Math.abs(x)), s, f), x, 6, 1, [-260, -240, 260, 60]);
  [[-4700, 1.3], [-2380, 1.5, '#ffd36b'], [-1900, 1.1], [-1250, 1.5, '#f08bb5'], [-760, 0.9], [720, 0.001], [1390, 0.8, '#fff3e0'], [4300, 1.3], [4800, 1.6, '#ffd36b'], [6500, 1.5]].forEach((b) => green(...b));
  V.shop = house({ w: 1460, h: 760, wall: '#efdcae', roof: 'hip', roofColor: '#a94e3b', trim: '#4f3324', shop: true, sign: 'Seeds', icon: 'sprout', room: shopRoom, seed: 3, roofH: 330, cellar: film.case.family ? 120 : 0 });
  V.shop.spot = S.add(V.shop, film.case.shopAt ?? PLACES.shop, 0, 1, [-860, -1320, 860, 80]);
  V.tree = tree(); if (!film.case.family) S.add(V.tree, PLACES.tree, 0, 1, [-1700, -2700, 1700, 220]);
  V.houses = film.case.systems.map((s, i) => { const k = KIND[s.house] || KIND[s.kind] || KIND.book; const n = house({ w: 800, h: k.h, wall: k.wall, roof: k.roof, roofColor: k.roofColor, trim: k.trim, roofH: k.roofH, sign: s.name, icon: s.kind, seed: 20 + i, room: connectorRoom({ icon: s.kind, open: s.open, back: k.back || s.house, wall: k.room, seed: 5 + i * 3, fact: s.fact, factIcon: s.factIcon, draws: s.draws, factSize: s.factSize, color: P[s.color] || P.lagoon }) }); n.x = PLACES.first + i * PLACES.step; S.add(n, n.x, 0, 1, [-500, -1240, 500, 80]); return n; });
  V.home = house({ w: 900, h: 660, wall: '#d9c7d4', roof: 'gable', roofColor: '#5b5f8d', trim: '#3c3350', sign: film.case.customer, icon: 'person', room: homeRoom, seed: 41, roofH: 380 }); S.add(V.home, PLACES.home, 0, 1, [-560, -1300, 560, 80]);
  V.post = waitingPost(); if (!film.case.family) S.add(V.post, PLACES.post, 0, 1, [-320, -780, 320, 60]);
  V.person = person(film.case.look); V.shop.inner.people.append(at(V.person, ...V.shop.inner.spots.keeper));
  V.customer = person({ skin: '#8a5a3c', hair: 'curly', hairColor: '#221815', top: '#3e8fa3', legs: '#4a3f63' }); V.home.inner.people.append(at(V.customer, -170, -24));
  V.person.give('left', 'phone', handset()); V.person.give('right', 'phone', handset()); V.customer.give('right', 'phone', handset());
  /** The person stands at `x` behind the counter; steps show while x changes. */
  V.keeper = (x, pose, steps = 0) => { move(V.person, x, 0); V.person.pose({ legsOn: false, ...pose, bob: (pose.bob || 0) - Math.abs(Math.sin(x / 34)) * 9 * steps }); };
  V.guest = person(film.case.look); V.guest.give('right', 'phone', handset()); V.guestSpot = S.add(V.guest, 0, 0); show(V.guestSpot, false);
  V.helpers = ['#c9771c', P.sky, '#3c8a4f'].map((c2) => { const n = agent(c2); n.spot = S.add(n, 0, 0); show(n.spot, false); return n; });
  V.agent = agent(P.lagoon); V.agent.give('front', 'question', envelope(P.mango), 0.62, 0, 0, 0, 62);
  const sheet = (s, i, plain, w = 190) => g(at(page({ w, plain, h: 236, fact: s.fact, icon: s.factIcon, draws: s.draws, color: P[s.color], size: s.factSize || 36, seed: 5 + i * 3 }), -w / 2, -118)); V.sheet = (i) => sheet(film.case.systems[i], i);
  film.case.systems.forEach((s, i) => { V.agent.give('front', `page${i}`, sheet(s, i, true), 1, (i - 1) * 7, (i - 1) * 16, 0, 98, 60); V.agent.give('front', `fact${i}`, V.sheet(i), 1, 0, 0, 0, 98, 84); });
  const named = (name) => envelope(P.pink, P.paper, name); V.named = named;
  (film.case.letters || []).slice(0, 2).forEach((name, i) => { V.agent.give(i ? 'right' : 'left', 'letter', named(name), 0.72, 0, i ? 80 : -80, -14); }); V.agentSpot = S.add(V.agent, 0, 0);
  if (film.case.family) {
    // A family's house stands where the tree stands in the other films; the roots below it are the memory.
    const look = film.case.family; V.family = house({ w: 1460, h: 760, wall: '#dcd6c0', roof: 'gable', roofColor: '#51708a', trim: '#4a382c', sign: look.name, icon: 'person', room: film.case.furniture ? (w, h) => livingRoom(w, h, film.case.furniture, P[film.case.item.color], film.case.room, stage) : familyRoom, seed: 9, roofH: 400, inside: true, cellar: 120 }); S.add(V.family, 0, 0, 1, [-860, -1380, 860, 80]);
    const figure = (who) => person(who); const inside = V.family.inner.people; const asker = figure(look.asks); const helper = figure(look.helps || look.asks); const wrapNode = path('M-34 -350C-92 -338 -122 -262 -112 -176C-84 -160 -52 -166 -30 -180L0 -286L30 -180C52 -166 84 -160 112 -176C122 -262 92 -338 34 -350Q0 -322 -34 -350Z', lit('#c65f6a', 0.25, 0.25), { stroke: dark('#c65f6a', 0.3), 'stroke-width': 3 }); const hem = line('M-104 -196C-80 -182 -56 -186 -38 -198M104 -196C80 -182 56 -186 38 -198', '#f3d9b0', 7); const blanket = g(wrapNode, hem);
    asker.cover(blanket); show(blanket, false); inside.append(asker, helper); helper.give('right', 'tools', toolbox()); helper.give('left', 'wrench', wrench()); show(helper, false); V.helper = helper; V.box = toolbox(); set(V.box, { 'data-rest': 1 }); show(V.box, false); inside.append(V.box); V.blanket = (k) => { show(blanket, k > 0.01); set(blanket, { transform: `translate(0 ${60 * (1 - k)})`, opacity: Math.min(1, k * 4) }); };
    V.asker = (x, pose) => { move(asker, x, -24); asker.pose(pose); }; V.askAt = [0, -440]; V.below = { asker: figure(look.asks), helper: figure(look.helps || look.asks) }; Object.values(V.below).forEach((n) => { n.give('right', 'lamp', handLamp()); show(n, false); });
    if (film.case.shopAt) { V.firmRoots = roots(11); S.add(V.firmRoots, film.case.shopAt, 0, 0.8, [-1500, 0, 1500, 2000]); } if (film.case.systems.length) S.world.append(V.agentSpot); show(V.agentSpot, false); asker.give('right', 'phone', handset()); // whoever fetches stands before the house
  }
  return V;
}
