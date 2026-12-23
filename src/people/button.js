// Button: a Scout that Pip mended. The same body as the ones that hunt you, with a door's worth of yellow paint, a smile somebody drew, a lamp from a bedside table, and a string so it can be held on to.
// people.js says where it ought to be; everything it seems to feel is here.
import * as THREE from 'three';
import { Body } from '../enemies/rig.js';
import { ScoutBody, Beam } from '../enemies/scout.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), { clamp } = THREE.MathUtils, WARM = new THREE.Color(1, .50, .16), t = V(), u = V();
function painted(src) { // brushed on by hand, over the makers' grey: position in the bind pose decides
  const m = src.clone(); m.name = 'button'; m.userData.noWet = true; m.onBeforeCompile = sh => {
    sh.vertexShader = 'varying vec3 vPaint;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPaint = position;');
    sh.fragmentShader = `varying vec3 vPaint;
float bh(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); } float bn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(bh(i), bh(i + vec2(1, 0)), f.x), mix(bh(i + vec2(0, 1)), bh(i + 1.), f.x), f.y); }
` + sh.fragmentShader.replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
{ vec3 q = vPaint; float a = atan(q.x, -q.z), r = length(q.xz), top = step(.4, q.y), n = bn(vec2(a * 7., q.y * 55. + r * 40.)), st = bn(vec2(a * 4., q.y * 300. + r * 210.));
  float w = smoothstep(.62, .70, a + (n - .5) * .34) * smoothstep(2.75, 2.66, a + (n - .5) * .4), on = max(top * smoothstep(.10, .125, r + (n - .5) * .05), (1. - top) * smoothstep(-.036, -.028, q.y) * smoothstep(.20, .21, r)), k = w * on * smoothstep(.08, .36, st + .2);
  diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.80, .44, .02), vec3(.52, .27, .015), st * .7), k); roughnessFactor = mix(roughnessFactor, .55 + st * .2, k); metalnessFactor *= 1. - k; }`);
  }; m.customProgramCacheKey = () => 'button'; return m;
}
// a strip of tin off somebody's bin, painted yellow, bolted to the front. The smile is Pip's
function face() {
  const c = document.createElement('canvas'); c.width = 384; c.height = 192; const g = c.getContext('2d'); let r = 11; const R = () => (r = r * 16807 % 2147483647) / 2147483647; g.fillStyle = '#6f7271'; g.fillRect(0, 0, 384, 192); g.lineCap = 'round';
  for (let i = 0; i < 260; i++) { const y = 10 + R() * 172; g.strokeStyle = `rgba(${214 + R() * 30 | 0},${150 + R() * 26 | 0},${22 + R() * 20 | 0},.55)`; g.lineWidth = 5 + R() * 9; g.beginPath(); g.moveTo(12 + R() * 40, y); g.quadraticCurveTo(190, y + R() * 14 - 7, 332 + R() * 42, y + R() * 10 - 5); g.stroke(); }
  for (let i = 0; i < 46; i++) { g.fillStyle = R() < .5 ? 'rgba(96,98,96,.85)' : 'rgba(120,66,26,.45)'; g.beginPath(); const a = R(), x = a < .5 ? R() * 384 : R() < .5 ? R() * 18 : 366 + R() * 18, y = a < .5 ? R() < .5 ? R() * 12 : 180 + R() * 12 : R() * 192; g.ellipse(x, y, 2 + R() * 7, 1 + R() * 4, R() * 3, 0, 7); g.fill(); }
  const pen = (pts, w) => { g.strokeStyle = '#141216'; for (let k = 0; k < 2; k++) { g.lineWidth = w * (k ? .7 : 1); g.beginPath(); pts.forEach(([x, y], i) => { const X = x + (R() - .5) * 3, Y = y + (R() - .5) * 3 + k * 2; i ? g.lineTo(X, Y) : g.moveTo(X, Y); }); g.stroke(); } }; const arc = []; for (let i = 0; i <= 16; i++) { const u = i / 16 * 2 - 1; arc.push([192 + u * 104, 82 + (1 - u * u) * 66 - u * 7]); } pen(arc, 13); pen([[78, 90], [98, 70]], 11); pen([[284, 58], [308, 78]], 11); // it goes up a bit more on one side
  g.fillStyle = '#3c3f40'; for (const [x, y] of [[24, 28], [360, 30], [26, 164], [358, 162]]) { g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export class Button {
  constructor(G) {
    this.G = G; const rig = G.enemies.rigs.scout, mat = painted(rig.mat), far = painted(rig.far);
    this.body = new Body({ ...rig, mat, far }, G.scene); this.body.hue = WARM; this.an = new ScoutBody(rig, this.body); this.beam = new Beam(G); this.inp = { pos: V(), vel: V(), yaw: 0, alt: 2.3, eyeYaw: 0, eyePitch: -.3, lit: 0, power: 1 }; this.off = V(); this.offT = V(); this.fear = 0; this.hide = 0; this.t = 0; this.peek = 4; this.peekT = 0; this.roll = 0; this.hop = 0; this.hopV = 0; this.look = V(); this.seen = false;
    const W = .66, pg = new THREE.CylinderGeometry(.287, .279, .125, 14, 1, true, Math.PI - W, W * 2), pm = new THREE.MeshStandardMaterial({ name: 'button_face', map: face(), roughness: .58, metalness: .05, side: THREE.DoubleSide }); pm.userData.noWet = true; pg.translate(0, -.012, 0); this.face = new THREE.Mesh(pg, pm); this.face.matrixAutoUpdate = false; this.face.castShadow = true; this.face.name = 'folk'; G.scene.add(this.face);
    const n = 9, g = this.sg = new THREE.CylinderGeometry(.0042, .0042, 1, 5, n - 1); this.string = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: 'button_string', color: 0xb8322a, roughness: .95 })); this.string.frustumCulled = false; this.string.castShadow = false; this.string.name = 'folk'; G.scene.add(this.string); this.n = n; this.pt = Array.from({ length: n }, () => V()); this.pv = Array.from({ length: n }, () => V());
  }
  parts() { return [...this.body.lods.flat(), this.string, this.face]; }
  show(on) { if (!on) { this.body.show(-1); this.beam.hide(); this.string.visible = this.face.visible = false; this.seen = false; } }
  bang(k) { this.fear = Math.max(this.fear, k); this.hide = 2.6; this.hopV -= 1.6 * k; this.an.kick.x += .5 * k; this.an.kick.z += (Math.random() - .5) * 1.2 * k; } // a shot
  glad() { this.hopV += 1.3; } // somebody said its name
  update(p, dt, who) {
    const G = this.G, P = G.player, I = this.inp, fresh = !this.seen; this.seen = true; this.t += dt; this.fear = damp(this.fear, 0, 1.1, dt); this.hide -= dt; const pip = G.people.by.pip, decoy = p.state === 'decoy';
    // frightened: behind Pip, or failing that behind you
    this.offT.set(0, 0, 0); if (this.hide > 0 && !decoy) { const s = pip && pip.state !== 'gone' && !pip.held && pip.pos.distanceToSquared(p.pos) < 90 ? pip.pos : P.pos.distanceToSquared(p.pos) < 40 ? P.pos : null; if (s) { const a = P.yaw, bx = s.x + Math.sin(a) * .75, bz = s.z + Math.cos(a) * .75; this.offT.set(bx - p.pos.x, s === P.pos ? -.5 : -.95, bz - p.pos.z).clampLength(0, 5); } }
    const o = this.off, ox = o.x, oz = o.z; o.lerp(this.offT, 1 - Math.exp(-(this.hide > 0 ? 3.4 : 1.7) * dt)); this.hopV += (-this.hop * 46 - this.hopV * 5.2) * dt; this.hop += this.hopV * dt;
    I.pos.set(p.pos.x + o.x, 0, p.pos.z + o.z); I.vel.set(p.vel.x + (o.x - ox) / Math.max(dt, .004), 0, p.vel.z + (o.z - oz) / Math.max(dt, .004)); if (fresh) { I.vel.set(0, 0, 0); o.set(0, 0, 0); this.an.reset(I.pos, p.yaw); }
    const y = I.alt = Math.max(.6, p.alt + o.y + this.hop + Math.sin(this.t * 2.3) * .035), cam = G.camera.position; // it bobs; the wobble is the bad rotor
    // what it looks at: where you should go, and every so often you, with its head on one side
    const dx = P.pos.x - I.pos.x, dz = P.pos.z - I.pos.z, d = Math.hypot(dx, dz), a = Math.atan2(-(I.pos.x - P.pos.x), -(I.pos.z - P.pos.z)), stare = d < 4.5 && Math.abs(wrap(a - P.yaw)) < .22; this.peek -= dt; if (this.peek < 0) { this.peek = 6 + Math.random() * 6; this.peekT = 1.7; } this.peekT = stare ? Math.max(this.peekT, .5) : this.peekT - dt; const T = this.look, tg = G.mission.target?.p; let tilt = 0;
    if (this.fear > .35) T.set(P.pos.x - Math.sin(P.yaw) * 9, 1, P.pos.z - Math.cos(P.yaw) * 9); else if (who) T.set(who.x, 1.3, who.z); else if (this.peekT > 0 && !decoy) { T.set(cam.x, cam.y, cam.z); tilt = .42; } else if (p.look) T.set(p.look.x, .9, p.look.z); else if (tg) T.set(tg[0], .5, tg[2]); else T.set(I.pos.x - Math.sin(P.yaw) * 6, .3, I.pos.z - Math.cos(P.yaw) * 6);
    const lx = T.x - I.pos.x, lz = T.z - I.pos.z, ld = Math.max(1.2, Math.hypot(lx, lz)), scan = this.peekT > 0 || who ? 0 : Math.sin(this.t * .9) * .10; I.eyeYaw = Math.atan2(-lx, -lz) + scan; I.eyePitch = clamp(Math.atan2(T.y - y, ld), -.95, .5) + Math.sin(this.t * 1.3) * .03; if (ld > 14 && I.eyePitch > -.16) I.eyePitch = -.16;
    I.yaw = p.yaw + clamp(wrap(I.eyeYaw - p.yaw), -.9, .9) * .55 + Math.sin(this.t * .8) * .08; this.roll = damp(this.roll, tilt, 5, dt); this.an.kick.z += (this.roll * 3.4 + Math.sin(this.t * 11.3) * .10) * dt; I.power = 1 - this.fear * .12; this.an.update(I, dt);
    const b = this.body; b.commit(I.pos); { const S = this.an.S, i = this.an.I.body, f = this.face; f.matrix.compose(t.copy(this.an.P[i]).multiplyScalar(S), this.an.Q[i], u.set(S, S, S)); f.matrixWorld.copy(f.matrix); f.visible = true; } const cd = cam.distanceTo(t.set(I.pos.x, y, I.pos.z)), blink = (this.t * .23 % 1) < .018 || this.fear > .8 && Math.sin(this.t * 60) > 0 ? .1 : 1; b.show(cd < 13 ? 0 : 1); b.glow((1.1 + 2.4 * p.lamp) * blink); b.boost(1 + cd * .02, 0);
    this.beam.set(this.an.eye, this.an.dir, cd < 60 ? (.10 + p.lamp * .5) * blink : 0, 1, .62, .26, dt, .22); this.cord(dt, fresh, cd);
  }
  cord(dt, fresh, cd) { // the string: a few points on a rope, hung under its left side
    const s = this.string; s.visible = cd < 16; if (!s.visible) return; const n = this.n, L = .075, X = this.pt, W = this.pv, S = this.an.S, b = this.an.P[this.an.I.body]; u.set(-.13, -.05, .05).applyQuaternion(this.an.Q[this.an.I.body]).add(b).multiplyScalar(S); if (fresh || X[0].distanceToSquared(u) > 4) for (let i = 0; i < n; i++) { X[i].copy(u); X[i].y -= i * L; W[i].copy(X[i]); }
    const h = Math.min(dt, .033); X[0].copy(u); for (let i = 1; i < n; i++) { const p = X[i], w = W[i]; t.copy(p).sub(w).multiplyScalar(.965); w.copy(p); p.add(t); p.y -= 9.8 * h * h; p.x += Math.sin(this.t * 3 + i) * .02 * h; } for (let k = 0; k < 4; k++) for (let i = 1; i < n; i++) { t.subVectors(X[i], X[i - 1]); const l = t.length() || 1e-4, e = (l - L) / l; if (i === 1) X[i].addScaledVector(t, -e); else { X[i].addScaledVector(t, -e * .5); X[i - 1].addScaledVector(t, e * .5); } }
    const A = this.sg.attributes.position, c = 6; for (let r = 0; r < n; r++) { const p = X[r], R = r === n - 1 ? .011 : r === n - 2 ? .009 : .0042; for (let k = 0; k < c; k++) { const an = k / 5 * 6.2832; A.setXYZ(r * c + k, p.x + Math.cos(an) * R, p.y, p.z + Math.sin(an) * R); } } for (let i = n * c; i < A.count; i++) { const q = i < n * c + (A.count - n * c) / 2 ? X[0] : X[n - 1]; A.setXYZ(i, q.x, q.y, q.z); } A.needsUpdate = true;
  }
}
