// film.js - puts the scenes of a film in order. A scene is a function of the stage, the words and the case.
import { clamp, set, keys, show } from './kit.js';
import { Stage, Cues, cameraAt } from './stage.js';
import { village } from './village.js';
import { shopScene } from './scenes/problem.js';
import { villageScene, askScene, doorScene, answerScene } from './scenes/ask.js';
import { gatherScene } from './scenes/gather.js';
import { rootsScene } from './scenes/roots.js';
import { yesScene, afterScene } from './scenes/yes.js';
import { doorsScene, startScene } from './scenes/close.js';
import { coldScene, memoryScene, ownScene } from './scenes/memory.js';
import { contentsScene } from './scenes/contents.js';
import { playScene } from './scenes/play.js';
import { wishScene, meetScene } from './scenes/connector.js';

export const SCENES = { problem: shopScene, promise: villageScene, ask: askScene, door: doorScene, gather: gatherScene, roots: rootsScene, answer: answerScene, yes: yesScene, after: afterScene, doors: doorsScene, start: startScene, cold: coldScene, memory: memoryScene, own: ownScene, contents: contentsScene, play: playScene, wish: wishScene, meet: meetScene };

export function build(root, manifest) {
  const stage = new Stage(root, manifest); const cues = new Cues(manifest.beats, manifest.lead ?? 1, manifest.case.words); const world = village(stage, manifest);
  const names = manifest.scenes || Object.keys(SCENES).slice(0, 11); const scenes = names.map((name) => SCENES[name](stage, cues, world, manifest));
  const moves = scenes.flatMap((s) => s.camera || []).sort((a, b) => a.t - b.t); const hours = scenes.flatMap((s) => s.hour || []).sort((a, b) => a[0] - b[0]); const tint = scenes.flatMap((s) => s.tint || []).sort((a, b) => a[0] - b[0]);
  const api = { breath: 1 }; // the gates hold the camera's breath: drift is no event
  const render = (t) => {
    const cam = cameraAt(moves, t, api.breath); const hour = keys(t, hours); const k = keys(t, tint);
    stage.cam = cam;
    // Scenes hand things to each other (a letter, the agent's place). The second pass reads what this
    // moment says, so that a frame never depends on the frame that was painted before it.
    for (let pass = 0; pass < 2; pass += 1) scenes.forEach((s) => s.update(t, cam)); stage.look(cam); world.sky.update(t, hour, cam); world.ridges.forEach((r) => r.update(hour)); if (world.weather) world.weather.update(t); world.tree.sway(t); for (const h of [world.shop, world.home, world.family, ...world.houses].filter(Boolean)) h.sign(cam.z); show(world.shop.inner.night, hour > 1.01); set(world.shop.inner.night, { opacity: clamp((hour - 1) * 1.15) });
    set(stage.tint, { fill: world.sky.tint(hour), opacity: k }); set(stage.lights, { opacity: clamp(0.35 + hour * 0.5) });
    const said = cues.list.find((s) => t >= s.start + cues.lead - 0.15 && t < s.end + cues.lead + Math.min(0.5, (s.pause ?? 0.3) - 0.05)); const beside = scenes.flatMap((s) => s.room || []).find((r) => t >= r[0] && t < r[1]); stage.say(said ? said.text : '', beside && beside[2]);
  };
  return Object.assign(api, { render, cues, events: scenes.flatMap((s) => s.sounds || []) });
}
