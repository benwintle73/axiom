// Procedural animator. Feet are planted in the world and stepped (never slid), everything else is layered on top:
// pelvis -> spine -> rifle (follows the aim) -> arm IK to the rifle (or free arms, or a screen in the left hand) -> leg IK to the feet -> hit springs.
// Body frame: faces -Z at yaw 0, right = +X. Positive yaw turns left. Positive pitch looks up.
import * as THREE from 'three';
import { B, basis } from './rig.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Qn = () => new THREE.Quaternion(), { clamp, lerp, smoothstep: ss } = THREE.MathUtils, D = Math.PI / 180, TAU = Math.PI * 2;
export const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
const eul = new THREE.Euler(0, 0, 0, 'YXZ'), qe = (q, yaw, pitch, roll) => q.setFromEuler(eul.set(pitch, yaw, roll));
const t1 = V(), t2 = V(), t3 = V(), t4 = V(), t5 = V(), t6 = V(), q1 = Qn(), q2 = Qn(), q3 = Qn(), Y = V(0, 1, 0);

// rifle poses: position of the rifle origin in the chest-heading frame (relative to the chest joint) + direction
const GUN = { ready: { p: V(.115, -.055, -.27), y: 38, x: -36, r: 8 }, carry: { p: V(.10, .02, -.29), y: 52, x: 14, r: -4 }, high: { p: V(.13, .06, -.27), y: 14, x: 46, r: 0 }, slack: { p: V(.12, -.20, -.25), y: 24, x: -52, r: 12 } };
for (const k in GUN) { const g = GUN[k]; g.q = qe(Qn(), g.y * D, g.x * D, g.r * D); }
const guns = c => Object.fromEntries(Object.entries(c).map(([k, a]) => [k, { p: V(a[0], a[1], a[2]), q: qe(Qn(), a[3] * D, a[4] * D, a[5] * D) }])), GUN_S = guns({ ready: [.31, -.20, -.16, 2, -22, 4], carry: [.31, -.20, -.12, 2, 8, 0], high: [.32, -.06, -.16, 0, 44, 0], slack: [.28, -.34, -.14, 8, -50, 12] }), HIP_S = [.31, -.12, -.20];
const BUTT = V(0, .0, .322), GRIP_R = { f: V(-.06, .10, -1).normalize(), u: V(.02, 1, .17).normalize() }, GRIP_L = { f: V(.80, -.20, -.52).normalize(), u: V(-.30, .45, -.82).normalize() };
const orth = (f, u) => { u.addScaledVector(f, -u.dot(f)).normalize(); }; orth(GRIP_R.f, GRIP_R.u); orth(GRIP_L.f, GRIP_L.u);
const qGripR = Qn().setFromRotationMatrix(basis(GRIP_R.f, GRIP_R.u)), qGripL = Qn().setFromRotationMatrix(basis(GRIP_L.f, GRIP_L.u));
// palm centre in hand space (f, u, n): where a held cylinder's axis passes. n = f x u for the left hand and -(f x u) for the right
const PALM_R = V(.082, -.002, -.031), PALM_L = V(.082, -.002, .034), AT_R = V(-.004, -.052, .012), AT_L = V(0, .026, -.235), AT_MAG = V(0, -.115, -.112);
const wristOn = (qh, at, palm) => V().copy(palm).applyQuaternion(qh).negate().add(at);
const W_R = wristOn(qGripR, AT_R, PALM_R), W_L = wristOn(qGripL, AT_L, PALM_L);
const qBarL = Qn().setFromRotationMatrix(basis(V(0, .5, -.86).normalize(), V(1, 0, 0))), W_BAR = wristOn(qBarL, V(-.03, 0, .06), PALM_L); // the screen's handle
const qLift = Qn().setFromRotationMatrix(basis(V(0, .1, -1).normalize(), V(-1, 0, 0)));
const qMagL = Qn().setFromRotationMatrix(basis(V(.25, .35, -.9).normalize(), (() => { const u = V(.1, .93, .36); orth(V(.25, .35, -.9).normalize(), u); return u; })())), W_MAG = wristOn(qMagL, AT_MAG, V(.082, 0, .034));

class Spring { constructor(k, c) { this.k = k; this.c = c; this.x = V(); this.v = V(); } reset() { this.x.set(0, 0, 0); this.v.set(0, 0, 0); } step(dt) { const n = Math.ceil(dt / .009), h = dt / n; for (let i = 0; i < n; i++) { this.v.addScaledVector(this.x, -this.k * h).multiplyScalar(Math.max(0, 1 - this.c * h)); this.x.addScaledVector(this.v, h); } } }
class Limb { // two-bone IK working on bind-delta rotations
  constructor(rig, a, b, c, hinge) {
    this.a = a; this.b = b; this.c = c; const p = rig.bind, d1 = V().subVectors(p[b], p[a]), d2 = V().subVectors(p[c], p[b]); this.l1 = d1.length(); this.l2 = d2.length(); d1.normalize(); d2.normalize(); this.h0 = hinge ? hinge.clone() : V().crossVectors(d1, d2).normalize(); this.ax = d2.clone();
    const f = d => { const h = this.h0.clone(); orth(d, h); return Qn().setFromRotationMatrix(basis(d, h)).invert(); }; this.f1 = f(d1); this.f2 = f(d2); this.hinge = V(1, 0, 0);
  }
  // S fixed (P[a]); target T; pole = direction the middle joint should point. Writes P[b], P[c], Q[a], Q[b].
  solve(P, Q, T, pole) {
    const S = P[this.a], d = t1.subVectors(T, S); let L = d.length(); const mx = (this.l1 + this.l2) * .9985, mn = Math.abs(this.l1 - this.l2) + .06; d.divideScalar(L || 1); L = clamp(L, mn, mx);
    const x = (this.l1 * this.l1 - this.l2 * this.l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, this.l1 * this.l1 - x * x)), b = t2.copy(pole).addScaledVector(d, -pole.dot(d)).normalize(), hg = this.hinge.crossVectors(b, d);
    P[this.b].copy(S).addScaledVector(d, x).addScaledVector(b, h); P[this.c].copy(S).addScaledVector(d, L);
    this.orient(P, Q, hg);
  }
  orient(P, Q, hg) { const u = t3.subVectors(P[this.b], P[this.a]).normalize(); t4.copy(hg); orth(u, t4); Q[this.a].setFromRotationMatrix(basis(u, t4)).multiply(this.f1); u.subVectors(P[this.c], P[this.b]).normalize(); t4.copy(hg); orth(u, t4); Q[this.b].setFromRotationMatrix(basis(u, t4)).multiply(this.f2); }
}
export class Animator {
  constructor(rig, body) {
    this.rig = rig; this.S = rig.s; this.C = rig.spec; this.pos = V(); this.gunW = V(); this.toe = V(); this.body = body; this.P = body.P; this.Q = body.Q; const b = rig.bind; this.off = (i, j) => V().subVectors(b[i], b[j]);
    this.armL = new Limb(rig, B.uarmL, B.farmL, B.handL); this.armR = new Limb(rig, B.uarmR, B.farmR, B.handR); this.legL = new Limb(rig, B.thighL, B.shinL, B.footL, V(-1, 0, 0)); this.legR = new Limb(rig, B.thighR, B.shinR, B.footR, V(-1, 0, 0));
    this.links = [[B.spine, B.hips], [B.chest, B.spine], [B.neck, B.chest], [B.head, B.neck], [B.clavL, B.chest], [B.clavR, B.chest], [B.uarmL, B.clavL], [B.uarmR, B.clavR], [B.thighL, B.hips], [B.thighR, B.hips]].map(([c, p]) => ({ c, p, o: this.off(c, p) })); this.link = {}; for (const l of this.links) this.link[l.c] = l;
    this.hipH = b[B.hips].y; this.ankle = b[B.footL].y; this.magOff = this.off(B.mag, B.gun);
    this.foot = [0, 1].map(i => ({ i, p: V(), from: V(), to: V(), yaw: 0, fromYaw: 0, planted: true, t: 1, dur: .3, h: 0, pitch: 0, roll: 0, s: 0, s0: 0, toYaw: 0, idle: false }));
    this.limp = new Spring(26, 2.2); this.arms2 = [0, 1].map(() => ({ w: 0, p: V() })); // free arms: where a hand should be, in arm lengths from the shoulder, and how much it is
    this.hitBody = new Spring(150, 13); this.hitHead = new Spring(190, 14); this.hitPos = new Spring(120, 13); this.recoil = new Spring(420, 26); this.hitArm = new Spring(170, 13); this.muzzle = V(); this.muzzleDir = V(0, 0, -1); this.eye = V(); this.gunQ = Qn(); this.gunP = V(); this.onStep = null; this.setup(); this.reset(V(), 0);
  }
  // free: no rifle, the arms swing or go where arms2 says. screen: a plate held in the left hand. limp: the left arm hangs dead. limps: drags the right leg (below zero: the left)
  setup(o = {}) { this.free = !!o.free; this.screen = o.screen || null; this.limpArm = !!o.limp; this.limps = o.limps || 0; this.gun = this.screen ? GUN_S : GUN; this.hip = this.screen ? HIP_S : null; this.muz = o.muzzle || this.C.muzzle; }
  reset(at, yaw) {
    const pos = this.pos.copy(at).divideScalar(this.S);
    Object.assign(this, { phase: Math.random(), yaw, pelYaw: yaw, crouch: 0, aimW: 0, runW: 0, highW: 0, slackW: 0, lean: 0, pitch: 0, moveW: 0, drop: .04, lookYaw: 0, lookPitch: 0, leanF: 0, leanS: 0, reload: -1, breath: Math.random() * 9, spd: 0, fresh: 3, lookHold: 0, lookAtY: 0, lookAtP: 0, stance: 0, stumble: 0, seed: Math.random() * 100, kneel: 0 });
    this.vel = this.vel || V(); this.vel.set(0, 0, 0); this.acc = this.acc || V(); this.acc.set(0, 0, 0); for (const s of [this.hitBody, this.hitHead, this.hitPos, this.recoil, this.hitArm, this.limp]) s.reset(); for (const a of this.arms2) a.w = 0;
    for (const f of this.foot) { this.home(f, pos, yaw, f.p); f.to.copy(f.p); f.from.copy(f.p); f.yaw = yaw; f.planted = true; f.h = f.pitch = 0; f.t = 1; }
  }
  // resting spot for a foot. st 0 = relaxed, 1 = bladed shooting stance, 2 = kneeling
  home(f, pos, yaw, out) {
    const L = f.i === 0, a = this.stance, k = this.kneel, x = (L ? -1 : 1) * this.C.wide * lerp(lerp(.115, .150, a), L ? .13 : .12, k), z = L ? lerp(lerp(-.035, -.19, a), -.30, k) : lerp(lerp(.035, .17, a), .36, k), s = Math.sin(yaw), c = Math.cos(yaw);
    return out.set(pos.x + x * c + z * s, 0, pos.z - x * s + z * c);
  }
  // a hit: dir = bullet direction (world), part, strength 0..1.5
  hit(dir, part, k, side = Math.random() < .5 ? -1 : 1) {
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), lx = dir.x * c - dir.z * s, lz = dir.x * s + dir.z * c; // to body frame
    if (part === 'head') { this.hitHead.v.x += -lz * -9 * k; this.hitHead.v.z += -lx * 9 * k; this.hitHead.v.y += (Math.random() - .5) * 8 * k; this.hitBody.v.x += lz * 3 * k; this.hitBody.v.z += -lx * 3 * k; }
    else if (part === 'torso') { this.hitBody.v.x += lz * 11 * k; this.hitBody.v.z += -lx * 9 * k; this.hitBody.v.y += -side * lz * 9 * k; this.hitHead.v.x += -lz * 5 * k; this.hitHead.v.z += lx * 3 * k; }
    else { this.hitBody.v.y += -side * lz * 6 * k; this.hitBody.v.z += -side * 4.5 * k; this.hitBody.v.x += -2.2 * k; this.hitPos.v.y -= .9 * k; }
    this.hitPos.v.x += dir.x * 2.1 * k; this.hitPos.v.z += dir.z * 2.1 * k; this.hitArm.v.x += (Math.random() - .5) * 3 * k; this.hitArm.v.y += -2.4 * k; this.hitArm.v.z += lz * 1.2 * k;
  }
  shot() { this.recoil.v.z += 1.15; this.recoil.v.x += .55 + Math.random() * .3; this.recoil.v.y += (Math.random() - .5) * .7; this.hitBody.v.x += .42; this.hitBody.v.y -= .3; }

  // i: {pos, vel, yaw, aimPitch, aimYaw(world), aim 0..1, crouch 0..1, lean -1..1, look: {yaw,pitch}, high, slack}
  update(i, dt) {
    const { P, Q } = this, S = this.S, pos = this.pos.copy(i.pos).divideScalar(S), V_ = t6.copy(i.vel).divideScalar(S), vx = V_.x, vz = V_.z; this.breath += dt; if (this.fresh > 0) this.fresh--;
    this.acc.set((vx - this.vel.x) / dt, 0, (vz - this.vel.z) / dt).clampLength(0, 22); this.vel.x = vx; this.vel.z = vz; const v = Math.hypot(vx, vz); this.spd = damp(this.spd, v, 14, dt);
    this.yaw = i.yaw; this.crouch = damp(this.crouch, i.crouch, 7.5, dt); this.aimW = damp(this.aimW, i.aim, i.aim > this.aimW ? 11 : 7, dt); this.lean = damp(this.lean, i.lean, 9, dt); this.pitch = damp(this.pitch, i.aimPitch, 16, dt); this.highW = damp(this.highW, i.high || 0, 8, dt); this.slackW = damp(this.slackW, i.slack || 0, 10, dt); this.stumble = damp(this.stumble, i.stumble || 0, 9, dt); this.wade = i.wade || 0;
    const cr = this.crouch, mv = this.moveW = damp(this.moveW, v > .25 ? 1 : 0, 10, dt), run = ss(this.spd, 2.0, 4.2); this.runW = damp(this.runW, run * (1 - i.aim), 8, dt);
    this.stance = damp(this.stance, Math.max(i.aim, cr * .8), 8, dt); this.kneel = damp(this.kneel, cr > .72 && mv < .5 ? 1 : 0, 8, dt); const kn = this.kneel;
    // hips follow the direction of travel, shoulders follow the aim
    let hy = i.yaw - 14 * D * this.stance * (1 - mv); if (v > .4) { const mdir = Math.atan2(-vx, -vz); let r = wrap(mdir - i.yaw); this.back = Math.abs(r) > (this.back ? 95 : 118) * D; if (this.back) r = wrap(r + Math.PI); hy = i.yaw + clamp(r, -62 * D, 62 * D) * .88; } else this.back = false;
    this.pelYaw += clamp(wrap(hy - this.pelYaw), -9 * dt, 9 * dt); if (Math.abs(wrap(hy - this.pelYaw)) > 1.6) this.pelYaw = hy + 1.6 * Math.sign(wrap(this.pelYaw - hy));
    this.legs(pos, v, run, dt);
    // --- pelvis
    const duty = this.duty, ph = this.phase, mid = Math.cos(TAU * 2 * (ph - duty / 2)), sw = Math.cos(TAU * (ph - duty / 2)), bobA = lerp(.017, -.040, run) * mv, br = Math.sin(this.breath * 1.7) * .0012 * (1 - mv);
    const drop = lerp(lerp(.022, .075, this.stance), .30, ss(cr, 0, .6)) + ss(cr, .5, 1) * .245 + run * mv * .055 + mv * .02 + this.stumble * .20; this.drop = damp(this.drop, drop, 14, dt);
    const psn = Math.sin(this.pelYaw), pcs = Math.cos(this.pelYaw), sway = -sw * lerp(.022, .010, run) * mv + Math.sin(this.breath * .55 + this.seed) * .004 * (1 - mv) * (1 - this.aimW * .7), hipBack = .035 * this.stance + ss(cr, .2, 1) * .02 + kn * .02;
    const hp = P[B.hips].set(pos.x + (sway - this.limps * .045 * (1 + .6 * sw * mv)) * pcs + hipBack * psn, pos.y + this.hipH - this.drop + bobA * mid + br - Math.abs(this.limps) * (.05 + .055 * Math.max(0, this.limps < 0 ? -sw : sw) * mv), pos.z - sway * psn + hipBack * pcs).add(this.hitPos.x);
    // lateral lean shifts the hips over the peeking foot
    const isn = Math.sin(i.yaw), ics = Math.cos(i.yaw), ln = this.lean; hp.x += ln * .10 * ics; hp.z -= ln * .10 * isn;
    // leaning into acceleration and speed (body frame)
    const fw = -(this.acc.x * isn + this.acc.z * ics), rt = this.acc.x * ics - this.acc.z * isn, vf = -(vx * isn + vz * ics), vr = vx * ics - vz * isn;
    this.leanF = damp(this.leanF, clamp(fw * .012, -.17, .17) + clamp(vf * .030, -.07, .20) * (.5 + .5 * run), 7, dt); this.leanS = damp(this.leanS, clamp(rt * .011, -.14, .14) + vr * .012, 7, dt);
    const pYaw = this.pelYaw + Math.cos(TAU * ph) * lerp(.10, .17, run) * -1 * mv * (this.back ? -1 : 1), aimS = this.aimW;
    qe(Q[B.hips], pYaw, -(.04 + this.leanF * .55 + ss(cr, .1, .8) * .22 + run * mv * .05) + kn * .16 + this.stumble * -.25, sw * lerp(.055, .035, run) * mv - this.leanS * .5 - ln * .10 + this.limps * .10);
    // lower the hips until both planted feet are in reach
    const reach = this.legL.l1 + this.legL.l2 - .006; let need = 0; for (const f of this.foot) { const l = this.link[f.i ? B.thighR : B.thighL], h = t1.copy(l.o).applyQuaternion(Q[B.hips]).add(hp), dx = f.a.x - h.x, dz = f.a.z - h.z, dh = Math.sqrt(Math.max(.02, reach * reach - dx * dx - dz * dz)); if (f.planted) need = Math.max(need, h.y - f.a.y - dh); } this.pull = damp(this.pull || 0, clamp(need, 0, .22), need > (this.pull || 0) ? 40 : 10, dt); hp.y -= this.pull;
    this.child(B.spine);
    // --- shoulders: bladed behind the rifle, twist counter to the hips, hit springs on top
    const hb = this.hitBody.x, blade = lerp(lerp(-.10, -.16, this.runW), this.C.blade, aimS), cy = i.yaw + blade + lerp(.06, .11, run) * Math.cos(TAU * ph) * mv * (1 - aimS * .75) + hb.y, up = lerp(0, this.pitch, aimS);
    const cPitch = -(.03 + this.leanF * 1.05 + ss(cr, .15, 1) * lerp(.42, .16, aimS) + aimS * .085 + this.runW * .10) + up * .55 + hb.x + br * 2.4 - this.stumble * .42, cRoll = -this.leanS - ln * .30 + hb.z + sw * .02 * mv;
    qe(Q[B.chest], cy, cPitch, cRoll); Q[B.spine].slerpQuaternions(Q[B.hips], Q[B.chest], .52); this.child(B.chest); this.child(B.neck);
    // --- head
    const hh = this.hitHead.x, ly = i.look ? wrap(i.look.yaw - cy) : 0, lp = i.look ? i.look.pitch : 0; this.lookHold -= dt; if (this.lookHold <= 0 && (Math.abs(ly - this.lookAtY) > .10 || Math.abs(lp - this.lookAtP) > .06)) { this.lookAtY = clamp(ly, -1.15, 1.15); this.lookAtP = clamp(lp, -.6, .6); this.lookHold = .10 + Math.random() * .16; } this.lookYaw = damp(this.lookYaw, this.lookAtY, 24, dt); this.lookPitch = damp(this.lookPitch, this.lookAtP, 24, dt);
    qe(Q[B.head], cy + this.lookYaw + hh.y, this.lookPitch - .05 - aimS * .10 + hh.x - this.stumble * .55 - Math.abs(this.limps) * .10, hh.z + this.limps * .16 - aimS * .13 + ln * .10 + cRoll * .35); Q[B.neck].slerpQuaternions(Q[B.chest], Q[B.head], .5); this.child(B.head); this.eye.set(0, .115, -.09).applyQuaternion(Q[B.head]).add(P[B.head]).multiplyScalar(S);
    // --- rifle
    this.rifle(i, cy, aimS, dt, run, mv, sw);
    this.arms(i, dt);
    // --- legs
    for (const f of this.foot) { const L = f.i ? this.legR : this.legL, th = f.i ? B.thighR : B.thighL, fb = f.i ? B.footR : B.footL, sd = f.i ? 1 : -1; this.child(th); const o = sd * (.12 + kn * (f.i ? .10 : .05) + cr * .22), fy = f.yawNow, sn = Math.sin(fy), cs = Math.cos(fy); t5.set(-sn + o * cs, .12 - kn * (f.i ? .55 : 0), -cs - o * sn).normalize(); L.solve(P, Q, f.a, t5); qe(Q[fb], fy - sd * .0, f.pitchNow, 0); }
    this.plates?.update(dt); for (const s of [this.hitBody, this.hitHead, this.hitPos, this.recoil, this.hitArm, this.limp]) s.step(dt);
  }
  step(p, v) { this.onStep?.(this.toe.copy(p).multiplyScalar(this.S), v * this.S); }
  child(c) { const l = this.link[c]; this.P[c].copy(l.o).applyQuaternion(this.Q[l.p]).add(this.P[l.p]); }

  legs(pos, v, run, dt) {
    const F = this.foot, moving = v > .25, duty = this.duty = lerp(.62, .36, run), stride = (.80 + .43 * v) * (1 - this.crouch * .25), freq = v / stride, py = this.pelYaw;
    if (moving) this.phase = (this.phase + freq * dt) % 1;
    for (const f of F) {
      const sd = f.i ? 1 : -1, ph = (this.phase + (f.i ? .5 : 0)) % 1, lat = (.085 + .03 * (1 - run) + this.crouch * .05) * this.C.wide;
      if (moving) {
        const st = ph < duty, shuffling = f.idle && !f.planted; f.idle = false;
        if (st && !f.planted) { f.planted = true; if (!shuffling) { f.p.copy(f.to); f.yaw = f.toYaw; } f.t = 0; this.step(f.p, v); }
        if (!st) {
          if (f.planted || shuffling) { f.planted = false; f.from.copy(f.p); f.fromYaw = f.yaw; f.lift = f.h; f.s0 = (ph - duty) / (1 - duty); }
          const s = f.s = clamp(((ph - duty) / (1 - duty) - f.s0) / Math.max(.15, 1 - f.s0), 0, 1), tr = (1 - ph) / freq, lead = Math.min(tr + duty / freq * .5, .75), cs = Math.cos(py), sn = Math.sin(py);
          f.to.set(pos.x + this.vel.x * lead + sd * lat * cs, 0, pos.z + this.vel.z * lead - sd * lat * sn); f.toYaw = py - sd * .06; const e = s * s * (3 - 2 * s) * .72 + s * .28;
          f.p.lerpVectors(f.from, f.to, e); f.yaw = f.fromYaw + wrap(f.toYaw - f.fromYaw) * e; const bk = this.back ? .45 : 1;
          f.h = Math.sin(Math.PI * Math.pow(s, .82)) * lerp(.075, .20, run * bk) + run * bk * .13 * Math.exp(-(((s - .33) / .22) ** 2));
          if (this.wade) f.h += Math.sin(Math.PI * s) * .17 * this.wade; /* through water: every step clears the surface */ f.pitch = this.back ? lerp(-.35, .12, s) * Math.sin(Math.PI * s) : lerp(-lerp(.62, 1.25, run), lerp(.30, .16, run), ss(s, .18, .88)) * Math.min(1, s * 7 + .75); f.t = 0;
        } else { // stance: heel strike, flat, then roll over the ball of the foot
          const s = ph / duty; f.s = s; f.h = 0; f.pitch = this.back ? .0 : (lerp(.28, .10, run) * (1 - ss(s, 0, .16)) - lerp(.55, .85, run) * ss(s, .55, 1) ** 1.6);
        }
      } else { // standing: re-plant one foot at a time when the body has drifted or turned
        this.home(f, pos, py + 14 * D * this.stance, t6); const yw = py + (f.i ? -.30 : .12) * (.35 + this.stance * .65);
        if (f.planted) { f.pitch = damp(f.pitch, 0, 14, dt); f.h = 0; const o = F[1 - f.i], er = Math.hypot(f.p.x - t6.x, f.p.z - t6.z) + Math.abs(wrap(yw - f.yaw)) * .22, oer = o.err || 0; f.err = er; if (this.fresh > 0) { f.p.copy(t6); f.yaw = yw; } else if (er > .10 && o.planted && er >= oer - .02) { f.planted = false; f.idle = true; f.t = 0; f.dur = clamp(.20 + er * .28, .22, .40); f.from.copy(f.p); f.fromYaw = f.yaw; } }
        else { if (!f.idle) { f.idle = true; f.t = 0; f.dur = .24; f.from.copy(f.p); f.fromYaw = f.yaw; f.h0 = f.h; f.p0 = f.pitch; } f.t += dt / f.dur; const s = Math.min(1, f.t), e = s * s * (3 - 2 * s); f.p.lerpVectors(f.from, t6, e); f.yaw = f.fromYaw + wrap(yw - f.fromYaw) * e; f.h = Math.max(Math.sin(Math.PI * s) * .065, (f.h0 || 0) * (1 - s)); f.pitch = lerp(f.p0 || -.25 * Math.sin(Math.PI * s), 0, e); if (s >= 1) { f.planted = true; f.h = f.pitch = 0; f.h0 = f.p0 = 0; f.err = 0; this.step(f.p, .6); } }
      }
      // ankle from the sole: pivot over the toe when pitched down, over the heel when pitched up
      const kr = f.i ? this.kneel * (moving ? 0 : 1) : 0, pt = lerp(f.pitch, -1.02, kr), a = f.a || (f.a = V()), piv = pt < 0 ? -.135 : .055, cy = Math.cos(pt), sy = Math.sin(pt); f.pitchNow = pt; f.yawNow = f.yaw;
      const zz = piv + (-piv) * cy + this.ankle * sy, yy = this.ankle * cy + piv * sy; a.set(f.p.x + zz * Math.sin(f.yaw), pos.y + f.h + Math.max(yy, .05), f.p.z + zz * Math.cos(f.yaw));
      const l = f.l || (f.l = V()); if (this.fresh <= 0) { t1.subVectors(a, l); const d = t1.length(), m = 15 * dt; if (d > m) a.copy(l).addScaledVector(t1, m / d); } l.copy(a); // a foot catches up quickly, it never jumps
    }
  }
  rifle(i, cy, aimS, dt, run, mv, sw) {
    const { P, Q } = this, rc = this.recoil.x, ha = this.hitArm.x, qc = qe(q1, cy, Q[B.chest] ? -(.03 + this.leanF + this.crouch * .22) * .8 + this.hitBody.x.x : 0, this.hitBody.x.z - this.leanS);
    // hanging poses, in the chest heading frame
    const g = this.gun, wC = this.runW, wH = this.highW * (1 - wC), wS = this.slackW; t1.copy(g.ready.p).lerp(g.carry.p, wC).lerp(g.high.p, wH).lerp(g.slack.p, wS); q2.copy(g.ready.q).slerp(g.carry.q, wC).slerp(g.high.q, wH).slerp(g.slack.q, wS);
    t1.x += sw * .018 * mv; t1.y += Math.abs(sw) * .016 * mv * (1 + run); t1.applyQuaternion(qc).add(P[B.chest]); q2.premultiply(qc);
    // shouldered: butt in the pocket, barrel on the aim line
    qe(q3, i.aimYaw + rc.y * .3 + ha.x * .3, this.pitch + rc.x * .35 + ha.y * .5, -this.lean * .16 - .03); t2.set(-.052, .035, -.135).add(t3.copy(this.link[B.uarmR].o)).add(this.link[B.clavR].o).applyQuaternion(Q[B.chest]).add(P[B.chest]); t3.copy(BUTT).applyQuaternion(q3); t2.sub(t3); t3.set(0, 0, 1).applyQuaternion(q3); t2.addScaledVector(t3, Math.max(-.01, rc.z * .9));
    if (this.hip) { const h = this.hip; qe(q3, i.aimYaw + rc.y * .3 + ha.x * .3, this.pitch + rc.x * .22 + ha.y * .5, -.03); t4.set(h[0], h[1], h[2] + Math.max(-.01, rc.z * .9)); t2.copy(P[B.chest]).add(t4.applyAxisAngle(Y, i.aimYaw)); t2.y += this.pitch * .1; } // one hand only: fired from the hip
    const k = ss(aimS, .08, .96); this.gunP.lerpVectors(t1, t2, k); this.gunP.y -= Math.sin(k * Math.PI) * .03; this.gunQ.slerpQuaternions(q2, q3, k); this.gunP.addScaledVector(ha, .05);
    // reload: tip the rifle up and in
    const r = i.reload; this.rl = r >= 0 ? ss(r, 0, .12) * (1 - ss(r, .86, 1)) : damp(this.rl || 0, 0, 12, dt); if (this.rl > .001) { q2.setFromEuler(eul.set(.42, .28, -.38)); q3.copy(this.gunQ).multiply(q2); this.gunQ.slerp(q3, this.rl); t1.set(-.02, .03, .05).applyQuaternion(qc); this.gunP.addScaledVector(t1, this.rl); }
    P[B.gun].copy(this.gunP); Q[B.gun].copy(this.gunQ); this.muzzle.fromArray(this.muz).applyQuaternion(this.gunQ).add(this.gunP).multiplyScalar(this.S); this.gunW.copy(this.gunP).multiplyScalar(this.S); this.muzzleDir.set(0, 0, -1).applyQuaternion(this.gunQ);
  }
  arms(i, dt) {
    if (this.free) return this.loose(i, dt); const { P, Q } = this, qg = this.gunQ, r = i.reload;
    // targets
    const wr = t5.copy(W_R).applyQuaternion(qg).add(this.gunP); // right wrist
    q2.copy(qg).multiply(qGripR).multiply(this.rig.handR); this.arm(this.armR, B.clavR, B.uarmR, B.farmR, B.handR, wr, q2, 1);
    const wl = t5.copy(W_L).applyQuaternion(qg).add(this.gunP); q2.copy(qg).multiply(qGripL).multiply(this.rig.handL);
    if (this.screen) { // held square to where it faces, low edge just off the ground
      const p = this.screen, ps = P[p.bone], qs = Q[p.bone]; qe(qs, i.yaw + this.hitArm.x.x * .4, this.crouch * -.06 + this.hitArm.x.y * .3 - this.stumble * .5, -this.lean * .1); ps.set(-.10, 0, -.50).applyAxisAngle(Y, i.yaw).add(P[B.chest]); ps.y = Math.max(ps.y - .12 - this.runW * .05, pos_y(this) + .50) + this.hitArm.x.z * .1; wl.copy(W_BAR).applyQuaternion(qs).add(ps); q2.copy(qs).multiply(qBarL).multiply(this.rig.handL);
    }
    // magazine rides with the left hand between "out" and "in"
    const mq = Q[B.mag].copy(qg), mp = P[B.mag].copy(this.magOff).applyQuaternion(qg).add(this.gunP);
    if (r >= 0 && !this.screen) {
      const onMag = ss(r, .10, .22) * (1 - ss(r, .74, .88)), away = ss(r, .26, .42) * (1 - ss(r, .54, .68)); t6.copy(W_MAG).applyQuaternion(qg).add(this.gunP); q3.copy(qg).multiply(qMagL).multiply(this.rig.handL); wl.lerp(t6, onMag); q2.slerp(q3, onMag);
      if (away > 0) { t6.set(-.17, .02, -.21).applyQuaternion(Q[B.hips]).add(P[B.hips]); t4.copy(t6).sub(wl).multiplyScalar(away); wl.add(t4); mp.add(t4); } // down to the belt pouch and back
    }
    if (i.reach?.w > .001 && !this.screen) { t6.copy(i.reach.p).divideScalar(this.S); wl.lerp(t6, i.reach.w); q3.setFromAxisAngle(Y, i.yaw).multiply(qLift).multiply(this.rig.handL); q2.slerp(q3, i.reach.w); } // a hand off the rifle and under something heavy
    this.arm(this.armL, B.clavL, B.uarmL, B.farmL, B.handL, wl, q2, -1);
  }
  arm(L, cl, ua, fa, ha, T, qh, sd) {
    const { P, Q } = this, qc = Q[B.chest]; Q[cl].copy(qc); this.child(cl); this.child(ua);
    // collar bone follows a long reach
    const d = t1.subVectors(T, P[ua]), over = clamp((d.length() - (L.l1 + L.l2) * .86) * 5, 0, 1); t2.subVectors(P[ua], P[cl]).normalize(); d.normalize(); q3.setFromUnitVectors(t2, d); q1.identity().slerp(q3, .10 + .22 * over); Q[cl].premultiply(q1); this.child(ua);
    t6.set(sd * lerp(.42, .62, this.aimW * (sd > 0 ? 1 : .25)), -1, lerp(.32, .10, this.aimW)).normalize().applyQuaternion(qc); L.solve(P, Q, T, t6); Q[ha].copy(qh);
    // share wrist twist with the forearm so the sleeve does not candy-wrap
    q3.copy(Q[fa]).invert().multiply(qh); const a = L.ax, dt = q3.x * a.x + q3.y * a.y + q3.z * a.z; let ang = 2 * Math.atan2(dt, q3.w); ang = wrap(ang); q3.setFromAxisAngle(a, clamp(ang * .5, -1.1, 1.1)); Q[fa].multiply(q3);
  }
  // arms without a rifle: they swing against the legs, reach, or hang
  loose(i, dt) {
    const { P, Q } = this, qc = Q[B.chest], mv = this.moveW, run = this.runW, ys = Math.sin(i.yaw), yc = Math.cos(i.yaw), fwd = -(this.acc.x * ys + this.acc.z * yc), side = this.acc.x * yc - this.acc.z * ys; this.limp.v.x -= fwd * dt * .9; this.limp.v.z -= side * dt * .9; this.limp.v.x += Math.cos(TAU * this.phase) * mv * dt * 5;
    for (let k = 0; k < 2; k++) {
      const sd = k ? 1 : -1, L = k ? this.armR : this.armL, cl = k ? B.clavR : B.clavL, l = L.l1 + L.l2, a = this.arms2[k]; Q[cl].copy(qc); this.child(cl); this.child(L.a); const sw = sd * Math.cos(TAU * this.phase) * mv;
      if (!k && this.limpArm) { t5.set(-.06 + this.limp.x.z, -.985, -this.limp.x.x); t6.set(0, 0, 1); } else { t5.set(sd * (.10 + .04 * mv), -.93 + run * .10, -.10 - sw * lerp(.20, .42, run) - this.crouch * .2); if (a.w > 0) t5.lerp(a.p, a.w); t6.set(sd * .55, -.35, .8); }
      t5.multiplyScalar(l).applyAxisAngle(Y, i.yaw).add(P[L.a]); t6.applyAxisAngle(Y, i.yaw).normalize(); L.solve(P, Q, t5, t6); Q[L.c].copy(Q[L.b]);
    }
    P[B.gun].copy(P[B.chest]); Q[B.gun].copy(qc); P[B.mag].copy(P[B.chest]); Q[B.mag].copy(qc);
  }
}
const pos_y = a => a.pos.y;
export { Limb };
