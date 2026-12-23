// The people, drawn. core/people.js decides who is where and how they feel about it; this gives them bodies, clothes and manners.
import * as THREE from 'three';
import { loadFolk, FolkBody, B } from './body.js';
import { Motion, wrap } from './motion.js';
import { Button } from './button.js';
import { Hand } from '../weapons/hand.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), { clamp } = THREE.MathUtils, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), D = Math.PI / 180, FOG = 46;
const t = V(), u = V(), m4 = new THREE.Matrix4(), q1 = new THREE.Quaternion(), e1 = new THREE.Euler(0, 0, 0, 'YXZ'), zz = V(), ONE = V(1, 1, 1);
const NAMES = { PIP: 'pip', LENA: 'lena', TEO: 'teo', RANA: 'rana', IDRIS: 'idris', ILSE: 'ilse', 'MR. OYELARAN': 'oyelaran', OKORO: 'okoro', REYES: 'reyes' };
// how each of them stands when nothing is asked of them: at home, on the way, in the school
const WAY = {
  pip: { idle: 'hip', safe: 'hip', follow: 'stand' }, teo: { wait: 'sitLow', idle: 'sitLow', safe: 'sitLow', follow: 'sitLow' }, lena: { wait: 'kneel', idle: 'worry', safe: 'hip', follow: 'stand' }, rana: { wait: 'hug', idle: 'hug', safe: 'hug', follow: 'hug' },
  idris: { wait: 'bat', idle: 'bat', safe: 'bat', follow: 'bat' }, ilse: { wait: 'heart', idle: 'heart', safe: 'kneel', follow: 'heart' }, oyelaran: { wait: 'stick2', idle: 'stick2', safe: 'stick2', follow: 'stick' }, okoro: {}, crew1: {}, crew2: {},
};
// held: where the hips are in front of the eyes, and how the body lies there. hands: [x, y, z, pitch, yaw, roll] of Kade's hands
export const HOLD = {
  teo: { p: [.11, -.55, -.66], up: [-1, .24, -.04], front: [.20, .92, .38], pose: 'lift', lookY: -.62, lookP: .1, calm: 1, L: [-.20, -.27, -.76, 50, 180, 0], R: [.05, -.29, -.56, 0, 70, -20] },
  pip: { p: [-.43, -.69, -.52], up: [-.20, 1, -.04], front: [.75, .05, .62], pose: 'hipride', lookY: 1.1, lookP: .1, L: [-.20, -.36, -.48, 0, -40, 60], R: [-.12, -.22, -.50, 0, 70, -40] },
};
export async function createFolk(G) {
  const [data, metro] = await Promise.all([loadFolk(G), G.chapter === 3 ? import('./metro.js').then(m => m.createMetro(G)) : null]), all = {}, light = G.mobile || G.settings.quality === 'low', ev = G.events, dry = G.layout.dry || [], water = G.layout.water || 0;
  for (const id in { ...data.people, ...metro?.people }) { const own = metro?.people[id], b = new FolkBody(own || data.people[id], own ? metro.mat : data.mat, G.scene, HOLD[id] && !metro ? G.viewScene : null), m = new Motion(b, id); all[id] = { id, b, m, on: false, n: 0, wet: 0, wetT: 0, glT: Math.random() * 3, gy: 0, gp: 0, jolt: 0, look: V(), inp: { vf: 0, vr: 0, speed: 0, wet: 0, lookY: 0, lookP: 0, fear: 0, talk: 0, quick: 6, aimP: 0, hands: 1, tilt: 0, free: false, kick: 0, down: null }, down: V(0, -1, 0) }; }
  const button = G.enemies?.rigs?.scout ? new Button(G) : null, talk = { id: null, t: 0, line: '' }; let ending = 0, boat = null, held = null, holdT = 0, taken = null;
  // Kade's arms, for carrying
  const arms = new THREE.Group(); arms.name = 'folk_arms'; G.viewScene.add(arms); const gv = G.weapons?.view, hands = gv ? ['L', 'R'].map(s => { const H = gv[s], src = H.mirror.children[0]; let mat; src.traverse(o => { if (o.isMesh) mat = o.material; }); const h = new Hand(src, mat, gv.info.hand, s === 'R'); arms.add(h.root); h.root.rotation.order = 'YXZ'; return h; }) : [];
  // for the warm-up everybody stands in a row before the camera; the first update puts them away
  Object.values(all).forEach((f, i) => { f.b.place((i - 4.5) * .7, 0, G.camera.position.z - 4, Math.PI); });
  const off = f => { if (f.on !== null) { f.b.show(-1); f.on = null; metro?.off(f); } };
  const say = o => { const id = NAMES[o.who]; talk.id = id || (o.who === 'KADE' ? 'kade' : null); talk.t = o.dur || 3; talk.line = o.line || ''; if (button && /Button/.test(o.text || '') && id === 'pip') button.glad(); if (/^o_/.test(talk.line)) ending = Math.max(ending, +talk.line[2] || 1); };
  ev.on('mission:radio', say); ev.on('story:line', say); ev.on('roof:okoro', () => { ending = .5; });
  ev.on('weapon:fire', () => { const P = G.player.pos; for (const p of G.people.list) { const d = Math.hypot(p.pos.x - P.x, p.pos.z - P.z); if (d > 16) continue; if (p.kind === 'scout') button?.bang(1 - d / 22); else if (p.id !== 'okoro' && !p.id.startsWith('crew') && !metro?.calm(p)) all[p.id]?.m.jolt((1 - d / 20) * (p.id === 'idris' ? .7 : 1)); } });
  ev.on('person:board', ({ p }) => { boat = { id: p.id, t: 0, x: p.pos.x, z: p.pos.z, yaw: p.yaw }; }); ev.on('mission:stage', () => { ending = 0; boat = null; talk.id = null; });
  const isWet = (x, z) => water && z < 60 && z > -65 && !dry.some(d => x > d.x0 && x < d.x1 && z > d.z0 && z < d.z1);
  // where a head turns
  function gaze(f, p, dt) {
    const I = f.inp, P = G.player, C = G.camera.position, me = p.id; let tx = null, ty = 1.4, tz = 0, quick = 6, fear = 0; const dx = P.pos.x - p.pos.x, dz = P.pos.z - p.pos.z, d = Math.hypot(dx, dz), sp = talk.t > 0 && talk.id && talk.id !== me ? talk.id === 'kade' ? P : G.people.by[talk.id] : null;
    if (p.fear && p.state !== 'pinned') { tx = p.fear.pos.x; tz = p.fear.pos.z; ty = 1.2; quick = 12; fear = 1; } else if (p.state === 'pinned' && p.pin) { tx = p.pin.pos.x; tz = p.pin.pos.z; ty = 1; fear = 1; }
    else if (ending && me !== 'pip') { tx = C.x; ty = C.y - .05; tz = C.z; } else if (sp && Math.hypot(sp.pos.x - p.pos.x, sp.pos.z - p.pos.z) < 14 && sp.state !== 'gone') { tx = sp === P ? C.x : sp.pos.x; tz = sp === P ? C.z : sp.pos.z; ty = sp === P ? C.y : sp.kind === 'child' ? 1.05 : 1.5; }
    else if (p.look) { tx = p.look.x; tz = p.look.z; } else if (talk.t > 0 && talk.id === me || d < 6 && p.state !== 'follow') { tx = C.x; ty = C.y; tz = C.z; }
    f.glT -= dt; if (f.glT < 0) { const walk = p.state === 'follow' || p.state === 'walk'; f.glT = walk ? .5 + Math.random() * 1.6 : 2 + Math.random() * 4; const r = Math.random(); f.gy = r < .35 ? 0 : (Math.random() - .5) * (walk ? 2.6 : 1.7); f.gp = walk ? (Math.random() - .3) * .5 : (Math.random() - .6) * .4; f.hold = Math.random() < .3 && !walk; }
    if (tx !== null) { const ex = tx - p.pos.x, ez = tz - p.pos.z; I.lookY = clamp(wrap(Math.atan2(-ex, -ez) - p.yaw), -1.45, 1.45); I.lookP = clamp(Math.atan2(ty - (f.m.P[B.head].y + .1), Math.max(.6, Math.hypot(ex, ez))), -.8, .7); if (!fear && f.hold && talk.id !== me) { I.lookY += f.gy * .3; I.lookP -= .12; } } else { I.lookY = f.gy; I.lookP = f.gp; }
    if (metro) quick = metro.gaze(f, p, d, talk) || quick; I.quick = p.state === 'follow' ? Math.max(quick, 8) : quick; I.fear = damp(I.fear, Math.max(fear, p.state === 'cower' ? .8 : p.state === 'follow' ? .3 : 0), 4, dt); I.talk = damp(I.talk, talk.t > .25 && talk.id === me ? 1 : 0, 6, dt); I.hands = p.state === 'cower' || p.state === 'pinned' ? 0 : me === 'idris' || me === 'oyelaran' ? .45 : 1; return d;
  }
  function choose(f, p) {
    if (metro?.choose(f, p, talk)) return;
    const w = WAY[p.id], m = f.m, moving = p.speed > .35, armed = !w || !w.idle && !w.safe; if (armed) { const up = p.id === 'okoro' ? ending < 4 : ending < 6; return m.pose(ending ? up ? 'aim' : 'ready' : 'ready', 3); }
    if (p.state === 'pinned') return m.pose('pinned', 9); if (p.id === 'teo' && p.state !== 'walk' && p.state !== 'carried') return m.pose(p.fear || p.low > .84 ? 'sitHide' : 'sitLow', 6); if (p.low > .4) return m.pose('cower', 8);
    if (moving) return m.pose(p.id === 'idris' || p.id === 'oyelaran' ? w.follow : p.state === 'follow' && p.speed > 2.2 ? 'hurry' : p.id === 'rana' ? 'hug' : 'walk', 6);
    if (ending && p.id === 'pip') return m.pose('worry', 4); m.pose(w[p.state] || w.idle || 'stand', 3.5);
  }
  function person(f, p, dt) {
    const I = f.inp, C = G.camera.position, dc = Math.hypot(p.pos.x - C.x, p.pos.z - C.z), fresh = f.on === null || !f.on; if (dc > FOG) return off(f); const l = dc < (light ? 4.5 : 6) ? 0 : light ? 1 : dc < 15 ? 1 : 2; f.b.show(Math.min(l, f.b.lod.length - 1)); f.on = true;
    f.n++; f.acc = (f.acc || 0) + dt; if (!fresh && dc > 18 && f.n % 2) return metro ? 0 : f.b.place(p.pos.x, 0, p.pos.z, p.yaw); const h = Math.min(f.acc, .1); f.acc = 0;
    if ((f.wetT -= h) <= 0) { f.wetT = .2; f.wet = isWet(p.pos.x, p.pos.z) ? 1 : 0; } gaze(f, p, h); choose(f, p); const s = Math.sin(p.yaw), c = Math.cos(p.yaw); I.vf = -(p.vel.x * s + p.vel.z * c); I.vr = p.vel.x * c - p.vel.z * s; I.speed = p.low > .5 ? 0 : p.speed; I.wet = f.wet; I.free = false; I.down = null; I.kick = 0; I.tilt = 0; I.aimP = p.id === 'okoro' || p.id.startsWith('crew') ? clamp(I.lookP, -.3, .3) : 0;
    // under a Hunter: on their back with their feet towards it, and as far away as the ground allows
    let x = p.pos.x, z = p.pos.z, yaw = p.yaw; const pin = p.state === 'pinned' && p.pin; f.pk = damp(f.pk || 0, pin ? 1 : 0, 8, h); if (pin) f.py2 = Math.atan2(-(pin.pos.x - x), -(pin.pos.z - z)); if (f.pk > .01) { yaw += wrap(f.py2 - yaw) * f.pk; x += Math.sin(f.py2) * .26 * f.pk; z += Math.cos(f.py2) * .26 * f.pk; if (pin) { I.lookY = clamp(wrap(f.py2 - yaw), -1, 1); } }
    let y = 0; const lay = metro?.set(f, p, I, h, dc); if (lay) { x = lay.x; y = lay.y; z = lay.z; yaw = lay.yaw; }
    f.x = x; f.z = z; f.yaw = yaw; if (fresh) f.m.snap(); f.m.update(I, h); f.b.commit(); f.b.place(x, y, z, yaw); metro?.after(f, p, h, dc, fresh);
  }
  const xf = (up, front, pos) => { const y = t.set(...up).normalize().clone(), z = u.set(...front).negate(); z.addScaledVector(y, -z.dot(y)).normalize(); const x = V().crossVectors(y, z); return new THREE.Matrix4().makeBasis(x, y, z).setPosition(...pos); }, holdM = Object.fromEntries(Object.entries(HOLD).map(([k, h]) => [k, xf(h.up, h.front, [0, 0, 0])]));
  const lie = (f, M) => { q1.setFromRotationMatrix(M).invert(); f.inp.down = f.down.set(0, -1, 0).applyQuaternion(q1); };
  function carried(f, p, dt) { // in your arms: drawn like the gun, breathing and swinging with your steps
    const H = HOLD[p.id], I = f.inp, P = G.player, M = holdM[p.id]; holdT = Math.min(1, holdT + dt * 2.6); const k = 1 - (1 - holdT) ** 3, sp = clamp(P.speed / 4, 0, 1.3), T = f.m.t; f.b.show('view'); f.on = true; arms.visible = hands.length > 0; if (f.last !== 'held') { f.last = 'held'; f.m.pose(H.pose, 7); f.m.snap(); }
    f.m.pose(H.pose, 7); lie(f, M); Object.assign(I, { vf: 0, vr: 0, speed: 0, wet: 0, free: true, lookY: H.lookY + Math.sin(T * .7) * (H.calm ? .03 : .15), lookP: H.lookP, quick: 4, fear: H.calm ? 0 : .3, talk: talk.t > .25 && talk.id === p.id ? .7 : 0, hands: .4, kick: 0, aimP: 0, tilt: 0 }); f.m.update(I, dt); f.b.commit();
    const step = (f.step = (f.step || 0) + dt * (4 + P.speed * 1.7)), bx = Math.sin(step) * .010 * sp, by = -Math.abs(Math.cos(step)) * .016 * sp + Math.sin(T * 1.5) * (H.calm ? .0035 : .002), dyaw = wrap(P.yaw - (f.py ?? P.yaw)); f.py = P.yaw; f.sw = damp(f.sw || 0, clamp(dyaw / Math.max(dt, .004) * .012, -.05, .05), 7, dt); const pit = clamp(P.pitch, -.9, .9);
    const x = bx + f.sw, y = by - (1 - k) * .45 - Math.max(0, pit) * .22, z = 0; const m = f.b.view; m.matrix.copy(M); const hp = f.m.P[0]; t.copy(hp).applyMatrix4(M); m.matrix.setPosition(H.p[0] + x - t.x, H.p[1] + y - t.y, H.p[2] + z - t.z); m.matrixWorld.copy(m.matrix); m.matrixWorldNeedsUpdate = false; arms.position.set(x, y, z);
    if (f.armsFor !== p.id) { f.armsFor = p.id; hands.forEach((h, i) => { const a = i ? H.R : H.L; h.root.position.set(a[0], a[1], a[2]); h.root.rotation.set(a[3] * D, a[4] * D, a[5] * D); h.fingers(REST, REST, 0); h.apply(); h.elbow(t.set(i ? .34 : -.34, -.62, -.12), 1.6); }); } for (const o in all) if (o !== p.id) all[o].armsFor = null;
  }
  function away(dt) { // the one they already have: two Sentinels carry them off, alive, into the fog
    const c = G.enemies.carrier?.carry; if (!c || !all[c.person] || G.people.by[c.person]) { if (taken) { off(taken); taken = null; } return; } const f = all[c.person]; c.drawn = true; const C = G.camera.position; if (Math.hypot(c.pos.x - C.x, c.pos.z - C.z) > FOG) { off(f); taken = f; return; } const fresh = taken !== f; taken = f; f.b.show(Math.min(1, f.b.lod.length - 1)); f.on = true; f.m.pose('lift', 6); if (fresh) f.m.snap();
    const s = Math.sin(c.yaw), k = Math.cos(c.yaw); m4.makeBasis(u.set(-s, 0, -k), t.set(-k, .18, s).normalize(), zz.set(-s * .18, -1, -k * .18).normalize()); Object.assign(f.inp, { vf: 0, vr: 0, speed: 0, wet: 0, free: true, lookY: Math.sin(f.m.t * .9) * .9, lookP: .3, fear: .8, talk: 0, hands: 1, kick: .8, aimP: 0 }); lie(f, m4); f.m.update(f.inp, dt); f.b.commit(); t.copy(f.m.P[0]).applyMatrix4(m4); m4.setPosition(c.pos.x - t.x, c.pos.y + .05 - t.y, c.pos.z - t.z); f.b.placeM(m4);
  }
  function climb(dt) { // over the edge and down the ladder: their hands are the last thing you see
    if (!boat) return; const f = all[boat.id], b = boat; b.t += dt; if (b.t > 3.2 || !f) { if (f) off(f); boat = null; return; } const k = b.t, y = k < .5 ? 0 : -(k - .5) * .72 - Math.max(0, Math.sin(k * 6)) * .05, fw = Math.min(1, k * 1.8) * .7; f.b.show(Math.min(1, f.b.lod.length - 1)); f.on = true; f.m.pose('ladder', 7); Object.assign(f.inp, { vf: 0, vr: 0, speed: 0, wet: 0, free: false, lookY: 0, lookP: k > 1.2 ? .4 : -.4, fear: .4, talk: 0, kick: k > .5 ? 1.4 : 0, down: null, hands: 0 }); f.m.update(f.inp, dt); f.b.commit(); const yaw = Math.PI / 2; b.yaw += wrap(yaw - b.yaw) * (1 - Math.exp(-7 * dt)); f.b.place(b.x + fw, y, b.z, b.yaw);
  }
  metro?.init({ all, talk, off });
  const api = {
    all, button, muzzle: (id, o) => metro?.muzzle(id, o) || null, act: (id, name, gun) => metro?.act(id, name, gun), HOLD, get talking() { return talk.t > 0 ? talk.id : null; },
    update(dt) {
      if (!dt) return; talk.t -= dt; metro?.update(dt); const P = G.people; for (const id in all) { const f = all[id], p = P.by[id]; if (p && p.held && f.b.view) { held = f; carried(f, p, dt); } else { if (f.last === 'held') { f.last = null; f.on = null; f.armsFor = null; f.b.show(-1); holdT = 0; } if (!p || p.state === 'gone') { if (f !== taken && boat?.id !== id) off(f); } else person(f, p, dt); } }
      if (held && !P.carried) { held = null; } if (!P.carried) arms.visible = false; away(dt); climb(dt);
      if (button) { const b = P.by.button; if (!b || b.state === 'gone') button.show(false); else { const w = talk.t > .3 && talk.id ? talk.id === 'kade' ? G.player : P.by[talk.id] : null; button.update(b, dt, w && w.pos && w !== b && Math.hypot(w.pos.x - b.pos.x, w.pos.z - b.pos.z) < 12 && Math.sin(talk.t * 1.1) > -.2 ? w.pos : null); } }
    },
  };
  return api;
}
const REST = { thumb: [6, 8, 10, 8], index: [22, 2, 26, 14], middle: [24, 0, 28, 14], ring: [24, -1, 28, 14], pinky: [22, -3, 26, 14] };
