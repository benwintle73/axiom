// The Reaper: demolition walker, one of it, and it does not stop. It walks at you, swings when you are close, and every few seconds it plants its feet,
// opens the shutters over its lamp and fires one enormous shot down a line you can see. The line follows you, then holds still: step out of it, or put a pillar in it.
// While the shutters are open the core behind them is bare. Plates soak fire until they break off; break both shutters and the core has nowhere to hide.
import * as THREE from 'three';
import { Enemy } from './ai.js';
import { damp, wrap } from './pose.js';
import { B } from './rig.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), t1 = V(), t2 = V(), t3 = V(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), Y = V(0, 1, 0);
export const REAPER = {
  hp: 5000, walk: 1.55, rage: 2.15, girth: .86, plate: { irisL: 330, irisR: 330, padL: 300, padR: 300, cuisL: 260, cuisR: 260, greaveL: 260, greaveR: 260 }, leak: .10, hull: .32, bare: 1, core: 2.0, lamp: 1.25,
  charge: 1.9, lock: .42, cool: 1.2, gap: [3.4, 5.0], range: 40, dmg: 52, blast: 24, blastR: 2.4, wide: .62, stagger: 1.9, need: 520, slam: { reach: 3.5, wind: .85, dmg: 34, gap: 2.4 },
};
// [from bone, to bone, radius from, radius to, zone]. Model space
export const CAPS = [[B.spine, B.chest, .20, .24, 'hull'], [B.chest, B.neck, .29, .24, 'hull'], [B.uarmL, B.uarmL, .19, .19, 'padL'], [B.uarmR, B.uarmR, .19, .19, 'padR'], [B.uarmL, B.farmL, .09, .09, 'arm'], [B.farmL, B.handL, .11, .11, 'arm'], [B.uarmR, B.farmR, .09, .09, 'arm'], [B.farmR, B.handR, .11, .11, 'arm'], [B.hips, B.hips, .17, .17, 'hull'], [B.thighL, B.shinL, .13, .115, 'cuisL'], [B.shinL, B.footL, .115, .13, 'greaveL'], [B.thighR, B.shinR, .13, .115, 'cuisR'], [B.shinR, B.footR, .115, .13, 'greaveR']];
const CORE = V(0, .135, -.24); // from the chest joint
let lineG; // the line it draws before it fires: a flat ribbon that always faces the eye would need its own shader, so it is a thin crossed pair
class AimLine {
  constructor(G) { if (!lineG) { const p = [], c = [], ix = []; for (const [a, b] of [[1, 0], [0, 1]]) { const o = p.length / 3; for (const z of [0, 1]) for (const s of [-1, 0, 1]) { p.push(s * a, s * b, -z); const k = s ? 0 : 1; c.push(k, k, k); } ix.push(o, o + 1, o + 3, o + 1, o + 4, o + 3, o + 1, o + 2, o + 4, o + 2, o + 5, o + 4); } lineG = new THREE.BufferGeometry(); lineG.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); lineG.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); lineG.setIndex(ix); }
    this.m = new THREE.MeshBasicMaterial({ name: 'scout_beam', vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, toneMapped: false }); this.o = new THREE.Mesh(lineG, this.m); this.o.frustumCulled = false; this.o.visible = false; this.o.name = 'enemy_beam'; this.o.renderOrder = 7; G.scene.add(this.o); }
  hide() { this.o.visible = false; }
  set(a, dir, L, w, r, g, b) { const o = this.o; o.visible = true; o.position.copy(a); o.quaternion.setFromUnitVectors(t1.set(0, 0, -1), dir); o.scale.set(w, w, L); this.m.color.setRGB(r, g, b); }
}
export class Reaper extends Enemy {
  constructor(D, body, anim, doll) {
    super(D, body, anim, doll); this.kind = this.role0 = 'reaper'; this.big = true; this.girth = REAPER.girth; this.aimY = 2.95; this.ph = {}; this.line = new AimLine(this.G); this.bolt = new AimLine(this.G); this.core = V(); this.dir = V(0, 0, -1); this.open_ = 0;
    // the shutters slide apart and fold flat against the hull
    for (const [n, s] of [['irisL', -1], ['irisR', 1]]) this.plates.by[n].open = (p, q) => { const k = this.open_; if (k < .001) return; t1.set(s * .135 * k, 0, .035 * k).applyQuaternion(q); p.add(t1); q.multiply(q2.setFromAxisAngle(Y, s * -1.0 * k)); };
  }
  kitUp() { this.kind = this.role0 = 'reaper'; this.screened = this.thrower = false; this.plates.reset(); this.body.gone.fill(0); this.anim.setup({ free: true }); }
  init(o) { super.init(o); Object.assign(this, { hp: REAPER.hp * this.D.soft(), role: 'reaper', phase: 'walk', phT: 0, shotIn: rr(2.6, 3.6), slamCd: 1.5, at_: 'hull', soft: 0, coreHit: 0, stagCd: 0, open_: 0, coreK: 0, flash: 0, locked: false, fired: false, side: 1, pathT: 0 }); for (const k in REAPER.plate) this.ph[k] = REAPER.plate[k]; this.body.heat = 1; this.D.heavyFire = this; this.line.hide(); this.bolt.hide(); }
  halt() { if (this.phase === 'charge') { this.phase = 'cool'; this.phT = 0; this.line.hide(); this.shotIn = rr(2, 3); } } // the Hesitation: it had the shot, and did not take it
  open() { this.st = 'open'; this.goal = null; this.cancelPath(); }
  stepFx(p, v) { if (v < .5) return; this.G.events.emit('enemy:step', { pos: p, enemy: this, speed: v, heavy: true }); const d = p.distanceTo(this.G.player.pos); if (d < 14 && this.G.player.alive) this.G.player.addTrauma(.20 * (1 - d / 14)); }
  bareCore() { return this.open_ > .45 || !(this.plates.has('irisL') || this.plates.has('irisR')); }
  // what a bullet meets on the capsule it hit. p, d in model space / world direction
  zoneAt(z, p, d) {
    if (z === 'hull') { const Q = this.body.Q[B.chest]; t1.copy(p).sub(this.body.P[B.chest]).applyQuaternion(q1.copy(Q).invert()); t2.set(0, 0, -1).applyQuaternion(Q); if (t1.z < -.10 && t2.dot(d) < -.30) { const x = t1.x, y = t1.y - CORE.y, rr_ = Math.hypot(x, y); if (rr_ < .165) z = this.bareCore() ? (rr_ < .135 ? 'core' : 'hull') : x < 0 ? (this.plates.has('irisL') ? 'irisL' : 'core') : (this.plates.has('irisR') ? 'irisR' : 'core'); } }
    this.at_ = z; return z === 'core' ? 'core' : z === 'arm' || /^(cuis|greave)/.test(z) ? 'limb' : 'torso';
  }
  damage(amount, i = {}) {
    if (!this.alive) return false; const H = REAPER, z = i.zone || this.at_, dir = i.dir || t3.set(0, 0, 1).clone(), E = this.G.events; let out, kind = 'armour';
    if (z === 'core') { out = amount * (this.open_ > .45 ? H.core : H.lamp); kind = 'weak'; this.soft = .14; this.coreHit += out; } else if (z in H.plate && this.plates.has(z)) { this.ph[z] -= amount; out = amount * H.leak; this.plates.rattle(z, .8); } else if (z in H.plate) { out = amount * H.bare; kind = 'weak'; } else out = amount * H.hull;
    if (this.stunT > 0) out *= 1.3; this.hp -= out; this.lastHit = { zone: z === 'core' ? 'core' : z in H.plate && this.plates.has(z) ? 'plate' : 'armour', kind }; this.anim.hit(dir, 'torso', clamp(out / 260, .02, .22), 1);
    if (this.hp <= 0) { this.die(i, dir, amount); return true; }
    if (z in H.plate && this.plates.has(z) && this.ph[z] <= 0) { this.plates.tear(z, dir, 1.2); E.emit('reaper:plate', { enemy: this, part: z, pos: (i.point || this.pos).clone() }); if (this.phase !== 'charge') this.stagger(.55); }
    if (this.coreHit > H.need && this.phase === 'charge') { this.coreHit = 0; this.stagger(1); }
    if (!this.alerted) this.alertAt(this.pos.x - dir.x * 18, this.pos.z - dir.z * 18, .3); return false;
  }
  stagger(k) { if (this.stagCd > 0) return; this.stagCd = 5; this.phase = 'reel'; this.phT = 0; this.reelT = REAPER.stagger * k; this.line.hide(); this.shotIn = Math.max(this.shotIn, this.reelT + 1.6); this.G.events.emit('reaper:stagger', { enemy: this, pos: this.pos.clone().setY(2.9), dur: this.reelT }); }
  stun(sec, pos) { super.stun(sec * .5, pos); this.line.hide(); if (this.phase === 'charge') { this.phase = 'walk'; this.shotIn = 2.5; } }
  slump(dt) { this.stunT -= dt; this.phase = 'reel'; this.phT = 0; this.reelT = .35; this.update(dt); this.body.glow(R() < .5 ? R() * 6 : .2); this.shock(dt); }
  die(i, dir, amount) { this.line.hide(); this.bolt.hide(); for (const p of this.plates.list) this.plates.tear(p.name, dir, .8 + R() * .7); super.die({ ...i, force: .35, part: 'torso' }, dir, 15); this.G.events.emit('reaper:down', { enemy: this, pos: this.pos.clone().setY(2.6) }); }

  update(dt) {
    const D = this.D, I = this.inp, P = D.player, H = REAPER, pl = this.G.player, A = this.anim.arms2; this.age += dt; this.stats.t += dt; this.stagCd -= dt; this.slamCd -= dt; this.soft -= dt; this.phT += dt; this.coreHit = Math.max(0, this.coreHit - 60 * dt); this.sense(dt); if (this.st === 'react' && (this.reactT -= dt) <= 0) this.st = 'open';
    const kx = this.sees ? P.x : D.kx, kz = this.sees ? P.z : D.kz, kd = Math.hypot(this.pos.x - kx, this.pos.z - kz), ky = Math.atan2(-(kx - this.pos.x), -(kz - this.pos.z)), rage = this.hp < H.hp * .4; let sp = 0, face = this.yaw, turn = 1.7, crouch = .05, open = 0; this.want.set(0, 0, 0); I.look.yaw = this.alerted ? ky : this.yaw; I.look.pitch = -.1; I.aim = I.high = I.lean = I.slack = 0; I.reload = -1; I.stumble = 0; let w0 = 0, w1 = 0;
    // the muzzle is the lamp
    this.core.copy(CORE).applyQuaternion(this.body.Q[B.chest]).add(this.body.P[B.chest]).multiplyScalar(this.body.s); this.muzzle.copy(this.core); if (this.flash > 0) { this.flash -= dt; const k = this.flash / .22; if (k <= 0) this.bolt.hide(); else this.bolt.set(this.bolt.o.position, this.bdir, this.bL, .05 + .34 * k, 9 * k * k, 2.2 * k * k, .5 * k * k); }
    if (!this.alerted) { this.scan += dt; face = this.home.yaw + Math.sin(this.scan * .3) * .4; }
    else switch (this.phase) {
      case 'charge': { // planted, open, drawing the line
        const T = H.charge * (rage ? .85 : 1), u = clamp(this.phT / T, 0, 1), left = T - this.phT; open = 1; crouch = .22 * ss(u, 0, .3); turn = this.locked ? 0 : 2.2; face = ky; w0 = w1 = ss(u, 0, .25); A[0].p.set(-.62, -.62, .22); A[1].p.set(.62, -.62, .22); this.coreK = u;
        if (!this.locked) { t1.set(kx, this.sees ? P.eye - .45 : 1.1, kz).sub(this.core).normalize(); const y0 = Math.atan2(-t1.x, -t1.z), lim = clamp(wrap(y0 - this.yaw), -.6, .6), h = Math.hypot(t1.x, t1.z); t1.set(-Math.sin(this.yaw + lim) * h, t1.y, -Math.cos(this.yaw + lim) * h).normalize(); if (this.phT < dt * 1.5) this.dir.copy(t1); else this.dir.lerp(t1, 1 - Math.exp(-lerp(4.5, 9, u) * dt)).normalize(); if (left < H.lock) { this.locked = true; this.G.events.emit('reaper:lock', { enemy: this, pos: this.core.clone(), t: left }); } }
        const hit = this.G.physics.raycast(this.core, this.dir, 60), L = hit ? hit.dist : 60, bl = this.locked ? (this.phT * 22 % 1 < .5 ? 5 : 1.2) : .5 + 1.6 * u; this.line.set(this.core, this.dir, L, this.locked ? .05 : .022 + .012 * u, bl, bl * .10, bl * .03); if (this.phT >= T) this.shoot(L, hit); break;
      }
      case 'cool': open = 1 - ss(this.phT, H.cool * .7, H.cool); crouch = .16; face = ky; turn = .8; w0 = w1 = .6 * (1 - ss(this.phT, 0, H.cool)); this.coreK = damp(this.coreK, .25, 2.2, dt); if (this.phT > H.cool) { this.phase = 'walk'; this.phT = 0; } break;
      case 'reel': { const u = this.phT / this.reelT, k = Math.sin(clamp(u, 0, 1) * Math.PI); open = 1; I.stumble = k * .9; crouch = .3 * k; this.coreK = .5 + R() * .5; this.want.set(Math.sin(this.yaw), 0, Math.cos(this.yaw)); sp = u < .4 ? .8 : 0; if (u >= 1) { this.phase = 'walk'; this.phT = 0; } break; }
      case 'slam': { // one arm goes up. It comes down where you were
        const S = H.slam, u = this.phT / S.wind, a = A[this.side > 0 ? 1 : 0], up = ss(u, 0, .7), dn = ss(u, .84, 1); turn = u < .72 ? 2.6 : 0; face = ky; crouch = .05 + dn * .35; a.p.set(this.side * lerp(.45, .1, dn), lerp(lerp(-.6, .72, up), -.78, dn), lerp(lerp(-.1, .12, up), -.66, dn)); if (this.side > 0) w1 = 1; else w0 = 1; this.coreK = damp(this.coreK, .3, 4, dt); if (u > .3 && u < .8 && kd > 1.9) { this.want.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)); sp = 1.8; }
        if (!this.fired && u >= 1) { this.fired = true; const f = Math.abs(wrap(ky - this.yaw)), hp = t2.set(this.pos.x - Math.sin(this.yaw) * 2.1, .1, this.pos.z - Math.cos(this.yaw) * 2.1).clone(); this.G.events.emit('reaper:slam', { enemy: this, pos: hp }); this.anim.hitBody.v.x -= 2.2; if (pl.alive) pl.addTrauma(.6 * (1 - clamp(kd / 12, 0, 1))); this.burstFx(hp, 16, .8); if (pl.alive && kd < S.reach && f < .85 && Math.abs(pl.pos.y) < 1.6) { const h = pl.health; pl.damage(S.dmg * D.soft(), this.pos.clone()); if (pl.health < h) { pl.vel.x -= Math.sin(ky) * 8; pl.vel.z -= Math.cos(ky) * 8; } } } if (this.phT > S.wind + .55) { this.phase = 'walk'; this.phT = 0; this.slamCd = S.gap * (rage ? .75 : 1); this.side = -this.side; } break;
      }
      default: { this.coreK = damp(this.coreK, .22, 3, dt); this.shotIn -= dt * (this.sees ? 1 : .35); face = ky;
        if (this.nav.line(this.pos.x, this.pos.z, kx, kz, true)) { if (kd > 1.6) this.want.set(-Math.sin(ky), 0, -Math.cos(ky)); this.goal = null; this.pathT = 0; } else { if ((this.pathT -= dt) <= 0 && !this.req.live) { this.pathT = .9; this.go(kx, kz, H.walk); } if (this.pathOk) this.follow(dt, .6); if (this.want.lengthSq() > .01) face = this.sees && kd < 12 ? ky : Math.atan2(-this.want.x, -this.want.z); }
        sp = rage ? H.rage : H.walk; if (kd < H.slam.reach * .85 && this.sees && this.slamCd <= 0 && pl.alive && Math.abs(wrap(ky - this.yaw)) < .7) { this.phase = 'slam'; this.phT = 0; this.fired = false; this.G.events.emit('reaper:windup', { enemy: this, pos: this.core.clone(), dur: H.slam.wind }); }
        else if (this.shotIn <= 0 && this.sees && pl.alive && kd > 3.2 && kd < H.range && Math.abs(wrap(ky - this.yaw)) < .5) { this.phase = 'charge'; this.phT = 0; this.locked = false; this.coreHit = 0; this.G.events.emit('reaper:charge', { enemy: this, pos: this.core.clone(), t: H.charge * (rage ? .85 : 1) }); } }
    }
    A[0].w = damp(A[0].w, w0, this.phase === 'slam' ? 22 : 7, dt); A[1].w = damp(A[1].w, w1, this.phase === 'slam' ? 22 : 7, dt); this.open_ = damp(this.open_, open, open > this.open_ ? 9 : 5, dt);
    { const dx = this.pos.x - P.x, dz = this.pos.z - P.z, d = Math.hypot(dx, dz); if (d < 1.5 && d > .01) { this.want.x += dx / d * (1.5 - d) * 2; this.want.z += dz / d * (1.5 - d) * 2; sp = Math.max(sp, 1); } }
    this.vel.x = damp(this.vel.x, this.want.x * sp, 4, dt); this.vel.z = damp(this.vel.z, this.want.z * sp, 4, dt); if (this.vel.lengthSq() < .003) this.vel.set(0, 0, 0); this.advance(dt, H.girth); this.yaw += clamp(wrap(face - this.yaw) * (1 - Math.exp(-4 * dt)), -turn * dt, turn * dt); I.yaw = I.aimYaw = this.yaw; I.aimPitch = 0; I.crouch = crouch;
    this.body.glow(this.phase === 'charge' ? 5 + 8 * this.coreK : rage ? 5.5 + Math.sin(this.age * 7) * 2 : 4); this.body.heat = this.soft > 0 ? 26 : lerp(1.6, 22, this.coreK ** 1.6); this.lampT = (this.lampT || 0) - dt; if (this.phase === 'charge' && this.lampT <= 0) { this.lampT = .05; this.G.lighting.flash?.({ pos: t2.copy(this.core).addScaledVector(this.dir, .5), color: '#ff5a28', intensity: 6 + 26 * this.coreK, dur: .09 }); }
  }
  shoot(L, hit) {
    const H = REAPER, pl = this.G.player, o = this.core, d = this.dir, F = this.G.weapons?.fx; this.phase = 'cool'; this.phT = 0; this.shotIn = rr(...H.gap) / this.D.soft() * (this.hp < H.hp * .4 ? .72 : 1); this.line.hide(); this.bdir ??= V(); this.bdir.copy(d); this.bL = L; this.flash = .22; this.bolt.set(o, d, L, .4, 9, 2.2, .5); this.anim.hitBody.v.x += 3.2; this.anim.hitPos.v.addScaledVector(d, -1.6);
    const end = o.clone().addScaledVector(d, L); this.G.events.emit('reaper:fire', { enemy: this, pos: o.clone(), dir: d.clone(), to: end }); this.G.lighting.flash?.({ pos: end.clone().addScaledVector(d, -.4), color: '#ff8a40', intensity: 90, dur: .16 }); if (hit) this.G.events.emit('impact', { point: end, normal: hit.normal, surface: hit.surface, dir: d.clone(), source: this, power: 3 }); this.burstFx(end.clone().addScaledVector(d, -.15), 40, 1.5);
    const near = pl.pos.distanceTo(this.pos); pl.addTrauma(.75 * (1 - clamp(near / 40, 0, .7))); if (!pl.alive) return; // straight through anyone standing in the line, and a blast where it lands
    const px = pl.pos.x - o.x, py = pl.pos.y + pl.height * .55 - o.y, pz = pl.pos.z - o.z, t = clamp(px * d.x + py * d.y + pz * d.z, 0, L), m = Math.hypot(px - d.x * t, (py - d.y * t) * .7, pz - d.z * t), e = pl.pos.distanceTo(end), hp = pl.health;
    if (m < H.wide) pl.damage(H.dmg * this.D.soft(), this.pos.clone()); else if (e < H.blastR && this.G.physics.clear(t2.copy(end).addScaledVector(d, -.3), t1.copy(pl.pos).setY(pl.pos.y + 1))) pl.damage(this.D.soft() * H.blast * (1 - e / H.blastR * .6), end.clone()); if (pl.health < hp) { pl.vel.x += d.x * 5; pl.vel.z += d.z * 5; }
  }
  burstFx(p, n, k) { const F = this.G.weapons?.fx; if (!F?.spark) return; for (let i = 0; i < n; i++) { const a = R() * 6.28, s = (3 + R() * 8) * k; F.spark(p, t1.set(Math.cos(a) * s, R() * 6 * k, Math.sin(a) * s), .3 + R() * .5, .006, .03, 14, 5, 1); } for (let i = 0; i < n * .4; i++) F.puff(p, t1.set((R() - .5) * 5 * k, R() * 2.6 * k, (R() - .5) * 5 * k), .9 + R(), .3, 1.7 * k, .16, .15, .14, .5); }
}
