// The one person of chapter 9: G.folk. scene(stage) puts her where that stage has her; pose(id, name), coat(0..1), lead(id, points, {wait}) are the mission's.
import * as THREE from 'three'; import { loadFolk, FolkBody, B } from './body.js'; import { Motion, wrap } from './motion.js'; import { POSE } from './juno.js'; import { land as heightAt } from '../level/evolution/height.js';
const { clamp } = THREE.MathUtils, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), PI = Math.PI;
// where each pose is done: [x, z, yaw (radians, 0 = -z)]. Seats are placed from the furniture, so the pose's own hips land on it
const SPOT = { bed: [107.0, -75.7, -PI / 2], table: [118.28, -74, -PI / 2], feet: [118.0, -70.3, -PI / 2], turn: [118.28, -74, -PI / 2] };
export async function createFolk9(G) {
  let data; const j = { here: false, x: 103.4, y: 0, z: -41, yaw: 0 }, cast = { juno: j }; try { data = await loadFolk(G, 'folk10'); } catch (e) { console.info('people: set 10 not there yet', e.message); return { cast, update() {}, scene() {}, pose() {}, coat() {}, lead() {} }; }
  const light = G.mobile || G.settings.quality === 'low', ev = G.events, talk = { id: null, t: 0 }, C = data.people, bodies = [C.juno, C.juno_open || C.juno, C.juno_coat || C.juno].map((p, i, a) => a.indexOf(p) === i ? new FolkBody(p, data.mat, G.scene, null) : null); let wear = 0, body = bodies[0], shown = null, stage = -1, name = 'stand', path = null, wait = 3.5, sp = 0, step = 0, foot = 0, held = null, gt = 0, gy = 0, gp = 0, loud = 0, holdT = 0;
  const m = new Motion(body, 'juno'), I = { vf: 0, vr: 0, speed: 0, wet: 0, lookY: 0, lookP: 0, fear: 0, talk: 0, quick: 5, aimP: 0, hands: .5, tilt: 0, free: false, kick: 0, down: null, hand: [[0, 0, 0], [0, 0, 0]] };
  bodies.forEach((b, i) => { if (b) { b.commit(); b.place(i * .7 - .7, G.camera.position.y - 1.5, G.camera.position.z - 3.4, PI); b.show(0); } }); // seen once before play, so that nothing is built during it
  const hear = o => { talk.id = o.who === 'JUNO' ? 'juno' : null; talk.t = o.dur || 3; loud = o.who === 'JUNO' && /!/.test(o.text || '') ? 1 : 0; }; ev.on('mission:radio', hear); ev.on('story:line', hear); ev.on('mission:respawn', () => { talk.t = 0; });
  const change = k => { wear = k; const b = bodies[k] || bodies[k === 2 ? 1 : 0] || bodies[0]; if (b === body) return; body.show(-1); body = b; m.body = b; m.P = b.P; m.Q = b.Q; shown = null; }, at = (x, z, yaw) => { j.x = x; j.z = z; j.yaw = yaw; j.y = heightAt(x, z); path = null; sp = 0; }, foe = () => G.enemies.evo?.boss?.pos;
  const api = {
    cast, body: () => body, motion: m,
    // what she has pulled out is in her hands for a while
    plug(o) { if (!(held?.k === 'behind' && held.pull) && !(stage === 7 && holdT > 0)) return null; const a = m.P[B.handL], b = m.P[B.handR], x = (a.x + b.x) / 2, y = (a.y + b.y) / 2, z = (a.z + b.z) / 2, s = Math.sin(j.yaw), c = Math.cos(j.yaw); return o.set(j.x + x * c + z * s, j.y + y, j.z - x * s + z * c); },
    // 6.5: down the stair in her socks, and behind him, at full stretch
    scene(i) {
      const was = stage; stage = i; j.here = i >= 6.5; held = null; path = null; name = 'stand'; if (!j.here) { change(0); return; } if (i < 8) change(0); else change(2);
      if (i === 6.5) { at(120, -52, PI); name = 'hurry'; const b = foe() || { x: 101, z: -38 }, p = G.player.pos, dx = b.x - p.x, dz = b.z - p.z, l = Math.hypot(dx, dz) || 1; path = [[118, -47], [b.x + dx / l * 1.1 + 1.2, b.z + dz / l * .9 - .8], [b.x + dx / l * .62, b.z + dz / l * .62]]; wait = 0; held = { k: 'behind' }; }
      else if (i === 7 && was === 6.5) { name = 'fold'; } else if (i === 7) { at(103.4, -41, PI * .75); name = 'fold'; }
      else if (i === 8) api.pose('juno', 'bed'); else if (i === 9) api.pose('juno', 'feet');
    },
    pose(id, n) { if (n === 'lift') { name = 'chair'; const s = SPOT.table; at(s[0] - .1, s[1] + .75, -PI * .1); return; } if (n === 'cross') { name = 'fold'; return; } const s = SPOT[n]; if (s && !(path && n === 'bed')) { at(...s); } name = n === 'feet' ? 'carry' : n === 'turn' ? 'table' : n; held = n === 'feet' ? { k: 'feet' } : n === 'turn' ? { k: 'turn' } : null; m.snapNext = true; },
    coat(k) { G.hud.blink?.(.16); change(k >= 1 ? 2 : k > .3 ? 1 : 0); if (k < .3) change(1); },
    lead(id, pts, o = {}) { path = pts.map(p => [...p]); wait = o.wait ?? 3.5; name = 'stand'; held = null; },
    update(dt) {
      if (!dt) return; talk.t -= dt; holdT -= dt; if (!j.here) { if (shown !== -1) { for (const b of bodies) b?.show(-1); shown = -1; } return; }
      const P = G.player.pos, cam = G.camera.position, me = talk.t > .2 && talk.id === 'juno', d = Math.hypot(P.x - j.x, P.z - j.z), run = name === 'hurry', T = m.t; let want = 0, fwd = 0, pose = name;
      if (held?.k === 'behind' && !path) { const b = foe(); if (b) { j.yaw += wrap(Math.atan2(-(b.x - j.x), -(b.z - j.z)) - j.yaw) * (1 - Math.exp(-9 * dt)); held.t = (held.t || 0) + dt; pose = held.pull ? 'pull' : 'reach'; } }
      if (held?.k === 'feet') { const b = foe(); if (b) { const s = Math.atan2(b.x - P.x, b.z - P.z), tx = b.x + Math.sin(s) * 1.15, tz = b.z + Math.cos(s) * 1.15; want = G.player.moveScale < 1 ? Math.min(1.4, Math.hypot(tx - j.x, tz - j.z) * 3) : 0; if (want > .05) { const l = Math.hypot(tx - j.x, tz - j.z), k = Math.min(l, want * dt); j.x += (tx - j.x) / l * k; j.z += (tz - j.z) / l * k; } j.yaw += wrap(Math.atan2(-(b.x - j.x), -(b.z - j.z)) - j.yaw) * (1 - Math.exp(-6 * dt)); sp = damp(sp, want, 6, dt); fwd = -sp * .7; } }
      else if (path) {
        const p = path[0], dx = p[0] - j.x, dz = p[1] - j.z, l = Math.hypot(dx, dz), last = path.length === 1, top = run ? 3.3 : 1.35, far = wait && d > wait && Math.hypot(P.x - p[0], P.z - p[1]) > l; want = far ? 0 : last ? Math.min(top, .25 + l * 2.6) : top; const to = Math.atan2(-dx, -dz), off = wrap((far ? Math.atan2(-(P.x - j.x), -(P.z - j.z)) : to) - j.yaw); j.yaw += off * (1 - Math.exp(-7 * dt)); want *= clamp(1.25 - Math.abs(off) * .8, .1, 1);
        sp = damp(sp, want, 6, dt); const k = Math.min(sp * dt, l); if (l > 1e-4) { j.x += dx / l * k; j.z += dz / l * k; fwd = Math.cos(off) * sp; } if (l < (last ? .06 : .3)) { path.shift(); if (!path.length) { path = null; if (stage === 7) name = 'rail'; } }
      } else { sp = damp(sp, 0, 9, dt); if ((name === 'fold' || name === 'stand' || name === 'rail') && d < 7 && Math.abs(wrap(Math.atan2(-(P.x - j.x), -(P.z - j.z)) - j.yaw)) > .5) j.yaw += wrap(Math.atan2(-(P.x - j.x), -(P.z - j.z)) - j.yaw) * (1 - Math.exp(-2.6 * dt)); }
      if (sp > .3) { if ((step += sp * dt) > (run ? 1.05 : .62)) { step = 0; foot ^= 1; ev.emit('juno:step', { pos: { x: j.x, y: j.y, z: j.z }, foot, run }); } if (held?.k !== 'feet') pose = run ? 'hurry' : 'walk'; } else if (me && loud && (name === 'fold')) pose = 'shout'; if (name === 'hurry' && sp <= .3 && !held) pose = 'stand';
      j.y = damp(j.y, heightAt(j.x, j.z), 14, dt); I.vf = fwd; I.speed = sp;
      // where she looks: at who is talking, at the work in her hands, and otherwise anywhere but at him
      const h = m.P[B.head], see = held?.k === 'turn' ? foe() : (me || talk.t > .2 || d < 2.2 || name === 'fold') ? cam : null; if (see) { const ty = see === cam ? cam.y : see.y + 1.2; I.lookY = clamp(wrap(Math.atan2(-(see.x - j.x), -(see.z - j.z)) - j.yaw), -1.25, 1.25); I.lookP = clamp(Math.atan2(ty - (j.y + h.y + .08), Math.max(.5, Math.hypot(see.x - j.x, see.z - j.z))), -.8, .7); } else { if ((gt -= dt) < 0) { gt = 1.6 + Math.random() * 4; gy = (Math.random() - .5) * .9; gp = (Math.random() - .7) * .3; } I.lookY = gy; I.lookP = gp; }
      I.quick = run ? 9 : 5; I.hands = me ? .8 : .3; I.fear = damp(I.fear, stage < 7 ? .3 : loud && me ? .2 : .04, 3, dt); I.talk = damp(I.talk, me ? 1 : 0, 7, dt); I.hand[1][1] = Math.sin(T * .9) * .006; I.hand[0][1] = Math.sin(T * 1.4) * .005;
      const cd = Math.hypot(cam.x - j.x, cam.z - j.z), l = cd > (light ? 30 : 46) ? -1 : Math.min(light ? cd < 4.5 ? 0 : 1 : cd < 6 ? 0 : cd < 14 ? 1 : 2, body.lod.length - 1); if (shown !== l) { for (const b of bodies) if (b && b !== body) b.show(-1); body.show(l); } if (l < 0) { shown = l; return; }
      m.pose(POSE[pose] || 'j_stand', pose === 'pull' ? 11 : pose === 'reach' ? 6 : pose === 'shout' ? 6 : 4); if (shown === null || shown === -1 || m.snapNext) { m.snap(); m.snapNext = false; } shown = l; m.update(I, dt); body.commit(); body.place(j.x, j.y, j.z, j.yaw);
      const ax = P.x - j.x, az = P.z - j.z, a = Math.hypot(ax, az), R = .44; if (a < R && a > 1e-3 && !G.player.frozen && !G.player.sit) { const k = (R - a) / a * (1 - Math.exp(-18 * dt)); P.x += ax * k; P.z += az * k; const v = G.player.vel, i = -(v.x * ax + v.z * az) / a, s = v.z * ax - v.x * az < 0 ? -1 : 1; if (i > .3) { P.x -= az / a * s * i * .8 * dt; P.z += ax / a * s * i * .8 * dt; } /* straight at somebody: you go round them */ }
    },
  }; ev.on('plug:pull', () => { if (held?.k === 'behind') { held.pull = 1; holdT = 7; } }); return api;
}
