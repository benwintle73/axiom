// People of chapter 3, loaded only there: Reyes, Okoro's crew out of the rain, a child who draws, and a rifle for whoever stands at a post.
// folk.js still draws everybody; this says what they are doing: a home by day, a defence by night. Until assets/models/folk3.bin exists it stays out of the way.
import * as THREE from 'three';
import { loadFolk, FolkBody, B } from './body.js';
import { Motion, def, wrap } from './motion.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), { clamp } = THREE.MathUtils, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), D = Math.PI / 180;
const FL = { f: [.02, 0, .02] }, HEEL = { f: [.03, .02, -.36], k: [.24, -.1, 1], b: 74, y: -4 };
// at the sandbags
def('guard', { sp: 6, cp: 7, np: -2, sh: .25, gun: 1, gx: .07, gy: -.22, gz: .36, ga: -26, gb: 16, l: { f: [.11, 0, .16], y: 2 }, r: { f: [.16, 0, -.14], y: 28 } });
def('fire', { hy: .955, hp: 3, sp: 7, cp: 8, np: 11, dp: 2, dr: -9, sh: .55, gun: 1, gx: .11, gy: .11, gz: .42, ga: 0, gb: 0, l: { f: [.10, 0, .26], y: 0 }, r: { f: [.17, 0, -.20], y: 32 } });
def('duck', { hy: .50, hz: -.04, hp: 16, sp: 20, cp: 14, np: 8, dp: 12, sh: 1, gun: 1, gx: .04, gy: -.20, gz: .26, ga: 52, gb: 22, l: { f: [.10, 0, .30], k: [.20, 1, .7], y: 8 }, r: { f: [.06, .02, -.42], k: [.18, -.2, 1], b: 72 } });
def('port', { sp: 6, cp: 5, np: -4, sh: .2, gun: 1, gx: .02, gy: -.34, gz: .32, ga: 34, gb: 44 });
// hurt: sitting where they fell, a hand pressed to the side
def('hurt', { hy: .19, hz: -.06, hx: -.02, hp: -13, hr: 5, sp: 12, sr: -7, cp: 14, cr: -5, np: 14, dp: 10, dr: 8, sh: .5, L: { a: [-.30, -.60, .20], e: [.95, -.3, -.2], f: [-.92, -.15, .3], p: [-.05, .15, 1] }, R: { a: [.34, -.72, -.10], e: [.7, .1, -.7], f: [.5, -.35, .4], p: [0, 1, .1] }, l: { f: [.05, 0, .50], k: [.25, 1, .2], b: -4, y: 10 }, r: { f: [.10, .01, .90], k: [.2, 1, .1], b: -26, y: 22 } });
def('hurtUp', { np: -2, dp: -6, R: { a: [-.02, -.10, .80], e: [.6, -.8, -.1], f: [-.1, .35, .9], p: [.85, .1, .2] } }, 'hurt'); // a hand held out to be taken
def('rise', { hy: .60, hz: .02, hp: 24, sp: 20, cp: 12, np: -6, sh: .5, L: { a: [-.26, -.60, .24], e: [.95, -.3, -.2], f: [-.9, -.15, .3], p: [-.05, .15, 1] }, R: { a: [.02, -.40, .66], e: [.6, -.7, -.3], f: [-.1, .1, .9], p: [.85, .1, .2] }, l: { f: [.10, 0, .30], k: [.18, .9, .8], y: 6 }, r: { f: [.08, .02, -.36], k: [.18, -.2, 1], b: 66 } });
def('hobble', { hy: .93, hp: 8, hr: 4, sp: 14, sr: -8, cp: 11, np: 2, dp: 4, sh: .5, L: { a: [-.32, -.60, .20], e: [.95, -.3, -.2], f: [-.92, -.15, .3], p: [-.05, .15, 1] }, R: { a: [.26, -.84, .10], f: [-.05, -.95, .3] } });
// a home
def('write', { hz: .03, sp: 3, cp: 3, np: 4, dp: -2, dr: -5, sw: 4, R: { a: [-.02, .10, .66], e: [.75, -.75, -.1], f: [-.35, .55, .75], p: [-.75, -.35, .5] }, L: { a: [-.12, -.52, .40], e: [.7, -.6, -.4], f: [-.55, .25, .8], p: [.25, .85, -.25] }, l: { f: [.03, 0, .05] }, r: { f: [.07, 0, -.05], y: 14 } });
def('book', { hr: -3, sr: 3, sp: 4, cp: 5, np: 6, R: { a: [-.16, -.46, .46], e: [.7, -.6, -.3], f: [-.5, -.1, .8], p: [.0, -.8, .5] }, L: { a: [-.14, -.50, .42], e: [.7, -.6, -.4], f: [-.55, .25, .8], p: [.25, .85, -.25] }, l: FL, r: { f: [.07, 0, .06], y: 14 } }); // the notebook open, pencil ready
def('bookLow', { hr: -3, sr: 3, sp: 3, cp: 3, np: 3, R: { a: [.10, -.86, .14], f: [-.08, -.92, .3] }, L: { a: [-.20, -.38, .30], e: [.8, -.7, -.2], f: [-.8, .3, .35], p: [-.05, .05, 1] }, l: FL, r: { f: [.07, 0, .06], y: 14 } }); // held to the chest while he listens
def('tend', { hz: -.08, hp: 22, sp: 18, cp: 12, np: -2, dp: 6, sh: .2, L: { a: [-.06, -.66, .56], e: [.8, -.2, -.5], f: [-.35, -.45, .85], p: [.3, .75, .4] }, R: { a: [-.04, -.62, .62], e: [.8, -.2, -.5], f: [-.35, -.45, .85], p: [.3, .75, .4] }, l: { f: [.06, 0, .10] }, r: { f: [.08, 0, -.06], y: 14 } });
def('work', { hp: 5, sp: 11, cp: 11, np: 14, dp: 8, sh: .2, L: { a: [-.14, -.52, .54], e: [.8, -.45, -.4], f: [-.5, -.2, .85], p: [.35, .75, .3] }, R: { a: [-.12, -.50, .56], e: [.8, -.45, -.4], f: [-.5, -.25, .8], p: [.45, .7, .3] }, l: FL, r: { f: [.08, 0, .05], y: 12 } });
def('cook', { hr: -3, sp: 6, cp: 7, np: 12, dp: 6, L: { a: [.02, -.56, .46], e: [.7, -.4, -.6], f: [-.3, -.2, .95], p: [.6, .7, .1] }, R: { a: [-.08, -.38, .54], e: [.85, -.4, -.3], f: [-.45, -.45, .7], p: [.45, .2, .8] }, l: FL, r: { f: [.08, 0, .06], y: 14 } });
def('draw', { hy: .30, hz: -.12, hp: 30, sp: 26, cp: 22, np: 4, dp: 14, L: { a: [.12, -.80, .52], e: [.8, 0, -.6], f: [-.1, -.35, .9], p: [.1, .95, .3] }, R: { a: [-.16, -.70, .66], e: [.8, -.1, -.5], f: [-.4, -.55, .75], p: [.35, .55, .6] }, l: HEEL, r: HEEL });
def('drawUp', { hp: 12, sp: 8, cp: 6, np: 0, dp: -6, L: { a: [-.06, -.66, .40], e: [.8, -.2, -.5], f: [-.4, -.5, .75], p: [.2, .8, .5] }, R: { a: [-.06, -.62, .46], e: [.8, -.2, -.5], f: [-.4, -.4, .8], p: [.2, .7, .5] } }, 'draw');
def('sleep', { hy: .135, hp: -88, sp: 3, cp: 5, np: 12, dp: 6, dr: 9, L: { a: [-.30, -.52, .26], e: [.95, -.1, .1], f: [-.95, -.1, .1], p: [0, .1, 1] }, R: { a: [-.22, -.58, .30], e: [.95, -.1, .1], f: [-.95, -.05, .1], p: [0, .1, 1] }, l: { f: [.03, .07, .985], k: [.2, 1, 0], b: -62, y: 16 }, r: { f: [.05, .07, .96], k: [.3, 1, 0], b: -58, y: 24 } });
def('still', { sp: 0, cp: 0, np: 0, dp: 0, sh: .12, L: { a: [.13, -.965, .02], f: [0, -1, .06], p: [1, 0, 0] }, R: { a: [.13, -.965, .02], f: [0, -1, .06], p: [1, 0, 0] }, l: { f: [.0, 0, 0], y: 4 }, r: { f: [.0, 0, 0], y: 4 } });

// where a day finds them: [x, z, yaw, what they are at]
const DAY = { reyes: [2.75, -25.62, 180, 'write'], lena: [-12.5, -16.3, 180, 'work'], ilse: [-21.62, -16.5, 90, 'tend'], teo: [-23, -16.6, 180, 'sleep'], rana: [23.0, -15.62, 180, 'cook'], oyelaran: [21.8, -20.6, -130, null], crew2: [-12.5, -16.3, 180, 'work'] }; // Sol only minds the workshop when Lena is the one who is missing
const BED = .60, CREW = new Set(['okoro', 'crew1', 'crew2']), CALM = new Set(['still', 'fire', 'guard', 'duck', 'sleep']);
export async function createMetro(G) {
  let data; try { data = await loadFolk(G, 'folk3'); } catch (e) { console.info('people: chapter 3 set not there yet'); return null; }
  const people = { ...data.people }, src = { noor: people.noor, rifle: people.rifle }; delete people.noor; delete people.rifle;
  const ev = G.events, mat = data.mat, light = G.mobile || G.settings.quality === 'low'; let F = null, talk = null, day = false, alarm = false, fight = false, count = false, bang = 3;
  const padOf = id => { const L = G.posts?.list; if (L) for (const p of L) if (p.who === id) return p; return null; };
  // ---- the rifle: one plain mesh each, in the hands, on the back or on the ground beside them
  const grip = src.rifle.bind[B.prop].clone(), tip = V(); { const p = src.rifle.lod[0].attributes.position; let z = 9; for (let i = 0; i < p.count; i++) if (p.getZ(i) < z) { z = p.getZ(i); tip.fromBufferAttribute(p, i); } tip.x = grip.x; tip.sub(grip); }
  const guns = {}, tp = V(), tq = Q(), q1 = Q(), v1 = V(), m1 = new THREE.Matrix4(), ONE = V(1, 1, 1), basis = (x, y, z) => Q().setFromRotationMatrix(m1.makeBasis(x, y, z));
  const zB = V(.46, -.89, 0).normalize(), QB = basis(V(0, 0, 1), V().crossVectors(zB, V(0, 0, 1)), zB), QG = basis(V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1)); // slung: the muzzle over the left shoulder. Laid down: on its side
  for (const id of ['okoro', 'crew1', 'crew2', 'lena', 'rana', 'idris', 'ilse']) { const o = new THREE.Mesh(src.rifle.lod[0], mat); o.name = 'rifle'; o.matrixAutoUpdate = false; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; G.scene.add(o); guns[id] = { o, mode: null, k: 1, p: V(), q: Q(), p0: V(), q0: Q(), M: new THREE.Matrix4(), on: true }; o.matrix.makeTranslation(0, 0, G.camera.position.z - 4); o.matrixWorld.copy(o.matrix); }
  const mode = (id, f, p) => { const a = f.act; if (a === 'hurt' || a === 'hurtUp') return 'ground'; if (f.gun) return 'hands'; return CREW.has(id) && !f.out ? 'back' : null; };
  function gun(f, p, h, dc, fresh) {
    const g = guns[p.id]; if (!g) return; const w = mode(p.id, f, p), m = f.m; if (!w) { g.o.visible = false; g.mode = null; return; }
    if (w === 'hands') { if (!m.gq) return; tq.copy(m.gq); tp.copy(m.gp); } else if (w === 'back') { const q = m.Q[B.chest]; tq.copy(q).multiply(QB); tp.set(.075, -.10, p.id === 'crew1' ? .235 : .215).applyQuaternion(q).add(m.P[B.chest]); } else { tq.copy(QG); tp.set(.46, .035, -.10); }
    if (g.mode !== w) { g.k = g.mode && !fresh ? 0 : 1; g.p0.copy(g.p); g.q0.copy(g.q); g.mode = w; } if (g.k < 1) { g.k = Math.min(1, g.k + h * 2.6); const k = g.k * g.k * (3 - 2 * g.k); tp.lerpVectors(g.p0, tp, k); tp.y += Math.sin(k * Math.PI) * .05; q1.copy(tq); tq.copy(g.q0).slerp(q1, k); }
    g.p.copy(tp); g.q.copy(tq); v1.copy(grip).negate().applyQuaternion(tq).add(tp); g.M.compose(v1, tq, ONE); const o = g.o; o.geometry = src.rifle.lod[dc < 6 ? 0 : src.rifle.lod.length - 1]; o.matrix.multiplyMatrices(f.b.lod[0].matrix, g.M); o.matrixWorld.copy(o.matrix); o.visible = dc < 40;
  }
  // ---- the child on the floor
  const nb = new FolkBody(src.noor, mat, G.scene, null), nm = new Motion(nb, 'noor'), noor = { on: null, x: 7.5, z: -22.7, yaw: 18 * D, act: 'draw', t: 3, inp: { vf: 0, vr: 0, speed: 0, wet: 0, lookY: 0, lookP: -.5, fear: 0, talk: 0, quick: 5, aimP: 0, hands: 1, tilt: 0, free: false, kick: 0, down: null, hand: [null, [0, 0, 0]] } }; nb.place(.4, 0, G.camera.position.z - 3.4, Math.PI);
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(.30, .42).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: drawing(), roughness: .95, polygonOffset: true, polygonOffsetFactor: -2 })); sheet.receiveShadow = true; sheet.name = 'drawing'; G.scene.add(sheet); { const a = noor.yaw; sheet.position.set(noor.x - Math.sin(a) * .42, .019, noor.z - Math.cos(a) * .42); sheet.rotation.y = a + .2; sheet.updateMatrixWorld(); }
  function child(dt) {
    const C = G.camera.position, d = Math.hypot(C.x - noor.x, C.z - noor.z), on = G.mission.stage >= 3 && d < 40 && !G.mission.done; sheet.visible = on; if (!on) { if (noor.on !== null) { nb.show(-1); noor.on = null; } return; }
    const I = noor.inp, T = nm.t, near = d < 3.2 && !fight; if ((noor.t -= dt) < 0) { noor.up = !noor.up; noor.t = noor.up ? 1.6 + Math.random() * 1.5 : 4 + Math.random() * 6; } const a = count ? 'still' : fight || alarm && G.mission.stage === 4 ? 'cower' : near || noor.up ? 'drawUp' : 'draw'; nm.pose(a, a === 'cower' ? 7 : 4); nb.show(Math.min(d < (light ? 4.5 : 6) ? 0 : light || d < 15 ? 1 : 2, nb.lod.length - 1));
    const h = I.hand[1]; if (a === 'draw') { h[0] = Math.sin(T * 5.1) * .05 + Math.sin(T * 1.3) * .05; h[1] = Math.max(0, Math.sin(T * 2.2)) * .02; h[2] = Math.cos(T * 4.3) * .045; } else h[0] = h[1] = h[2] = 0;
    if (a === 'drawUp' && near) { I.lookY = clamp(wrap(Math.atan2(-(C.x - noor.x), -(C.z - noor.z)) - noor.yaw), -1.3, 1.3); I.lookP = clamp(Math.atan2(C.y - .75, Math.max(.5, d)), -.4, .8); } else { I.lookY = 0; I.lookP = a === 'draw' ? -.25 : count ? 0 : -.1; } I.fear = damp(I.fear, a === 'cower' ? .8 : 0, 3, dt); if (noor.on === null) { nm.snap(); noor.on = true; } nm.update(I, dt); nb.commit(); nb.place(noor.x, 0, noor.z, noor.yaw);
  }
  // ---- what each of them is doing
  const hand = { write: (T, h) => { const u = T * .42 % 1, w = u < .8 ? 1 : 0; h[0] = -.16 + Math.min(u, .8) * .34 + Math.sin(T * 17) * .006 * w; h[1] = Math.sin(T * 23) * .010 * w - Math.floor(T * .42 % 4) * .035; h[2] = w ? 0 : -.05; }, tend: (T, h, l) => { h[0] = Math.sin(T * 1.7) * .05; h[2] = Math.cos(T * 1.7) * .05; h[1] = Math.sin(T * 3.1) * .012; l[2] = Math.sin(T * .8) * .03; }, work: (T, h, l) => { const k = Math.sin(T * .5) > 0; h[0] = Math.sin(T * (k ? 9 : 2)) * .025; h[2] = Math.cos(T * (k ? 9 : 1.4)) * .03; l[0] = Math.sin(T * .9) * .015; }, cook: (T, h) => { h[0] = Math.cos(T * 3.4) * .055; h[2] = Math.sin(T * 3.4) * .055; h[1] = Math.sin(T * 1.1) * .01; } };
  const at = (p, d) => Math.hypot(p.pos.x - d[0], p.pos.z - d[1]) < .7;
  const lay = { x: 0, y: 0, z: 0, yaw: 0 };
  const set = (f, name, rate = 5) => { f.act = name; f.m.pose(name, rate); return true; };
  function choose(f, p, tk) {
    const id = p.id, crew = CREW.has(id), pad = p.state === 'post' || p.state === 'down' || p.state === 'walk' ? padOf(id) : null, t = G.time.t; f.gun = false; if (f.b.bare !== !!pad) f.b.bare = !!pad;
    if (f.force) { f.gun = f.force[1]; return set(f, f.force[0], 5); } // a pose asked for by a scene
    if (count) { f.gun = p.state === 'post'; return set(f, id === 'teo' ? 'sitLow' : 'still', 3); } // forty seconds in which nobody breathes
    if (p.state === 'down') { const C = G.player.pos, near = Math.hypot(C.x - p.pos.x, C.z - p.pos.z) < 2.6; f.wasDown = true; return set(f, near ? 'hurtUp' : 'hurt', 5); }
    if (p.state === 'post') { f.gun = true; if (f.wasDown) { if (p.t < .75) return set(f, 'rise', 6); f.wasDown = false; } if (pad?.hitT > t - .55 && t - (f.shotT || 0) > .12) return set(f, 'duck', 11); return pad?.target?.alive ? set(f, 'fire', 9) : set(f, 'guard', 4); }
    if (p.state === 'walk') { if (f.out) return set(f, 'hobble', 5); if (pad || crew && (alarm || G.mission.stage < 3)) { f.gun = true; return set(f, 'port', 6); } }
    if (f.out && p.state === 'idle') return set(f, 'hurt', 4);
    if (p.speed > .35) { f.act = null; return crew || id === 'reyes' ? set(f, 'walk', 6) : false; }
    if (id === 'crew2' && day && !alarm && at(p, DAY.crew2)) return set(f, 'work', 4);
    if (crew) { const slung = day && !alarm && id !== 'crew1'; f.gun = !slung; return set(f, slung ? id === 'okoro' ? 'hip' : 'stand' : fight ? 'guard' : 'ready', 3.5); }
    const d = DAY[id]; if (day && !alarm && d && d[3] && at(p, d)) { const busy = talk.t > .1 && (talk.id === id || id === 'reyes' && talk.id === 'kade') && id !== 'teo'; f.busy = busy; if (!busy) return set(f, d[3], 4); return set(f, id === 'reyes' ? /4|5/.test(talk.line) ? 'bookLow' : 'book' : 'stand', 4); }
    if (fight && id !== 'reyes' && !(id === 'idris')) { f.act = 'cower'; if (id === 'teo') return set(f, 'sitHide', 6); return set(f, (Math.sin(p.seed * 40 + t * .21) > .1 || id === 'pip') ? 'cower' : id === 'rana' ? 'hug' : 'worry', 6); }
    if (id === 'reyes') return set(f, G.mission.done ? 'book' : 'bookLow', 4); f.act = null; return false;
  }
  function gaze(f, p, d, tk) {
    const I = f.inp, a = f.act; if (count) { I.lookY = 0; I.lookP = .02; return 2; } if (a === 'sleep') { I.lookY = .25; I.lookP = 0; return 2; }
    const pad = p.state === 'post' && padOf(p.id), e = pad?.target; if (e?.alive) { const x = e.pos.x - p.pos.x, z = e.pos.z - p.pos.z; I.lookY = clamp(wrap(Math.atan2(-x, -z) - p.yaw), -.5, .5); I.lookP = Math.atan2(e.pos.y + (e.aimY || 1.2) - 1.4, Math.max(1, Math.hypot(x, z))); return 14; }
    if (hand[a] && !f.busy && (d > 2.4 || a === 'write')) { I.lookY = a === 'write' ? .05 : 0; I.lookP = a === 'write' ? .02 : -.35; if (f.hold && d < 5) I.lookY = clamp(wrap(Math.atan2(-(G.camera.position.x - p.pos.x), -(G.camera.position.z - p.pos.z)) - f.yaw), -1.1, 1.1); return 4; } if (a === 'hurt') { I.lookP = -.3; I.lookY *= .5; } if (f.turn > .01 && d < 8) I.lookY = clamp(wrap(Math.atan2(-(G.camera.position.x - p.pos.x), -(G.camera.position.z - p.pos.z)) - f.yaw), -1.3, 1.3); return 0; // already turned to you: the head only does the rest
  }
  return {
    people, mat, choose, gaze, calm: p => count || CALM.has(F?.[p.id]?.act),
    init(o) { F = o.all; talk = o.talk; for (const id in F) F[id].inp.hand = [[0, 0, 0], [0, 0, 0]];
      const each = fn => { for (const p of G.people.list) if (F[p.id]) fn(F[p.id], p); };
      ev.on('mission:stage', ({ stage }) => { day = stage === 3; alarm = fight = count = false; for (const id in F) { F[id].out = F[id].wasDown = false; F[id].act = F[id].force = null; } });
      ev.on('home:start', () => { day = true; for (const id in DAY) { const p = G.people.by[id], d = DAY[id]; if (id === 'crew2' && G.people.by.lena) continue; if (!p || p.state !== 'idle' || p.speed > .1) continue; p.pos.set(d[0], 0, d[1]); p.yawT = d[2] * D; p.yaw = p.yawT; if (F[id]) F[id].on = null; } });
      ev.on('home:alarm', () => { alarm = true; each((f, p) => { if (!CREW.has(p.id)) f.m.jolt(.7); const d = DAY[p.id]; if (p.id === 'teo' && d && at(p, d)) { p.pos.set(-10.4, 0, -23); f.on = null; } }); });
      ev.on('defence:start', () => { alarm = true; each((f, p) => f.m.jolt(CREW.has(p.id) ? .4 : 1.1)); }); ev.on('defence:wave', () => { fight = true; }); ev.on('defence:count', () => { count = true; fight = false; }); ev.on('defence:leave', () => { count = false; }); ev.on('home:after', () => { day = alarm = fight = count = false; });
      ev.on('post:fire', ({ pad }) => { const f = pad.who && F[pad.who]; if (f) { f.m.fire(pad.who === 'okoro' ? 1.2 : .9); f.shotT = G.time.t; } }); ev.on('post:hit', ({ pad, enemy }) => { const f = pad.who && F[pad.who]; if (f && G.time.t - (f.hurtT || 0) > .5) { f.hurtT = G.time.t; f.m.jolt(.6); } }); ev.on('post:out', ({ pad }) => { const f = F[pad.who]; if (f) f.out = true; });
    },
    set(f, p, I, h) {
      const H = I.hand, a = f.act; H[0][0] = H[0][1] = H[0][2] = H[1][0] = H[1][1] = H[1][2] = 0; if (hand[a]) hand[a](f.m.t, H[1], H[0]); if (count) { I.fear = 0; I.aimP = 0; } else if (p.state === 'post') I.aimP = clamp(I.lookP, -.45, .6); if (f.act === 'still') I.wet = 0; if (p.state === 'down') I.speed = 0;
      if (a === 'sleep') { lay.x = -23; lay.y = BED; lay.z = -16.32; lay.yaw = 0; return lay; } const talkTo = f.busy; f.turn = damp(f.turn || 0, talkTo ? 1 : 0, 4, h); if (f.turn > .01) { const C = G.camera.position; lay.x = p.pos.x; lay.y = 0; lay.z = p.pos.z; lay.yaw = p.yaw + wrap(Math.atan2(-(C.x - p.pos.x), -(C.z - p.pos.z)) - p.yaw) * f.turn; return lay; } return null;
    },
    after(f, p, h, dc, fresh) { gun(f, p, h, dc, fresh); },
    off(f) { const g = guns[f.id]; if (g) { g.o.visible = false; g.mode = null; } },
    update(dt) { child(dt); if (fight && !count && (bang -= dt) < 0) { bang = 1.6 + Math.random() * 3.4; for (const p of G.people.list) { const f = F[p.id]; if (f && f.on && p.state === 'idle' && !CREW.has(p.id)) f.m.jolt(.25 + Math.random() * .4); } } },
    muzzle(id, o) { const g = guns[id]; if (!g || !g.o.visible || g.mode !== 'hands') return null; return o.copy(tip).add(grip).applyMatrix4(g.o.matrix); },
    act(id, name, gun = false) { const f = F[id]; if (f) f.force = name ? [name, gun] : null; }, // null: back to what they were doing
  };
}
function drawing() { // what a six-year-old draws under a city: a round machine with one eye, a woman with a torch, a sun
  const c = document.createElement('canvas'); c.width = 128; c.height = 180; const g = c.getContext('2d'); g.fillStyle = '#d9d2bd'; g.fillRect(0, 0, 128, 180); g.lineCap = 'round'; g.lineJoin = 'round'; const L = (col, w, ...p) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]); g.stroke(); }, O = (col, w, x, y, r) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); for (let a = 0; a < 6.8; a += .3) g.lineTo(x + Math.cos(a) * r * (1 + Math.sin(a * 3) * .06), y + Math.sin(a) * r); g.stroke(); };
  O('#c98a10', 3, 100, 26, 13); for (let i = 0; i < 8; i++) { const a = i * .785; L('#c98a10', 2.5, 100 + Math.cos(a) * 18, 26 + Math.sin(a) * 18, 100 + Math.cos(a) * 26, 26 + Math.sin(a) * 26); } O('#1d4f9c', 3, 34, 58, 17); O('#b8301c', 4, 34, 58, 5); L('#1d4f9c', 2.5, 18, 48, 8, 38); L('#1d4f9c', 2.5, 50, 48, 60, 38); O('#4a2a18', 3, 74, 92, 11); L('#4a2a18', 3, 74, 103, 74, 138, 62, 164); L('#4a2a18', 3, 74, 138, 86, 164); L('#4a2a18', 3, 56, 118, 74, 112, 96, 108); L('#c98a10', 3, 96, 108, 122, 96); L('#c98a10', 3, 96, 108, 122, 120); O('#b8301c', 3, 34, 120, 7); L('#b8301c', 3, 34, 127, 34, 146, 28, 162); L('#b8301c', 3, 34, 146, 41, 162); L('#b8301c', 3, 34, 134, 56, 118); for (let x = 4; x < 124; x += 7) L('#3c7a34', 2.5, x, 172, x + 3, 164);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
