// stage.js - the film: layers, one camera, captions, and words that start events.
import { P, el, g, set, rect, text, clamp, lerp, ease, show, fade, startDefs, setPalette, veil, glow } from './kit.js';

/** Times of spoken words: C.at('door', 'checks') is when the voice says it. */
export class Cues {
  /** `words` lets a case say a scene's word in its own way: {"boiler": "heater"}. */
  constructor(beats, lead = 0, words = {}) { this.lead = lead; this.words = words; this.byId = new Map(beats.sentences.map((s) => [s.id, s])); this.list = beats.sentences; }
  of(id) { const s = this.byId.get(id); if (!s) throw new Error(`CUE_UNBOUND: no sentence "${id}" in the beat table`); return s; }
  start(id) { return this.of(id).start + this.lead; }
  end(id) { return this.of(id).end + this.lead; }
  at(id, word, n = 0) {
    const clean = (w) => w.toLowerCase().replace(/[^a-z0-9]/g, ''); const mine = clean(this.words[word] || word); const hits = this.of(id).words.filter((w) => clean(w.word) === mine);
    if (!hits[n]) throw new Error(`CUE_UNBOUND: the sentence "${id}" never says "${this.words[word] || word}"`); return hits[n].start + this.lead;
  }
}

/** Zooming about a fixed point: the picture grows from where the camera goes. */
export function between(a, b, k) {
  const z = Math.exp(lerp(Math.log(a.z), Math.log(b.z), k)); const same = Math.abs(a.z - b.z) < 1e-3 * a.z;
  const m = same ? k : (1 / a.z - 1 / z) / (1 / a.z - 1 / b.z); return { x: lerp(a.x, b.x, m), y: lerp(a.y, b.y, m), z };
}
/** moves: [{t, x, y, z, take}] - arrive at `t` after travelling `take` seconds. */
export function cameraAt(moves, t, breath = 1) {
  let now = moves[0];
  for (const m of moves.slice(1)) { const t0 = m.t - (m.take ?? 1.4); if (t >= m.t) { now = m; continue; } if (t > t0) now = between(now, m, (m.curve || ease.io)(clamp((t - t0) / (m.t - t0)))); break; }
  const drift = 1 + Math.sin(t * 0.33) * 0.006 * breath;
  return { x: now.x + (Math.sin(t * 0.41) * 7 * breath) / now.z, y: now.y + (Math.cos(t * 0.31) * 5 * breath) / now.z, z: now.z * drift };
}

// Layers from back to front: sky, far ridges, world, tint (multiply), lights (screen), near leaves,
// `top` (moves with the world but takes no light: bubbles, facts, labels) and `over` (fixed to the lens).
export class Stage {
  constructor(root, film) {
    setPalette(film.palette); this.svg = el('svg', { viewBox: '0 0 1920 1080', width: 1920, height: 1080 }); root.append(this.svg); startDefs(this.svg);
    this.sky = g(); this.far = g(); this.world = g(); this.tint = rect(0, 0, 1920, 1080, '#fff'); this.lights = g(); this.near = g(); this.top = g(); this.over = g(); this.edge = g(rect(0, 0, 1920, 170, veil('#04181c', 0.3, 0)));
    for (const layer of [this.tint, this.lights, this.edge, this.near]) set(layer, { 'data-light': 1, 'pointer-events': 'none' }); this.tint.style.mixBlendMode = 'multiply'; this.lights.style.mixBlendMode = 'screen'; this.caption = g(); this.box = rect(0, 0, 10, 10, '#07211f', 30, { opacity: 0.9 }); this.words = g(); this.caption.append(this.box, this.words); this.caption.id = 'caption';
    this.svg.append(this.sky, this.far, this.world, this.tint, this.lights, this.near, this.edge, this.top, this.over, this.caption); this.layers = []; this.props = []; this.said = null;
  }
  /** Put a drawn thing into the world. Its lights go to the light layer with the same place. */
  add(node, x = 0, y = 0, scale = 1, reach = null) { const holder = g(node); set(holder, { transform: `translate(${x} ${y}) scale(${scale})` }); this.world.append(holder); let shine = null; if (node.lights) { shine = g(node.lights); set(shine, { transform: `translate(${x} ${y}) scale(${scale})` }); this.lights.append(shine); } if (reach) this.props.push({ holder, shine, box: [x + reach[0] * scale, y + reach[1] * scale, x + reach[2] * scale, y + reach[3] * scale] }); return holder; }
  parallax(node, factor, y = 0) { const holder = g(node); this.far.append(holder); this.layers.push({ holder, factor, y }); return node; }
  front(node, factor) { const holder = g(node); this.near.append(holder); this.layers.push({ holder, factor, y: 0 }); return node; }
  look(cam) {
    const m = `translate(${(960 - cam.x * cam.z).toFixed(2)} ${(540 - cam.y * cam.z).toFixed(2)}) scale(${cam.z.toFixed(5)})`; set(this.world, { transform: m }); set(this.lights, { transform: m }); set(this.top, { transform: m });
    for (const l of this.layers) { const z = Math.pow(cam.z, l.factor > 1 ? 1.1 : l.factor + 0.25); set(l.holder, { transform: `translate(${(960 - cam.x * cam.z * l.factor).toFixed(2)} ${(540 - cam.y * cam.z * (l.factor > 1 ? 1 : lerp(1, l.factor, 0.12)) + l.y).toFixed(2)}) scale(${z.toFixed(5)})` }); }
    const [hw, hh] = [960 / cam.z, 540 / cam.z]; for (const p of this.props) { const on = p.box[2] > cam.x - hw && p.box[0] < cam.x + hw && p.box[3] > cam.y - hh && p.box[1] < cam.y + hh; show(p.holder, on); if (p.shine) show(p.shine, on); }
  }
  /** The caption stands in the middle of `room` = [left, right], beside a device and never on it. */
  say(words, room = [0, 1920]) {
    const key = words + room; if (key === this.said) return; this.said = key; this.words.replaceChildren(); show(this.caption, Boolean(words)); if (!words) return;
    const parts = words.split(' '); const rows = ['']; const size = 46;
    const mid = (room[0] + room[1]) / 2; const fit = Math.floor((room[1] - room[0] - 150) / (size * 0.53));
    const limit = words.length > Math.min(62, fit) ? Math.min(fit, Math.max(20, Math.ceil(words.length / 2) + 4)) : 99;
    for (const w of parts) { if ((rows[rows.length - 1] + w).length > limit) rows.push(''); rows[rows.length - 1] += `${w} `; }
    rows.forEach((row, i) => this.words.append(text(row.trim(), mid, 1014 - (rows.length - 1 - i) * 58, size, '#fffaf0', { 'text-anchor': 'middle', 'font-weight': 600 })));
    const wide = Math.max(...[...this.words.children].map((n) => n.getComputedTextLength())); set(this.box, { x: mid - wide / 2 - 38, y: 1014 - (rows.length - 1) * 58 - 58, width: wide + 76, height: rows.length * 58 + 24 });
  }
}
