// CHAPTER 2: what these machines can do that chapter 1's cannot. Loaded only there; ai.js asks it first, every tick, and carries on as always when it says no.
//   turn(sec)      it fights for you, burns out and falls               hard        the white collar: the clicker slides off until a pulse breaks it
//   hold / take    a Hunter that goes for a person and stands over them  enter       over the parapet, or down a line out of the fog
//   lure(light)    everything forgets you and follows it over the edge   prowl       packs that stop and listen: in this fog they hunt by ear
//   carry          the pair that takes somebody away (G.enemies.carrier)
// events: hack:end{enemy,killed} hack:kill{enemy,by} harden:break{enemy,pos} hunter:take{enemy,person} enemy:enter{enemy,how,pos,dur} enemy:land{enemy,how,pos,wet} enemy:leave{enemy} sweep:lift{person,enemy} sweep:gone{person}
import * as THREE from 'three';
import { damp, wrap } from './pose.js';
import { HUNTER } from './hunter.js';
import { SCOUT } from './scout.js';
import { Gear } from './gear.js';
import { B } from './rig.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), hyp = Math.hypot, t1 = V(), t2 = V(), t3 = V(), aim = V();
export const FALLEN = {
  sight: 24, share: [0, .34, .5, .67], hp: { sentinel: 170, hunter: 140, scout: 60 }, ally: { dmg: 12, hit: .68, bite: 11 }, foe: { dmg: 6, hit: .45, bite: 20 },
  climb: 1.15, drop: 1.6, high: 9.5, wade: { sentinel: 3.7, hunter: 5.7 }, take: { first: 4, again: 11, hurt: 7, reach: .85 },
};
const AMBER = new THREE.Color(1, .33, .02);
export function createFallen(G, { dir, nav, pool, list, rm, boostOf, cam }) {
  const E = G.events, L = G.layout, gear = new Gear(G), F = () => G.weapons?.fx, P = () => G.player; dir.far0 = FALLEN.sight - 2; dir.far1 = FALLEN.sight; let seq = 0, ruleT = 0, takeCd = FALLEN.take.first, markT = 0;
  const edges = G.physics.boxes.filter(b => b.kind === 'parapet');
  // standing water: outside, on the ground. Not under a roof, and not on one
  const wetAt = (x, z) => { if (!L.water) return false; for (const Z of L.zones) if (x >= Z.x0 && x <= Z.x1 && z >= Z.z0 && z < Z.z1) { if (Z.indoor || Z.id === 'roof') return false; break; } for (const q of L.dry || []) if (x > q.x0 && x < q.x1 && z > q.z0 && z < q.z1) return false; return true; };
  const splash = (x, y, z, k, n = 5) => { const f = F(); if (!f?.puff || (x - cam.x) ** 2 + (z - cam.z) ** 2 > 900) return; t1.set(x, y, z); for (let i = 0; i < n; i++) { const a = R() * 6.28, s = rr(.4, 1.5) * k; f.puff(t1, t2.set(Math.cos(a) * s, rr(1, 2.6) * k, Math.sin(a) * s), rr(.3, .6), .03 * k, rr(.14, .3) * k, .62, .68, .70, .34, 0, 7, 1.2, 1, y - .02); } };
  const sparks = (p, k, n) => { const f = F(); if (f?.spark) for (let i = 0; i < n; i++) f.spark(p, t2.set(rr(-2.4, 2.4) * k, rr(.2, 3) * k, rr(-2.4, 2.4) * k), rr(.2, .55), .005, .025, 13, 6, 1.6); };
  const free = e => { dir.release(e, .6); e.leaveCover(); e.role = e.kind === 'sentinel' ? null : e.kind; e.goal = null; e.cancelPath(); e.charge = e.burst = 0; const K = dir.pack; if (K) { if (K.leaper === e) { K.leaper = null; K.t = Math.max(K.t, .8); } if (K.bait === e) K.bait = null; } if (e.kind === 'hunter') { e.act = 'roam'; e.actT = 0; e.inp.jump = false; e.inp.shiver = 0; } };
  const foeOf = e => e.alive && !e.turned && !e.lured && !e.off && e.kind !== 'reaper' && e.kind !== 'architect' && !(e.cloak > .6);

  // ------------------------------------------------ the pooled machines learn new words
  for (const e of pool) {
    if (e.pool === 'reaper' || e.pool === 'architect') continue; const damage = e.damage, alertAt = e.alertAt, stun = e.stun, advance = e.advance, stepFx = e.stepFx, slump = e.slump;
    Object.assign(e, { turned: 0, hard: 0, hold: null, take: null, lured: null, enter: null, duel: null, off: 0, wet: false, ghost: false });
    e.damage = function (n, i = {}) {
      if (this.ghost || this.off) return false; if (this.enter) n *= 1.4; const was = this.alive, down = damage.call(this, n, i); if (!was) return down;
      if (down) { this.hold = this.take = this.duel = null; if (this.turned) end(this, true); if (this.enter) this.enter.killed?.(); return true; }
      if (i.source === 'player' && !this.turned) { if (this.hold || this.take) letGo(this, FALLEN.take.hurt); if (this.duel) endDuel(this, 4); } return false;
    };
    e.alertAt = function (...a) { if (!this.turned && !this.lured && !this.ghost) alertAt.apply(this, a); };
    e.stun = function (sec, pos) { if (this.ghost) return; strip(this, pos); if (this.take || this.hold) letGo(this, FALLEN.take.again); if (this.duel) endDuel(this, 1); this.grab = null; stun.call(this, sec, pos); };
    e.advance = function (dt, g) { const m = this.wet && this.act !== 'leap' && FALLEN.wade[this.pool]; if (m) this.vel.clampLength(0, m); advance.call(this, dt, g); };
    e.stepFx = function (p, v) { if (!this.wet) return stepFx.call(this, p, v); if (v <= .5) return; E.emit('enemy:step', { pos: p, enemy: this, speed: v, wet: true }); if (v > 2.8) splash(p.x, L.water, p.z, this.pool === 'hunter' ? 1.15 : .8, this.pool === 'hunter' ? 5 : 3); };
    e.slump = function (dt) { slump.call(this, dt); if (this.by?.alive && this.by.grab === this) { this.inp.crouch = this.inp.low = 1; this.inp.stumble = .7; } else this.by = null; };
    e.turn = function (sec) { turn(this, sec); }; e.lure = function (t) { if (!this.turned && !this.ghost && this.alive) { this.lured = t; this.lureT = 0; this.lureAt = rr(.1, 1.1); } };
  }
  // footsteps carry over water. Three or four of them close by are enough; a crouched player makes none
  dir.noise = r => {
    const p = P().pos, shot = r > 20, k = shot ? r : r * (wetAt(p.x, p.z) ? 1.6 : 1.1); for (const e of list) {
      if (!e.alive || e.turned || e.lured || e.enter) continue; const d = hyp(e.pos.x - p.x, e.pos.z - p.z); if (d > k) continue;
      if (e.alerted) { if (shot) { dir.kx = lerp(dir.kx, p.x, .5); dir.kz = lerp(dir.kz, p.z, .5); dir.seenT = Math.min(dir.seenT, 1.5); dir.known = true; } else if (d < k * .8) { dir.kx = lerp(dir.kx, p.x, .3); dir.kz = lerp(dir.kz, p.z, .3); dir.seenT = Math.min(dir.seenT, 2.4); dir.known = true; } continue; }
      if (shot || d < 3) { e.alertAt(p.x + rr(-1, 1) * d * .12, p.z + rr(-1, 1) * d * .12, shot ? rr(.25, .9) : rr(.3, .7)); continue; }
      e.ears = (e.ears || 0) + .05 + .3 * (1 - d / k); e.hear = 1.4; e.hearYaw = Math.atan2(-(p.x - e.pos.x), -(p.z - e.pos.z)); e.leadT = 7; e.leadX = p.x + rr(-1, 1) * d * .2; e.leadZ = p.z + rr(-1, 1) * d * .2; if (e.ears >= 1) e.alertAt(p.x, p.z, rr(.2, .5));
    }
  };

  // ------------------------------------------------ the collar
  function strip(e, pos) { if (!(e.hard > 0)) return; e.hard = 0; const p = gear.snap(e); if (!p) return; sparks(p, 1.3, 16); F()?.glow?.(p, .5, .16, 2.4, 2.8, 3.4, .5); E.emit('harden:break', { enemy: e, pos: p }); }

  // ------------------------------------------------ changing sides
  function turn(e, sec) {
    if (!e.alive || e.turned || e.ghost) return; if (e.hold || e.take) letGo(e, FALLEN.take.again); if (e.duel) endDuel(e, 0); free(e); Object.assign(e, { turned: sec, turnT: 0, turnDur: sec, alerted: false, sees: false, thrower: false, stunT: 0, reloadT: -1, stag: 0, down: 0, st: 'open', foe: null, foeT: 0, grab: null, aimT: 0, shotT: 0, chkT: 0, restT: .4, lured: null, called: false, callT: 0, hear: 0 });
    e.hp = Math.max(e.hp, FALLEN.hp[e.pool] || e.hp); e.inp.reload = -1; e.inp.slack = e.inp.stumble = 0; e.ammo = 99; e.body.hue = AMBER; e.pingT = -9; t3.copy(e.pos); t3.y += e.aimY || 1.2; sparks(t3, 1, 12); F()?.glow?.(t3, 1.1, .4, 4, 1.9, .2, .4); ruleT = .5;
  }
  function end(e, killed) { e.turned = 0; e.grab = null; for (const q of list) if (q.duel === e) endDuel(q, .5); E.emit('hack:end', { enemy: e, killed }); }
  function burn(e) { // eighteen seconds of its own mind, and nothing left to run it on
    const d = t3.set(-Math.sin(e.yaw), 0, -Math.cos(e.yaw)).multiplyScalar(-1).clone(), p = e.pos.clone(); p.y += e.aimY || 1.2; sparks(p, 1.4, 22); F()?.glow?.(p, 1, .25, 5, 2.4, .3, .5); for (let i = 0; i < 6; i++) F()?.puff?.(p, t2.set(rr(-.4, .4), rr(.4, 1.3), rr(-.4, .4)), rr(1, 1.9), .12, .8, .16, .16, .17, .4); e.beam?.hide(); e.hp = 0; e.die({ part: 'torso', point: p, force: .4 }, d, 6); if (e.pool === 'hunter') e.pos.y = 0; end(e, false);
  }
  // the nearest thing worth fighting: one that holds somebody first of all
  function seek(e, dt) { if (G.kin) { e.foe = null; return null; }
    if ((e.foeT -= dt) > 0 && e.foe && foeOf(e.foe)) return e.foe; e.foeT = .35; const p = P().pos, here = nav.regionAt(e.pos.x, e.pos.z); let b = null, bs = 1e9; for (const q of list) {
      if (!foeOf(q) || e.pool === 'hunter' && q.kind === 'scout' && q.alt > 1) continue; const d = hyp(q.pos.x - e.pos.x, q.pos.z - e.pos.z); if (d > 34 || e.soft && (d > e.soft.range || q.ride?.hold)) continue; const los = nav.los(e.pos.x, nav.lift(e.pos.x, e.pos.z) + 1.3, e.pos.z, q.pos.x, Math.max(.7, q.pos.y + (q.aimY || 1.2)), q.pos.z); if (!los && (d > 20 && !q.alerted || nav.regionAt(q.pos.x, q.pos.z) !== here)) continue;
      const s = d + (los ? 0 : 8) + hyp(q.pos.x - p.x, q.pos.z - p.z) * .35 - (q.hold ? 16 : q.take ? 7 : 0) - (q === e.foe ? 3 : 0) - (q.duel === e ? 2 : 0) + (q.kind === 'scout' ? 5 : 0) + (q.by ? 6 : 0); if (s < bs) { bs = s; b = q; }
    } return e.foe = b;
  }
  // is the player on this line? Then it waits, and steps aside
  const crosses = (ax, az, bx, bz, r) => { const p = P().pos, dx = bx - ax, dz = bz - az, l = dx * dx + dz * dz || 1, k = clamp(((p.x - ax) * dx + (p.z - az) * dz) / l, 0, 1); return hyp(ax + dx * k - p.x, az + dz * k - p.z) < r; };
  // never stand in front of the player's gun. Adds to want; returns true if it has to move
  function clearView(e) { const q = P(), dx = e.pos.x - q.pos.x, dz = e.pos.z - q.pos.z, fx = -Math.sin(q.yaw), fz = -Math.cos(q.yaw), a = dx * fx + dz * fz, s = dx * -fz + dz * fx, w = .9 + a * .05; if (a < .2 || a > 14 || Math.abs(s) > w) return hyp(dx, dz) < 1.5 ? (e.want.x += dx, e.want.z += dz, true) : false; const k = s >= 0 ? 1 : -1; e.want.x += -fz * k * 1.3; e.want.z += fx * k * 1.3; return true; }
  function steer(e, x, z, dt, sp) {
    if (!nav.ok(x, z)) { const n = nav.near(x, z); if (n >= 0) { x = nav.cx(n % nav.w); z = nav.cz((n / nav.w) | 0); } } const dx = x - e.pos.x, dz = z - e.pos.z, d = hyp(dx, dz); if (nav.line(e.pos.x, e.pos.z, x, z)) { if (d > .12) e.want.set(dx / d, 0, dz / d); e.goal = null; e.wayT = 0; return d; }
    if ((e.wayT = (e.wayT || 0) - dt) <= 0 && !e.req.live) { e.wayT = .7; e.go(x, z, sp); } if (e.pathOk) e.follow(dt, .4); return d;
  }

  // ---- two legs. W is what the moment wants; legs() makes the body do it
  const W = { sp: 0, face: 0, turn: 8, aim: 0, crouch: .12, high: 0, at: null, lookY: null, lookP: -.05 };
  const calm = e => { W.sp = 0; W.face = e.yaw; W.turn = 8; W.aim = 0; W.crouch = .10; W.high = 0; W.at = null; W.lookY = null; W.lookP = -.05; e.want.set(0, 0, 0); };
  function legs(e, dt) {
    const I = e.inp; let sp = W.sp, aimW = W.aim, high = W.high, cr = W.crouch; if (e.stag > 0) { e.stag -= dt; sp *= .35; aimW = Math.min(aimW, .5); } if (e.down > 0) { e.down -= dt; sp = 0; aimW = 0; cr = .52; } I.slack = e.down > 0 ? 1 : 0; I.stumble = e.down > 0 ? Math.sin(Math.min(1, e.down / .9) * Math.PI) : 0;
    let l = hyp(e.want.x, e.want.z); if (l > 1) e.want.multiplyScalar(1 / l); let wx = e.want.x * sp, wz = e.want.z * sp; for (const q of list) if (q !== e && q.alive && q.kind !== 'scout' && !q.enter) { const dx = e.pos.x - q.pos.x, dz = e.pos.z - q.pos.z, d = hyp(dx, dz); if (d < 1.1 && d > .001) { wx += dx / d * (1.1 - d) * 2.6; wz += dz / d * (1.1 - d) * 2.6; } }
    const dead = hyp(wx, wz) < .12; e.vel.x = damp(e.vel.x, dead ? 0 : wx, 8, dt); e.vel.z = damp(e.vel.z, dead ? 0 : wz, 8, dt); if (dead && e.vel.lengthSq() < .004) e.vel.set(0, 0, 0); e.advance(dt, e.girth);
    const m = W.turn * dt; e.yawT = W.face; e.yaw += clamp(wrap(W.face - e.yaw) * (1 - Math.exp(-W.turn * 1.6 * dt)), -m, m); let ay = e.yaw, ap = -.05; if (W.at && aimW > .3) { ay = Math.atan2(-(W.at.x - e.anim.gunW.x), -(W.at.z - e.anim.gunW.z)); ay = e.yaw + clamp(wrap(ay - e.yaw), -.75, .75); ap = Math.atan2(W.at.y - 1.42 * (1 - .28 * e.anim.crouch), Math.max(1, hyp(W.at.x - e.pos.x, W.at.z - e.pos.z))); }
    e.aimYaw = e.aimYaw === undefined || aimW < .3 ? ay : e.aimYaw + wrap(ay - e.aimYaw) * (1 - Math.exp(-13 * dt)); I.aimPitch = ap; if (aimW > .3 && e.barrelBlocked(dt, .92)) { aimW = 0; high = 1; } Object.assign(I, { yaw: e.yaw, aim: aimW, crouch: cr, lean: 0, high: aimW < .5 ? high : 0, reload: -1, aimYaw: e.aimYaw }); I.look.yaw = W.lookY ?? (W.at ? ay : e.yaw); I.look.pitch = W.at ? ap * .8 : W.lookP;
  }
  // machine against machine. Never the player: the shot is worked out here, not by the thing that can hurt you
  function engage(e, f, dt, side) {
    calm(e); const T = side ? e.soft || FALLEN.ally : FALLEN.foe, dx = f.pos.x - e.pos.x, dz = f.pos.z - e.pos.z, d = hyp(dx, dz), ky = Math.atan2(-dx, -dz), fy = f.pos.y + (f.by ? .7 : f.aimY || 1.2); aim.set(f.pos.x, fy, f.pos.z);
    if ((e.chkT -= dt) <= 0) { e.chkT = .12; const m = e.muzzle; e.shotOk = d < 30 && nav.los(m.x, m.y, m.z, aim.x, aim.y, aim.z) && nav.los(e.pos.x, nav.lift(e.pos.x, e.pos.z) + 1.3, e.pos.z, aim.x, aim.y, aim.z) && !crosses(m.x, m.z, aim.x, aim.z, .75); }
    if ((e.strafeT -= dt) <= 0) { e.strafeT = rr(.9, 1.8); e.strafe = -e.strafe; } const firing = e.charge > 0 || e.burst > 0;
    if (!e.shotOk || d > 14) { steer(e, f.pos.x, f.pos.z, dt, 4); W.sp = d > 15 ? 4.5 : 3; } else { const s = e.strafe * .7, w = d < 4 ? -1 : 0; e.want.set(-Math.cos(ky) * s - Math.sin(ky) * w, 0, Math.sin(ky) * s - Math.cos(ky) * w); if (!nav.ok(e.pos.x + e.want.x * .8, e.pos.z + e.want.z * .8)) { e.strafe = -e.strafe; e.want.set(0, 0, 0); } W.sp = firing ? .9 : 2; }
    if (side && clearView(e)) W.sp = Math.max(W.sp, 3); W.at = aim; W.aim = e.shotOk || d < 16 ? 1 : .3; W.face = W.aim > .5 || e.want.lengthSq() < .01 ? ky : Math.atan2(-e.want.x, -e.want.z); W.turn = 11; W.crouch = .2; legs(e, dt);
    if (e.stag > .05 || e.down > 0) { e.charge = e.burst = 0; return; }
    if (e.burst > 0) { e.shotT -= dt; while (e.shotT <= 0 && e.burst > 0 && e.alive) { e.shotT += .111; e.burst--; shoot(e, f, T, d, side); } if (e.burst <= 0) { e.charge = 0; e.aimT = -rr(.35, .8) - (side && T.rest || 0); } return; }
    e.aimT += dt; const on = e.anim.aimW > .86 && Math.abs(wrap(Math.atan2(-e.anim.muzzleDir.x, -e.anim.muzzleDir.z) - ky)) < .16; if (!e.shotOk || !on || e.aimT < 0) { e.charge = Math.max(0, e.charge - dt * 3); return; } e.charge += dt / .36; if (e.charge >= 1) { e.charge = 1; e.burst = 4 + (R() * 3 | 0); e.shotT = 0; }
  }
  function shoot(e, f, T, d, side) {
    if (!e.bore() || !f.alive || crosses(e.muzzle.x, e.muzzle.z, f.pos.x, f.pos.z, .75)) { e.burst = 0; return; } const m = e.muzzle.clone(), hit = R() < T.hit * (1 - clamp((d - 8) / 40, 0, .5)), to = V(f.pos.x + rr(-.12, .12), f.pos.y + (f.by ? .7 : f.aimY || 1.2) + rr(-.2, .16), f.pos.z + rr(-.12, .12)); if (!hit) { const l = d || 1, o = (R() < .5 ? -1 : 1) * rr(.35, .8); to.x += (f.pos.z - m.z) / l * o; to.z -= (f.pos.x - m.x) / l * o; to.y += rr(-.4, .5); }
    const D = V().subVectors(to, m), len = D.length(); D.divideScalar(len || 1); e.anim.shot(); E.emit('enemy:fire', { enemy: e, pos: m, dir: D, ally: side }); if (side) e.pingT = -9; const w = hit ? null : G.physics.raycast(m, D, 70), at = hit ? to : w ? w.point : m.clone().addScaledVector(D, 60); E.emit('tracer', { from: m.clone(), to: at.clone(), source: e }); if (w) E.emit('impact', { point: w.point, normal: w.normal, surface: w.surface, dir: D, source: e, power: 1 });
    if (hit) wound(e, f, T.dmg, at, D);
  }
  function wound(e, f, n, at, D) { // front of a screen carrier: the screen takes it
    if (e.army) n *= .34; const front = f.screened && Math.sin(f.yaw) * D.x + Math.cos(f.yaw) * D.z > .3; sparks(at, .8, 4); const down = f.damage(n, { part: front ? 'shield' : 'torso', point: at.clone(), dir: D.clone(), force: 1, source: e }); if (down) { if (e.turned) E.emit('hack:kill', { enemy: f, by: e }); e.foe = null; } else if (e.turned && !f.duel && f.kind !== 'scout' && !(f.duelCd > 0)) callOut(f, e); return down;
  }
  // nobody to fight: it walks with you
  function heel(e, dt) { calm(e); const q = P(), k = e.id & 1 ? 1 : -1, s = Math.sin(q.yaw), c = Math.cos(q.yaw), x = q.pos.x + s * 1.6 + c * k * 2.4, z = q.pos.z + c * 1.6 - s * k * 2.4, d = steer(e, x, z, dt, 3); W.sp = d < .5 ? 0 : clamp(d * 1.5, .8, 4.6); if (d < .5) e.want.set(0, 0, 0); if (clearView(e)) W.sp = Math.max(W.sp, 2.4); e.scan += dt; W.face = W.sp > .9 && e.want.lengthSq() > .01 ? Math.atan2(-e.want.x, -e.want.z) : q.yaw + Math.sin(e.scan * .5) * .5; W.lookY = W.face + Math.sin(e.scan * 1.1) * .6; W.turn = 5; legs(e, dt); }

  // ---- four legs, for or against you. grip: it brings the other down and stays on it
  function hound(e, f, dt, grip) {
    const I = e.inp, H = HUNTER; e.actT += dt; e.want.set(0, 0, 0); let sp = 0, face = e.yaw, turn = 9, low = 0, g = 4.5; I.shiver = 0; I.limp = damp(I.limp, 0, 6, dt); if (e.restT > 0) e.restT -= dt; e.weave += dt;
    if (e.act === 'leap') {
      e.vy -= 15 * dt; e.pos.y = Math.max(0, e.pos.y + e.vy * dt); I.jump = true; I.air = clamp(e.actT / H.fly, 0, 1); I.vy = e.vy; e.vel.set(e.jx, 0, e.jz); e.advance(dt, e.girth); if (e.pos.y <= 0 && e.vy < 0) { e.pos.y = 0; I.jump = false; I.vy = 0; e.act = 'roam'; e.actT = 0; e.vel.multiplyScalar(.4); E.emit('hunter:land', { enemy: e, pos: e.pos.clone() }); if (e.wet) splash(e.pos.x, L.water, e.pos.z, 1.6, 12); if (f?.alive && hyp(f.pos.x - e.pos.x, f.pos.z - e.pos.z) < 1.9 && (f.alt === undefined || f.alt < 1)) { if (grip) catch_(e, f); else { t3.set(e.jx, 0, e.jz).normalize(); wound(e, f, FALLEN.foe.bite, f.pos.clone().setY(.8), t3); f.vel.addScaledVector(t3, 3); } } e.restT = grip ? .25 : 1.3; } return e.finish(face, turn, dt, 0, 9, true);
    }
    if (e.grab) { const q = e.grab; if (!foeOf(q)) { e.grab = null; e.restT = .5; } else {
      const dx = q.pos.x - e.pos.x, dz = q.pos.z - e.pos.z, d = hyp(dx, dz) || 1; q.stunT = Math.max(q.stunT, .3); q.by = e; if (d > .8) { e.want.set(dx / d, 0, dz / d); sp = clamp((d - .7) * 4, 0, 4); } else if (d < .66) { e.want.set(-dx / d, 0, -dz / d); sp = 1; } face = Math.atan2(-dx, -dz); low = .62 + Math.sin(e.age * 9) * .08; I.look.yaw = face; I.look.pitch = -.2; I.shiver = .7; g = 7; if ((e.biteT -= dt) <= 0) { e.biteT = .5; e.anim.kickV.x += 3; t3.set(dx / d, 0, dz / d); wound(e, q, FALLEN.ally.bite, t2.set(q.pos.x - t3.x * .2, .75, q.pos.z - t3.z * .2).clone(), t3.clone()); }
      return bound(e, face, turn, dt, low, g, sp);
    } }
    if (e.act === 'wind') { const W_ = .32; if (!f) { e.act = 'roam'; } else { face = Math.atan2(-(f.pos.x - e.pos.x), -(f.pos.z - e.pos.z)); low = 1; I.shiver = e.actT / W_; g = lerp(5, 14, e.actT / W_); if (e.actT > W_) { const x = f.pos.x + f.vel.x * .3 - e.pos.x, z = f.pos.z + f.vel.z * .3 - e.pos.z, l = hyp(x, z) || 1, D = Math.max(.4, l - .6); e.act = 'leap'; e.actT = 0; e.jx = x / l * D / H.fly; e.jz = z / l * D / H.fly; e.vy = 15 * H.fly / 2; e.pos.y = .02; e.yaw = Math.atan2(-x, -z); E.emit('hunter:leap', { enemy: e, pos: e.pos.clone(), dur: 0, ally: !!e.turned }); } return bound(e, face, 12, dt, low, g, 0); } }
    if (f) {
      const dx = f.pos.x - e.pos.x, dz = f.pos.z - e.pos.z, d = hyp(dx, dz) || 1; I.look.yaw = Math.atan2(-dx, -dz); I.look.pitch = -.05; if (e.restT > 0 && d < 5) { face = I.look.yaw; low = .4; const a = Math.atan2(-dx, -dz) + 1.2 * e.dirK; e.want.set(Math.sin(a), 0, Math.cos(a)); sp = 2.2; } else { steer(e, f.pos.x, f.pos.z, dt, H.run); sp = H.run + .5; face = e.want.lengthSq() > .01 ? Math.atan2(-e.want.x, -e.want.z) : I.look.yaw; if (d < 5.4 && nav.line(e.pos.x, e.pos.z, f.pos.x, f.pos.z) && !crosses(e.pos.x, e.pos.z, f.pos.x, f.pos.z, 1)) { e.act = 'wind'; e.actT = 0; } }
    } else { const q = P(), k = e.id & 1 ? 1 : -1, s = Math.sin(q.yaw), c = Math.cos(q.yaw), d = steer(e, q.pos.x + s * 1.2 + c * k * 2.1, q.pos.z + c * 1.2 - s * k * 2.1, dt, 4); sp = d < .5 ? 0 : clamp(d * 1.7, .8, 6); if (d < .5) e.want.set(0, 0, 0); face = sp > .9 && e.want.lengthSq() > .01 ? Math.atan2(-e.want.x, -e.want.z) : q.yaw; e.scan += dt; I.look.yaw = face + Math.sin(e.scan * .9) * .7; I.look.pitch = -.05; turn = 6; }
    if (e.turned && clearView(e)) sp = Math.max(sp, 3); bound(e, face, turn, dt, low, g, sp);
  }
  function bound(e, face, turn, dt, low, g, sp) { const l = e.want.length(); if (l > 1) e.want.divideScalar(l); const k = sp > 3 ? 5.5 : 8; e.vel.x = damp(e.vel.x, e.want.x * sp, k, dt); e.vel.z = damp(e.vel.z, e.want.z * sp, k, dt); e.advance(dt, e.girth); e.finish(face, turn, dt, low, g, false); }
  function catch_(e, f) { e.grab = f; e.biteT = .35; e.actT = 0; free(f); f.take = f.duel = null; if (f.screened) f.dropScreen(t3.set(f.pos.x - e.pos.x, 0, f.pos.z - e.pos.z).normalize()); f.stunT = Math.max(f.stunT, .3); f.by = e; E.emit('hunter:catch', { enemy: e, foe: f, pos: f.pos.clone() }); }

  // ---- the lamp: it lights every machine near you on the tape at the top of the screen
  function mark(e, dt) {
    const I = e.inp, q = P(), s = Math.sin(q.yaw), c = Math.cos(q.yaw), k = e.id & 1 ? 1 : -1, x = q.pos.x - s * 4.5 + c * k * 2.6, z = q.pos.z - c * 4.5 - s * k * 2.6; e.want.set(x - e.pos.x, 0, z - e.pos.z); const d = e.want.length(), sp = clamp(d * 1.4, 0, 6.5); if (d > .01) e.want.divideScalar(d); e.vel.x = damp(e.vel.x, e.want.x * sp, 3.2, dt); e.vel.z = damp(e.vel.z, e.want.z * sp, 3.2, dt); e.move(dt); if ((e.altT = (e.altT || 0) - dt) <= 0) { e.altT = .2; e.altW = e.ceil(); } e.alt = damp(e.alt, e.altW, 3, dt);
    let b = null, bd = 48; for (const o of list) if (foeOf(o)) { const l = hyp(o.pos.x - q.pos.x, o.pos.z - q.pos.z); if (l < bd) { bd = l; b = o; } } if ((e.markT = (e.markT || 0) - dt) <= 0) { e.markT = .5; for (const o of list) if (foeOf(o) && hyp(o.pos.x - q.pos.x, o.pos.z - q.pos.z) < 48) o.pingT = G.time.t; }
    const y = b ? Math.atan2(-(b.pos.x - e.pos.x), -(b.pos.z - e.pos.z)) : q.yaw + Math.sin(e.age * .8) * .7, l = b ? hyp(b.pos.x - e.pos.x, b.pos.z - e.pos.z) : 9; e.yaw += clamp(wrap(y - e.yaw) * (1 - Math.exp(-5 * dt)), -4 * dt, 4 * dt); I.power = 1; I.yaw = e.yaw; I.alt = e.aimY = e.alt; I.eyeYaw = y; I.eyePitch = -Math.atan2(e.alt - .9, Math.max(1, l)); I.lit = 1 + (e.age * 9 | 0) % 8; e.body.heat = 9; e.body.glow(6); e.beam.set(e.anim.eye, e.anim.dir, b ? 1.2 : .7, 1, .46, .08, dt, .2);
  }

  // ------------------------------------------------ the others notice
  function callOut(q, a) { if (G.kin || q.hold || q.take || q.duel || q.enter || q.stunT > 0) return; if (a.army) { let n = 0, m = 0; for (const o of list) if (o.alive && !o.turned && o.pool !== 'scout') { m++; if (o.duel) n++; } if (n >= Math.max(1, m * .25)) { q.duelCd = 3; return; } } free(q); q.duel = a; q.duelT = rr(5, 9); q.aimT = -rr(.1, .4); q.chkT = 0; q.restT = .3; q.dirK = R() < .5 ? 1 : -1; if (!q.alerted) { q.alerted = true; q.st = 'open'; dir.known || dir.spotted(a.pos.x, a.pos.z); } }
  function endDuel(q, cd) { q.duel = null; q.duelCd = cd; if (!q.alive) return; free(q); if (q.kind === 'sentinel') { q.st = 'open'; q.thinkT = rr(.4, .9); q.aimT = -.4; } }
  function rules(dt) { // twice a second: who fights whom, and which Hunter goes for somebody
    if ((ruleT -= dt) > 0) return; ruleT = .5; const allies = list.filter(e => e.alive && e.turned && !e.enter && e.pool !== 'scout'), p = P().pos; for (const q of list) { if (q.duelCd > 0) q.duelCd -= .5; if (!q.duel) continue; q.duelT -= .5; if (!q.alive) q.duel = null; else if (!q.duel.alive || !q.duel.turned || q.duelT <= 0 || q.kind === 'sentinel' && hyp(q.pos.x - p.x, q.pos.z - p.z) < 4.5) endDuel(q, rr(3, 6)); }
    if (allies.length) { const foes = list.filter(foeOf), max = foes.length >= 4 ? 2 : 1; let n = 0; for (const q of foes) if (q.duel) n++; if (n < max) { let b = null, bd = 18, who = null; for (const q of foes) if (!q.duel && !q.hold && !q.take && !q.enter && !(q.stunT > 0) && !(q.duelCd > 0) && q.kind !== 'scout' && q.act !== 'leap' && q.act !== 'wind') for (const a of allies) { const d = hyp(q.pos.x - a.pos.x, q.pos.z - a.pos.z) + (q.alerted ? 0 : 5); if (d < bd && nav.over(q.pos.x, 1, q.pos.z, a.pos.x, 1, a.pos.z)) { bd = d; b = q; who = a; } } if (b) callOut(b, who); } }
    const pack = list.filter(e => foeOf(e) && e.kind === 'hunter' && e.alerted && !e.enter && !(e.stunT > 0)); if (pack.some(e => e.take || e.hold) || pack.length < 2 || !G.people?.prey) return; takeCd -= .5; if (takeCd > 0) return; let b = null, bd = 26, who = null; for (const h of pack) { if (h.duel || h.act === 'leap' || h.act === 'wind' || h.shyT > 0) continue; const q = G.people.prey(h.pos.x, h.pos.z, bd); if (q) { b = h; who = q; bd = hyp(q.pos.x - h.pos.x, q.pos.z - h.pos.z); } }
    if (b) { free(b); b.take = who; b.takeT = 0; E.emit('hunter:take', { enemy: b, person: who }); }
  }

  // ------------------------------------------------ a Hunter and a person. It does not bite: it stands over them, and they are not going anywhere
  function letGo(e, cd) { const p = e.hold || e.take; e.hold = e.take = null; takeCd = cd; if (p) { e.shyT = 1.5; e.shyX = p.pos.x; e.shyZ = p.pos.z; e.act = 'roam'; } }
  function stand(e, dt) {
    const p = e.hold || e.take, I = e.inp, T = FALLEN.take; e.takeT += dt; if (e.hold ? p.pin !== e : p.pin && p.pin !== e || p.state !== 'follow' && p.state !== 'cower' && p.state !== 'pinned' || e.takeT > 16) { e.hold = e.take = null; takeCd = e.takeT > 16 ? 3 : T.again; return false; }
    const dx = p.pos.x - e.pos.x, dz = p.pos.z - e.pos.z, d = hyp(dx, dz) || .01, y = Math.atan2(-dx, -dz); e.want.set(0, 0, 0); let sp = 0, low = 0, face = y, turn = 7, g = 4; e.actT += dt; I.look.yaw = y; I.look.pitch = -Math.atan2(.62, Math.max(.5, d)); I.limp = damp(I.limp, 0, 6, dt); I.shiver = 0; I.jump = false;
    if (d > T.reach + .12) { steer(e, p.pos.x, p.pos.z, dt, 5.5); sp = d > 3.2 ? 5.8 : clamp((d - T.reach) * 3, .5, 3); low = d < 5 ? .4 : 0; if (d > 3.2 && e.want.lengthSq() > .01) face = Math.atan2(-e.want.x, -e.want.z); g = 5; } else { if (d < T.reach - .2) { e.want.set(-dx / d, 0, -dz / d); sp = .9; } low = e.hold ? .66 + Math.sin(e.age * 1.7) * .06 : .45; I.shiver = e.hold ? .18 : 0; g = e.hold ? 6.5 + Math.sin(e.age * 2.6) * 2.5 : 6; }
    if (!e.hold && d < 2.1) { p.fear = e; p.seeT = .3; } // people.js asks whom they fear: the one standing over them
    for (const q of list) if (q !== e && q.alive && q.kind !== 'scout') { const ax = e.pos.x - q.pos.x, az = e.pos.z - q.pos.z, l = hyp(ax, az); if (l < 1.3 && l > .01) { e.want.x += ax / l * (1.3 - l); e.want.z += az / l * (1.3 - l); sp = Math.max(sp, 1.2); } } bound(e, face, turn, dt, low, g, sp); return true;
  }

  // ------------------------------------------------ prowl: walk, stop, listen. Red lights low over the water
  function prowl(e, dt) {
    e.ears = Math.max(0, (e.ears || 0) - dt * .1); if (e.leadT > 0) e.leadT -= dt; if (e.kind === 'scout') return false; const quad = e.kind === 'hunter', lead = e.leadT > 0 && e.wait <= 0;
    if (!quad && !lead) { if (e.st === 'patrol' && e.wait <= 0 && (e.stopT = (e.stopT ?? rr(4, 9)) - dt) < 0) { e.stopT = rr(5, 10); e.wait = rr(1.6, 3.2); e.inp.look.pitch = .1; } return false; } if (quad && !e.route && !lead) return false;
    e.age += dt; e.stats.t += dt; e.scan += dt; e.sense(dt); if (e.alerted) return true; const p = dir.player, q = P(), d = hyp(p.x - e.pos.x, p.z - e.pos.z); if (quad) { if (d < 13 && q.alive && (!G.hide || G.hide.k(d) > .2) && nav.los(e.pos.x, nav.lift(e.pos.x, e.pos.z) + .8, e.pos.z, p.x, p.eye - .2, p.z)) { if ((e.smell = (e.smell || 0) + dt * (d < 6 ? 2.4 : .7) * (q.crouch > .5 ? .5 : 1)) > 1.1) { e.alertAt(p.x, p.z, .2, true); return true; } } else e.smell = Math.max(0, (e.smell || 0) - dt); }
    let x, z; if (lead) { x = e.leadX; z = e.leadZ; } else { const r = e.route[e.ri]; x = r[0]; z = r[1]; } e.want.set(0, 0, 0); let sp = 0, face = e.yaw; const stop = e.wait > 0; if (stop) e.wait -= dt; else { const l = steer(e, x, z, dt, 1.6); sp = lead ? 2.3 : 1.7; if (l < .7) { if (lead) e.leadT = 0; else e.ri = (e.ri + 1) % e.route.length; e.wait = rr(2, 4); e.goal = null; e.cancelPath(); } else if ((e.stopT = (e.stopT ?? rr(3, 7)) - dt) < 0) { e.stopT = rr(3.5, 7); e.wait = rr(1.6, 3.4); } if (e.want.lengthSq() > .01) face = Math.atan2(-e.want.x, -e.want.z); } if (stop && e.hear > 0) face = e.hearYaw; e.hear = Math.max(0, e.hear - dt);
    if (quad) { const I = e.inp; I.shiver = 0; I.limp = damp(I.limp, 0, 6, dt); I.look.yaw = e.yaw + (stop ? Math.sin(e.scan * .9) * .95 : Math.sin(e.scan * 2.1) * .5); I.look.pitch = stop ? .22 : -.42 + Math.sin(e.scan * 1.3) * .12; bound(e, face, stop ? 2.2 : 3.4, dt, stop ? 0 : .3, stop ? 3.4 : 2.4, sp); }
    else { calm(e); if (!stop) steer(e, x, z, dt, 1.6); W.sp = stop ? 0 : 1.5; W.face = face; W.turn = 3.4; W.lookY = face + Math.sin(e.scan * 1.3) * .7; W.high = .5; legs(e, dt); e.glow = damp(e.glow, 2.8, 8, dt); e.body.glow(e.glow); } return true;
  }

  // ------------------------------------------------ ways in
  // the nearest parapet: where on it, and which way is in
  function edgeAt(x, z) { let b = null, bd = 5; for (const q of edges) { const qx = clamp(x, q.x - q.hx, q.x + q.hx), qz = clamp(z, q.z - q.hz, q.z + q.hz), d = hyp(x - qx, z - qz); if (d < bd) { bd = d; const alongX = q.hx > q.hz; b = { x: alongX ? qx : q.x, z: alongX ? q.z : qz, nx: alongX ? 0 : Math.sign(x - q.x), nz: alongX ? Math.sign(z - q.z) : 0, top: q.y + q.hy }; } } return b; }
  function arrive(e, how) {
    const p = e.pos, N = { how, t: 0, x: p.x, z: p.z, yaw: e.yaw, beat: 0 }; if (how === 'climb') { N.edge = edgeAt(p.x, p.z); if (!N.edge) return; N.dur = FALLEN.climb; N.yaw = Math.atan2(-N.edge.nx, -N.edge.nz); N.grip = V(N.edge.x + N.edge.nx * .05, N.edge.top + .17, N.edge.z + N.edge.nz * .05); } else { N.dur = FALLEN.drop; N.line = gear.line(e); N.tw = rr(-.7, .7); }
    N.killed = () => { if (N.line) gear.slack(N.line); if (how === 'climb' && N.t / N.dur < .62) e.off = .001; e.enter = null; }; e.enter = N; if (e.pool === 'sentinel') e.anim.setup({ free: true }); step(e, N, 0); if (e.kind === 'scout') { e.enter = null; return; } e.anim.reset(p, e.yaw); E.emit('enemy:enter', { enemy: e, how, pos: V(N.x, 1, N.z), dur: N.dur });
  }
  function step(e, N, dt) {
    const I = e.inp, u = clamp(N.t / N.dur, 0, 1), quad = e.pool === 'hunter', A = e.anim.arms2, k = N.edge; e.yaw = N.yaw; I.yaw = I.look.yaw = e.yaw; I.low = 0; I.limp = 0; I.shiver = 0; I.gripW = 0; I.rear = 0; if (!quad) { I.aimYaw = e.yaw; I.aim = I.high = I.lean = I.slack = I.stumble = 0; I.crouch = .1; }
    if (k) { // paws on the edge; a breath; up; over; down
      const hang = quad ? -.12 : -.86, y = u < .2 ? lerp(-2.6, hang, ss(u, 0, .2)) : u < .42 ? hang - .05 * Math.sin((u - .2) / .22 * Math.PI) : u < .70 ? lerp(hang, quad ? .62 : 1.02, ss(u, .42, .70)) : lerp(quad ? .62 : 1.02, 0, ((u - .70) / .30) ** 1.7), out = u < .42 ? -.62 : u < .70 ? lerp(-.62, .02, ss(u, .46, .70)) : lerp(.02, 1, (u - .70) / .30), l = hyp(N.x - k.x, N.z - k.z), s = out < 0 ? out : out * l; const ox = e.pos.x, oz = e.pos.z; e.pos.set(N.x * Math.abs(k.nz) + k.x * Math.abs(k.nx) + k.nx * s, y, N.z * Math.abs(k.nx) + k.z * Math.abs(k.nz) + k.nz * s); if (dt) e.vel.set((e.pos.x - ox) / dt, 0, (e.pos.z - oz) / dt).clampLength(0, 5);
      const g = ss(u, .10, .18) * (1 - ss(u, .62, .74)); if (quad) { I.jump = u < .97; I.air = u < .7 ? .12 : .75; I.vy = 0; I.rear = u < .42 ? 1.05 : u < .70 ? lerp(1.05, .1, ss(u, .46, .7)) : lerp(.1, -.38, Math.sin((u - .7) / .3 * Math.PI)); I.gripW = g; I.grip = N.grip; I.look.pitch = u < .42 ? .35 : -.2; } else { for (const a of A) { a.w = Math.max(g, .001); a.p.set(0, u < .42 ? .62 : lerp(.62, -.75, ss(u, .42, .7)), -.62); } A[0].p.x = -.12; A[1].p.x = .12; I.crouch = u > .44 ? .85 : .1; }
      if (u > .16 && !N.beat) { N.beat = 1; sparks(N.grip, .8, 10); E.emit('enemy:grab', { enemy: e, pos: N.grip.clone() }); }
    } else { // paid out fast, braked hard at the end, the drum screaming
      const v = u < .72 ? .86 * (u / .72) ** .92 : .86 + .14 * (1 - (1 - (u - .72) / .28) ** 2), sway = (1 - u) * .22; e.pos.set(N.x + Math.sin(N.t * 2.6 + N.tw * 9) * sway, FALLEN.high * (1 - v), N.z + Math.cos(N.t * 2.1) * sway); e.vel.set(0, 0, 0); e.yaw = N.yaw + N.tw * (1 - v) * 1.6; I.yaw = I.look.yaw = I.aimYaw = e.yaw; I.look.pitch = -.35; if (quad) { I.jump = u < .97; I.air = .45; I.vy = 0; I.rear = .25 * (1 - u); } else { A[1].w = 1; A[1].p.set(-.16, .93, -.10); A[0].w = .8; A[0].p.set(-.22, -.62, -.2); I.crouch = .05 + ss(u, .86, 1) * .55; }
      if (N.line) { const S = e.body.s, h = e.body.P[quad ? 0 : B.handR]; N.line.p.set(quad ? e.pos.x : h.x * S, dt ? h.y * S + (quad ? .2 : 0) : e.pos.y + 2, quad ? e.pos.z : h.z * S); N.line.ready = dt > 0; if (u > .5 && u < .95 && R() < dt * 34) { t1.copy(N.line.p); t1.y += .12; sparks(t1.clone(), .5, 2); } }
    }
  }
  function entering(e, dt) {
    const N = e.enter; e.age += dt; N.t += dt; step(e, N, dt); e.glow = damp(e.glow, 6.5, 10, dt); e.body.glow(e.turned ? 7 : e.glow); if (N.t < N.dur) return; e.pos.set(N.x, 0, N.z); e.vel.set(0, 0, 0); if (N.edge) e.vel.set(N.edge.nx * 1.6, 0, N.edge.nz * 1.6); Object.assign(e.inp, { jump: false, rear: 0, gripW: 0, vy: 0 }); if (e.pool === 'sentinel') { for (const a of e.anim.arms2) a.w = 0; const long = !e.body.gone[e.body.rig.idx.long]; e.anim.setup({ screen: e.screened ? e.plates.by.shield : null, muzzle: long ? [0, .033, -.96] : null }); }
    if (N.line) gear.slack(N.line); e.enter = null; e.reactT = Math.min(e.reactT, .35); const wet = wetAt(N.x, N.z); splash(N.x, wet ? L.water : .04, N.z, N.edge ? .9 : 1.5, N.edge ? 6 : 14); if (!N.edge) { t1.set(N.x, .08, N.z); sparks(t1.clone(), 1, 10); } E.emit('enemy:land', { enemy: e, how: N.how, pos: e.pos.clone(), wet }); const d = hyp(N.x - P().pos.x, N.z - P().pos.z); if (d < 9) P().addTrauma?.(.16 * (1 - d / 9));
  }

  // ------------------------------------------------ ways out: after the light, over the edge, gone
  function follow(e, dt) {
    e.lureT += dt; e.age += dt; const T = e.lured, quad = e.pool === 'hunter'; if (e.lureT < e.lureAt) { const y = Math.atan2(-(T.pos.x - e.pos.x), -(T.pos.z - e.pos.z)); if (quad) { e.want.set(0, 0, 0); e.inp.look.yaw = y; e.inp.look.pitch = .3; bound(e, y, 4, dt, 0, 3, 0); } else if (e.pool === 'scout') glide(e, T, dt, .3); else { calm(e); W.face = y; W.lookY = y; W.lookP = .3; legs(e, dt); e.body.glow(3); } return; }
    if (e.act === 'leap') { e.pos.y = Math.max(0, e.pos.y - 6 * dt); if (e.pos.y <= 0) { e.act = 'roam'; e.inp.jump = false; } } if (!e.forgot) { e.forgot = true; free(e); e.alerted = false; e.sees = false; e.take = e.hold = e.duel = null; if (e.beam) { e.callT = 0; e.called = false; } dir.known = false; dir.seenT = 99; }
    if (e.pool === 'scout') { glide(e, T, dt, 1); if (e.pos.distanceTo(P().pos) > 44 || e.lureT > 14) leave(e); return; }
    const j = ((e.id * .618) % 1 - .5) * 7; let x = T.pos.x + j, z = T.pos.z, k = null; if (edges.length && e.pos.z < -65) { x = clamp(x, -18.4, 18.4); z = clamp(z, -102.4, -71); if (x < -17 && z < -101) j > 0 ? x += j : z -= j * 1.6; k = edgeAt(e.pos.x, e.pos.z); if (k && (hyp(e.pos.x - k.x, e.pos.z - k.z) > 1.7 || k.nx > .5 && T.pos.x > e.pos.x || hyp(e.pos.x - x, e.pos.z - z) > 3 && e.lureT < 9)) k = null; }
    if (k) { e.out = k; e.outT = 0; e.vyO = quad ? 5.4 : 5.9; e.yawO = Math.atan2(k.nx, k.nz); return; } if (!edges.length || e.pos.z > -65) { if (e.pos.distanceTo(P().pos) > 34) return leave(e); }
    if (quad) { e.want.set(0, 0, 0); steer(e, x, z, dt, 5); e.inp.look.yaw = Math.atan2(-(T.pos.x - e.pos.x), -(T.pos.z - e.pos.z)); e.inp.look.pitch = .25; bound(e, e.want.lengthSq() > .01 ? Math.atan2(-e.want.x, -e.want.z) : e.yaw, 7, dt, 0, 4, 5.4); } else { calm(e); steer(e, x, z, dt, 4); W.sp = 4; W.face = e.want.lengthSq() > .01 ? Math.atan2(-e.want.x, -e.want.z) : e.yaw; W.lookY = Math.atan2(-(T.pos.x - e.pos.x), -(T.pos.z - e.pos.z)); W.lookP = .3; legs(e, dt); e.body.glow(3.6); } if (e.lureT > 22) leave(e);
  }
  function glide(e, T, dt, k) { const dx = T.pos.x - e.pos.x, dz = T.pos.z - e.pos.z, d = hyp(dx, dz) || 1, I = e.inp, y = Math.atan2(-dx, -dz), sp = k * clamp((d - 3) * 1.2, 0, 6.2); e.vel.x = damp(e.vel.x, dx / d * sp, 2.6, dt); e.vel.z = damp(e.vel.z, dz / d * sp, 2.6, dt); if (k < 1) e.move(dt); else { e.pos.x += e.vel.x * dt; e.pos.z += e.vel.z * dt; } e.alt = damp(e.alt, 3.6, 1.5, dt); e.yaw += clamp(wrap(y - e.yaw), -3 * dt, 3 * dt); I.power = 1; I.lit = 0; I.yaw = I.eyeYaw = e.yaw; I.eyePitch = -.1; I.alt = e.aimY = e.alt; e.body.glow(4); e.body.heat = 4; e.beam.set(e.anim.eye, e.anim.dir, .5, 1, .62, .42, dt, .2); }
  function over(e, dt) { const k = e.out, I = e.inp, quad = e.pool === 'hunter'; e.age += dt; e.outT += dt; e.vyO -= 13 * dt; e.pos.y += e.vyO * dt; e.pos.x -= k.nx * 3.1 * dt; e.pos.z -= k.nz * 3.1 * dt; e.yaw += clamp(wrap(e.yawO - e.yaw), -7 * dt, 7 * dt); e.vel.set(-k.nx * 3.1, 0, -k.nz * 3.1); I.yaw = e.yaw; I.look.yaw = e.yaw; I.look.pitch = -.2; if (quad) { I.jump = true; I.air = clamp(e.outT / .9, 0, 1); I.vy = clamp(e.vyO, -4, 4); I.low = 0; } else { I.aim = 0; I.crouch = .55; I.aimYaw = e.yaw; } e.body.glow(4); if (e.pos.y < -9) leave(e); }
  function leave(e) { E.emit('enemy:leave', { enemy: e }); e.quit = true; }

  // killed while it still hung on the wall: it lets go and the fog has it
  function falling(e, dt) { const y0 = e.off * e.off * 4.9; e.off += dt; const y = e.off * e.off * 4.9; for (const p of e.body.P) { p.y -= (y - y0) / e.body.s; const k = e.enterK; if (k) { p.x -= k.nx * dt * 1.3; p.z -= k.nz * dt * 1.3; } } e.pos.y -= y - y0; e.body.glow(R() < .5 ? 5 * Math.max(0, 1 - e.off) : .2); e.body.boost(boostOf(e), 0); e.body.commit(e.pos); return e.off > 1.5; }

  // ------------------------------------------------ carried away. Two of them, and somebody in the arms of the first. They are not in the list: nothing can reach them
  const S = { on: false, a: null, b: null, load: V(), t: 0 };
  function take2() { let e = pool.find(q => q.pool === 'sentinel' && q.free && !q.req.live); if (!e) { e = list.filter(q => q.pool === 'sentinel' && !q.alive).sort((x, y) => y.bodyT - x.bodyT)[0]; if (!e) return null; rm(e); } return e; }
  function ghost(x, z, yaw, free_) { const e = take2(); if (!e) return null; e.init({ pos: [x, 0, z], yaw, squad: 'sweep', mode: 'guard', kit: {}, mods: {} }); reset(e); e.ghost = true; e.anim.setup({ free: free_ }); e.anim.update(e.inp, 1 / 60); e.body.commit(e.pos); return e; }
  E.on('sweep:take', o => { stopCarry(); const dx = o.to[0] - o.from[0], dz = o.to[2] - o.from[2], y = Math.atan2(-dx, -dz), l = hyp(dx, dz) || 1; const a = ghost(o.from[0] + dx / l * 1.5, o.from[2] + dz / l * 1.5, y, true); if (!a) return; Object.assign(S, { on: true, a, b: ghost(a.pos.x - dx / l * 2.4, a.pos.z - dz / l * 2.4, y, false), t: 0, up: 0, person: o.person, to: o.to, way: round(o), lines: null }); a.carry = { person: o.person, pos: S.load, yaw: y, drawn: false }; G.enemies.carrier = a; });
  // round the outside of the house, not through somebody's kitchen
  function round(o) {
    const H = L.homes?.[o.id], to = [o.to[0], o.to[2]], fr = [o.from[0], o.from[2]]; if (!H) return [to]; const X = H.hx + 1.3, Z = H.hz + 1.3, C = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [H.x + a * X, H.z + b * Z]).map(([x, z]) => { const n = nav.near(x, z); return n < 0 ? [x, z] : [nav.cx(n % nav.w), nav.cz((n / nav.w) | 0)]; });
    const cost = (a, b) => { const l = hyp(a[0] - b[0], a[1] - b[1]), n = Math.ceil(l / .5); let c = l; for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, z = a[1] + (b[1] - a[1]) * i / n; if (Math.abs(x - H.x) < H.hx + .3 && Math.abs(z - H.z) < H.hz + .3) c += 30; else if (!nav.ok(x, z)) c += 3; } return c; };
    let best = [to], bc = cost(fr, to); for (let i = 0; i < 4; i++) { const c = cost(fr, C[i]) + cost(C[i], to); if (c < bc) { bc = c; best = [C[i], to]; } for (const j of [(i + 1) % 4, (i + 3) % 4]) { const e = cost(fr, C[i]) + cost(C[i], C[j]) + cost(C[j], to); if (e < bc) { bc = e; best = [C[i], C[j], to]; } } } return best;
  }
  function stopCarry() { if (!S.on) return; S.on = false; for (const e of [S.a, S.b]) if (e) { e.ghost = false; e.carry = null; gear.drop(e); e.free = true; e.alive = false; e.body.show(-1); e.goal = null; e.cancelPath(); e.req.dead = e.req.live; } gear.load.visible = gear.lamp.visible = false; G.enemies.carrier = null; }
  function carry(dt) {
    if (!S.on) return; const { a, b, to } = S, p = P().pos, d = hyp(a.pos.x - p.x, a.pos.z - p.z); S.t += dt; const run = d < 13 || S.ran; if (d < 13) S.ran = true; if (!S.up && (hyp(a.pos.x - to[0], a.pos.z - to[2]) < 1.2 || d < 7.5 && S.t > 2 || S.t > 40)) { S.up = .001; S.lines = [a, b].map(e => e && gear.line(e)); S.v = 0; S.y0 = 14; }
    for (const e of [a, b]) { if (!e) continue; e.age += dt; e.wet = wetAt(e.pos.x, e.pos.z) && !S.up; e.inp.wade = e.wet ? 1 : 0; calm(e); if (!S.up) { const lead = e === a; let gd; if (lead) { gd = steer(e, S.way[0][0], S.way[0][1], dt, 2); if (gd < .9 && S.way.length > 1) { S.way.shift(); e.wayT = 0; } } else { const s = Math.sin(a.yaw), c = Math.cos(a.yaw); gd = steer(e, a.pos.x + s * 2.3 + c * .5, a.pos.z + c * 2.3 - s * .5, dt, 2); } W.sp = lead ? (run ? 3.6 : 1.5) : clamp(gd * 2, 0, run ? 4.4 : 2.4); W.face = e.want.lengthSq() > .01 && W.sp > .3 ? Math.atan2(-e.want.x, -e.want.z) : e.yaw; W.turn = 4; if (!lead) { W.lookY = Math.atan2(-(p.x - e.pos.x), -(p.z - e.pos.z)); if (R() < dt * .2) e.scan = 0; } } else { W.face = e.yaw; } legs(e, dt); if (S.up) e.vel.set(0, 0, 0); }
    if (S.up) { S.up += dt; const near = d < 7 ? 2 : 1; if (S.up < .9 / near) S.y0 = lerp(14, 2.0, ss(S.up * near, 0, .9)); else { if (!S.v) E.emit('sweep:lift', { person: S.person, enemy: a }); S.v = Math.min(8, S.v + 5.5 * near * dt); for (const e of [a, b]) if (e) e.pos.y += S.v * dt; } [a, b].forEach((e, i) => { const l = S.lines[i]; if (e && l) { l.p.set(e.pos.x, e.pos.y + S.y0, e.pos.z); if (i && S.v) l.p.y = e.pos.y + 1.95; } }); if (a.pos.y > 15) { const who = S.person; stopCarry(); E.emit('sweep:gone', { person: who }); return; } }
    const A = a.anim.arms2; for (let i = 0; i < 2; i++) { A[i].w = 1; A[i].p.set(i ? .10 : -.10, -.52, -.60); } a.carry.yaw = a.yaw;
  }
  function drawCarry(dt, zoom) {
    if (!S.on) return; for (const e of [S.a, S.b]) if (e) { e.anim.update(e.inp, dt); e.body.commit(e.pos); e.body.glow(3.4); e.body.boost(boostOf(e), 0); e.body.show(cam.distanceTo(e.pos) * zoom < 13 ? 0 : 1); } const a = S.a, s = a.body.s; S.load.copy(a.body.P[B.handL]).add(a.body.P[B.handR]).multiplyScalar(.5 * s); S.load.y += .17; const f = !a.carry.drawn && (gear.load.visible = true); if (f) { gear.load.position.copy(S.load); gear.load.position.x += Math.sin(a.yaw) * .02; gear.load.rotation.set(0, a.yaw, .04 * Math.sin(S.t * 5)); } else gear.load.visible = false;
    gear.lamp.visible = true; const sw = Math.sin(S.t * 3.2) * .07; gear.lamp.position.set(S.load.x - Math.cos(a.yaw) * (.22 + sw), S.load.y - .55, S.load.z + Math.sin(a.yaw) * (.22 + sw));
  }

  // the lights of every machine, as the fog sees them. From near by there is nothing to see: you have the machine itself
  const eye = V(); function halo(e) {
    const d = cam.distanceTo(e.pos); if (d > 60) return; eye.copy(e.anim.eye); const k = ss(d, 6, 20), g = Math.min(1.6, .25 + e.body.ember * .16), f = Math.sin(e.yaw) * (e.pos.x - cam.x) + Math.cos(e.yaw) * (e.pos.z - cam.z) > 0 ? 1 : .35; if (e.body.ember < .5 || e.pool === 'mercer' && e.turned || e.asks || e.enter?.edge && e.enter.t < .7) return; // from behind there is less of it
    if (e.turned) { if (e.pool === 'sentinel') eye.copy(e.body.P[B.neck]).multiplyScalar(e.body.s); const s = e.watch ? .45 : 1; gear.light(eye, .6 * s, 1.3 * g * s, .44 * g * s, .02 * g * s, cam, G.camera.quaternion, .32); gear.light(eye, .16 * (.4 + .6 * s), 2.2 * g, .8 * g, .05 * g, cam, G.camera.quaternion, .32); }
    else if (k > .01) { const w = e.white || 0; gear.light(eye, .42, lerp(1.9, 1.1, w) * k * g * f, lerp(.10, 1.3, w) * k * g * f, lerp(.04, 1.5, w) * k * g * f, cam, G.camera.quaternion); }
    if (e.hard > 0 && k > .01) { gear.seat(e, eye, tq); eye.multiplyScalar(e.body.s); gear.light(eye, .5, .9 * k, .95 * k, 1.05 * k, cam, G.camera.quaternion); }
  }
  const tq = new THREE.Quaternion(); function halos() { gear.begin(); for (const e of list) if (e.alive && e.pool !== 'reaper') halo(e); if (S.on) for (const e of [S.a, S.b]) if (e) halo(e); }

  // ------------------------------------------------
  function reset(e) { Object.assign(e, { turned: 0, turnT: 0, hard: 0, hold: null, take: null, takeT: 0, shyT: 0, lured: null, forgot: false, quit: false, enter: null, out: null, duel: null, duelCd: 0, off: 0, ghost: false, by: null, grab: null, foe: null, foeT: 0, ears: 0, leadT: 0, wait: e.wait, stopT: undefined, restT: 0, dirK: 1, smell: 0, wet: false, wetT: 0, enterK: null, pingT: -9 }); e.body.hue = null; Object.assign(e.inp, { wade: 0, rear: 0, gripW: 0 }); }
  return {
    kit: { engage, hound, seek, heel, mark, steer, calm, legs, bound, W, free, sparks }, gear, edgeAt, wetAt, warmDone() { gear.warmDone(); }, gone(e) { gear.drop(e); e.body.hue = null; e.duel = null; if (e.turned) e.turned = 0; e.soft = null; }, clear() { stopCarry(); gear.clear(); takeCd = FALLEN.take.first; for (const e of pool) if (e.ghost !== undefined) reset(e); },
    init(e, o) {
      if (e.pool === 'architect') return; reset(e); if (e.pool === 'reaper') return; const m = o.mods || {}; if (m.keep > 1) e.mods = { ...m, keep: 1 }; // nobody can keep further off than they can see
      if (m.harden && o.squad !== 'first' && (++seq * .618034) % 1 < FALLEN.share[Math.min(3, m.harden)] && gear.fit(e)) e.hard = m.harden; if (o.how) arrive(e, o.how);
    },
    // true: this one has been dealt with here
    tick(e, dt) {
      if (e.enter) { e.enterK = e.enter.edge; if (e.turned) e.turnT = 0; entering(e, dt); return true; } if ((e.wetT -= dt) <= 0) { e.wetT = .15; e.wet = wetAt(e.pos.x, e.pos.z); } e.inp.wade = damp(e.inp.wade || 0, e.wet ? 1 : 0, 6, dt); if (e.out) { over(e, dt); return true; }
      if (e.turned) { e.turnT += dt; e.turned = Math.max(.001, e.turnDur - e.turnT); if (e.turnT >= e.turnDur) { burn(e); return true; } } if (e.stunT > 0) return false;
      if (e.turned) {
        const left = e.turned, weak = left < 2.6 ? 1 - left / 2.6 : 0; e.tokT -= dt; e.dmgT = Math.max(0, e.dmgT - dt); if (e.pool === 'scout') { e.age += dt; mark(e, dt); } else { e.age += dt; const f = seek(e, dt); if (e.pool === 'hunter') hound(e, f, dt, true); else { f ? engage(e, f, dt, true) : heel(e, dt); e.glow = damp(e.glow, e.burst > 0 ? 9 : e.charge > 0 ? lerp(5, 12, e.charge) : 5.5, 18, dt); e.body.glow(e.glow); e.body.heat = 2; } }
        if (weak) { e.body.glow((R() < .25 + weak * .45 ? .3 : 6) * (1 + weak)); if (R() < dt * 9 * weak) e.shock(1); } return true;
      }
      if (e.lured) { follow(e, dt); return true; } if (e.kind === 'hunter') { if (e.shyT > 0) { e.shyT -= dt; const dx = e.pos.x - e.shyX, dz = e.pos.z - e.shyZ, d = hyp(dx, dz) || 1; if (d < 5 && e.act === 'roam') { e.age += dt; e.sense(dt); e.want.set(0, 0, 0); steer(e, e.pos.x + dx / d * 3, e.pos.z + dz / d * 3, dt, 6); if (e.want.lengthSq() < .1) e.want.set(dx / d, 0, dz / d); e.inp.look.yaw = Math.atan2(-(P().pos.x - e.pos.x), -(P().pos.z - e.pos.z)); bound(e, Math.atan2(-e.want.x, -e.want.z), 9, dt, .2, 5, 6.2); return true; } } if ((e.take || e.hold) && (e.age += dt, e.sense(dt), stand(e, dt))) return true; }
      if (e.duel) { if (!e.duel.alive || !e.duel.turned) { endDuel(e, 2); return false; } e.age += dt; e.tokT -= dt; e.dmgT = Math.max(0, e.dmgT - dt); if (e.kind === 'hunter') hound(e, e.duel, dt, false); else { engage(e, e.duel, dt, false); e.glow = damp(e.glow, e.burst > 0 ? 8 : e.charge > 0 ? lerp(4, 13, e.charge) : 3.6, 18, dt); e.body.glow(e.glow); } return true; }
      return !e.alerted && prowl(e, dt);
    },
    update(dt) { rules(dt); carry(dt); for (let i = list.length - 1; i >= 0; i--) if (list[i].quit) rm(list[i]); },
    draw(dt, zoom) { drawCarry(dt, zoom); halos(); gear.draw(dt, cam, boostOf); }, falling,
  };
}
