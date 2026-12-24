// The people of the prologue: Mum in bed six, and Grace, one nurse for eleven beds. folk.js is for people who fight, follow and are carried; these two only have to be believed.
import * as THREE from 'three'; import { loadFolk, FolkBody, B } from './body.js'; import { Motion, def, wrap } from './motion.js';
const { clamp } = THREE.MathUtils, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), D = Math.PI / 180;
// propped on two pillows: hips in the dip of the mattress, legs straight under the blanket, hands on top of it
const LEG = s => ({ f: [.01 + s, .47, .90], k: [.1, 1, .1], b: -58, y: 10 });
def('bed', { hy: .69, hp: -47, sp: 7, cp: 9, np: 20, dp: 12, sh: .15, L: { a: [-.20, -.54, .50], e: [.42, -.9, -.35], f: [-.72, -.45, .5], p: [.05, .8, .55] }, R: { a: [-.25, -.50, .53], e: [.42, -.9, -.35], f: [-.80, -.35, .4], p: [.05, .8, .55] }, l: LEG(0), r: LEG(.01) });
def('bedSit', { hp: -36, sp: 9, cp: 9, np: 12, dp: 6, sh: .2, L: { a: [.14, -.72, .30], e: [.5, -.6, -.7], f: [.2, -.6, .75], p: [.1, .85, .5] } }, 'bed'); // up on one elbow: the lights went
def('bedReach', { hp: -35, hr: 3, sp: 9, sr: -4, cp: 8, cw: 10, np: 12, dp: 6, sh: .2, L: { a: [.56, -.40, .42], e: [.6, -.8, -.1], f: [.80, -.12, .58], p: [-.3, .85, .3] } }, 'bed'); // her hand held out to him over the edge of the bed
// Grace
def('nurse', { sp: 3, cp: 4, np: 4, L: { a: [-.24, -.60, .30], e: [.9, -.4, -.3], f: [-.85, .05, .3], p: [.1, .3, .9] }, R: { a: [-.20, -.62, .34], e: [.9, -.4, -.3], f: [-.85, .0, .3], p: [.1, .3, .9] }, l: { f: [.02, 0, .03] }, r: { f: [.06, 0, .06], y: 12 } });
def('chart', { hz: .02, hp: 8, sp: 9, cp: 11, np: 18, dp: 10, R: { a: [-.06, -.60, .56], e: [.8, -.4, -.5], f: [-.45, -.45, .75], p: [.2, .75, .5] }, L: { a: [.02, -.66, .52], e: [.8, -.3, -.6], f: [-.35, -.25, .9], p: [.2, .95, .1] }, l: { f: [.03, 0, .05] }, r: { f: [.07, 0, -.05], y: 12 } }); // writing at the desk
def('pumpcare', { hp: 7, sp: 8, cp: 7, np: 6, dp: 4, R: { a: [.02, -.18, .72], e: [.8, -.7, -.2], f: [-.12, .1, .95], p: [.2, .9, .1] }, L: { a: [-.04, -.46, .60], e: [.8, -.5, -.3], f: [-.3, .1, .9], p: [.2, .9, .2] }, l: { f: [.03, 0, .07] }, r: { f: [.07, 0, -.06], y: 12 } }); // one hand on the pump, one on the line
def('hold', { hp: 5, sp: 7, cp: 6, np: 2, dp: 0, sh: .5, R: { a: [-.14, -.42, .60], e: [.9, -.5, -.2], f: [-.3, .15, .9], p: [.75, .3, .5] }, L: { a: [-.12, -.50, .54], e: [.9, -.5, -.2], f: [-.3, .15, .9], p: [.75, .3, .5] }, l: { f: [.05, 0, .09] }, r: { f: [.10, 0, -.09], y: 18 } }); // a plug that will not stay in unless two hands keep it there
def('shoulder', { hr: -2, sp: 6, cp: 6, np: 9, dp: 6, R: { a: [.05, -.44, .66], e: [.8, -.6, -.2], f: [-.1, -.15, .95], p: [.1, .95, .2] } }, 'nurse');

// she never leaves the bed: what is under the blanket is not drawn, so no knee or hem can come through it
function tuck(src) {
  const cut = src.bind[B.thighL].y - .075; for (const g of src.lod) {
    const P = g.attributes.position, J = g.attributes.skinIndex.array, W = g.attributes.skinWeight.array, ix = g.index.array, out = [], under = i => { if (P.getY(i) > cut) return false; let arm = 0; for (let k = 0; k < 4; k++) { const j = J[i * 4 + k]; if (j >= B.clavL && j <= B.handR) arm += W[i * 4 + k]; } return arm < 100; };
    for (let i = 0; i < ix.length; i += 3) if (!(under(ix[i]) || under(ix[i + 1]) || under(ix[i + 2]))) out.push(ix[i], ix[i + 1], ix[i + 2]); g.setIndex(new THREE.BufferAttribute(new Uint16Array(out), 1));
  }
}
const DESK = [.15, 14.02, 0], BED = [4.62, 4.88, -68 * D], DAWN = [5.42, 4.84, -150 * D], MUM = { x: 6.13, y: 0, z: 6, yaw: 90 * D };
const WAY = { bed: [[-1.42, 14.02], [-1.42, 11.3], [1.7, 7.9], [3.5, 5.0]], desk: [[3.5, 5.0], [1.7, 7.9], [-1.42, 11.3], [-1.42, 14.02]], dawn: [[-1.42, 14.02], [-1.42, 11.3], [1.7, 7.9], [3.5, 5.0]] };
export async function createColdFolk(G) {
  let data; try { data = await loadFolk(G, 'folk0'); } catch (e) { console.info('people: prologue set not there yet'); return null; }
  tuck(data.people.mum); const light = G.mobile || G.settings.quality === 'low', ev = G.events, V = () => new THREE.Vector3(), talk = { id: null, t: 0 }, mouth = V();
  const mk = id => { const b = new FolkBody(data.people[id], data.mat, G.scene, null), m = new Motion(b, id); return { id, b, m, x: 0, y: 0, z: 0, yaw: 0, on: null, gt: 1, gy: 0, gp: 0, inp: { vf: 0, vr: 0, speed: 0, wet: 0, lookY: 0, lookP: 0, fear: 0, talk: 0, quick: 5, aimP: 0, hands: .5, tilt: 0, free: false, kick: 0, down: null, hand: [[0, 0, 0], [0, 0, 0]] } }; };
  const all = { mum: mk('mum'), grace: mk('grace') }, { mum, grace } = all; Object.assign(mum, MUM); let path = null, at = 'desk', goal = DESK, step = 0, foot = 0, sp = 0, asleep = 0, reach = 0, ask = 0, stage = -1;
  Object.values(all).forEach((f, i) => f.b.place(i * .8 - .4, 0, G.camera.position.z - 3.4, Math.PI)); // seen once while the picture is still black, so that nothing is built during play
  const NAME = { MUM: 'mum', GRACE: 'grace', 'YOUNG KADE': 'kade' }, say = o => { talk.id = NAME[o.who] || null; talk.t = o.dur || 3; }; ev.on('mission:radio', say); ev.on('story:line', say);
  const go = (to, how) => { if (at === to) return; at = to; path = (WAY[to] || []).map(p => [...p]); goal = { desk: DESK, bed: BED, dawn: DAWN }[to]; path.push([goal[0], goal[1]]); if (how) { path = null; [grace.x, grace.z, grace.yaw] = goal; sp = 0; } };
  ev.on('cold:dark', () => { go('bed'); reach = 0; }); ev.on('cold:scarf', () => { reach = 1.6; }); ev.on('cold:ask', () => { ask = 1; }); ev.on('cold:miss', () => { grace.m.jolt(.5); mum.m.jolt(.35); }); ev.on('cold:dawn', () => { ask = 0; go('dawn', true); });
  const near = f => Math.hypot(f.x - G.camera.position.x, f.z - G.camera.position.z);
  function gaze(f, dt, tx, ty, tz, lim = 1.3) { const I = f.inp; if (tx === null) { if ((f.gt -= dt) < 0) { f.gt = 1.5 + Math.random() * 4; f.gy = (Math.random() - .5) * 1.1; f.gp = (Math.random() - .6) * .3; } I.lookY = f.gy; I.lookP = f.gp; return; } const h = f.m.P[B.head], ex = tx - f.x, ez = tz - f.z; I.lookY = clamp(wrap(Math.atan2(-ex, -ez) - f.yaw), -lim, lim); I.lookP = clamp(Math.atan2(ty - (f.y + h.y + .08), Math.max(.6, Math.hypot(ex, ez))), -.8, .7); }
  function draw(f, dt) { const d = near(f), I = f.inp; if (d > (light ? 26 : 34)) { if (f.on !== null) { f.b.show(-1); f.on = null; } return false; } f.b.show(Math.min(light ? d < 4.5 ? 0 : 1 : d < 5 ? 0 : d < 13 ? 1 : 2, f.b.lod.length - 1)); I.talk = damp(I.talk, talk.t > .25 && talk.id === f.id ? 1 : 0, 7, dt); if (f.on === null) { f.m.snap(); f.on = true; } f.m.update(I, dt); f.b.commit(); f.b.place(f.x, f.y, f.z, f.yaw); return true; }
  function mumTick(dt, s, dark) {
    const C = G.camera.position, d = near(mum), I = mum.inp, me = talk.t > 0 && talk.id === 'mum', him = talk.t > 0 && talk.id === 'kade'; if (reach > 0) reach -= dt; const close = d < 3.4;
    const hand = G.mission.step === 4 && s === 0 && close || reach > 0; mum.m.pose(hand ? 'bedReach' : dark && s === 0 || s === 4 && d < 5 ? 'bedSit' : 'bed', hand ? 3.2 : 1.8);
    const see = me || him || close || G.mission.intro === false && s === 0 && d < 7; if (talk.t > 0 && talk.id === 'grace' && !close) gaze(mum, dt, grace.x, 1.5, grace.z, 1.1); else if (see) gaze(mum, dt, C.x, C.y, C.z, 1.25); else gaze(mum, dt, null); I.fear = damp(I.fear, dark && s === 0 ? .12 : .03, 2, dt); I.quick = 3.5; const T = mum.m.t; I.hand[1][1] = Math.sin(T * .9) * .008; I.hand[0][1] = Math.sin(T * 1.5) * .006; I.hands = .35; I.tilt = me || close ? -4 : 0;
  }
  function graceTick(dt, s, dark) {
    const C = G.camera.position, I = grace.inp, T = grace.m.t, d = near(grace), me = talk.t > 0 && talk.id === 'grace'; let want = 0, fwd = 0;
    if (path) { // along the ward: she never runs, because eleven people would hear it
      const p = path[0], dx = p[0] - grace.x, dz = p[1] - grace.z, l = Math.hypot(dx, dz), last = path.length === 1; want = last ? Math.min(1.5, .25 + l * 2.2) : 1.5; const to = Math.atan2(-dx, -dz), off = wrap(to - grace.yaw); grace.yaw += off * (1 - Math.exp(-6.5 * dt)); want *= clamp(1.25 - Math.abs(off) * .9, .1, 1);
      if (l < (last ? .05 : .38)) { path.shift(); if (!path.length) path = null; } sp = damp(sp, want, 5, dt); const k = Math.min(sp * dt, l); if (l > 1e-4) { grace.x += dx / l * k; grace.z += dz / l * k; fwd = Math.cos(off) * sp; }
      if ((step += sp * dt) > .66) { step = 0; foot ^= 1; ev.emit('cold:nurse', { pos: { x: grace.x, y: 0, z: grace.z }, foot }); }
    } else { sp = damp(sp, 0, 8, dt); const face = me && d < 6 && at === 'bed' ? grace.yaw + clamp(wrap(Math.atan2(-(C.x - grace.x), -(C.z - grace.z)) - goal[2]) * .45, -.8, .8) - (grace.yaw - goal[2]) : goal[2]; grace.yaw += wrap(face - grace.yaw) * (1 - Math.exp(-3.2 * dt)); }
    const moving = sp > .3; grace.m.pose(moving ? 'walk' : at === 'desk' ? s === 4 ? ask ? 'hold' : 'nurse' : dark || me ? 'nurse' : 'chart' : at === 'dawn' ? 'pumpcare' : me ? 'nurse' : 'pumpcare', moving ? 7 : 3.4); I.vf = fwd; I.speed = sp; const him = talk.t > 0 && talk.id === 'kade';
    if (!moving && (me || him) && d < 15 || !moving && s === 4) gaze(grace, dt, C.x, C.y, C.z); else if (at === 'bed' && !moving) d < 2.2 ? gaze(grace, dt, C.x, C.y, C.z) : gaze(grace, dt, 6.05, 1.3, 4.75); else if (at === 'desk' && !moving && !dark) { I.lookY = Math.sin(T * .3) > .8 ? .5 : 0; I.lookP = I.lookY ? .1 : -.25; } else gaze(grace, dt, null);
    const h = I.hand[1]; if (at === 'desk' && !dark && s === 0 && !moving) { const u = T * .5 % 1; h[0] = -.08 + u * .16 + Math.sin(T * 17) * .005; h[1] = Math.sin(T * 23) * .006; h[2] = u > .85 ? -.03 : 0; } else h[0] = h[1] = h[2] = 0; I.fear = damp(I.fear, ask ? .22 : dark ? .10 : 0, 2, dt); I.quick = 6; I.hands = me ? .7 : .3;
    // he cannot walk through her
    const P = G.player.pos, ax = P.x - grace.x, az = P.z - grace.z, a = Math.hypot(ax, az), R = .46; if (a < R && a > 1e-3 && !G.player.frozen) { const k = (R - a) / a * (1 - Math.exp(-18 * dt)); P.x += ax * k; P.z += az * k; }
  }
  const api = {
    all, get talking() { return talk.t > 0 ? talk.id : null; },
    where(id) { const f = all[id]; if (!f) return null; if (f.on === null) return mouth.set(f.x, id === 'mum' ? 1.2 : 1.5, f.z).clone(); const h = f.m.P[B.head], s = Math.sin(f.yaw), c = Math.cos(f.yaw); return V().set(f.x + h.x * c + h.z * s, f.y + h.y + .05, f.z - h.x * s + h.z * c); },
    update(dt) {
      if (!dt) return; const M = G.mission, s = M.stage ?? 0, dark = (G.power?.v.ward ?? 1) < .4; talk.t -= dt;
      if (s !== stage || M.done && at !== 'dawn') { if (s !== stage) { stage = s; ask = 0; reach = 0; go(s === 0 ? 'desk' : s === 4 ? 'desk' : 'bed', true); if (s === 0 || s === 4) { at = 'desk'; path = null; [grace.x, grace.z, grace.yaw] = DESK; goal = DESK; } } else go('dawn'); }
      if (draw(mum, dt)) mumTick(dt, s, dark); if (near(grace) < 40) { graceTick(dt, s, dark); draw(grace, dt); } else draw(grace, dt);
    },
  };
  return api;
}
