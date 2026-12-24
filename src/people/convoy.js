// The people behind the glass on the road. One of them is known; the rest have been put into the same grey, and sit the way people sit who have stopped asking.
import * as THREE from 'three'; import { loadFolk, FolkBody, B } from './body.js'; import { Motion, def, wrap } from './motion.js'; import { CONVOY } from '../core/mission_country.js';
const { clamp } = THREE.MathUtils, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), D = Math.PI / 180, FLOOR = 1.50;
const LAP = { a: [-.14, -.64, .36], e: [.9, -.3, -.4], f: [-.6, -.3, .75], p: [.2, .85, .4] }, SEAT = { l: { f: [.03, 0, .42], k: [.10, 1, .6], b: 0, y: 5 }, r: { f: [.05, 0, .38], k: [.14, 1, .6], b: 0, y: 9 } };
def('van', { hy: .42, hp: 4, sp: 13, cp: 13, np: 16, dp: 13, sh: .35, L: LAP, R: LAP, ...SEAT }); def('vanLow', { sp: 20, cp: 18, np: 22, dp: 20, sh: .6 }, 'van'); def('vanSide', { sp: 9, cp: 9, np: 6, dp: 6, sr: 7, cr: 6, dr: 15 }, 'van'); // against the next shoulder
def('glass', { hy: .47, hz: .02, hp: 15, sp: 9, cp: 5, np: -3, dp: -6, sh: .25, R: { a: [.06, .06, .74], e: [.7, -.8, 0], f: [.04, 1, .12], p: [0, -.1, 1] }, L: { a: [.02, -.40, .64], e: [.8, -.5, -.3], f: [-.2, .1, 1], p: [.1, -.95, .1] }, l: { f: [.04, .02, -.44], k: [.15, -.2, 1], b: 72, y: 0 }, r: { f: [.06, .02, -.40], k: [.18, -.2, 1], b: 72, y: 0 } }); // on their knees behind the bench, one hand flat on the window
export async function createConvoyFolk(G) {
  let data; try { data = await loadFolk(G); } catch (e) { console.info('people: not there'); return null; }
  let who = 'lena'; try { who = JSON.parse(localStorage['axiom.story'] || '{}').fallen?.taken || who; } catch { } if (!['lena', 'idris', 'oyelaran'].includes(who)) who = 'lena';
  const mat = data.mat, grey = mat.clone(); grey.name = 'folk_grey'; grey.userData.noWet = true; grey.onBeforeCompile = (sh, r) => { // the same cloth on all of them; faces, hair and hands stay their own
    mat.onBeforeCompile(sh, r); sh.vertexShader = 'varying float vOwn;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n{ float o = 0.; for (int i = 0; i < 4; i++) { int j = int(skinIndex[i] + .5); if (j == ${B.head} || j == ${B.neck} || j == ${B.handL} || j == ${B.handR}) o += skinWeight[i]; } vOwn = o; }`);
    sh.fragmentShader = 'varying float vOwn;\n' + sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n{ float l = dot(diffuseColor.rgb, vec3(.3, .6, .1)); diffuseColor.rgb = mix(vec3(.30, .315, .32) * (.62 + .9 * smoothstep(0., .5, l)), diffuseColor.rgb, smoothstep(.35, .65, vOwn)); }'); }; grey.customProgramCacheKey = () => 'folk_grey';
  // x along the truck, z across it (+ is the side that passes you), which way they face, how they sit. The front of the truck is -x
  const seats = [['crew1', -2.75, .86, 0, 'van'], ['ilse', -1.95, .86, 0, 'vanLow'], ['rana', 1.35, .86, 0, 'vanSide'], ['crew2', 2.05, .86, 0, 'van'], ['crew1', 3.9, .86, 0, 'vanLow'], ['rana', -2.5, -.86, 180, 'vanLow'], ['crew2', -.9, -.86, 180, 'van'], ['ilse', 1.9, -.86, 180, 'van'], ['crew1', 3.1, -.86, 180, 'vanSide']], at = { x: -.35, z: .50 };
  const mk = (id, own, m) => { const b = new FolkBody(data.people[id], m, G.scene, null), mo = new Motion(b, id); for (const o of b.lod) o.castShadow = own; return { id, b, m: mo, gt: 1 + Math.random() * 4, inp: { vf: 0, vr: 0, speed: 0, wet: 0, lookY: 0, lookP: 0, fear: own ? .12 : .04, talk: 0, quick: 4, aimP: 0, hands: .3, tilt: 0, free: false, kick: 0, down: null } }; };
  const me = mk(who, true, mat), rest = seats.filter((s, i) => !G.mobile || i % 2 === 0).map(([id, x, z, yaw, pose]) => Object.assign(mk(id, false, grey), { x, z, yaw: yaw * D, pose })); let on = null, seen = 0;
  [me, ...rest].forEach((f, i) => { f.m.pose('stand'); f.b.place((i - 5) * .6, 0, G.camera.position.z - 4, Math.PI); f.b.show(0); }); // for the warm-up: once in front of the camera
  const light = G.mobile || G.settings.quality === 'low';
  return { me, rest, update(dt) {
    const C = G.convoy, X = C?.on ? C.x + CONVOY.cage * CONVOY.gap : 999, cam = G.camera.position, near = C?.on && Math.abs(X - cam.x) < 60 && cam.z < -150; if (!near) { if (on !== false) { for (const f of [me, ...rest]) f.b.show(-1); on = false; seen = 0; } return; }
    if (!on) { on = true; me.m.pose('vanSide'); me.m.snap(); for (const f of rest) { f.m.pose(f.pose); f.m.snap(); f.b.show(light ? 1 : 1); } me.b.show(light ? 1 : 0); }
    const h = Math.min(dt, .1), T = G.time.t, sway = Math.sin(T * 1.9) * .010 + Math.sin(T * 3.1) * .006;
    // they have been looking at the floor. Then somebody is standing by the road
    if (X < 12) seen += h; const up = seen > .1; me.m.pose(up ? 'glass' : 'vanSide', 3.2); const x = X + at.x, z = CONVOY.z + (up ? at.z : .5), yaw = Math.PI, I = me.inp, hd = me.m.P[B.head], ex = cam.x - x, ez = cam.z - z; I.lookY = up ? clamp(wrap(Math.atan2(-ex, -ez) - yaw), -1.3, 1.3) : 0; I.lookP = up ? clamp(Math.atan2(cam.y - (FLOOR + hd.y + .1), Math.hypot(ex, ez)), -.5, .4) : -.3; me.m.update(I, h); me.b.commit(); me.b.place(x, FLOOR + .02 + sway, z, yaw);
    for (const f of rest) { if ((f.gt -= h) < 0) { f.gt = 3 + Math.random() * 6; f.inp.lookY = (Math.random() - .5) * .5; f.inp.lookP = -Math.random() * .2; } f.m.update(f.inp, h); f.b.commit(); f.b.place(X + f.x, FLOOR + sway, CONVOY.z + f.z, f.yaw); }
  } };
}
