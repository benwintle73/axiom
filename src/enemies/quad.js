// Four legs: gait, leap, and the heap of parts that is left. Same rules as the walkers: feet are planted in the world and stepped, never slid.
import * as THREE from 'three';
import { basis } from './rig.js';
import { Limb, damp, wrap } from './pose.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Qn = () => new THREE.Quaternion(), TAU = Math.PI * 2, eu = new THREE.Euler(0, 0, 0, 'YXZ'), qe = (q, yaw, pitch, roll) => q.setFromEuler(eu.set(pitch, yaw, roll)), Y = V(0, 1, 0), X = V(1, 0, 0);
const t1 = V(), t2 = V(), t3 = V(), t4 = V(), t5 = V(), q1 = Qn(), q2 = Qn();
// phase of each leg: front left, front right, back left, back right
const FAST = 21; // paws never move faster than this (model units a second), whatever the gait decides
const TROT = [0, .5, .5, 0], GALLOP = [.46, .58, 0, .12];
export class QuadAnim {
  constructor(rig, body) {
    this.rig = rig; this.body = body; this.P = body.P; this.Q = body.Q; this.S = rig.s; const I = this.I = rig.idx, at = rig.at, off = (a, b) => V().subVectors(at[I[a]], at[I[b]]);
    this.leg = ['FL', 'FR', 'BL', 'BR'].map((k, i) => { const front = i < 2, sd = i & 1 ? 1 : -1; return { k, i, front, sd, par: I[front ? 'body' : 'rump'], o: off('a' + k, front ? 'body' : 'rump'), L: new Limb(rig, I['a' + k], I['b' + k], I['c' + k], V(front ? 1 : -1, 0, 0)), c: I['c' + k], toe: V(0, front ? -.150 : -.205, front ? -.075 : -.055), hx: sd * (front ? .17 : .175), hz: front ? -.33 : .385, p: V(), from: V(), to: V(), planted: true, h: 0, t: 1, dur: .2, pitch: 0, a: V(), l: V(), g: 0, err: 0 }; });
    this.o = { rump: off('rump', 'body'), head: off('head', 'body'), tail: off('tail', 'rump') }; this.H = at[I.body].y; this.pos = V(); this.vel = V(); this.acc = V(); this.eye = V(); this.muzzle = V(); this.kick = V(); this.kickV = V(); this.tl = V(); this.tv = V(); this.arms2 = null; this.lookYaw = 0; this.reset(V(), 0);
  }
  reset(at, yaw) { this.pos.copy(at).divideScalar(this.S); Object.assign(this, { yaw, phase: Math.random(), gal: 0, low: 0, roll: 0, pit: 0, hy: 0, hp: 0, spd: 0, mv: 0, airK: 0, fresh: 3, t: Math.random() * 40, splay: 0 }); this.vel.set(0, 0, 0); this.kick.set(0, 0, 0); this.kickV.set(0, 0, 0); this.tl.set(0, 0, 0); this.tv.set(0, 0, 0); for (const f of this.leg) { this.home(f, f.p); f.to.copy(f.p); f.from.copy(f.p); f.planted = true; f.h = 0; f.pitch = 0; f.t = 1; } }
  home(f, out) { const s = Math.sin(this.yaw), c = Math.cos(this.yaw), w = 1 + this.low * .55 + this.splay * .8, x = f.hx * w, z = f.hz * (1 + this.low * .12); return out.set(this.pos.x + x * c + z * s, 0, this.pos.z - x * s + z * c); }
  hit(dir, part, k) { const s = Math.sin(this.yaw), c = Math.cos(this.yaw); this.kickV.x += (dir.x * s + dir.z * c) * 5 * k; this.kickV.z += -(dir.x * c - dir.z * s) * 7 * k; this.kickV.y += (Math.random() - .5) * 5 * k; }
  // i: {pos (y = height of a leap), vel, vy, yaw, low 0..1, look:{yaw,pitch}, air 0..1 (how far through the leap), jump:bool, limp 0..1, shiver, wade 0..1 (through water), rear (nose up, radians), grip: Vector3 the front paws hold on to, gripW}
  update(i, dt) {
    const { P, Q, I, S } = this, pos = this.pos.copy(i.pos).divideScalar(S), vx = i.vel.x / S, vz = i.vel.z / S; this.t += dt; if (this.fresh > 0) this.fresh--; this.acc.set((vx - this.vel.x) / dt, 0, (vz - this.vel.z) / dt).clampLength(0, 26); this.vel.x = vx; this.vel.z = vz; const v = Math.hypot(vx, vz), dy = wrap(i.yaw - this.yaw), turn = dy / dt; this.yaw = i.yaw; this.spd = damp(this.spd, v, 12, dt); this.mv = damp(this.mv, v > .3 && !i.jump ? 1 : 0, 10, dt); this.low = damp(this.low, i.low, i.low > this.low ? 9 : 14, dt); this.splay = damp(this.splay, i.limp || 0, 8, dt); this.airK = damp(this.airK, i.jump ? 1 : 0, i.jump ? 26 : 16, dt);
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), run = this.gal = damp(this.gal, ss(v, 3.2, 4.6), 7, dt), mv = this.mv, duty = lerp(.60, .34, run), freq = v / (.62 + .30 * v), fw = -(this.acc.x * s + this.acc.z * c); if (v > .3 && !i.jump) this.phase = (this.phase + freq * dt) % 1; const ph = this.phase * TAU;
    // hit springs and tail
    for (let n = Math.ceil(dt / .01), h = dt / n; n-- > 0;) { this.kickV.addScaledVector(this.kick, -170 * h).multiplyScalar(1 - 12 * h); this.kick.addScaledVector(this.kickV, h); this.tv.x += (-turn * .22 - this.tl.x * 60 - this.tv.x * 5) * h; this.tv.y += (Math.sin(ph) * run * 1.2 + (i.low > .5 ? .7 : 0) - this.tl.y * 60 - this.tv.y * 5) * h * 8 * .2; this.tl.addScaledVector(this.tv, h); }
    // trunk
    const bob = mv * lerp(.012 * Math.cos(ph * 2), .055 * Math.sin(ph + .6), run), rock = mv * lerp(.02 * Math.sin(ph * 2), .17 * Math.cos(ph + .5), run), flex = mv * run * .34 * Math.sin(ph - .4), J = this.airK, vy = i.vy || 0, jp = clamp(vy * .11, -.5, .55) * J, brt = Math.sin(this.t * 2.2) * .004 * (1 - mv);
    this.pit = damp(this.pit, -this.low * .16 + clamp(fw * .008, -.14, .18), 8, dt); this.roll = damp(this.roll, clamp(turn * v * .018, -.30, .30), 7, dt); const sh = i.shiver ? Math.sin(this.t * 47) * .012 * i.shiver : 0; qe(q1, this.yaw + this.kick.y * .4 + sh, this.pit + rock + jp + this.kick.x * .3 + (i.rear || 0), -this.roll + this.kick.z * .35 + this.splay * .22); Q[I.body].copy(q1); P[I.body].set(pos.x + s * -.16, pos.y + this.H - .035 - this.low * .245 - this.splay * .36 + bob + brt - mv * .02, pos.z + c * -.16).addScaledVector(t1.set(s, 0, c), this.low * .10);
    Q[I.rump].copy(q1).multiply(q2.setFromAxisAngle(X, -flex - this.low * .20 - J * .12 * Math.sign(vy) + (i.low > .5 ? .06 * Math.sin(this.t * 19) * this.low : 0))); P[I.rump].copy(this.o.rump).applyQuaternion(Q[I.body]).add(P[I.body]);
    // head: holds dead level on the target while the body moves under it
    const ly = clamp(wrap(i.look.yaw - this.yaw), -1.1, 1.1), lp = clamp(i.look.pitch, -.7, .6); this.hy = damp(this.hy, ly, 16, dt); this.hp = damp(this.hp, lp, 14, dt); this.lookYaw = this.hy; P[I.head].copy(this.o.head).applyQuaternion(Q[I.body]).add(P[I.body]); qe(Q[I.head], this.yaw + this.hy, this.hp - this.splay * .5, -this.hy * .25 + this.kick.z * .5); this.eye.set(0, .02, -.2).applyQuaternion(Q[I.head]).add(P[I.head]).multiplyScalar(S); this.muzzle.copy(this.eye);
    P[I.tail].copy(this.o.tail).applyQuaternion(Q[I.rump]).add(P[I.rump]); Q[I.tail].copy(Q[I.rump]).multiply(qe(q2, clamp(this.tl.x, -.9, .9), clamp(this.tl.y, -.6, .8) - run * mv * .75 - this.low * .3 + this.splay * .8, 0));
    // legs
    for (const f of this.leg) {
      f.g = damp(f.g, run > .5 ? wrap((GALLOP[f.i] - TROT[f.i]) * TAU) / TAU : 0, 6, dt); const p0 = (this.phase + TROT[f.i] + f.g + 1) % 1, a = f.a; let pit = 0;
      if (i.jump) { // folded up at take-off, reaching at the top, fronts first on the way down
        const u = i.air, reach = ss(u, .15, .75), x = f.hx * 1.05, y = f.front ? lerp(-.30, -.50, ss(u, .6, 1)) : lerp(-.56, -.34, ss(u, .1, .5)), z = f.front ? lerp(-.10, -.52, reach) : lerp(.62, .55, u) - ss(u, .7, 1) * .3; t1.set(x, y, z + (f.front ? 0 : 0)).applyQuaternion(Q[I.body]).add(P[I.body]); t1.y = Math.max(t1.y, Math.min(0, pos.y) * 1.6 + (f.front ? .16 : .21)); if (f.front && i.gripW > 0) { t2.copy(i.grip).divideScalar(S); t2.x += c * f.hx * .9; t2.z -= s * f.hx * .9; t1.lerp(t2, i.gripW); } f.p.set(t1.x, 0, t1.z); f.h = t1.y; a.copy(t1); f.planted = false; f.air = true; f.from.copy(f.p); pit = f.front ? .7 - reach * .5 : -.8; f.pitch = pit;
      } else {
        if (f.air) { f.air = false; f.planted = true; f.h = 0; this.home(f, f.p); f.p.x += this.vel.x * .06; f.p.z += this.vel.z * .06; this.onStep?.(t1.copy(f.p).multiplyScalar(S), v * S); }
        if (v > .3) {
          if (p0 < duty) { if (!f.planted) { f.planted = true; f.p.copy(f.to); this.onStep?.(t1.copy(f.p).multiplyScalar(S), v * S); } const u = p0 / duty; f.h = 0; pit = lerp(.30, -.55, u) * lerp(.6, 1, run); f.t = 1; }
          else { if (f.planted) { f.planted = false; f.from.copy(f.p); f.s0 = (p0 - duty) / (1 - duty); } const u = clamp(((p0 - duty) / (1 - duty) - f.s0) / Math.max(.2, 1 - f.s0), 0, 1), lead = Math.min((1 - p0) / freq + duty / freq * .5, .6); this.home(f, f.to); f.to.x += this.vel.x * lead; f.to.z += this.vel.z * lead; const e = u * u * (3 - 2 * u); f.p.lerpVectors(f.from, f.to, e); f.h = Math.sin(Math.PI * u) * (lerp(.10, .22, run) + (i.wade ? .10 * i.wade : 0)); pit = lerp(-.8, .35, ss(u, .2, .9)); }
        } else { this.home(f, t2); if (this.fresh > 0) { f.p.copy(t2); f.planted = true; } else if (f.planted) { f.err = Math.hypot(f.p.x - t2.x, f.p.z - t2.z); f.h = 0; const mate = this.leg[f.i ^ 1], diag = this.leg[3 - f.i]; if (f.err > .09 && mate.planted && f.err >= mate.err - .03 && (diag.planted || true)) { f.planted = false; f.t = 0; f.dur = .16; f.from.copy(f.p); f.s0 = 0; } } else { f.t = Math.min(1, (f.t >= 1 ? 0 : f.t) + dt / f.dur); const u = f.t; f.p.lerpVectors(f.from, t2, u * u * (3 - 2 * u)); f.h = Math.sin(Math.PI * u) * .07; if (u >= 1) { f.planted = true; f.h = 0; f.err = 0; this.onStep?.(t1.copy(f.p).multiplyScalar(S), .7); } } pit = 0; }
        f.pitch = damp(f.pitch, pit, 26, dt); a.copy(f.toe).negate().applyEuler(eu.set(f.pitch, this.yaw, 0)).add(f.p); a.y += f.h + pos.y; a.y = Math.max(a.y, .08);
      }
      if (this.fresh > 0) f.l.copy(a); else { t1.subVectors(a, f.l); const l = t1.length(), m = FAST * dt; if (l > m) a.copy(f.l).addScaledVector(t1, m / l); f.l.copy(a); }
      const L = f.L; P[L.a].copy(f.o).applyQuaternion(Q[f.par]).add(P[f.par]); t5.set(f.sd * (.10 + this.low * .35 + this.splay * .8), .05, f.front ? 1 : -1).applyAxisAngle(Y, this.yaw).normalize(); L.solve(P, Q, a, t5); qe(Q[f.c], this.yaw, f.pitch, 0);
    }
    this.plates?.update(dt);
  }
}

// What is left of one: trunk points, three points a leg, distance constraints.
const N = 7 + 12, BL = 7;
export class QuadWreck {
  constructor(rig, anim) {
    this.an = anim; this.S = rig.s; const at = rig.at, I = rig.idx, leg = anim.leg; this.x = Array.from({ length: N }, V); this.o = Array.from({ length: N }, V); this.r = new Float32Array(N).fill(.05); this.c = new Uint8Array(N); for (let i = 0; i < 5; i++) this.r[i] = .09; this.r[5] = .06; this.r[6] = .03; this.active = this.asleep = false;
    const b = [I.aFL, I.aFR, I.aBL, I.aBR].map(i => at[i].clone()); b.push(V(0, .76, .05), V(0, .66, -.70), V(0, 1.0, .66)); for (const f of leg) b.push(at[f.L.b].clone(), at[f.c].clone(), at[f.c].clone().add(f.toe)); this.b = b; const d = (i, j) => b[i].distanceTo(b[j]); this.con = []; const rod = (i, j, s = 1) => this.con.push([i, j, d(i, j), d(i, j), s]), rng = (i, j, lo, hi, s = 1) => this.con.push([i, j, lo, hi, s]);
    for (let i = 0; i < 5; i++) for (let j = i + 1; j < 5; j++) rod(i, j); for (const i of [0, 1, 4]) rng(5, i, d(5, i) * .86, d(5, i) * 1.06, .8); for (const i of [2, 3]) rng(6, i, d(6, i) * .5, d(6, i) * 1.02, .5); for (let k = 0; k < 4; k++) { const q = BL + k * 3; rod(k, q); rod(q, q + 1); rod(q + 1, q + 2); rng(k, q + 1, .16, d(k, q + 1) * 1.15); rng(q, q + 2, .20, 9, .6); rng(q, k ^ 1, .20, 9, .6); rng(q, 4, .22, 9, .6); rng(q + 2, 4, .2, 9, .5); }
    const fr = (r, f) => { t2.copy(f).addScaledVector(r, -f.dot(r)).normalize(); return Qn().setFromRotationMatrix(basis(r, t2)); }; this.fr = fr; this.inv = fr(V().subVectors(b[1], b[0]).normalize(), V(0, 0, -1)).invert(); this.mid = V().addVectors(b[0], b[1]).multiplyScalar(.5).sub(at[I.body]).negate(); this.hq = Qn(); this.tq = Qn(); this.P0 = null;
  }
  live(i, out) { const { P, Q, leg } = this.an, I = this.an.I; if (i < 4) return out.copy(P[leg[i].L.a]); if (i < 7) return out.copy(this.b[i]).sub(this.an.rig.at[I[i === 4 ? 'body' : i === 5 ? 'head' : 'tail']]).applyQuaternion(Q[I[i === 4 ? 'body' : i === 5 ? 'head' : 'tail']]).add(P[I[i === 4 ? 'body' : i === 5 ? 'head' : 'tail']]); const f = leg[(i - BL) / 3 | 0], k = (i - BL) % 3; return k === 0 ? out.copy(P[f.L.b]) : k === 1 ? out.copy(P[f.c]) : out.copy(f.toe).applyQuaternion(Q[f.c]).add(P[f.c]); }
  anchors(o) { for (let i = 0; i < N; i++) this.live(i, o[i]); }
  start(prev, dt, vel, hit) {
    this.active = true; this.asleep = false; this.t = this.still = this.acc = 0; t4.copy(hit.point).divideScalar(this.S); for (let i = 0; i < N; i++) { const p = this.live(i, this.x[i]); p.y = Math.max(p.y, this.r[i]); t1.subVectors(p, prev[i]).divideScalar(dt).clampLength(0, 8).multiplyScalar(.6).addScaledVector(vel, .4 / this.S); const k = Math.exp(-((p.distanceTo(t4) / .3) ** 2)); t1.addScaledVector(hit.dir, hit.power * (i < 5 ? 1.5 : .5) + k * 2.4 * hit.power); t1.y += hit.power * (i < 5 ? .9 : .3); this.o[i].copy(p).addScaledVector(t1, -1 / 120); }
    this.c.fill(0); this.hq.copy(this.an.Q[this.an.I.body]).invert().multiply(this.an.Q[this.an.I.head]); this.tq.copy(this.an.Q[this.an.I.rump]).invert().multiply(this.an.Q[this.an.I.tail]);
  }
  step(dt, ph) {
    if (!this.active || this.asleep) return; this.t += dt; this.lastDt = dt; this.acc = Math.min(this.acc + dt, .05); const h = 1 / 120, { x, o, con, r, c } = this; let mv = 0, any = false;
    while (this.acc >= h) {
      this.acc -= h; any = true; for (let i = 0; i < N; i++) { const p = x[i], q = o[i], k = c[i] ? .80 : .9985, a = p.x - q.x, b = p.y - q.y, d = p.z - q.z; q.copy(p); p.x += a * k; p.y += b * .9985 - 9.8 / this.S * h * h; p.z += d * k; }
      for (let it = 0; it < 7; it++) { for (const [i, j, lo, hi, s] of con) { const a = x[i], b = x[j], dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-4, t = d < lo ? lo : d > hi ? hi : d; if (t === d) continue; const wi = i < 5 ? .3 : 1, wj = j < 5 ? .3 : 1, k = (d - t) / d / (wi + wj) * s; a.x += dx * k * wi; a.y += dy * k * wi; a.z += dz * k * wi; b.x -= dx * k * wj; b.y -= dy * k * wj; b.z -= dz * k * wj; } if (it & 1 || it === 6) for (let i = 0; i < N; i++) this.world(i, ph); }
      for (let i = 0; i < 5; i++) mv = Math.max(mv, x[i].distanceTo(o[i]));
    }
    if (any) { this.still = mv < .0009 ? this.still + dt : 0; if ((this.still > .4 && this.t > 1) || this.t > 6) this.asleep = true; } this.pose(dt);
  }
  world(i, ph) { const p = this.x[i], S = this.S, r = this.r[i]; this.c[i] = 0; if (p.y < r) { p.y = r; this.c[i] = 1; } const X_ = p.x * S, Y_ = p.y * S + (this.base || 0), Z_ = p.z * S, R = r * S; for (const b of ph.near(X_, Z_)) { const ly = Y_ - b.y; if (Math.abs(ly) > b.hy + R) continue; const dx = X_ - b.x, dz = Z_ - b.z, lx = dx * b.c - dz * b.s, lz = dx * b.s + dz * b.c, ex = b.hx + R - Math.abs(lx), ez = b.hz + R - Math.abs(lz), ey = b.hy + R - Math.abs(ly); if (ex <= 0 || ez <= 0 || ey <= 0) continue; if (ey < ex && ey < ez) { p.y += Math.sign(ly) * ey / S; this.c[i] = 1; } else if (ex < ez) { const k = Math.sign(lx) * ex / S; p.x += b.c * k; p.z -= b.s * k; } else { const k = Math.sign(lz) * ez / S; p.x += b.s * k; p.z += b.c * k; } return; } }
  pose(dt) {
    const { P, Q, I, leg, o } = this.an, x = this.x; t3.subVectors(x[1], x[0]).normalize(); t1.addVectors(x[0], x[1]).multiplyScalar(.5); t4.addVectors(x[2], x[3]).multiplyScalar(.5); t5.subVectors(t1, t4).normalize(); q1.copy(this.fr(t3, t5)).multiply(this.inv); Q[I.body].copy(q1); P[I.body].copy(this.mid).applyQuaternion(q1).add(t1); Q[I.rump].copy(q1); P[I.rump].copy(o.rump).applyQuaternion(q1).add(P[I.body]); P[I.head].copy(o.head).applyQuaternion(q1).add(P[I.body]); Q[I.head].copy(q1).multiply(this.hq); t1.subVectors(x[5], P[I.head]).normalize(); t2.set(0, -.04, -.26).normalize().applyQuaternion(Q[I.head]); q2.setFromUnitVectors(t2, t1); Q[I.head].premultiply(q2); P[I.tail].copy(o.tail).applyQuaternion(q1).add(P[I.rump]); Q[I.tail].copy(q1).multiply(this.tq); t1.subVectors(x[6], P[I.tail]).normalize(); t2.set(0, .30, .26).normalize().applyQuaternion(Q[I.tail]); Q[I.tail].premultiply(q2.setFromUnitVectors(t2, t1));
    for (const f of leg) { const k = BL + f.i * 3, L = f.L; P[L.a].copy(f.o).applyQuaternion(q1).add(P[f.par]); P[L.b].copy(x[k]); P[f.c].copy(x[k + 1]); t4.set(f.front ? 1 : -1, 0, 0).applyQuaternion(q1); L.orient(P, Q, t4.clone()); t1.subVectors(x[k + 2], x[k + 1]).normalize(); Q[f.c].copy(q1); t2.copy(f.toe).normalize().applyQuaternion(q1); Q[f.c].premultiply(q2.setFromUnitVectors(t2, t1)); }
    this.an.plates?.update(dt);
  }
}
export const QUAD_POINTS = N;
