// Chapter 5: machines that come to you while the road goes by. Hunters run beside the train and leap aboard, Sentinels ride in on driverless trucks or drop from an overpass, and whatever dies out there is left behind.
// The train stands still, so a running Hunter lives in two places: in the frame of the road, where its paws are planted (r.vp, r.vv), and beside the train, where it is drawn, seen and shot.
//   spawn({ via: 'pace' | 'fall' | 'truck' | 'held', side: -1 | 1, dz, truck })
//   G.trucks: [{ id, side, x, z, state: come | dock | burn | gone, hp, k (0..1 burnt), v }]
// events: rider:run{enemy} rider:sweep{enemy,pos} rider:bounce{pos,k} truck:come{t} truck:dock{t} truck:hit{t,pos} truck:burn{t} truck:gone{t} held:wake{enemy}, and hunter:leap, hunter:land, enemy:land
import * as THREE from 'three'; import { damp, wrap } from './pose.js'; import { B } from './rig.js'; import { ROADY } from '../level/road/layout.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), t1 = V(), t2 = V(), q1 = new THREE.Quaternion(), GR = 15;
export const TRUCK = { x: 3.46, hp: 190, cell: [0, 1.46, -3.1], r: .46, bed: .045, walk: 12.5 }, RUN = { side: { [-1]: -4.75, 1: 4.2 }, fly: .74, wind: .72, bite: .95, dmg: 22 };
export function createRiders(G, { dir, nav, pool, list, rm, X }) {
  const E = G.events, L = G.layout, P = () => G.player, F = () => G.weapons?.fx, trucks = G.trucks = []; let seq = 0;
  const shift = (A, x, y, z) => { const S = A.S; for (const p of A.body.P) { p.x += x / S; p.y += y / S; p.z += z / S; } for (const k of ['eye', 'muzzle', 'gunW', 'core']) if (A[k]) { A[k].x += x; A[k].y += y; A[k].z += z; } };
  // from the road's frame into the train's: everything it remembers about where its feet are goes along
  const rebase = (A, x, z) => { const S = A.S; for (const f of A.leg || A.foot) for (const k of ['p', 'from', 'to', 'l']) if (f[k]?.isVector3) { f[k].x += x / S; f[k].z += z / S; } };
  const board = e => { const r = e.ride; if (r?.virt) { r.virt = false; rebase(e.anim, e.pos.x - r.vp.x, e.pos.z - r.vp.z); } };
  for (const e of pool) {
    if (e.pool === 'scout') continue; const upd = e.anim.update, adv = e.advance, stepFx = e.stepFx, dmg = e.damage;
    e.anim.update = function (i, dt) { const r = e.ride; if (!r?.virt) return upd.call(this, i, dt); const p = i.pos, v = i.vel; i.pos = r.vp; i.vel = r.vv; upd.call(this, i, dt); i.pos = p; i.vel = v; shift(this, p.x - r.vp.x, p.y - r.vp.y, p.z - r.vp.z); };
    e.advance = function (dt, g) { if (this.ride) { this.vel.set(0, 0, 0); return; } adv.call(this, dt, g); };
    e.stepFx = function (p, v) { const r = this.ride; if (!r?.virt) return stepFx.call(this, p, v); if (r.via !== 'pace') return; p.x += this.pos.x - r.vp.x; p.y = ROADY; p.z += this.pos.z - r.vp.z; E.emit('enemy:step', { pos: p, enemy: this, speed: 6, wet: true }); const f = F(); if (f?.puff && p.distanceTo(G.camera.position) < 26) for (let n = 0; n < 4; n++) f.puff(p, t2.set(rr(-.8, .8), rr(1, 2.4), G.road.v * .5 + rr(0, 3)), rr(.25, .5), .04, rr(.2, .42), .5, .56, .62, .22, 0, 6, 1.4, 1, ROADY); };
    e.damage = function (n, i) { if (this.held) return false; if (this.ride && this.ride.via !== 'truck') n *= 1.35; return dmg.call(this, n, i); };
  }
  // ---- where to come down: near the player, on wood, under the open sky
  const roofed = (x, z) => L.roofs.some(q => x > q[0] - .2 && x < q[2] + .2 && z > q[1] - .5 && z < q[3] + .5);
  function spot(side, z0, reach = 7.5, near = 1.9) {
    const p = P().pos; let b = null, bs = 1e9; for (let k = 0; k < 22; k++) { const z = p.z + (R() < .5 ? -1 : 1) * rr(near, 11), x = rr(-1.25, 1.25); if (Math.abs(z - z0) > reach || !nav.ok(x, z) || roofed(x, z) || Math.abs(z) > 40) continue; if (list.some(e => e.alive && Math.hypot(e.pos.x - x, e.pos.z - z) < 1.1 || e.ride?.to && Math.hypot(e.ride.to.x - x, e.ride.to.z - z) < 1.2)) continue; const s = Math.abs(z - z0) * .5 + Math.abs(Math.abs(z - p.z) - 3.4) + Math.abs(x - side * .5) * .8 + R(); if (s < bs) { bs = s; b = { x, z }; } } return b;
  }
  const quadLook = e => { const p = dir.player, dx = p.x - e.pos.x, dz = p.z - e.pos.z; e.inp.look.yaw = Math.atan2(-dx, -dz); e.inp.look.pitch = Math.atan2(p.eye - .5 - e.pos.y, Math.max(1.5, Math.hypot(dx, dz))); };
  // ---- running beside the train
  function pace(e, dt) {
    const r = e.ride, I = e.inp, K = dir.pack, p = P(), v = Math.min(G.road.v, 12.5), d = Math.abs(e.pos.z - p.pos.z); r.t += dt; e.age += dt; e.dmgT = Math.max(0, e.dmgT - dt); if (e.stunT > 0) { e.stunT = 0; fell(e); return; }
    if ((r.dzT -= dt) < 0) { r.dzT = rr(1.6, 3.4); r.dz = clamp(r.dz * .4 + rr(-3.6, 3.6), -6, 6); } const tz = clamp(p.pos.z + r.dz, -40, 44), want = clamp((tz - e.pos.z) * .85, -8.5, 6), in_ = r.st === 'wind' ? -.35 : 0; r.vz = damp(r.vz, want, r.st === 'wind' ? .8 : 2, dt); const x = r.side * (Math.abs(r.x) + in_) + Math.sin(r.t * .9 + e.id) * .28, vx = (x - e.pos.x) * 2.2; e.pos.x += vx * dt; e.pos.z += r.vz * dt; e.pos.y = ROADY; r.vv.set(vx, 0, r.vz - v); r.vp.addScaledVector(r.vv, dt); r.vp.y = 0;
    e.yaw = damp(e.yaw, clamp(-vx * .08, -.25, .25), 5, dt); I.yaw = e.yaw; quadLook(e); I.jump = false; I.limp = 0; let low = 0, g = 5 + Math.sin(e.age * 5) * 2;
    if (r.st === 'run') { if (d < 7) r.near += dt; if (r.near > r.wait && !K.leaper && K.t <= 0 && p.alive && !p.frozen && !r.hold) { const s = spot(r.side, e.pos.z); if (s) { r.st = 'wind'; r.at = r.t; r.to = s; K.leaper = e; E.emit('hunter:leap', { enemy: e, pos: e.pos.clone(), dur: RUN.wind, behind: false }); } else r.near = r.wait - .5; } }
    else { const u = (r.t - r.at) / RUN.wind; low = .55; g = lerp(6, 18, u); I.shiver = u * .5; if (u >= 1) { if (Math.abs(r.to.z - e.pos.z) > 9 || !p.alive) { r.st = 'run'; r.near = 0; r.to = null; K.leaper = null; } else { board(e); r.st = 'fly'; r.via = 'fly'; r.t = 0; r.from = e.pos.clone(); r.vy = (-ROADY + .5 * GR * RUN.fly ** 2) / RUN.fly; r.bit = false; I.shiver = 0; e.act = 'leap'; } } }
    I.low = low; e.glow = damp(e.glow, g, 20, dt); e.body.glow(e.glow);
  }
  // ---- through the air, on to the deck
  function fly(e, dt) {
    const r = e.ride, I = e.inp, quad = e.pool === 'hunter', T = r.T || RUN.fly; r.t += dt; e.age += dt; const u = Math.min(1, r.t / T), x = lerp(r.from.x, r.to.x, u), z = lerp(r.from.z, r.to.z, u); e.vel.set((r.to.x - r.from.x) / T, 0, (r.to.z - r.from.z) / T); e.pos.set(x, Math.max(u < .5 ? -9 : 0, r.from.y + r.vy * r.t - .5 * GR * r.t * r.t), z);
    if (quad) { I.jump = true; I.air = u; I.vy = r.vy - GR * r.t; I.low = 0; e.yaw += clamp(wrap(Math.atan2(-e.vel.x, -e.vel.z) - e.yaw), -8 * dt, 8 * dt); I.yaw = e.yaw; quadLook(e); const p = P(); if (!r.bit && u > .45 && p.alive && Math.hypot(p.pos.x - x, p.pos.z - z) < RUN.bite && Math.abs(p.pos.y - e.pos.y) < 1.2) { r.bit = true; const h = p.health; p.damage(RUN.dmg * dir.soft(), e.pos.clone()); if (p.health < h) { p.vel.x += e.vel.x * .5; p.vel.z += e.vel.z * .5; E.emit('hunter:bite', { enemy: e, pos: e.pos.clone() }); } } }
    else { const y = Math.atan2(-(dir.player.x - x), -(dir.player.z - z)); e.yaw += clamp(wrap(y - e.yaw), -4 * dt, 4 * dt); I.yaw = I.aimYaw = I.look.yaw = e.yaw; I.look.pitch = -.3; I.aim = 0; I.high = 1; I.lean = 0; I.crouch = u < .25 ? .6 : lerp(.15, .9, ss(u, .7, 1)); }
    e.glow = damp(e.glow, 8, 12, dt); e.body.glow(e.glow); if (u < 1) return; e.pos.set(r.to.x, 0, r.to.z); e.ride = null; e.vel.multiplyScalar(quad ? .4 : .15); const p = P().pos, d = Math.hypot(p.x - e.pos.x, p.z - e.pos.z); if (d < 9) P().addTrauma(.17 * (1 - d / 9)); boards(e.pos, quad ? 1 : 1.5);
    dir.spotted(p.x, p.z); e.alerted = true; if (quad) { const K = dir.pack; Object.assign(I, { jump: false, vy: 0, air: 0 }); e.act = 'rest'; e.actT = .25; if (K.leaper === e) K.leaper = null; K.t = Math.max(K.t, rr(1.3, 2.1) / dir.ease() ** .7); E.emit('hunter:land', { enemy: e, pos: e.pos.clone() }); } else { I.high = 0; e.open(); e.aimT = -.5; E.emit('enemy:land', { enemy: e, how: 'hop', pos: e.pos.clone(), wet: false }); }
  }
  const boards = (p, k) => { const f = F(); if (!f?.puff) return; for (let i = 0; i < 9; i++) { const a = R() * 6.28, s = rr(.6, 1.9) * k; f.puff(t1.set(p.x, .05, p.z), t2.set(Math.cos(a) * s, rr(.4, 1.5) * k, Math.sin(a) * s), rr(.3, .6), .03, rr(.14, .32) * k, .55, .60, .66, .30, 0, 7, 1.4, 1, .02); } };
  // ---- on the back of a truck: up to shoot, down behind the side wall, and over when it lies alongside
  function rider(e, dt) {
    const r = e.ride, T = r.truck, I = e.inp, p = dir.player; r.t += dt; const X0 = T.x + r.lx, Z0 = T.z + r.lz; e.pos.set(X0, ROADY + 1.35 + TRUCK.bed, Z0); if (e.stunT > 0) { e.slump(dt); e.pos.set(X0, TRUCK.bed, Z0); return; }
    const d = Math.hypot(p.x - X0, p.z - Z0); if (!e.alerted && d < 30) { e.alertAt(p.x, p.z, .3); dir.spotted(p.x, p.z); } e.st = e.st === 'react' ? 'react' : 'open'; e.role = null; e.thinkT = 9; e.update(dt); e.pos.set(X0, TRUCK.bed, Z0); e.vel.set(0, 0, 0);
    r.up -= dt; if (r.up < -1.2 && e.burst <= 0) r.up = rr(1.8, 3); if ((r.up < 0 || e.reloadT >= 0) && e.burst <= 0) { I.crouch = 1; I.aim = 0; e.charge = 0; e.aimT = Math.min(e.aimT, 0); } else I.crouch = Math.min(I.crouch, .12);
    if (T.state === 'dock' && T.t > r.hop && e.burst <= 0 && P().alive) hop(e, r); else if (T.state === 'burn' && T.t > .15 && T.t < .8 && Math.abs(T.z - T.tz) < 2.5) hop(e, r);
  }
  function hop(e, r) { if ((r.askT = (r.askT || 0) - 1 / 60) > 0) return; r.askT = .3; const s = spot(r.truck.side, e.pos.z, 6, 2.6); if (!s) return; board(e); r.via = 'fly'; r.to = s; r.from = e.pos.clone(); r.T = .95; r.vy = (0 - e.pos.y + .5 * GR * .95 ** 2) / .95; r.t = 0; dir.release(e); e.charge = e.burst = 0; e.reloadT = -1; e.inp.reload = -1; }
  // ---- held in the clamp, asleep. The clicker wakes it, and it is yours
  function held(e, dt) {
    const r = e.ride, I = e.inp, A = e.anim.arms2, w = r.wake; e.age += dt; e.pos.set(r.x, 0, r.z); if (e.turned) { e.turnT = 0; if (w === undefined) { r.wake = 0; E.emit('held:wake', { enemy: e }); } r.wake = Math.min(1, (r.wake || 0) + dt / 2.6); }
    { const q = P().pos, dx = q.x - r.x, dz = q.z - r.z, d = Math.hypot(dx, dz) || 1; if (d < .48 && q.y < 1.7) { q.x += dx / d * (.48 - d); q.z += dz / d * (.48 - d); } } const k = r.wake || 0, up = ss(k, .05, .45), off = ss(k, .55, .95); I.yaw = I.aimYaw = e.yaw; I.look.yaw = e.yaw + (k > .2 ? clamp(wrap(Math.atan2(-(P().pos.x - e.pos.x), -(P().pos.z - e.pos.z)) - e.yaw), -1.1, 1.1) * up : 0); I.look.pitch = lerp(-.62, .02, up); I.crouch = lerp(.22, .02, up); I.slack = 0; I.aim = 0; I.lean = 0; I.high = 0; for (let i = 0; i < 2; i++) { A[i].w = Math.max(.001, 1 - off); A[i].p.set((i ? 1 : -1) * .30, -.02 + (k > .1 && k < .5 ? Math.sin(e.age * 50) * .02 : 0), -.05); }
    e.body.hue = e.turned ? e.body.hue : null; e.body.glow(e.turned ? lerp(.2, 6, up) * (k < .3 && R() < .4 ? .2 : 1) : .12); if (k < 1) return; for (const a of A) a.w = 0; e.anim.setup({ muzzle: r.muz }); for (const i of r.gun) e.body.gone[i] = 0; e.held = false; e.ride = null; e.hp = 520;
  }
  // ---- dead or knocked off: a thing with no legs under it, on a road that goes by at sixty
  function fell(e) { if (e.alive) { e.hp = 0; const c = t1.copy(e.pos); c.y += .5; e.die({ part: 'torso', point: c.clone(), force: .6 }, V(0, 0, 1), 20); } sweep(e); }
  function sweep(e) { if (e.off) return; board(e); const c = e.body.P[0], S = e.body.s; e.off = .001; e.sw = { t: 0, v: 0, vx: clamp(e.pos.x, -1, 1) * 1.2, vy: rr(.4, 1.4), ax: V(rr(.6, 1), rr(-.4, .4), rr(-.5, .5)).normalize(), w: rr(2, 5), n: 0 }; e.goal = null; e.cancelPath(); if (dir.pack?.leaper === e) { dir.pack.leaper = null; dir.pack.t = Math.max(dir.pack.t, .7); } e.ride = null; E.emit('rider:sweep', { enemy: e, pos: V(c.x * S, c.y * S, c.z * S) }); }
  function falling(e, dt) {
    const s = e.sw, S = e.body.s, c = e.body.P[0]; s.t += dt; let x = c.x * S, y = c.y * S, z = c.z * S; const over = Math.abs(x) < 1.75 && y > -.3 && z < 40, floor = (over ? 0 : ROADY) + .26, air = y > floor + .06; s.v = damp(s.v, over ? 0 : G.road.v, air ? .5 : 4.5, dt); s.vy -= 13 * dt; let dy = s.vy * dt;
    if (y + dy < floor) { dy = floor - y; if (s.vy < -1.2) { s.n++; const p = V(x, floor - .2, z), f = F(); if (f?.spark) for (let i = 0; i < 16; i++) f.spark(p, t2.set(rr(-2, 2), rr(.6, 3.6), G.road.v * rr(.3, .9)), rr(.25, .7), .006, .035, 14, 6.5, 1.6); if (f?.puff) for (let i = 0; i < 6; i++) f.puff(p, t2.set(rr(-1.5, 1.5), rr(1, 3), G.road.v * .6), rr(.4, .8), .1, rr(.5, .9), .5, .55, .6, .3, 0, 5, 1.2, 1, ROADY); E.emit('rider:bounce', { pos: p, k: Math.min(1, -s.vy / 5) }); s.w = rr(5, 11) * clamp(s.v / 12, .3, 1); s.vy = Math.min(3.2, -s.vy * .42 + s.v * .06); } else s.vy = 0; }
    s.vx = over ? s.vx : damp(s.vx, Math.sign(x) * .8, 1, dt); const dx = s.vx * dt, dz = s.v * dt; q1.setFromAxisAngle(s.ax, s.w * dt * (over ? .2 : 1)); const cx = c.x, cy = c.y, cz = c.z; e.body.P.forEach((p, i) => { p.set(p.x - cx, p.y - cy, p.z - cz).applyQuaternion(q1); p.x += cx + dx / S; p.y += cy + dy / S; p.z += cz + dz / S; e.body.Q[i].premultiply(q1); }); e.pos.set(x + dx, 0, z + dz); e.body.glow(R() < .3 ? 4 * Math.max(0, 1 - s.t * .6) : .15); e.body.boost?.(1, 0); e.body.commit(e.pos); return e.pos.z > 66 || s.t > 9;
  }
  // ---- the trucks
  const boxes = T => { const mk = (x, z, hx, hz, y0, h, o) => ({ kind: 'truck', x: T.x + x, y: y0 + h / 2, z: T.z + z, hx, hy: h / 2, hz, yaw: 0, surface: 'metal', ...o }); return [mk(0, -.35, 1.3, 4.65, ROADY + .3, 1.05 + TRUCK.bed, {}), mk(-1.14, .95, .05, 3.35, 0, 1.24), mk(1.14, .95, .05, 3.35, 0, 1.24), mk(0, -3.75, 1.22, 1.25, 0, 1.1)]; };
  const solid = (T, on) => { if (!!T.boxes === on) return; const ph = G.physics; if (on) { T.boxes = boxes(T); for (const b of T.boxes) ph.add(b); } else { for (const b of T.boxes) ph.remove(b); T.boxes = null; } ph.build(); };
  class Truck {
    constructor(o) { Object.assign(this, { id: ++seq, side: 1, x: 0, z: 78, tz: 0, v: -8, vx: 0, t: 0, age: 0, state: 'come', hp: TRUCK.hp, k: 0, flash: 0, lead: 0, alive: true, tail: false }, o); this.max = this.hp; this.x = this.tail ? 0 : this.side * (TRUCK.x + 1.5); this.home = this.tail ? 0 : this.side * TRUCK.x; this.pos = V(); this.label = [0, 0, 0]; const T = this; this.cell = { alive: true, kind: 'cell', pos: this.pos, damage(n, i) { return T.hurt(n, i); } }; this.put(); }
    put() { this.pos.set(this.x + TRUCK.cell[0], TRUCK.cell[1], this.z + TRUCK.cell[2]); this.label[0] = this.pos.x; this.label[2] = this.pos.z; }
    hurt(n, i = {}) { if (this.state === 'burn') return false; this.hp -= n; this.flash = 1; E.emit('truck:hit', { t: this, pos: (i.point || this.pos).clone() }); if (this.hp > 0) return false; this.state = 'burn'; this.t = 0; this.cell.alive = false; E.emit('truck:burn', { t: this, pos: this.pos.clone() }); return true; }
    update(dt) {
      this.t += dt; this.age += dt; this.flash = Math.max(0, this.flash - dt * 5); const z0 = this.z, x0 = this.x;
      if (this.state === 'come') { const g = this.tz - this.z, w = clamp(g * .75, -10, 5); this.v += clamp(w - this.v, -7 * dt, 7 * dt); this.z += this.v * dt; const near = Math.abs(g) < 7; this.x += clamp((near ? this.home : this.side * (this.tail ? 0 : TRUCK.x + 1.5)) - this.x, -.9 * dt, .9 * dt); if (Math.abs(g) < .12 && Math.abs(this.v) < .25 && Math.abs(this.x - this.home) < .02) { this.z = this.tz; this.x = this.home; this.state = 'dock'; this.t = 0; solid(this, true); E.emit('truck:dock', { t: this }); } }
      else if (this.state === 'burn') { this.k = Math.min(1, this.k + dt * .5); if (this.t > .9) { solid(this, false); this.v = Math.min(15, Math.max(0, this.v) + (2 + this.t * 3) * dt); this.z += this.v * dt; if (!this.tail) this.x += this.side * Math.min(1.2, this.t * .4) * dt; } if (this.z > 92) { this.state = 'gone'; E.emit('truck:gone', { t: this }); } }
      const p = P(); if ((this.z !== z0 || this.x !== x0) && p.pos.y > -.3 && p.pos.y < 1.6 && Math.abs(p.pos.x - x0) < 1.35 && p.pos.z > z0 - 5.1 && p.pos.z < z0 + 4.4) { p.pos.x += this.x - x0; p.pos.z += this.z - z0; if (p.pos.y < TRUCK.bed + .1) { p.pos.y = TRUCK.bed; p.vel.y = Math.max(0, p.vel.y); p.grounded = true; } } this.put();
    }
  }
  E.on('emp:burst', o => { for (const T of trucks) if (T.pos.distanceTo(o.pos) < o.r + .5) T.hurt(130, {}); });
  const api = {
    trucks, truck(o) { const T = new Truck(o); trucks.push(T); E.emit('truck:come', { t: T }); return T; }, sweep, fell, spot,
    // o as for spawn, already shaped by AXIOM
    ride(o) { return G.enemies.spawn(o); },
  };
  return {
    api, falling, ray(o, d, best) { let hit = null; for (const T of trucks) { if (!T.cell.alive || T.state === 'gone') continue; const x = T.pos.x - o.x, y = T.pos.y - o.y, z = T.pos.z - o.z, t = x * d.x + y * d.y + z * d.z; if (t < 0 || t - .5 > best) continue; const m = x * x + y * y + z * z - t * t, r2 = TRUCK.r ** 2; if (m < r2) { const s = t - Math.sqrt(r2 - m); if (s < best) { best = s; hit = { enemy: T.cell, part: 'core', dist: s }; } } } return hit; },
    init(e, o) {
      e.ride = null; e.held = false; e.sw = null; e.off = 0; if (!o.via) return; const r = e.ride = { via: o.via, t: 0, side: o.side || 1, vp: V(e.pos.x, 0, e.pos.z), vv: V(), vz: 0, st: 'run', near: 0, wait: o.wait ?? rr(.8, 2.4), dz: o.dz ?? rr(-4, 4), dzT: rr(1, 3), hold: !!o.hold };
      if (o.via === 'pace') { r.virt = true; r.x = RUN.side[r.side] + r.side * (o.lane || 0); e.pos.set(r.x, ROADY, o.z ?? 58); r.vz = -6; e.yaw = 0; e.alerted = true; e.anim.reset(r.vp, 0); E.emit('rider:run', { enemy: e }); }
      else if (o.via === 'truck') { r.virt = true; r.truck = o.truck; r.lx = o.lx || 0; r.lz = o.lz || 0; r.up = rr(1, 3); r.hop = o.hop ?? 99; e.pos.set(o.truck.x + r.lx, TRUCK.bed, o.truck.z + r.lz); e.yaw = o.truck.side > 0 ? Math.PI / 2 : o.truck.side < 0 ? -Math.PI / 2 : 0; r.vp.set(0, 0, 0); e.anim.reset(r.vp, e.yaw); }
      else if (o.via === 'fall') { r.via = 'fly'; r.to = { x: e.pos.x, z: e.pos.z }; r.T = .98; r.from = V(e.pos.x * .6, 6.1, e.pos.z - 7.5); r.vy = (-6.1 + .5 * GR * r.T ** 2) / r.T; e.pos.copy(r.from); e.anim.reset(e.pos, e.yaw); }
      else if (o.via === 'held') { e.held = true; r.x = e.pos.x; r.z = e.pos.z; const id = e.body.rig.idx; r.gun = [id.gun, id.mag, id.long].filter(i => i !== undefined && !e.body.gone[i]); r.muz = id.long !== undefined && !e.body.gone[id.long] ? [0, .033, -.96] : null; for (const i of r.gun) e.body.gone[i] = 1; e.anim.setup({ free: true }); e.alerted = true; e.anim.reset(e.pos, e.yaw); }
    },
    clear() { for (const T of trucks) solid(T, false); trucks.length = 0; },
    tick(e, dt) { const r = e.ride; if (!r) return false; if (r.via === 'pace') pace(e, dt); else if (r.via === 'fly') fly(e, dt); else if (r.via === 'truck') rider(e, dt); else held(e, dt); return true; },
    update(dt) {
      for (let i = trucks.length; i--;) { const T = trucks[i]; T.update(dt); if (T.state === 'gone') { solid(T, false); trucks.splice(i, 1); } }
      // nobody waits for ever behind a pickup: five seconds without a line to the player and a Sentinel comes looking
      { const p = P(), q = dir.player; for (const e of list) if (e.alive && e.pool === 'sentinel' && !e.ride && !e.turned && !e.held && !(e.stunT > 0)) { if (nav.los(e.pos.x, 1.35, e.pos.z, p.pos.x, 1.2, p.pos.z)) { if (e.come && Math.hypot(e.pos.x - q.x, e.pos.z - q.z) < 9) { e.come = 0; if (e.st === 'move') e.open(); } e.lurk = Math.max(0, (e.lurk || 0) - dt * 2); } else if ((e.lurk = (e.lurk || 0) + dt) > 5 && p.alive) { e.lurk = 2; e.come = 1; e.leaveCover(); e.role = null; dir.release(e); e.st = 'move'; e.go(p.pos.x, p.pos.z, 3.4); } } }
      for (const e of [...list]) { if (e.off) continue; const r = e.ride; if (r?.truck && (r.truck.state === 'gone' || r.truck.state === 'burn' && r.truck.t > 1.5)) { fell(e); continue; } if (!e.alive && (r || e.pool !== 'scout' && offDeck(e))) sweep(e); else if (!e.alive && e.pool === 'scout' && e.bodyT > .5 && offDeck(e)) sweep(e); }
    },
  };
  function offDeck(e) { const c = e.body.P[0], S = e.body.s, x = c.x * S, z = c.z * S; if (Math.abs(x) > 1.78) return true; return !L.decks.some(d => x > d.x0 - .1 && x < d.x1 + .1 && z > d.z0 - .1 && z < d.z1 + .1); }
}
