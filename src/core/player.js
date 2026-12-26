import * as THREE from 'three';
import { REACH, find, start, run } from './vault.js';
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const SLIDE = .95; // seconds
export class Player {
  constructor(G) {
    this.G = G; this.pos = new THREE.Vector3(); this.vel = new THREE.Vector3(); this.yaw = 0; this.pitch = 0;
    const B = G.layout.body || {}; this.tall = B.h || 1; this.pace = B.speed || 1; this.radius = 0.34; this.height = 1.78 * this.tall; this.eye = 1.64 * this.tall; this.health = this.maxHealth = 100; this.alive = true; this.grounded = true;
    this.ads = 0; this.adsFov = 1; this.moveScale = 1; this.sprinting = false; this.crouch = 0; this.stride = 0; this.speed = 0; this.shake = 0; this.trauma = 0;
    this.recoil = new THREE.Vector2(); this.recoilVel = new THREE.Vector2(); this.kick = new THREE.Vector3(); this.kickVel = new THREE.Vector3(); this.roll = 0; this.land = 0; this.landVel = 0; this.lastHurt = -99; this.lookRate = new THREE.Vector2();
    this.eyePos = new THREE.Vector3(); this.forward = new THREE.Vector3(0, 0, -1); this.fov = 78; this.noise = 0;
  }
  spawn(p, yaw) { const F = this.G.physics.land, sx = p[0], sz = p[2] ?? p[1]; this.pos.set(sx, F ? this.G.physics.groundHeight(sx, sz, this.radius, F.at(sx, sz) + 1.2) : 0, sz); this.vel.set(0, 0, 0); this.yaw = yaw; this.pitch = 0; this.health = this.maxHealth; this.alive = true; this.recoil.set(0, 0); this.deadT = 0; this.update(0); }
  // Aim climb (radians). Accumulates into a spring that partly recovers when you stop firing.
  addRecoil(pitch, yaw) { this.recoil.x += pitch; this.recoil.y += yaw; this.lastShot = this.G.time.t; }
  // Quick sidestep. For its first moments nothing can hurt you, and a machine that fires into it meets the Hesitation (main.js).
  dodge(fx, fz) {
    if (this.dodgeWait > 0 || !this.grounded || this.crouch > .6) return; if (!fx && !fz) fz = -1; const sn = Math.sin(this.yaw), cs = Math.cos(this.yaw), l = Math.hypot(fx, fz); fx /= l; fz /= l;
    this.dodgeT = .26; this.dodgeWait = this.dodgeRest || .95; this.dodgeX = fx * cs - fz * sn; this.dodgeZ = -fx * sn - fz * cs; this.punch(fz * .25, 0, -fx * .9); this.landVel -= .35; this.G.events.emit('player:dodge', { side: fx });
  }
  // Crouch while sprinting: down on one hip, on the speed you had. Steers a little, the gun stays up, a jump out of it keeps the speed.
  slide() {
    const v = Math.hypot(this.vel.x, this.vel.z); if (this.slideT > 0 || this.slideWait > 0 || !this.grounded || this.rail || this.dodgeT > 0 || v < 4.4 * this.pace * this.moveScale) return false;
    this.slideT = SLIDE; this.slideX = this.vel.x / v; this.slideZ = this.vel.z / v; this.slideV = Math.max(v, 6.3 * this.pace * this.moveScale) * 1.36; this.crouchToggle = false; this.punch(-.35, 0, .5); this.landVel -= .5;
    this.G.events.emit('player:slide', { surface: this.G.physics.surfaceAt(this.pos.x, this.pos.z, this.pos.y) }); return true;
  }
  // Low wall ahead and the way you are pushing leads over it: hands on it, and across. True if it took.
  vault(fx, fz, air) {
    if (this.over || this.rail || this.dodgeT > 0 || !(fz > .3) || this.noVault) return false; const sn = Math.sin(this.yaw), cs = Math.cos(this.yaw), l = Math.hypot(fx, fz), dx = (fx * cs - fz * sn) / l, dz = (-fx * sn - fz * cs) / l, v = Math.hypot(this.vel.x, this.vel.z), F = this.G.physics;
    const cap = air ? Math.min(this.pos.y + .95, this.leftY + REACH) : this.pos.y + REACH, m = find(F, this.pos, dx, dz, air ? .3 : .45 + Math.min(.6, v * .1), cap, this.radius, this.tall); if (!m) return false;
    this.over = start(F, this.pos, m, dx, dz, Math.max(v, 3.4 * this.pace * this.moveScale)); this.crouchToggle = false; this.slideT = 0; this.jumpT = 0; this.punch(-.55, 0, .75); this.G.events.emit('player:vault', { surface: this.over.surface, over: m.over, height: m.top - this.pos.y }); return true;
  }
  // Purely visual camera punch: rx pitch, ry yaw, rz roll (radians/s impulses).
  punch(rx, ry, rz) { this.kickVel.x += rx; this.kickVel.y += ry; this.kickVel.z += rz; }
  addTrauma(a) { this.trauma = Math.min(1, this.trauma + a); }
  damage(amount, from) {
    amount *= this.G.mission?.ease ?? 1; // each death at the same place makes the next try a little kinder
    if (!this.alive || this.god || this.frozen || this.G.time.t < (this.safeT || 0)) return; if (this.dodgeT > 0) { this.G.hesitate(.55); return; } this.health -= amount; this.lastHurt = this.G.time.t; this.addTrauma(0.12 + amount * 0.008); this.punch(amount * 0.03, (Math.random() - .5) * amount * 0.05, (Math.random() - .5) * amount * 0.12);
    this.G.events.emit('player:damage', { amount, from, health: Math.max(0, this.health) });
    if (this.health <= 0) { this.health = 0; this.alive = false; this.deadT = 0; this.G.events.emit('player:death', {}); }
  }
  update(dt) {
    const { input: I, physics, camera, time, events } = this.G;
    const ctl = this.alive && !this.frozen;
    if (ctl) {
      const s = 0.0021 * this.G.settings.sens * (1 - this.ads * (1 - 0.62 * this.adsFov)), inv = this.G.settings.invertY ? -1 : 1;
      this.yaw -= I.dx * s; this.pitch = THREE.MathUtils.clamp(this.pitch - I.dy * s * inv, -1.5, 1.5);
      // pulling the mouse down eats recoil first, so the gun settles where you put it
      if (I.dy > 0 && this.recoil.x > 0) { const e = Math.min(this.recoil.x, I.dy * s); this.recoil.x -= e; this.pitch += e * inv; }
      if (dt) { this.lookRate.x = damp(this.lookRate.x, I.dx * s / dt, 18, dt); this.lookRate.y = damp(this.lookRate.y, I.dy * s / dt, 18, dt); }
    }
    let fx = 0, fz = 0; if (ctl) { fz = (I.has('KeyW', 'ArrowUp') ? 1 : 0) - (I.has('KeyS', 'ArrowDown') ? 1 : 0); fx = (I.has('KeyD', 'ArrowRight') ? 1 : 0) - (I.has('KeyA', 'ArrowLeft') ? 1 : 0); }
    if (ctl && I.axis && (I.axis.x || I.axis.y)) { fx = I.axis.x; fz = I.axis.y; } const l = Math.max(1, Math.hypot(fx, fz)); fx /= l; fz /= l; const moving = fx || fz;
    this.slideWait = (this.slideWait || 0) - dt; const sliding = this.slideT > 0;
    if (ctl && (I.hit('KeyC') || I.hit('ControlLeft') && this.sprinting) && !(this.sprinting && this.slide()) && !sliding && !I.hit('ControlLeft')) this.crouchToggle = !this.crouchToggle;
    this.dodgeT = (this.dodgeT || 0) - dt; this.dodgeWait = (this.dodgeWait || 0) - dt; if (ctl && I.dodge) this.dodge(fx, fz);
    if (this.slideT > 0) {
      this.slideT -= dt; const k = Math.max(0, this.slideT / SLIDE), v = Math.hypot(this.vel.x, this.vel.z), stop = !ctl || this.dodgeT > 0 || !this.grounded || sliding && v < 2.4 * this.pace;
      if (k <= 0 || stop) { this.slideT = 0; this.slideWait = .55; if (ctl && this.grounded && !(I.has('ShiftLeft') && fz > .5)) this.crouchToggle = true; } // still running: up and on. Otherwise you stay down
      else { const sn = Math.sin(this.yaw), cs = Math.cos(this.yaw), wx = fx * cs - fz * sn, wz = -fx * sn - fz * cs, q = 1.5 * dt; this.slideX += wx * q; this.slideZ += wz * q; const l = Math.hypot(this.slideX, this.slideZ) || 1; this.slideX /= l; this.slideZ /= l; }
    }
    const down = this.slideT > 0; this.slid = damp(this.slid || 0, down ? 1 : 0, down ? 14 : 9, dt); const wantC = down || ctl && (this.crouchToggle || I.has('ControlLeft'));
    let c = damp(this.crouch, wantC ? 1 : 0, down ? 17 : 13, dt); const nh = (1.78 - c * 0.62) * this.tall; if (c < this.crouch && physics.blockedAt(this.pos.x, this.pos.z, this.pos.y + 0.4, this.radius * .9, nh - 0.4)) c = this.crouch; this.crouch = c; this.height = (1.78 - c * 0.62) * this.tall;
    this.sprinting = !!(ctl && !down && I.has('ShiftLeft') && fz > 0.5 && this.ads < 0.3 && !this.noSprint && !(this.load < 1)); if (this.sprinting) this.crouchToggle = false;
    const sp = (this.sprinting ? 6.3 : 4.1) * (1 - this.crouch * 0.48) * (1 - this.ads * 0.42) * this.moveScale * this.pace * (this.load ?? 1);
    const sn = Math.sin(this.yaw), cs = Math.cos(this.yaw), tx = (fx * cs - fz * sn) * sp, tz = (-fx * sn - fz * cs) * sp;
    const k = this.grounded ? (moving ? 12 : 15) : 2.2; this.vel.x = damp(this.vel.x, tx, k, dt); this.vel.z = damp(this.vel.z, tz, k, dt);
    if (down) { const k = this.slideT / SLIDE, v = this.slideV * (.42 + .58 * k ** .7); this.vel.x = this.slideX * v; this.vel.z = this.slideZ * v; }
    if (this.dodgeT > 0) { const v = 4 + 26 * this.dodgeT; this.vel.x = this.dodgeX * v; this.vel.z = this.dodgeZ * v; }
    if (this.pull && !this.over) { this.vel.x = this.pull.x; this.vel.z = this.pull.z; }
    // A press just before you land still counts, and so does one just after you ran off an edge
    this.jumpT = (this.jumpT || 0) - dt; this.airT = this.grounded ? 0 : (this.airT || 0) + dt; if (this.grounded) this.leftY = this.pos.y; if (ctl && I.hit('Space')) this.jumpT = .14; if (!ctl) this.jumpT = 0;
    if (this.jumpT > 0 && !this.over && !this.rail) {
      if (this.crouchToggle && !down) { if (this.grounded) { this.crouchToggle = false; this.jumpT = 0; } }
      else if (this.vault(fx, fz, !this.grounded)) { } else if (this.grounded || this.airT < .1 && this.vel.y <= 0) { this.jumpT = 0; this.airT = 1; this.crouchToggle = false; this.vel.y = 4.7; this.grounded = false; events.emit('player:jump', {}); }
    } else if (ctl && !this.grounded && !this.over && this.vel.y < 1.2 && fz > .3) this.vault(fx, fz, true); // jumped at it: catch the edge
    if (this.over && (!this.alive || this.rail)) this.over = null;
    if (dt && this.over) {
      const m = this.over; if (run(m, this.pos, dt)) { this.over = null; this.vel.set(m.dx * m.speed, m.over ? -1 : 0, m.dz * m.speed); this.grounded = true; this.leftY = this.pos.y; this.landVel -= .9; events.emit('player:step', { surface: physics.surfaceAt(this.pos.x, this.pos.z, this.pos.y), sprint: true, crouch: false, foot: 0 }); }
      else { this.vel.set(m.dx * m.speed, 0, m.dz * m.speed); this.grounded = false; }
    } else if (dt) {
      if (!this.grounded || this.vel.y > 0) this.vel.y -= 14 * dt; else this.vel.y = -0.5;
      const vy = this.vel.y, was = this.grounded; const r = this.rail ? (this.vel.set(0, 0, 0), { grounded: true }) : physics.moveCylinder(this.pos, this.vel, dt, this.radius, this.height); // rail: something else carries you
      this.grounded = r.grounded; if (!was && r.grounded && vy < -2) { this.landVel -= Math.min(2.4, -vy * 0.28); events.emit('player:land', { speed: -vy, surface: physics.surfaceAt(this.pos.x, this.pos.z, this.pos.y) }); }
    }
    const lift = this.over ? Math.sin(Math.min(1, this.over.t * 1.05) * Math.PI) : 0; this.hoist = damp(this.hoist || 0, lift, this.over ? 22 : 12, dt);
    this.speed = Math.hypot(this.vel.x, this.vel.z); const sf = Math.min(1, this.speed / 4.1);
    if (this.grounded && this.speed > 0.4 && !down) {
      const o = this.stride; this.stride += dt * this.speed / (this.sprinting ? 2.35 : 1.62) * Math.PI; // one step per PI
      if (Math.floor(o / Math.PI) !== Math.floor(this.stride / Math.PI)) events.emit('player:step', { surface: physics.surfaceAt(this.pos.x, this.pos.z, this.pos.y), sprint: this.sprinting, crouch: this.crouch > .5, foot: Math.floor(this.stride / Math.PI) & 1 });
    }
    // springs
    const n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n;
    for (let i = 0; i < n; i++) {
      for (const a of ['x', 'y', 'z']) { this.kickVel[a] += (-this.kick[a] * 260 - this.kickVel[a] * 21) * h; this.kick[a] += this.kickVel[a] * h; }
      this.landVel += (-this.land * 190 - this.landVel * 17) * h; this.land += this.landVel * h;
    }
    if (time.t - (this.lastShot ?? -9) > 0.11) { const f = Math.exp(-7.5 * dt), dx = this.recoil.x * (1 - f), dy = this.recoil.y * (1 - f); this.recoil.x -= dx; this.recoil.y -= dy; this.pitch += dx * 0.12; this.yaw += dy * 0.12; }
    this.trauma = Math.max(0, this.trauma - dt * 1.5); const T = this.trauma * this.trauma * (this.G.settings.shake ?? 1), q = time.t * 31;
    if (this.alive && time.t - this.lastHurt > 4.5 && this.health < this.maxHealth) this.health = Math.min(this.maxHealth, this.health + 34 * dt);
    if (!this.alive) this.deadT = (this.deadT || 0) + dt;
    const dead = this.alive ? 0 : Math.min(1, this.deadT * 1.7), de = Math.max(1 - (1 - dead) ** 3, this.lie || 0);
    this.eye = (1.64 - this.crouch * 0.6 - de * 1.28 - (this.sit || 0) * .44 - this.hoist * .3) * this.tall; const bob = (1 - this.ads * 0.82) * (down ? 0 : sf) * (this.sprinting ? 1.7 : 1) * (this.grounded ? 1 : 0) * (this.G?.settings.bob ?? 1);
    this.bob = damp(this.bob || 0, bob, 9, dt); const st = this.stride;
    this.roll = damp(this.roll, -fx * 0.014 * (1 - this.ads) + this.slid * .055 + this.hoist * .07, 8 + this.hoist * 10, dt);
    this.eyePos.set(this.pos.x, this.pos.y + this.eye + this.land * 0.35 + -Math.abs(Math.cos(st)) * 0.028 * this.bob + 0.014 * this.bob, this.pos.z);
    this.eyePos.x += cs * Math.sin(st) * 0.014 * this.bob; this.eyePos.z += -sn * Math.sin(st) * 0.014 * this.bob;
    camera.position.copy(this.eyePos); camera.rotation.order = 'YXZ';
    camera.rotation.set(THREE.MathUtils.clamp(this.pitch + this.recoil.x, -1.54, 1.54) + this.kick.x + this.land * 0.05 - this.hoist * .05 + T * 0.05 * Math.sin(q * 1.3), this.yaw + this.recoil.y + this.kick.y + T * 0.045 * Math.sin(q * 1.7 + 2), this.roll + this.kick.z + T * 0.05 * Math.sin(q * 1.1 + 4) + Math.sin(st) * 0.0028 * this.bob + de * 0.75);
    const base = this.G.settings.fov * (this.lens || 1), zoom = 1 - this.ads * (1 - 0.78 * this.adsFov); // adsFov<1 = more zoom
    const f = base * zoom + (this.sprinting ? 3.5 : down ? 6 : 0) * (1 - this.ads); this.fov = this.ads > 0.01 ? f : damp(this.fov, f, 9, dt || 1); if (Math.abs(camera.fov - this.fov) > 0.01) { camera.fov = this.fov; camera.updateProjectionMatrix(); }
    camera.updateMatrixWorld(); this.forward.set(0, 0, -1).applyQuaternion(camera.quaternion);
  }
}
