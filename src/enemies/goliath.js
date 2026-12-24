// The big one of chapter 6: six legs, nine metres, and it has been awake for a few minutes. Simulation only; level/foundry/goliath_art.js draws it from the joints.
// It walks on two tripods with planted feet. It is new to walking: feet land wrong and slide, less and less as the minutes pass (`skill`).
//   mode   off | rise | fight | kneel | come (walks to a point and does nothing else) | caught | dead
//   phase  'stab' the lights on three knees hold it steady, break them | 'field' nothing gets through, the crane's coils do | 'lid' only its feet matter now
//   attack 'cannon' a line follows you, holds still, fires | 'rake' a burst swept across you: be low behind something | 'stomp' if you stand under it
// events: goliath:step{pos,k,slip} goliath:lift{pos} goliath:slip{pos} goliath:warn{kind,pos,dur,r} goliath:fire{from,to,hit} goliath:rake{from,to} goliath:stomp{pos,hit} goliath:ping{point} goliath:field{point} goliath:hurt{i,left} goliath:stab{i,n,pos} goliath:kneel{on} goliath:arc{from,n}
import * as THREE from 'three';
import { damp, wrap } from './pose.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), R = Math.random, rr = (a, b) => a + (b - a) * R(), t1 = V(), t2 = V(), t3 = V(), t4 = V(), hyp = Math.hypot;
export const GOLIATH = {
  h: 6.9, hip: [2.1, 2.7], foot: [5.3, 5.2], up: 4.9, low: 5.3, lift: 1.5, step: .72, speed: 2.5, turn: .55, sole: 1.0,
  stab: 330, stabR: .62, field: 6.4, hull: [2.3, 3.6], gun: [1.35, -.9, -3.5],
  cannon: { track: 1.15, hold: .42, r: 3.0, dmg: 58, gap: [2.0, 3.2] }, rake: { wind: .7, n: 16, dt: .085, dmg: 7.5, w: .62, gap: [1.6, 2.6] }, stomp: { r: 3.3, warn: 1.0, dmg: 60, near: 7.4 },
};
const N = GOLIATH, TRI = [[0, 3, 4], [1, 2, 5]];
export class Goliath {
  constructor(G, region) {
    this.G = G; this.region = region; this.pos = V(); this.vel = V(); this.yaw = 0; this.y = 0; this.mode = 'off'; this.phase = 'stab'; this.t = 0; this.age = 0; this.skill = 0; this.fall = 0; this.k = 0; this.sway = V(); this.dip = 0; this.tilt = 0; this.pitch = this.roll = 0; this.lit = 0; this.field = 0; this.flash = 0; this.act = null; this.actT = 0; this.wait = 2; this.gunYaw = 0; this.gunPitch = 0; this.at = null; this.eye = V(); this.muzzle = V(); this.aim = V(); this.soft = 1;
    this.legs = [0, 1, 2, 3, 4, 5].map(i => ({ i, sx: i & 1 ? 1 : -1, row: (i >> 1) - 1, tri: TRI[0].includes(i) ? 0 : 1, p: V(), from: V(), to: V(), n: 0, on: true, lame: false, hip: V(), knee: V(), ankle: V() }));
    const self = this, part = (kind, damage) => ({ kind, alive: true, pos: V(), damage });
    this.stabs = TRI[0].map((leg, i) => { const s = part('stabilizer', function (n) { return self.hurt(this, n); }); return Object.assign(s, { i, leg, hp: N.stab, max: N.stab, flash: 0, aimY: 0 }); });
    this.hull = part('goliath', (n, i) => { G.events.emit('goliath:ping', { point: i.point }); return false; }); this.shell = part('goliath', (n, i) => { this.flash = 1; G.events.emit('goliath:field', { point: i.point }); return false; });
    G.events.on('emp:burst', e => { if (this.mode !== 'fight') return; for (const s of this.stabs) if (s.alive && this.phase === 'stab' && s.pos.distanceTo(e.pos) < e.r + 1.5) this.hurt(s, 110); });
  }
  get up() { return this.mode !== 'off'; }
  put(x, z, yaw) { this.pos.set(x, 0, z); this.vel.set(0, 0, 0); this.yaw = yaw; for (const l of this.legs) { this.home(l, 0, 0, l.p); l.to.copy(l.p); l.n = 0; l.on = true; l.lame = false; } this.fall = 0; this.act = null; this.at = null; this.tilt = 0; this.dip = 0; }
  home(l, ax, az, out) { const s = Math.sin(this.yaw), c = Math.cos(this.yaw), x = l.sx * N.foot[0] * (l.row ? .92 : 1.08), z = l.row * N.foot[1]; return out.set(this.pos.x + x * c + z * s + ax, 0, this.pos.z - x * s + z * c + az); }
  // out of the floor: from: how far down it begins
  rise(x, z, yaw, from = 15, dur = 9) { this.put(x, z, yaw); this.mode = 'rise'; this.t = 0; this.age = 0; this.skill = 0; this.phase = 'stab'; this.depth = from; this.dur = dur; this.field = 0; for (const s of this.stabs) { s.alive = true; s.hp = s.max; } }
  // at a checkpoint: standing, in this phase
  stand(x, z, yaw, phase) { this.rise(x, z, yaw, 0, 0); this.mode = 'fight'; this.depth = 0; this.wait = 2.6; this.age = 60; this.setPhase(phase, true); }
  setPhase(p, quiet) { this.phase = p; if (p !== 'stab') { for (const s of this.stabs) { s.alive = false; s.hp = 0; } } this.fieldOn = p === 'field'; if (quiet) this.field = this.fieldOn ? 1 : 0; }
  come(x, z, slow = 1, then = null) { this.at = [x, z, slow, then]; this.mode = 'come'; this.act = null; }
  fight() { this.mode = 'fight'; this.at = null; this.wait = 1.6; }
  hurt(s, n) {
    if (!s.alive || this.mode === 'rise' || this.phase !== 'stab') return false; s.hp -= n; s.flash = 1; this.G.events.emit('goliath:hurt', { i: s.i, left: Math.max(0, s.hp / s.max), pos: s.pos.clone() }); if (s.hp > 0) return false;
    s.alive = false; const l = this.legs[s.leg], n0 = this.stabs.filter(q => !q.alive).length; l.lame = true; this.slip(l, 1.6); this.act = null; this.wait = 2.2; this.G.events.emit('goliath:stab', { i: s.i, n: n0, pos: s.pos.clone() }); if (n0 === 3) this.kneel(5.5); return true;
  }
  kneel(t) { this.mode = 'kneel'; this.t = 0; this.dur = t; this.act = null; this.at = null; this.G.events.emit('goliath:kneel', { on: true }); }
  // a coil has let go into it
  arc(from) { this.arcs = (this.arcs || 0) + 1; this.flash = 2; this.arcT = 1.1; this.kneel(3.6); this.G.events.emit('goliath:arc', { from, n: this.arcs, to: this.eye.clone() }); }
  slip(l, k = 1) { const a = Math.atan2(l.p.x - this.pos.x, l.p.z - this.pos.z) + rr(-.5, .5); l.skid = { x: Math.sin(a) * k * 2.2, z: Math.cos(a) * k * 2.2, t: .5 }; this.dip = Math.max(this.dip, .55 * k); this.lurch = l.sx * .10 * k; this.G.events.emit('goliath:slip', { pos: l.p.clone(), k }); }
  // as it was left: for somebody who comes back after it
  lie(x, z, yaw) { this.stand(x, z, yaw, 'lid'); this.caught(x, z, yaw); for (let i = 0; i < 90; i++) this.update(1 / 30); this.mode = 'dead'; }
  caught(x, z, yaw) { this.mode = 'caught'; this.t = 0; this.act = null; this.at = [x, z]; this.wedge = yaw; }

  update(dt) {
    if (this.mode === 'off' || !(dt > 0)) return; const G = this.G, P = G.player; this.t += dt; this.age += dt; this.skill = damp(this.skill, 1, .014, dt); this.flash = Math.max(0, this.flash - dt * 2.5); this.arcT = Math.max(0, (this.arcT || 0) - dt); for (const s of this.stabs) s.flash = Math.max(0, s.flash - dt * 5);
    this.field = damp(this.field, this.fieldOn && this.mode !== 'kneel' ? 1 : this.fieldOn ? .25 : 0, 3, dt); this.lit = damp(this.lit, this.act ? 1 : .35, 5, dt); const M = this.mode; let tx = null, tz = 0, sp = N.speed, face = null; const dx = P.pos.x - this.pos.x, dz = P.pos.z - this.pos.z, d = hyp(dx, dz);
    if (M === 'rise') { const u = clamp(this.t / this.dur, 0, 1); this.depth = 15 * (1 - ss(u, 0, 1)); if (u >= 1) { this.depth = 0; this.mode = 'stand'; this.wait = 2; } }
    else if (M === 'fight') { this.think(dt, d); face = Math.atan2(-dx, -dz); if (!this.act || this.act === 'rake') { const w = this.spot(d); if (w) { tx = w[0]; tz = w[1]; } } }
    else if (M === 'come') { tx = this.at[0]; tz = this.at[1]; sp = N.speed * this.at[2]; face = Math.atan2(-(tx - this.pos.x), -(tz - this.pos.z)); if (hyp(tx - this.pos.x, tz - this.pos.z) < 1.1) { const f = this.at[3]; this.at[3] = null; face = Math.atan2(-dx, -dz); tx = null; f?.(); } }
    else if (M === 'kneel') { if (this.t > this.dur) { this.mode = 'fight'; this.wait = 1.8; G.events.emit('goliath:kneel', { on: false }); } }
    else if (M === 'caught') { const k = 1 - Math.exp(-2.2 * dt); this.pos.x += (this.at[0] - this.pos.x) * k; this.pos.z += (this.at[1] - this.pos.z) * k; this.yaw += wrap(this.wedge - this.yaw) * k; }
    // the body: heavy, and not sure of itself
    let vx = 0, vz = 0; if (tx !== null) { const ex = tx - this.pos.x, ez = tz - this.pos.z, l = hyp(ex, ez) || 1, v = Math.min(sp * (.45 + .55 * this.skill) * (this.lameN() ? 1 - .16 * this.lameN() : 1), l * .9); vx = ex / l * v; vz = ez / l * v; } this.vel.x = damp(this.vel.x, vx, 1.8, dt); this.vel.z = damp(this.vel.z, vz, 1.8, dt); this.pos.x += this.vel.x * dt; this.pos.z += this.vel.z * dt;
    if (M !== 'caught') { const r = this.region; if (M === 'fight') { this.pos.x = clamp(this.pos.x, r.x0, r.x1); this.pos.z = clamp(this.pos.z, r.z0, r.z1); } } if (face !== null) this.yaw += clamp(wrap(face - this.yaw), -N.turn * dt, N.turn * dt);
    if (M !== 'rise' && M !== 'caught' && M !== 'kneel' && M !== 'dead') this.gait(dt); for (const l of this.legs) if (l.skid) { const k = l.skid, v = k.t / .5; l.p.x += k.x * v * dt * 2; l.p.z += k.z * v * dt * 2; if ((k.t -= dt) <= 0) l.skid = null; }
    this.guns(dt); this.solve(dt);
  }
  lameN() { let n = 0; for (const l of this.legs) if (l.lame) n++; return n; }
  // where it wants to stand: eight to fourteen metres from you, and it cannot stay where you are not in sight
  spot(d) { const P = this.G.player.pos, r = this.region; if ((this.spotT = (this.spotT || 0) - .016) > 0 && this.goal) return this.goal; this.spotT = rr(1.6, 3); const a = Math.atan2(this.pos.x - P.x, this.pos.z - P.z) + rr(-.7, .7), w = this.phase === 'stab' ? rr(9, 14) : rr(6.5, 10.5); return this.goal = [clamp(P.x + Math.sin(a) * w, r.x0, r.x1), clamp(P.z + Math.cos(a) * w, r.z0, r.z1)]; }
  gait(dt) {
    const mv = hyp(this.vel.x, this.vel.z), G = this.G, set = this.legs.filter(l => l.tri === this.k); if (!this.air) { let far = 0; for (const l of set) far = Math.max(far, hyp(l.p.x - this.home(l, 0, 0, t1).x, l.p.z - t1.z)); if (mv < .18 && far < 1.3) { this.k ^= 1; return; }
      this.air = true; this.fall = 0; for (const l of set) { l.on = false; l.from.copy(l.p); l.miss = (1 - this.skill) * (R() < .4 ? 1 : .25) + (l.lame ? .5 : 0); l.ex = rr(-1, 1) * l.miss; l.ez = rr(-1, 1) * l.miss; } }
    const T = N.step * (1.25 - .25 * this.skill); this.fall = Math.min(1, this.fall + dt / T); const u = this.fall, lead = T * (1 - u) + T * .6; for (const l of set) { this.home(l, this.vel.x * lead + l.ex, this.vel.z * lead + l.ez, l.to); const e = ss(u, .08, .92); l.p.x = lerp(l.from.x, l.to.x, e); l.p.z = lerp(l.from.z, l.to.z, e); l.n = l.lame ? .18 * Math.sin(Math.PI * u) : Math.sin(Math.PI * u) ** .8 * N.lift; }
    if (u < 1) return; this.air = false; this.k ^= 1; const P = G.player; for (const l of set) { l.on = true; l.n = 0; const d = hyp(P.pos.x - l.p.x, P.pos.z - l.p.z); P.addTrauma(.17 * Math.max(0, 1 - d / 26)); G.events.emit('goliath:step', { pos: l.p.clone(), k: Math.max(0, 1 - d / 60), lame: l.lame, i: l.i }); if (P.alive && d < N.sole + .25 && this.mode === 'fight') { P.damage(34 * this.scale(), l.p.clone().setY(3)); const n = Math.max(.3, d); P.vel.x += (P.pos.x - l.p.x) / n * 7; P.vel.z += (P.pos.z - l.p.z) / n * 7; } }
    this.dip = Math.max(this.dip, .16); if (R() < (1 - this.skill) * .16 + this.lameN() * .05) this.slip(set[R() * 3 | 0], .7);
  }
  scale() { return this.soft * (this.G.enemies.dir.soft?.() ?? 1); }
  los(p, h = 1.1) { return this.G.physics.clear(this.muzzle, t3.set(p.x, p.y + h, p.z)); }
  think(dt, d) {
    const G = this.G, P = G.player; this.actT += dt; if (!P.alive || G.mission.done) { this.act = null; return; }
    if (!this.act) { if ((this.wait -= dt) > 0) return; const sees = this.los(P.pos) || this.los(P.pos, 1.55); this.unseen = sees ? 0 : (this.unseen || 0) + dt; this.act = d < N.stomp.near ? 'stomp' : !sees && this.unseen < 2.4 ? null : this.last === 'cannon' && R() < .75 ? 'rake' : 'cannon'; if (!this.act) { this.wait = .1; return; } this.actT = 0; this.last = this.act; this.n = 0; this.aim.set(P.pos.x, P.pos.y + .9, P.pos.z);
      if (this.act === 'stomp') { let b = null, bd = 1e9; for (const l of this.legs) if (l.on && !l.lame) { const q = hyp(l.p.x - P.pos.x, l.p.z - P.pos.z); if (q < bd) { bd = q; b = l; } } if (!b || bd > 6.5) { this.act = null; this.wait = .4; return; } this.leg = b; b.from.copy(b.p); b.on = false; this.aim.setY(0); G.events.emit('goliath:warn', { kind: 'stomp', pos: this.aim.clone(), dur: N.stomp.warn, r: N.stomp.r }); }
      else G.events.emit('goliath:warn', { kind: this.act, pos: this.aim.clone(), dur: this.act === 'cannon' ? N.cannon.track + N.cannon.hold : N.rake.wind, r: N.cannon.r }); return; }
    if (this.act === 'cannon') { const C = N.cannon; if (this.actT < C.track) { const k = 1 - Math.exp(-5.5 * dt); this.aim.x += (P.pos.x + P.vel.x * .12 - this.aim.x) * k; this.aim.y += (P.pos.y + .75 - this.aim.y) * k; this.aim.z += (P.pos.z + P.vel.z * .12 - this.aim.z) * k; } else if (!this.held) { this.held = true; G.events.emit('goliath:hold', { pos: this.aim.clone() }); } if (this.actT > C.track + C.hold) { this.held = false; this.boom(); this.act = null; this.wait = rr(...C.gap) * this.pace(); } }
    else if (this.act === 'rake') { const K = N.rake, t = this.actT - K.wind; if (t < 0) { this.rakeYaw = Math.atan2(-(P.pos.x - this.muzzle.x), -(P.pos.z - this.muzzle.z)); this.rakeD = this.rakeD || 1; } else while (this.n < K.n && t > this.n * K.dt) { if (!this.n) this.rakeD = R() < .5 ? 1 : -1; const u = this.n / (K.n - 1); this.n++; const y = this.rakeYaw + this.rakeD * lerp(K.w * .55, -K.w * .45, u) * .62, range = hyp(P.pos.x - this.muzzle.x, P.pos.z - this.muzzle.z); t2.set(this.muzzle.x - Math.sin(y) * range, .75, this.muzzle.z - Math.cos(y) * range).sub(this.muzzle).normalize(); this.bullet(t2, K.dmg); } if (this.n >= K.n) { this.act = null; this.wait = rr(...K.gap) * this.pace(); } this.aim.copy(P.pos).setY(.8); }
    else if (this.act === 'stomp') { const S = N.stomp, l = this.leg, u = this.actT / S.warn; if (u < 1) { const e = ss(u, 0, .7), f = u > .82 ? (u - .82) / .18 : 0; l.p.x = lerp(l.from.x, this.aim.x, e); l.p.z = lerp(l.from.z, this.aim.z, e); l.n = 3.4 * Math.sin(Math.PI * .5 * e) * (1 - f * f); } else { l.n = 0; l.on = true; l.p.set(this.aim.x, 0, this.aim.z); const q = hyp(P.pos.x - this.aim.x, P.pos.z - this.aim.z), hit = q < S.r && P.pos.y < 1; if (hit) { P.damage(S.dmg * this.scale() * (1 - .45 * q / S.r), l.p.clone().setY(3)); const n = Math.max(.3, q); P.vel.x += (P.pos.x - l.p.x) / n * 8; P.vel.z += (P.pos.z - l.p.z) / n * 8; } P.addTrauma(.75 * Math.max(.1, 1 - q / 24)); G.events.emit('goliath:stomp', { pos: l.p.clone(), hit, r: S.r }); this.act = null; this.wait = rr(1.2, 2) * this.pace(); this.dip = .4; } }
  }
  pace() { return (1.45 - .45 * this.skill) * (this.phase === 'stab' ? 1 : .85); }
  boom() { const G = this.G, P = G.player, C = N.cannon; t2.subVectors(this.aim, this.muzzle).normalize(); const h = G.physics.raycast(this.muzzle, t2, 80), to = this.muzzle.clone().addScaledVector(t2, h ? h.dist : 60), q = Math.hypot(P.pos.x - to.x, P.pos.y + .9 - to.y, P.pos.z - to.z), open = q < 1.2 || G.physics.clear(t1.copy(to).addScaledVector(t2, -.25), t4.set(P.pos.x, P.pos.y + .9, P.pos.z)), hit = q < C.r && open; if (hit) { P.damage(C.dmg * this.scale() * (1 - .6 * q / C.r), this.muzzle.clone()); P.vel.x += t2.x * 6; P.vel.z += t2.z * 6; } P.addTrauma(.7 * Math.max(.1, 1 - q / 26)); this.kick = 1; G.events.emit('goliath:fire', { from: this.muzzle.clone(), to, hit, normal: h?.normal }); }
  bullet(dir, dmg) { const G = this.G, P = G.player, h = G.physics.raycast(this.muzzle, dir, 80), D = h ? h.dist : 70, px = P.pos.x - this.muzzle.x, pz = P.pos.z - this.muzzle.z, l = hyp(dir.x, dir.z), k = (px * dir.x + pz * dir.z) / (l * l); let to = this.muzzle.clone().addScaledVector(dir, D); if (P.alive && k > 0 && k < D + .3) { const m = Math.abs(px * dir.z - pz * dir.x) / l; if (m < .62) { const low = this.los(P.pos, P.crouch > .5 ? .7 : 1.25); if (low) { P.damage(dmg * this.scale(), this.muzzle.clone()); to = this.muzzle.clone().addScaledVector(dir, Math.min(k, D)); } } } if (h && to.distanceTo(this.muzzle) > D - .1) G.events.emit('impact', { point: to.clone(), normal: h.normal.clone?.() || h.normal, surface: h.surface, dir: dir.clone(), source: this.hull, power: 1.4, box: h.box, damage: 0 }); this.kick = .35; G.events.emit('goliath:rake', { from: this.muzzle.clone(), to }); G.events.emit('tracer', { from: this.muzzle.clone(), to: to.clone(), source: this.hull }); }
  guns(dt) { const a = this.aim, live = this.act === 'cannon' || this.act === 'rake', P = this.G.player.pos, x = live ? a.x : P.x, z = live ? a.z : P.z, y = live ? a.y : 1; const w = this.mode === 'fight' || this.mode === 'stand' || this.mode === 'come' || this.mode === 'caught'; const wy = w ? clamp(wrap(Math.atan2(-(x - this.pos.x), -(z - this.pos.z)) - this.yaw), -1.3, 1.3) : Math.sin(this.age * .9) * .3, d = hyp(x - this.pos.x, z - this.pos.z), wp = w ? -Math.atan2(this.y - 1 - y, Math.max(3, d - 3)) : 0; this.gunYaw = damp(this.gunYaw, wy, live ? 9 : 2.2, dt); this.gunPitch = damp(this.gunPitch, wp, live ? 9 : 2.2, dt); this.kick = damp(this.kick || 0, 0, 9, dt); }
  solve(dt = .016) {
    this.dip = damp(this.dip, 0, 2.6, dt); this.lurch = damp(this.lurch || 0, 0, 2.4, dt); let sx = 0, sz = 0, n = 0, hl = [0, 0], hf = [0, 0]; for (const l of this.legs) { if (l.on) { sx += l.p.x; sz += l.p.z; n++; } if (l.lame) { hl[0] += l.sx; hf[0] += l.row; hl[1]++; } } n = n || 1; sx = sx / n - this.pos.x; sz = sz / n - this.pos.z; this.sway.x = damp(this.sway.x, clamp(sx, -2, 2) * .22, 2.4, dt); this.sway.z = damp(this.sway.z, clamp(sz, -2, 2) * .22, 2.4, dt);
    const down = this.mode === 'kneel' ? 1 : this.mode === 'caught' ? 1.25 : this.mode === 'dead' ? 1.5 : 0; this.tilt = damp(this.tilt, down, down ? 5 : 1.5, dt); const shake = (1 - this.skill) * .05 + (this.arcT > 0 ? .12 : 0), q = this.age, breathe = Math.sin(q * 1.1) * .07 + Math.sin(q * 11) * shake * .5; this.y = N.h - this.dip * 1.7 - this.tilt * 3.0 + breathe - (this.depth || 0) - hl[1] * .22;
    this.roll = damp(this.roll, -hl[0] * .035 + this.lurch + Math.sin(q * 7.3) * shake * .5 + this.tilt * .10, 5, dt); this.pitch = damp(this.pitch, -hf[0] * .02 - this.tilt * .13 + Math.sin(q * 5.7 + 1) * shake * .4, 5, dt);
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), bx = this.bx = this.pos.x + this.sway.x, bz = this.bz = this.pos.z + this.sway.z, put = (o, x, y, z) => { const Y = y - x * this.roll * -1 - z * this.pitch; return o.set(bx + x * c + z * s, this.y + Y, bz - x * s + z * c); };
    put(this.eye, 0, .2, -3.4); { const gy = this.gunYaw, r = 2.9; put(this.muzzle, N.gun[0] * .2 - Math.sin(gy) * r, N.gun[1], -1 - Math.cos(gy) * r); } this.hull.pos.set(bx, this.y, bz); this.shell.pos.copy(this.hull.pos);
    for (const l of this.legs) { put(l.hip, l.sx * N.hip[0], -.25, l.row * N.hip[1]); l.ankle.set(l.p.x, l.n + .75 - (this.depth || 0), l.p.z); t1.subVectors(l.ankle, l.hip); const L = clamp(t1.length(), 1.5, (N.up + N.low) * .998); t1.normalize(); const a = (N.up * N.up - N.low * N.low + L * L) / (2 * L), h = Math.sqrt(Math.max(0, N.up * N.up - a * a)); t2.set(l.sx * c + l.row * s * .7, 1.1, -l.sx * s + l.row * c * .7).normalize(); t2.addScaledVector(t1, -t2.dot(t1)).normalize(); l.knee.copy(l.hip).addScaledVector(t1, a).addScaledVector(t2, h); l.ankle.copy(l.hip).addScaledVector(t1, L); }
    for (const S of this.stabs) S.pos.copy(this.legs[S.leg].knee);
  }
  // what a bullet meets first
  ray(o, d, best) {
    if (this.mode === 'off') return null; let hit = null; const ball = (p, r, e, part) => { const x = p.x - o.x, y = p.y - o.y, z = p.z - o.z, t = x * d.x + y * d.y + z * d.z, m = x * x + y * y + z * z - t * t; if (t < 0 || m > r * r) return; const s = t - Math.sqrt(r * r - m); if (s > 0 && s < best) { best = s; hit = { enemy: e, part, dist: s }; } };
    if (this.field > .5) { ball(this.shell.pos, N.field, this.shell, 'shield'); return hit; }
    if (this.phase === 'stab') for (const s of this.stabs) if (s.alive) ball(s.pos, N.stabR * 1.25, s, 'core');
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw); for (const z of [-2, 0, 2]) ball(t4.set(this.bx + z * s, this.y, this.bz + z * c), N.hull[0], this.hull, 'armour');
    for (const l of this.legs) for (const [A, B] of [[l.hip, l.knee], [l.knee, l.ankle]]) for (const u of [.25, .6, .95]) ball(t4.lerpVectors(A, B, u), .42, this.hull, 'armour'); return hit;
  }
}
