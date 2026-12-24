// The Titan (chapter 4): twenty-four metres of machine on four legs, and nothing you carry matters to it. It walks four steps, then stands and listens.
// While it walks the ground shakes and it hears nothing. While it listens, whatever moves near it is heard; heard enough, it strikes the place once. Nothing else looks where it walks: under it you are hidden from every other machine.
// Feet are planted in the world and stepped, one at a time. Everything here is world space, metres.
//   mode: off | far (walks its line beyond the hills) | walk | listen | strike     heard 0..1     over(p): is that point under it
// events: titan:step{pos,k} titan:listen{on} titan:heard{pos} titan:strike{pos,hit} titan:lift{pos,dur,r} (a foot is on its way down to pos)
import * as THREE from 'three';
import { damp, wrap } from './pose.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), R = Math.random, t1 = V(), t2 = V(), t3 = V(), UP = V(0, 1, 0);
export const TITAN = { h: 17.5, hip: [4.6, 5.4], foot: [7.4, 8.6], up: 11.2, low: 12.6, step: 1.7, stride: 12.4, lift: 4.6, sole: 2.3, listen: [3.8, 5.2], grace: .45, range: 30, cover: 12.5, warn: .95, blast: 3.4, dmg: 62, stomp: 70 };
const T = TITAN, ORDER = [0, 3, 1, 2];
export class Titan {
  constructor(G) {
    this.G = G; this.pos = V(); this.yaw = 0; this.y = T.h; this.mode = 'off'; this.path = []; this.pi = 0; this.t = 0; this.heard = 0; this.eye = V(); this.aim = V(); this.lit = 0; this.anger = 0; this.sway = V(); this.done = false; this.onStop = null;
    this.legs = [0, 1, 2, 3].map(i => ({ i, sx: i & 1 ? 1 : -1, sz: i < 2 ? -1 : 1, p: V(), from: V(), to: V(), n: 0, on: true, hip: V(), knee: V(), ankle: V() })); this.fall = 0; this.k = 0; G.events.on('weapon:fire', () => this.loud(1)); G.events.on('emp:burst', () => this.loud(1)); G.events.on('player:step', e => { if (this.mode === 'listen' && !e.crouch) this.loud(e.sprint ? .5 : .16); });
  }
  loud(n) { if (!this.deaf && this.mode === 'listen' && this.t > T.grace && this.near() < T.range) this.heard = Math.min(1, this.heard + n); }
  near() { const p = this.G.player.pos; return Math.hypot(p.x - this.pos.x, p.z - this.pos.z); }
  over(p) { return this.mode !== 'off' && this.mode !== 'far' && Math.hypot(p.x - this.pos.x, p.z - this.pos.z) < T.cover; }
  home(l, ahead, out) { const s = Math.sin(this.yaw), c = Math.cos(this.yaw), x = l.sx * T.foot[0], z = l.sz * T.foot[1] - ahead; return out.set(this.pos.x + x * c + z * s, 0, this.pos.z - x * s + z * c); }
  put(x, z, yaw) { this.pos.set(x, 0, z); this.yaw = yaw; for (const l of this.legs) { this.home(l, 0, l.p); l.to.copy(l.p); l.n = 0; l.on = true; } this.fall = 0; this.k = 0; this.heard = 0; this.solve(); }
  // path: [[x, z], ...]. wait: listen first for this long. still: it does not stop to listen before this point of the path. onStop: called at the end of it
  go(path, o = {}) { this.deaf = !!o.deaf; this.path = path; this.pi = 1; this.done = false; const a = path[0], b = path[1]; if (!o.keep) this.put(a[0], a[1], Math.atan2(-(b[0] - a[0]), -(b[1] - a[1]))); this.mode = o.far ? 'far' : 'walk'; this.t = 0; this.steps = 0; this.still = o.still || 0; this.lifted = null; if (o.wait) { this.mode = 'listen'; this.dur = o.wait; this.G.events.emit('titan:listen', { on: true, first: true }); } }
  off() { this.mode = 'off'; this.heard = 0; }
  update(dt) {
    if (this.mode === 'off') return; const G = this.G; this.t += dt; const far = this.mode === 'far', P = G.player;
    if (this.mode === 'walk' || far) this.walk(dt, far);
    else if (this.mode === 'listen') { const d = this.near(), quiet = this.deaf || this.t < T.grace || G.mission.done; if (!quiet && P.alive && d < T.range && P.speed > .5) this.heard += dt * (P.crouch > .5 ? .32 : .75) * Math.min(1.4, P.speed / 3); else this.heard = Math.max(0, this.heard - dt * .22); if (this.heard >= 1) { this.mode = 'strike'; this.t = 0; this.aim.copy(P.pos).addScaledVector(P.vel, .25).setY(0); this.G.events.emit('titan:heard', { pos: this.aim.clone(), dur: T.warn, r: T.blast }); } else if (this.t > this.dur) { this.mode = 'walk'; this.t = 0; this.steps = 0; this.heard = 0; G.events.emit('titan:listen', { on: false }); } }
    else if (this.mode === 'strike') { if (this.t > T.warn && !this.hitDone) { this.hitDone = true; const d = Math.hypot(P.pos.x - this.aim.x, P.pos.z - this.aim.z), hit = d < T.blast; if (hit) P.damage(T.dmg * (1 - .4 * d / T.blast) * (G.enemies.dir.soft?.() ?? 1), this.eye.clone()); P.addTrauma(.8 * Math.max(.15, 1 - d / 30)); G.events.emit('titan:strike', { pos: this.aim.clone(), hit, from: this.eye.clone(), r: T.blast }); } if (this.t > T.warn + 1.3) { this.hitDone = false; this.heard = 0; this.mode = 'listen'; this.t = -.6; this.dur = 2.4; } }
    this.lit = damp(this.lit, this.mode === 'listen' ? 1 : 0, this.mode === 'listen' ? 5 : 2, dt); this.anger = damp(this.anger, this.mode === 'strike' ? 1 : this.heard * .5, 9, dt); this.solve(dt);
  }
  // one foot at a time. The body glides on while a foot is in the air and settles when it lands
  walk(dt, far) {
    const G = this.G, tgt = this.path[this.pi]; if (!tgt) return; const dx = tgt[0] - this.pos.x, dz = tgt[1] - this.pos.z, d = Math.hypot(dx, dz), sp = T.stride / 4 / T.step; if (d > .5) { const w = Math.atan2(-dx, -dz), m = .16 * dt; this.yaw += clamp(wrap(w - this.yaw), -m, m); }
    const u = this.fall = Math.min(1, this.fall + dt / T.step), v = sp * (.55 + .9 * Math.sin(Math.PI * u)); this.pos.x -= Math.sin(this.yaw) * v * dt; this.pos.z -= Math.cos(this.yaw) * v * dt; if (d < 4) { this.pi++; if (this.pi >= this.path.length) { if (far) { this.path = this.path.slice().reverse(); this.pi = 1; } else this.done = true; } }
    let l = this.lifted; if (!l) { l = this.lifted = this.legs[ORDER[this.k]]; l.on = false; l.from.copy(l.p); this.home(l, T.stride * .5 + sp * T.step * .5, l.to); if (!far) G.events.emit('titan:lift', { pos: l.to, dur: T.step, r: T.sole }); }
    const e = u < .12 ? 0 : ss(u, .12, .9); l.p.lerpVectors(l.from, l.to, e); l.n = Math.sin(Math.PI * clamp((u - .04) / .96, 0, 1)) ** .8 * T.lift; if (u > .82) l.n *= 1 - ss(u, .82, 1);
    if (u >= 1) { l.p.copy(l.to); l.n = 0; l.on = true; this.lifted = null; this.fall = 0; this.k = (this.k + 1) % 4; this.steps++; this.stomp(l, far); if (this.done) { this.done = false; this.onStop?.(); return; } else if (!far && this.steps >= 4 && !this.deaf && this.pi >= this.still) { this.mode = 'listen'; this.t = 0; this.heard = 0; this.dur = lerp(T.listen[0], T.listen[1], R()); G.events.emit('titan:listen', { on: true }); } }
  }
  stomp(l, far) { const G = this.G, P = G.player, d = Math.hypot(P.pos.x - l.p.x, P.pos.z - l.p.z); if (d < 70) P.addTrauma(.5 * Math.max(0, 1 - d / 60)); if (!far && P.alive && d < T.sole + .5) { P.damage(T.stomp * (G.enemies.dir.soft?.() ?? 1), l.p.clone().setY(6)); const n = Math.max(.3, d); P.vel.x += (P.pos.x - l.p.x) / n * 7; P.vel.z += (P.pos.z - l.p.z) / n * 7; } G.events.emit('titan:step', { pos: l.p.clone(), k: Math.max(0, 1 - d / 120), d, far }); this.dip = 1; }
  solve(dt = 0) { // where the body hangs, and where every joint is
    this.dip = damp(this.dip || 0, 0, 2.2, dt); let sx = 0, sz = 0, n = 0; for (const l of this.legs) if (l.on) { sx += l.p.x; sz += l.p.z; n++; } sx = sx / n - this.pos.x; sz = sz / n - this.pos.z; this.sway.x = damp(this.sway.x, sx * .16, 1.6, dt); this.sway.z = damp(this.sway.z, sz * .16, 1.6, dt); const breathe = Math.sin(this.G.time.t * .7) * .12; this.y = T.h - this.dip * .55 + breathe - this.lit * .8;
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), bx = this.pos.x + this.sway.x, bz = this.pos.z + this.sway.z; this.roll = -(this.sway.x * c - this.sway.z * s) * .035; this.pitch = (this.sway.x * s + this.sway.z * c) * .03; this.eye.set(bx, this.y - 3.2, bz); this.bx = bx; this.bz = bz;
    for (const l of this.legs) { const x = l.sx * T.hip[0], z = l.sz * T.hip[1]; l.hip.set(bx + x * c + z * s, this.y - x * this.roll * -1 + z * this.pitch * -1, bz - x * s + z * c); l.ankle.set(l.p.x, l.n + 1.5, l.p.z); t1.subVectors(l.ankle, l.hip); let L = clamp(t1.length(), 3, (T.up + T.low) * .998); t1.normalize(); const a = (T.up * T.up - T.low * T.low + L * L) / (2 * L), h = Math.sqrt(Math.max(0, T.up * T.up - a * a)); t2.set(l.sx * c + l.sz * s * .8, .9, -l.sx * s + l.sz * c * .8).normalize(); t2.addScaledVector(t1, -t2.dot(t1)).normalize(); l.knee.copy(l.hip).addScaledVector(t1, a).addScaledVector(t2, h); l.ankle.copy(l.hip).addScaledVector(t1, L); }
  }
}
// blocks, until the art is there
export function standIn(G) {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0xc9c6bc, roughness: .6 }), box = (x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(x, y, z), m); o.castShadow = true; o.frustumCulled = false; g.add(o); return o; }, body = box(9, 3.4, 13), L = [0, 1, 2, 3].map(() => [box(1.3, 1, 1.3), box(1, 1, 1), box(3.6, 1.2, 4)]), q = new THREE.Quaternion(); const bone = (o, a, b) => { t3.subVectors(b, a); o.scale.y = t3.length(); o.position.copy(a).addScaledVector(t3, .5); o.quaternion.copy(q.setFromUnitVectors(UP, t3.normalize())); }; G.scene.add(g);
  return { update(T_) { g.visible = T_.mode !== 'off'; if (!g.visible) return; body.position.set(T_.bx, T_.y, T_.bz); body.rotation.set(T_.pitch, T_.yaw, T_.roll, 'YXZ'); T_.legs.forEach((l, i) => { bone(L[i][0], l.hip, l.knee); bone(L[i][1], l.knee, l.ankle); L[i][2].position.set(l.p.x, l.n + .6, l.p.z); L[i][2].rotation.y = T_.yaw; }); } };
}
