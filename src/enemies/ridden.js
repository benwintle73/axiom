// The Titan, twice the size of the one in the valley, with somebody at the wheel on its front rail. Nothing carries the player but this: it says where the deck is, and the mission puts them there.
// It takes one step at a time and always finishes it. in: { y walk, x turn, hold keep the foot up, sx sy move its shadow, lean, side the mossy shoulder }
// under(x, z) => whoever is beneath a foot, or null: then it stops by itself. It cannot be made to tread on anybody.
// events: titan:lift{pos,dur,r,ride} titan:step{pos,k,d,ride} titan:somebody{pos,who} titan:clear{} titan:side{on}
import * as THREE from 'three'; import { damp, wrap } from './pose.js';
const { clamp, smoothstep: ss } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), t1 = V(), t2 = V(), ORDER = [0, 3, 1, 2], RAD = Math.PI / 180;
export const RIDE = { h: 35, deck: 13, hip: [9.2, 10.8], foot: [14.8, 17.2], up: 22.4, low: 25.2, step: 1.9, adv: 6.2, turn: 7, lift: 9.4, sole: 4.6, shadow: 8, hold: 5, lean: 16, wheel: [0, -14.4], ankle: 3 };
const T = RIDE;
export class RiddenTitan {
  constructor(G) {
    this.G = G; this.mode = 'off'; this.pos = V(); this.yaw = 0; this.y = T.h; this.t = 0; this.lit = .4; this.anger = 0; this.pitch = this.roll = 0; this.sway = V(); this.legs = [0, 1, 2, 3].map(i => ({ i, sx: i & 1 ? 1 : -1, sz: i < 2 ? -1 : 1, p: V(), from: V(), to: V(), n: 0, on: true, hip: V(), knee: V(), ankle: V() })); this.in = { y: 0, x: 0, hold: false, sx: 0, sy: 0, lean: false, side: false };
    this.half = { mode: 'off', t: 0, lit: 0, anger: 0, legs: this.legs.map(() => ({ hip: V(), knee: V(), ankle: V(), n: 0, on: true })) }; this.calm = 1; this.under = null; this.M = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ'); this.guide = null; this.reset();
  }
  reset() { this.lifted = null; this.u = 0; this.k = 0; this.steps = 0; this.leanK = 0; this.side = 0; this.sideK = 0; this.dip = 0; this.off_ = V(); this.held = 0; this.stop = null; this.auto = 0; }
  ground(x, z) { return this.floor ? this.floor(x, z) : 0; }
  home(l, x, z, yaw, ahead, out) { const s = Math.sin(yaw), c = Math.cos(yaw), a = l.sx * T.foot[0], b = l.sz * T.foot[1] - ahead; out.set(x + a * c + b * s, 0, z - a * s + b * c); out.y = this.ground(out.x, out.z); return out; }
  put(x, z, yaw) { this.pos.set(x, 0, z); this.yaw = yaw; this.reset(); for (const l of this.legs) { this.home(l, x, z, yaw, 0, l.p); l.to.copy(l.p); l.n = 0; l.on = true; } this.mode = 'still'; this.solve(0); this.M0 = null; }
  off() { this.mode = 'off'; }
  // one step, wherever the wheel says
  begin(y, x) { const l = this.lifted = this.legs[ORDER[this.k]]; let turn = -x * T.turn * RAD; if (this.guide) turn += this.guide(this) * (Math.abs(x) > .3 ? .35 : 1); this.y0 = this.yaw; this.y1 = this.yaw + turn; const a = T.adv * (y > .3 ? 1 : y < -.3 ? -.5 : .12); this.x0 = this.pos.x; this.z0 = this.pos.z; this.x1 = this.pos.x - Math.sin(this.y1) * a; this.z1 = this.pos.z - Math.cos(this.y1) * a; if (this.clampTo) [this.x1, this.z1] = this.clampTo(this.x1, this.z1); l.on = false; l.from.copy(l.p); this.home(l, this.x1, this.z1, this.y1, a * 1.5, l.to); this.base_ = l.to.clone(); this.off_.set(0, 0, 0); this.u = 0; this.held = 0; this.stop = null; this.G.events.emit('titan:lift', { pos: l.to, dur: T.step, r: T.sole, ride: true }); }
  update(dt) {
    if (this.mode === 'off') return; this.t += dt; const I = this.in, E = this.G.events, l = this.lifted; if (!(dt > 0)) return;
    if (I.side && this.side <= 0 && this.mode === 'walk') { this.side = 4; E.emit('titan:side', { on: true }); } this.sideK = damp(this.sideK, this.side > 0 ? 1 : 0, 1.6, dt);
    if (l) {
      const mid = this.u >= .5 && this.u < .56, who = this.u >= .42 && this.u < .6 ? this.under?.(l.to.x, l.to.z) : null; if (who && !this.stop) { this.stop = who; E.emit('titan:somebody', { pos: l.to, who }); } if (!who && this.stop && this.u < .6) { this.stop = null; E.emit('titan:clear', {}); }
      const wait = this.stop && this.u >= .5 || I.hold && mid && this.held < T.hold; if (this.u > .15 && this.u < .6) { const s = Math.sin(this.yaw), c = Math.cos(this.yaw), v = 5 * dt; if (I.hold || this.stop) { this.off_.x += (I.sx * c - I.sy * s) * v; this.off_.z += (-I.sx * s - I.sy * c) * v; this.off_.clampLength(0, T.shadow); } l.to.copy(this.base_).add(this.off_); l.to.y = this.ground(l.to.x, l.to.z); }
      if (wait) { this.held += dt; this.u = Math.max(this.u, .5); } else this.u = Math.min(1, this.u + dt / T.step);
      const u = this.u, g = ss(u, 0, 1); this.yaw = this.y0 + (this.y1 - this.y0) * g; this.pos.x = this.x0 + (this.x1 - this.x0) * g; this.pos.z = this.z0 + (this.z1 - this.z0) * g; const e = u < .1 ? 0 : ss(u, .1, .9); l.p.lerpVectors(l.from, l.to, e); l.n = Math.sin(Math.PI * clamp((u - .04) / .96, 0, 1)) ** .7 * T.lift; if (u > .84) l.n *= 1 - ss(u, .84, 1);
      if (u >= 1) { l.p.copy(l.to); l.n = 0; l.on = true; this.lifted = null; this.k = (this.k + 1) % 4; this.steps++; this.dip = 1; if (this.side > 0 && --this.side === 0) E.emit('titan:side', { on: false }); const P = this.G.player.pos, d = Math.hypot(P.x - l.p.x, P.z - l.p.z); E.emit('titan:step', { pos: l.p.clone(), k: 1, d: Math.min(d, 30), far: false, ride: true }); }
    } else if (this.mode === 'walk') { if (this.auto > 0) { this.auto--; this.begin(1, 0); } else if (!I.lean && this.leanK < .05 && (I.y > .3 || I.y < -.3 || Math.abs(I.x) > .3)) this.begin(I.y, I.x); }
    this.solve(dt);
  }
  solve(dt) {
    this.dip = damp(this.dip, 0, 2.2, dt); const live = this.mode === 'walk' ? 1 : 0; this.calm = dt ? damp(this.calm, 1 - live, 1.4, dt) : 1 - live; let sx = 0, sz = 0, n = 0; for (const l of this.legs) if (l.on) { sx += l.p.x; sz += l.p.z; n++; } sx = (sx / n - this.pos.x) * live; sz = (sz / n - this.pos.z) * live; this.sway.x = damp(this.sway.x, sx * .16, 1.4, dt); this.sway.z = damp(this.sway.z, sz * .16, 1.4, dt); if (!dt) this.sway.set(0, 0, 0);
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), L = this.leanK, breathe = Math.sin(this.G.time.t * .55) * .14 * (1 - this.calm); this.y = T.h - this.dip * .9 * (1 - this.calm) + breathe - L * 1.6; this.bx = this.pos.x + this.sway.x - s * L * 5; this.bz = this.pos.z + this.sway.z - c * L * 5;
    this.roll = -(this.sway.x * c - this.sway.z * s) * .022 - this.sideK * .07; this.pitch = (this.sway.x * s + this.sway.z * c) * .02 - this.dip * .018 * (1 - this.calm) - L * T.lean * RAD; this.q.setFromEuler(this.e.set(this.pitch, this.yaw, this.roll)); this.M.compose(t1.set(this.bx, this.y, this.bz), this.q, t2.set(1, 1, 1));
    for (const l of this.legs) { l.hip.set(l.sx * T.hip[0], 0, l.sz * T.hip[1]).applyMatrix4(this.M); l.ankle.set(l.p.x, l.p.y + l.n + T.ankle, l.p.z); t1.subVectors(l.ankle, l.hip); let D = clamp(t1.length(), 6, (T.up + T.low) * .998); t1.normalize(); const a = (T.up * T.up - T.low * T.low + D * D) / (2 * D), h = Math.sqrt(Math.max(0, T.up * T.up - a * a)); t2.set(l.sx * c + l.sz * s * .8, .9, -l.sx * s + l.sz * c * .8).normalize(); t2.addScaledVector(t1, -t2.dot(t1)).normalize(); l.knee.copy(l.hip).addScaledVector(t1, a).addScaledVector(t2, h); l.ankle.copy(l.hip).addScaledVector(t1, D); }
    // the same in half size, for the body it shares with the one in the valley
    const H = this.half; Object.assign(H, { mode: this.mode === 'off' ? 'off' : 'far', t: this.t, lit: this.lit, anger: this.anger, bx: this.bx / 2, y: this.y / 2, bz: this.bz / 2, pitch: this.pitch, yaw: this.yaw, roll: this.roll }); this.legs.forEach((l, i) => { const h = H.legs[i]; h.hip.copy(l.hip).multiplyScalar(.5); h.knee.copy(l.knee).multiplyScalar(.5); h.ankle.copy(l.ankle).multiplyScalar(.5); h.n = l.n / 2; h.on = l.on; });
  }
  at(x, y, z, out) { return out.set(x, T.deck + y, z).applyMatrix4(this.M); }
  toward(x, z) { return wrap(Math.atan2(-(x - this.pos.x), -(z - this.pos.z)) - this.yaw); }
}
