// The Architect (chapter 4): a mason on four legs. It never looks for you and never fights. It walks to whatever is broken and puts it back, layer by layer, with the long arm on its back.
// Shots near it make it fold down and wait; then it carries on. With the clicker on it, it builds for you until it burns out (G.hack.dur), your way over the river first of all.
// events: arch:fold{enemy} arch:print{enemy,pos} (while it works, ten times a second) hack:end{enemy}
import * as THREE from 'three';
import { Enemy } from './ai.js';
import { QuadAnim, QuadWreck, QUAD_POINTS } from './quad.js';
import { Limb, damp, wrap } from './pose.js';
const { clamp, lerp } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Qn = () => new THREE.Quaternion(), R = Math.random, rr = (a, b) => a + (b - a) * R(), t1 = V(), t2 = V(), t3 = V(), q1 = Qn(), eu = new THREE.Euler(0, 0, 0, 'YXZ'), AMBER = new THREE.Color(1, .33, .02);
export const ARCH = { hp: 190, walk: 1.5, busy: 2.5, keen: 3.8, reach: 2.7, fold: 2.4 };
export class ArchAnim extends QuadAnim {
  constructor(rig, body) { super(rig, body); const I = this.I, at = rig.at; this.arm = I.boom === undefined ? null : new Limb(rig, I.boom, I.stick, I.nozzle); if (this.arm) this.oB = V().subVectors(at[I.boom], at[I.rump]); this.tip = V(); this.tipW = V(); this.rest = V(); this.armK = 0; this.first = true; }
  reset(at, yaw) { super.reset(at, yaw); this.first = true; this.armK = 0; }
  // i.print: Vector3 in the world where the nozzle has to be, i.printK 0..1
  update(i, dt) {
    super.update(i, dt); const { P, Q, I, S } = this; if (!this.arm) return; const s = Math.sin(this.yaw), c = Math.cos(this.yaw); P[I.boom].copy(this.oB).applyQuaternion(Q[I.rump]).add(P[I.rump]); this.armK = damp(this.armK, i.printK || 0, 4, dt);
    const fold = this.low, x = Math.sin(this.t * .5) * .05, y = lerp(1.72, .95, fold) + Math.sin(this.t * .9) * .02, z = lerp(-.05, .30, fold); this.rest.set(P[I.boom].x + x * c + z * s, y + this.pos.y, P[I.boom].z - x * s + z * c); // carried folded back over itself, the nozzle looking ahead over the head
    if (i.print) t1.copy(i.print).divideScalar(S); else t1.copy(this.rest); t1.lerpVectors(this.rest, t1, this.armK); if (this.first) { this.tip.copy(t1); this.first = false; } else { this.tip.x = damp(this.tip.x, t1.x, 11, dt); this.tip.y = damp(this.tip.y, t1.y, 11, dt); this.tip.z = damp(this.tip.z, t1.z, 11, dt); }
    this.arm.solve(P, Q, this.tip, t2.set(s * .35, 1, c * .35)); q1.setFromEuler(eu.set(lerp(.15, -.75, this.armK), i.print && this.armK > .1 ? Math.atan2(-(t1.x - P[I.boom].x), -(t1.z - P[I.boom].z)) : this.yaw, 0)); Q[I.nozzle].copy(q1); this.tipW.set(0, -.10, -.02).applyQuaternion(q1).add(P[I.nozzle]).multiplyScalar(S);
  }
}
export { QuadWreck as ArchWreck, QUAD_POINTS as POINTS };
export const caps = I => [[I.head, I.head, .15, .15, 'head', [0, 0, -.12]], [I.body, I.rump, .24, .25, 'torso'], ...['FL', 'FR', 'BL', 'BR'].flatMap(k => [[I['a' + k], I['b' + k], .09, .07, 'limb'], [I['b' + k], I['c' + k], .07, .06, 'limb']]), ...(I.boom === undefined ? [] : [[I.boom, I.stick, .07, .06, 'limb'], [I.stick, I.nozzle, .05, .06, 'limb']])];
export class Architect extends Enemy {
  constructor(D, body, anim, doll) { super(D, body, anim, doll); this.kind = this.role0 = 'architect'; this.girth = .62; this.big = true; this.aimY = 1.15; this.at = V(); this.inp = { pos: this.pos, vel: this.vel, vy: 0, yaw: 0, low: 0, look: { yaw: 0, pitch: 0 }, air: 0, jump: false, limp: 0, shiver: 0, print: null, printK: 0 }; }
  kitUp() { this.kind = this.role0 = 'architect'; this.plates.reset(); this.body.gone.fill(0); this.body.hue = null; }
  init(o) { super.init(o); Object.assign(this, { hp: ARCH.hp, turned: 0, job: null, foldT: 0, sweep: R() * 6, act: 'roam', printT: 0, wait: rr(0, 2) }); this.alerted = false; Object.assign(this.inp, { low: 0, limp: 0, shiver: 0, printK: 0, print: null, jump: false }); this.pos.y = 0; }
  alertAt(x, z) { if (!this.alive || this.turned || this.foldT > 0) return; if (Math.hypot(x - this.pos.x, z - this.pos.z) < 14) this.fold(); } // it does not know what you are. It knows that something broke
  fold() { this.foldT = ARCH.fold; this.G.events.emit('arch:fold', { enemy: this, pos: this.pos }); }
  damage(n, i = {}) {
    if (!this.alive) return false; if (this.stunT > 0) n *= 1.4; this.lastHit = null; this.hp -= n; const dir = i.dir || t1.set(0, 0, 1).clone(); this.dmgT = 2; if (this.hp <= 0) { if (this.job) this.job.worker = null; this.job = null; this.inp.jump = false; for (const p of this.plates.list) if (R() < .6) this.plates.tear(p.n || p.name, dir, rr(.5, 1)); if (this.turned) this.end(true); super.die({ ...i, part: 'torso' }, dir, n); return true; }
    this.anim.hit(dir, i.part, clamp(n / 60, .3, 1)); if (!this.turned) this.fold(); return false;
  }
  stun(sec, pos) { super.stun(sec, pos); if (this.job) this.job.worker = null; this.job = null; }
  slump(dt) { const I = this.inp, s = this.stunT -= dt, up = clamp(s / .4, 0, 1); this.age += dt; I.limp = up * .6; I.low = .7 * up; I.printK = 0; I.look.pitch = -.5 * up; this.vel.multiplyScalar(Math.exp(-5 * dt)); this.advance(dt, this.girth); this.body.glow(R() < .5 ? R() * 4 : .1); this.shock(dt); }
  turn(sec) { this.turned = this.left = sec; this.stunT = this.foldT = 0; this.body.hue = AMBER; if (this.job) this.job.worker = null; this.job = null; this.goal = null; this.cancelPath(); }
  end(killed) { this.turned = 0; this.G.events.emit('hack:end', { enemy: this, killed }); }
  tick(dt) {
    if (this.turned) { this.left -= dt; this.turned = Math.max(.001, this.left); if (this.left <= 0 && !(this.job?.solidDown && this.job.k > 0)) { const p = this.pos.clone().setY(1.2); this.end(false); this.hp = 0; if (this.job) this.job.worker = null; super.die({ part: 'torso', point: p, force: .3 }, t1.set(0, 0, 1).clone(), 5); return; } } // it finishes a bridge it has begun
    if (this.stunT > 0) this.slump(dt); else this.update(dt);
  }
  walkTo(x, z, dt, sp) { const N = this.nav; if (N.line(this.pos.x, this.pos.z, x, z, true)) { t1.set(x - this.pos.x, 0, z - this.pos.z); const l = t1.length(); if (l > .1) this.want.copy(t1.divideScalar(l)); this.goal = null; return l; } if ((this.wayT = (this.wayT || 0) - dt) <= 0 && !this.req.live) { this.wayT = 1; this.go(x, z, sp); } if (this.pathOk) this.follow(dt, .5); return Math.hypot(x - this.pos.x, z - this.pos.z); }
  update(dt) {
    this.age += dt; this.stats.t += dt; const I = this.inp, B = this.G.builds, P = this.G.player, mine = !!this.turned; this.want.set(0, 0, 0); this.dmgT = Math.max(0, this.dmgT - dt); let sp = 0, face = this.yaw, low = 0, g = mine ? 6 : 3; I.limp = damp(I.limp, 0, 6, dt); I.look.pitch = -.15; I.look.yaw = this.yaw + Math.sin((this.scan += dt) * .6) * .35; I.shiver = 0; let print = 0;
    if (this.foldT > 0) { this.foldT -= dt; low = .85; g = 1.2; I.look.yaw = Math.atan2(-(P.pos.x - this.pos.x), -(P.pos.z - this.pos.z)); if (this.job) { this.job.worker = null; } }
    else {
      const j = this.job = B?.work(this, mine) || null; if (j) { // stand on the side it came from, an arm's length away
        const side = j.solidDown || j.hz <= j.hx ? [0, Math.sign(this.pos.z - j.z) || 1] : [Math.sign(this.pos.x - j.x) || 1, 0], off = ARCH.reach + (j.solidDown ? j.hz - .6 : Math.min(j.hx, j.hz)), x = j.x + side[0] * off, z = j.z + side[1] * off, d = this.walkTo(x, z, dt, ARCH.busy); sp = d > .3 ? (mine ? ARCH.keen : ARCH.busy) * clamp(d, .3, 1) : 0; if (this.want.lengthSq() > .01) face = Math.atan2(-this.want.x, -this.want.z);
        if (d < .9) { sp = 0; face = Math.atan2(-(j.x - this.pos.x), -(j.z - this.pos.z)); if (Math.abs(wrap(face - this.yaw)) < .5) { print = 1; low = .22; g = 6; B.raise(j, this, dt * (mine ? 1.15 : 1)); this.sweep += dt * 2.6; const u = Math.sin(this.sweep), near = j.solidDown ? j.z + side[1] * j.hz * (1 - 2 * j.k) : j.z; this.at.set(j.x + u * j.hx * .92, j.solidDown ? .12 : j.y - j.hy + Math.max(.12, j.k * j.hy * 2) + .06, near + (j.hz > j.hx ? u * j.hz * .92 : 0)); const l = t3.subVectors(this.at, this.pos).setY(0).length(); if (l > 3.6) { this.at.x = this.pos.x + t3.x / l * 3.6; this.at.z = this.pos.z + t3.z / l * 3.6; } I.print = this.at; I.look.yaw = Math.atan2(-(this.at.x - this.pos.x), -(this.at.z - this.pos.z)); I.look.pitch = -.35; if ((this.printT -= dt) <= 0) { this.printT = .1; this.G.events.emit('arch:print', { enemy: this, pos: this.anim.tipW, b: j }); } } }
      } else if (mine) { const s = Math.sin(P.yaw), c = Math.cos(P.yaw), d = this.walkTo(P.pos.x + s * 2.6 + c * 1.6, P.pos.z + c * 2.6 - s * 1.6, dt, ARCH.busy); sp = d > 1.2 ? clamp(d, .8, ARCH.keen) : 0; if (d < 1.2) this.want.set(0, 0, 0); if (sp && this.want.lengthSq() > .01) face = Math.atan2(-this.want.x, -this.want.z); }
      else if (this.route) { if (this.wait > 0) { this.wait -= dt; low = .12; } else { const q = this.route[this.ri], d = this.walkTo(q[0], q[1], dt, ARCH.walk); sp = ARCH.walk; if (this.want.lengthSq() > .01) face = Math.atan2(-this.want.x, -this.want.z); if (d < .7) { this.ri = (this.ri + 1) % this.route.length; this.wait = rr(3, 7); } } }
    }
    for (const e of this.D.list) if (e !== this && e.alive && e.pool !== 'scout') { const ax = this.pos.x - e.pos.x, az = this.pos.z - e.pos.z, l = Math.hypot(ax, az); if (l < 1.9 && l > .01 && sp) { this.want.x += ax / l * (1.9 - l); this.want.z += az / l * (1.9 - l); } }
    const l = this.want.length(); if (l > 1) this.want.divideScalar(l); this.vel.x = damp(this.vel.x, this.want.x * sp, 4, dt); this.vel.z = damp(this.vel.z, this.want.z * sp, 4, dt); this.advance(dt, this.girth); const t = 2.4 * dt; this.yaw += clamp(wrap(face - this.yaw) * (1 - Math.exp(-3.4 * dt)), -t, t); I.yaw = this.yaw; I.low = low; I.printK = print; this.glow = damp(this.glow, g, 8, dt); const weak = mine && this.left < 2.6 ? 1 - this.left / 2.6 : 0; this.body.glow(weak && R() < .3 + weak * .4 ? .3 : this.glow);
  }
}
