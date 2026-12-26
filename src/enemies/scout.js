// Scout: a lamp that used to walk people home. It cannot hurt you. When it sees you it stops, turns its light on you and fills its ring of eight
// lights in three seconds; when the ring is full, help is coming. Out of sight the ring drains again. A pulse drops it on the floor.
import * as THREE from 'three';
import { Enemy } from './ai.js';
import { damp, wrap } from './pose.js';
import { collide } from './nav.js';
const { clamp, lerp } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Qn = () => new THREE.Quaternion();
export const SCOUT = { hp: 40, call: 3, again: 30, see: 26, high: 3.3, low: 2.35, door: 1.75, cruise: 2.6, chase: 5.2, stand: [9, 15] };
const t1 = V(), t2 = V(), t3 = V(), q1 = Qn(), q2 = Qn(), eu = new THREE.Euler(0, 0, 0, 'YXZ'), Z = V(0, 0, 1), UP = V(0, 1, 0), D = Math.PI / 180;

export class ScoutBody { // stands where the walkers have an animator
  constructor(rig, body) { this.rig = rig; this.body = body; this.P = body.P; this.Q = body.Q; this.S = rig.s; this.eye = V(); this.muzzle = V(); this.I = rig.idx; this.o = rig.names.map(n => rig.at[rig.idx[n]].clone().sub(rig.at[rig.idx.body])); this.vel = V(); this.arms2 = null; this.p = V(); this.tilt = V(); this.dir = V(0, 0, -1); this.reset(V(), 0); }
  reset(at, yaw) { this.yaw = yaw; this.lookYaw = 0; this.spin = R() * 9; this.rpm = 42; this.t = R() * 50; this.tilt.set(0, 0, 0); this.kick = V(); this.vel.set(0, 0, 0); this.ey = yaw; this.ep = -.5; this.p.copy(at); }
  hit(dir, part, k) { this.kick.x += dir.z * 1.2 * k; this.kick.z -= dir.x * 1.2 * k; }
  // i: {pos, vel, yaw, alt, eyeYaw, eyePitch, lit 0..8, power 0..1}
  update(i, dt) {
    const { P, Q, I, S } = this; this.t += dt; this.yaw = i.yaw; const s = Math.sin(i.yaw), c = Math.cos(i.yaw), ax = (i.vel.x - this.vel.x) / dt, az = (i.vel.z - this.vel.z) / dt; this.vel.copy(i.vel); const f = -(i.vel.x * s + i.vel.z * c), r = i.vel.x * c - i.vel.z * s; this.kick.multiplyScalar(Math.exp(-3.4 * dt));
    this.tilt.x = damp(this.tilt.x, clamp(-f * .055 - clamp(-(ax * s + az * c), -9, 9) * .02, -.5, .5) + this.kick.x + (1 - i.power) * .35, 7, dt); this.tilt.z = damp(this.tilt.z, clamp(-r * .055, -.5, .5) + this.kick.z + (1 - i.power) * .25, 7, dt);
    const bob = i.power * (Math.sin(this.t * 2.1) * .05 + Math.sin(this.t * 3.7) * .02); q1.setFromEuler(eu.set(this.tilt.x, i.yaw, this.tilt.z)); t1.set(i.pos.x, i.alt + bob, i.pos.z).divideScalar(S); this.pose(t1, q1, i.power, dt);
    this.ey += wrap(i.eyeYaw - this.ey) * (1 - Math.exp(-9 * dt)); this.ep = damp(this.ep, i.eyePitch, 9, dt); Q[I.eye].setFromEuler(eu.set(this.ep, this.ey, 0)); this.lookYaw = 0; this.dir.set(0, 0, -1).applyQuaternion(Q[I.eye]); this.eye.copy(P[I.eye]).multiplyScalar(S).addScaledVector(this.dir, .1); this.muzzle.copy(this.eye);
    for (let k = 0; k < 8; k++) this.body.gone[I['seg' + k]] = k < i.lit ? 0 : 1; this.plates?.update(dt);
  }
  pose(p, q, power, dt) { const { P, Q, I } = this; for (let k = 0; k < P.length; k++) { P[k].copy(this.o[k]).applyQuaternion(q).add(p); Q[k].copy(q); } this.rpm = damp(this.rpm, power * 42, power > .5 ? 4 : 1.4, dt); this.spin += this.rpm * dt; Q[I.rotor].multiply(q2.setFromAxisAngle(UP, this.spin)); }
}
export class ScoutWreck { // one tumbling body
  constructor(rig, anim) { this.an = anim; this.S = rig.s; this.p = V(); this.v = V(); this.q = Qn(); this.w = V(); this.active = this.asleep = false; }
  anchors(o) { o[0].copy(this.an.P[0]); }
  start(prev, dt, vel, hit) { this.active = true; this.asleep = false; this.t = 0; this.still = 0; this.p.copy(this.an.P[0]).multiplyScalar(this.S); this.q.copy(this.an.Q[0]); this.v.copy(vel).addScaledVector(hit.dir, 2.2 * hit.power); this.v.y = 1.2; this.w.set(rr(-7, 7), rr(-12, 12), rr(-7, 7)); this.bangs = 0; }
  step(dt, ph) {
    if (!this.active || this.asleep) return; this.t += dt; const p = this.p, v = this.v, r = .24; v.y -= 9.8 * dt; const ox = p.x, oz = p.z; p.addScaledVector(v, dt); let fl = .14; t2.set(0, 1, 0).applyQuaternion(this.q); fl += (1 - Math.abs(t2.y)) * .2;
    for (const b of ph.near(p.x, p.z)) { const dx = p.x - b.x, dz = p.z - b.z, lx = Math.abs(dx * b.c - dz * b.s) - b.hx, lz = Math.abs(dx * b.s + dz * b.c) - b.hz, top = b.y + b.hy; if (lx > r || lz > r || p.y < b.y - b.hy || p.y > top + .3) continue; if (p.y > top - .1 && lx < 0 && lz < 0) fl = Math.max(fl, top + .14); else if (p.y < top) { p.x = ox; p.z = oz; v.x *= -.4; v.z *= -.4; } }
    q1.set(this.w.x * dt * .5, this.w.y * dt * .5, this.w.z * dt * .5, 1).normalize(); this.q.premultiply(q1).normalize();
    if (p.y < fl) { p.y = fl; if (v.y < -1) { v.y *= -.36; this.w.multiplyScalar(.6); this.bangs++; this.onBang?.(p); } else v.y = 0; const f = Math.exp(-4 * dt); v.x *= f; v.z *= f; this.w.multiplyScalar(f); t3.set(0, t2.y < -.3 ? -1 : 1, .08).normalize(); q1.setFromUnitVectors(t2, t3); q2.identity().slerp(q1, 1 - Math.exp(-7 * dt)); this.q.premultiply(q2); this.still = v.lengthSq() < .02 ? this.still + dt : 0; if (this.still > .4) this.asleep = true; }
    t1.copy(p).divideScalar(this.S); this.an.pose(t1, this.q, 0, dt); this.an.Q[this.an.I.eye].multiply(q1.setFromAxisAngle(UP, .5)); this.an.plates?.update(dt); if (this.t > 8) this.asleep = true;
  }
}
// the searchlight: a cone of lit rain and a pool where it lands. Same two meshes for the life of the scout
// the cone is a skin; what is seen is the air inside it. So it is brightest through its middle, thins out to nothing at its outline, and does not end in a wall in front of your face
const airy = m => { m.onBeforeCompile = sh => {
  sh.vertexShader = 'attribute vec3 aN; varying vec3 vBN, vBV;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvec3 bs = vec3( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ), length( modelMatrix[ 2 ].xyz ) ); vBN = mat3( modelMatrix ) * ( aN / ( bs * bs ) ); vBV = cameraPosition - ( modelMatrix * vec4( transformed, 1. ) ).xyz;');
  sh.fragmentShader = 'varying vec3 vBN, vBV;\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\nfloat bd = length( vBV ), bf = abs( dot( normalize( vBN + 1e-6 ), vBV / max( bd, .01 ) ) ); diffuseColor.rgb *= bf * bf * ( 3. - 2. * bf ) * 1.45 * smoothstep( .4, 3.2, bd );');
}; m.customProgramCacheKey = () => 'airy'; return m; };
// what lands on a car stays on the car: outside the footprint of the thing it fell on (centre, half size, turn) the patch is not there. uBx.z < 0: no limit
const onBox = m => { const u = m.userData.u = { uBx: { value: new THREE.Vector4(0, 0, -1, -1) }, uBt: { value: new THREE.Vector2(1, 0) } }; m.onBeforeCompile = sh => {
  Object.assign(sh.uniforms, u); sh.vertexShader = 'varying vec3 vPw;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvPw = ( modelMatrix * vec4( transformed, 1. ) ).xyz;');
  sh.fragmentShader = 'varying vec3 vPw; uniform vec4 uBx; uniform vec2 uBt; float bh( vec2 p ) { p = fract( p * vec2( .1031, .1137 ) ); p += dot( p, p.yx + 33.33 ); return fract( ( p.x + p.y ) * p.x ); } float bnz( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f *= f * ( 3. - 2. * f ); return mix( mix( bh( i ), bh( i + vec2( 1, 0 ) ), f.x ), mix( bh( i + vec2( 0, 1 ) ), bh( i + 1. ), f.x ), f.y ); }\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n/* light on a surface, not paint: the grain of what it lies on, finer grain fading out before it shimmers, and seen flat along a wet road most of it is mirrored away */ vec3 bv = cameraPosition - vPw; float bl = length( bv ), bg = abs( dot( bv / max( bl, .01 ), normalize( cross( dFdx( vPw ), dFdy( vPw ) ) + 1e-9 ) ) ); vec2 bp = vPw.xz + vPw.y * vec2( .7, 1.3 ); diffuseColor.rgb *= ( .3 + .8 * smoothstep( 0., .7, bg ) ) * ( .62 + .5 * bnz( bp * 2.3 ) + mix( .26, .52 * bnz( bp * 60. ), smoothstep( 9., 2., bl ) ) );\nif ( uBx.z > 0. ) { vec2 bq = vPw.xz - uBx.xy; bq = abs( vec2( bq.x * uBt.x - bq.y * uBt.y, bq.x * uBt.y + bq.y * uBt.x ) ) - uBx.zw; diffuseColor.rgb *= smoothstep( .06, -.14, bq.x ) * smoothstep( .06, -.14, bq.y ); }');
}; m.customProgramCacheKey = () => 'onbox'; return m; };
let coneG, poolG; const beamMat = () => new THREE.MeshBasicMaterial({ name: 'scout_beam', vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, toneMapped: false });
export class Beam {
  constructor(G) {
    if (!coneG) {
      const n = 28, rings = 7, p = [], an = [], c = [], ix = []; for (let r = 0; r <= rings; r++) for (let i = 0; i < n; i++) { const u = r / rings, a = i / n * Math.PI * 2, k = Math.max(0, 1 - u) ** 1.6 * (r ? 1 : .9); p.push(Math.cos(a) * u, Math.sin(a) * u, -u); an.push(Math.cos(a), Math.sin(a), 1); c.push(k, k, k); if (r < rings) { const q = r * n + i, w = r * n + (i + 1) % n; ix.push(q, w, q + n, w, w + n, q + n); } } coneG = new THREE.BufferGeometry(); coneG.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); coneG.setAttribute('aN', new THREE.Float32BufferAttribute(an, 3)); coneG.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); coneG.setIndex(ix);
      poolG = new THREE.RingGeometry(0, 1, 28, 5); const q = poolG.attributes.position, cc = new Float32Array(q.count * 3); for (let i = 0; i < q.count; i++) { const l = Math.hypot(q.getX(i), q.getY(i)), k = Math.max(0, 1 - l * l) ** 1.5; cc[i * 3] = cc[i * 3 + 1] = cc[i * 3 + 2] = k; } poolG.setAttribute('color', new THREE.BufferAttribute(cc, 3));
    }
    this.G = G; this.mc = airy(beamMat()); this.mp = onBox(beamMat()); this.mt = onBox(beamMat()); this.cone = new THREE.Mesh(coneG, this.mc); this.pool = new THREE.Mesh(poolG, this.mp); this.top = new THREE.Mesh(poolG, this.mt); this.box = null; for (const o of [this.cone, this.pool, this.top]) { o.frustumCulled = false; o.visible = false; o.name = 'enemy_beam'; o.renderOrder = 6; G.scene.add(o); } this.L = 10; this.k = 0; this.n = V(0, 1, 0); this.at = V(); this.tick = 0;
  }
  hide() { this.k = 0; this.cone.visible = this.pool.visible = this.top.visible = false; }
  set(o, d, want, r, g, b, dt, spread = .26) {
    this.k = damp(this.k, want, 8, dt); const on = this.k > .02; this.cone.visible = this.pool.visible = on; if (!on) { this.top.visible = false; return; } if (this.tick++ % 2 === 0) { let L = 22; if (d.y < -.02) L = Math.min(L, -o.y / d.y); const h = this.G.physics.raycast(o, d, L); this.box = null; if (h && h.dist < L) { L = h.dist; this.n.copy(h.normal); const b = h.box; if (this.n.y > .9 && d.y < -.02 && b.hx > 0 && Math.max(b.hx, b.hz) < 3 && b.y + b.hy < o.y - .5) this.box = b; } else this.n.set(0, 1, 0); this.L = L; }
    const L = this.L; this.cone.position.copy(o); q1.setFromUnitVectors(t1.set(0, 0, -1), d); this.cone.quaternion.copy(q1); this.cone.scale.set(L * spread, L * spread, L); const f = this.k * .050 * (this.G.layout.beam ?? 1); this.mc.color.setRGB(r * f, g * f, b * f); this.lay(this.pool, this.mp, o, d, L, r, g, b, spread);
    // on something small: its own patch on top, cut to its shape, and the rest goes on down to the ground around it
    const B = this.box; this.top.visible = !!B; if (!B) return; this.lay(this.top, this.mt, o, d, L, r, g, b, spread); this.mt.userData.u.uBx.value.set(B.x, B.z, B.hx, B.hz); this.mt.userData.u.uBt.value.set(B.c, B.s);
    let G = L; for (let i = 0; i < 2; i++) { const y = this.G.physics.ground0(o.x + d.x * G, o.z + d.z * G); G = Math.min(26, (y - o.y) / d.y); } this.lay(this.pool, this.mp, o, d, Math.max(L, G), r, g, b, spread);
  }
  lay(m, mat, o, d, L, r, g, b, spread) { m.position.copy(o).addScaledVector(d, L - .05).addScaledVector(this.n, .03); m.quaternion.setFromUnitVectors(Z, this.n); const cs = Math.max(.35, Math.abs(d.dot(this.n))), w = L * spread / Math.sqrt(cs); m.scale.set(w, w, 1); const e = this.k * .5 * clamp(9 / L, .35, 1.4) * (this.G.layout.beam ?? 1); /* beam: by day a lamp puts less on the ground */ mat.color.setRGB(r * e, g * e, b * e); }
}
export class Scout extends Enemy {
  constructor(Dir, body, anim, doll) { super(Dir, body, anim, doll); this.kind = this.role0 = 'scout'; this.girth = .3; this.beam = new Beam(this.G); this.top = V(); this.inp = { pos: this.pos, vel: this.vel, yaw: 0, alt: 3, eyeYaw: 0, eyePitch: -.4, lit: 0, power: 1, look: {} }; doll.onBang = p => this.bang(p); }
  kitUp() { this.kind = this.role0 = 'scout'; this.plates.reset(); this.body.heat = 0; }
  init(o) { super.init(o); const I = this.inp; Object.assign(this, { hp: SCOUT.hp, role: 'scout', callT: 0, called: false, wait2: 0, lost: 0, sweepT: 0, sw: R() * 9, wp: null, seeK: 0, sayN: 0, orb: R() < .5 ? 1 : -1, calm: 0 }); this.alt = this.ceil() + .4; I.alt = this.alt; I.power = 1; I.lit = 0; I.yaw = this.yaw; I.eyeYaw = this.yaw; I.eyePitch = -.5; this.aimY = this.alt; this.anim.reset(this.pos, this.yaw); }
  indoor() { const L = this.G.layout.zones; for (const z of L) if (this.pos.x >= z.x0 && this.pos.x <= z.x1 && this.pos.z >= z.z0 && this.pos.z < z.z1) return !!z.indoor; return false; }
  // how high to fly here: under lintels and ceilings, above heads
  ceil() { const p = this.pos; if (this.nav.clearAt(p.x, p.z) < .75) return SCOUT.door; const h = this.indoor() ? SCOUT.low : SCOUT.high; return this.nav.los(p.x, 1.3, p.z, p.x, h + .35, p.z) ? h : SCOUT.door; }
  stun(sec, pos) { super.stun(sec, pos); this.callT = 0; this.fall = 0; }
  damage(amount, i = {}) {
    if (!this.alive) return false; this.lastHit = null; this.hp -= amount; const dir = i.dir || t1.set(0, 0, 1); this.anim.hit(dir, 'body', .5); this.vel.addScaledVector(dir, 2.4); this.vel.y = 0; if (this.hp <= 0) { this.beam.hide(); this.calling = false; super.die({ ...i, part: 'torso' }, dir, amount); return true; } if (!this.alerted) this.alertAt(this.pos.x - dir.x * 14, this.pos.z - dir.z * 14, .2); return false;
  }
  bang(p) { const F = this.G.weapons?.fx; this.G.events.emit('scout:crash', { enemy: this, pos: p }); if (F?.spark) for (let k = 0; k < 9; k++) F.spark(p, t1.set(rr(-3, 3), rr(1, 4), rr(-3, 3)), .5, .004, .02, 12, 5, 1.4); }
  slump(dt) { const I = this.inp, s = this.stunT -= dt; this.age += dt; I.power = 0; this.fall = (this.fall || 0) + 9 * dt; this.alt = Math.max(.28, this.alt - this.fall * dt); if (this.alt <= .28 && this.fall > 1) { this.bang(t2.set(this.pos.x, .2, this.pos.z)); this.fall = 0; } this.vel.multiplyScalar(Math.exp(-3 * dt)); this.move(dt); I.alt = this.aimY = this.alt; I.lit = 0; this.body.glow(R() < .5 ? R() * 4 : .1); this.beam.set(this.anim.eye, this.anim.dir, 0, 1, 1, 1, dt); this.shock(dt); }
  move(dt) { this.pos.x += this.vel.x * dt; this.pos.z += this.vel.z * dt; collide(this.G.physics, this.pos, .42, true); }
  update(dt) {
    this.age += dt; this.stats.t += dt; const D = this.D, I = this.inp, P = D.player, pl = this.G.player, e = this.anim.eye, dx = P.x - this.pos.x, dz = P.z - this.pos.z, d = Math.hypot(dx, dz), ky = Math.atan2(-dx, -dz), sweep = this.mods.sweep || 0, inside = this.indoor(); I.power = 1; if (this.st === 'react' && (this.reactT -= dt) <= 0) this.st = 'open';
    // senses: a wide eye, but it has to look at you
    if ((this.seeT -= dt) <= 0) { this.seeT = .1; const L = this.nav.los(e.x, e.y, e.z, P.x, P.eye - .1, P.z), cone = Math.abs(wrap(ky - this.anim.ey)); this.sees = pl.alive && L && (this.G.hide ? this.G.hide.k(d, this.alerted) : 1) > .2 && d < Math.min(SCOUT.see, D.far1) && (this.callT > 0 || this.called ? true : cone < (this.alerted ? 1.3 : .75)); }
    this.seeK = clamp(this.seeK + (this.sees ? dt / (this.alerted ? .45 : .8) * (pl.crouch > .5 && !this.alerted ? .6 : 1) : -dt * .8), 0, 1.2); if (this.wait2 > 0) this.wait2 -= dt;
    let sp = 0, eyeP = -.5, eyeY = this.yaw, face = this.yaw; this.want.set(0, 0, 0); const calling = this.callT > 0;
    if (this.seeK >= 1 && !calling && this.wait2 <= 0) { this.callT = .001; this.lost = 0; if (!this.alerted) this.alertAt(P.x, P.z, .1, true); this.G.events.emit('scout:spot', { enemy: this, pos: t1.set(this.pos.x, this.alt, this.pos.z).clone(), dur: SCOUT.call }); }
    if (this.callT > 0) { // stop, stare, count
      if (this.sees) { this.lost = 0; this.callT += dt; D.spotted(P.x, P.z); } else { this.lost += dt; if (this.lost > .35) this.callT -= dt * 1.4; if (this.callT <= 0) this.callT = 0; }
      face = eyeY = ky; eyeP = Math.atan2(P.eye - .4 - e.y, Math.max(1, d)); if (this.callT >= SCOUT.call) { this.callT = 0; this.called = true; this.wait2 = SCOUT.again; this.seeK = 0; this.G.events.emit('scout:call', { enemy: this, pos: this.pos.clone() }); }
    } else if (this.called && this.wait2 > 0 && this.sees) { // job done: hang back, keep the light on you
      face = eyeY = ky; eyeP = Math.atan2(P.eye - .4 - e.y, Math.max(1, d)); D.spotted(P.x, P.z); const f = d < SCOUT.stand[0] ? -1 : d > SCOUT.stand[1] ? 1 : 0; this.want.set(-Math.sin(ky) * f - Math.cos(ky) * .6 * this.orb, 0, -Math.cos(ky) * f + Math.sin(ky) * .6 * this.orb); sp = 3; if (!this.nav.ok(this.pos.x + this.want.x, this.pos.z + this.want.z)) this.orb = -this.orb;
    } else { // look for somebody: its round, or room by room
      this.sw += dt; const known = this.alerted && D.known, speed = known && !sweep ? SCOUT.chase : SCOUT.cruise + sweep * .35; if (this.wait > 0) { this.wait -= dt; }
      else { if (!this.goal || (!this.pathOk && !this.req.live)) this.next(known, sweep); if (this.goal) { const done = this.pathOk && this.follow(dt, .5); sp = speed; if (this.pathOk) this.stuckCheck(dt); if (done) { this.goal = null; this.cancelPath(); this.wait = known && !sweep ? .2 : rr(1, 2); } } }
      if (this.want.lengthSq() > .01) face = Math.atan2(-this.want.x, -this.want.z); else face = this.yaw + Math.sin(this.sw * .7) * dt; eyeY = face + Math.sin(this.sw * 1.25) * (sweep || inside ? .95 : .6); eyeP = -.40 + Math.sin(this.sw * .8) * .16; if (this.seeK > .25) { eyeY = ky; eyeP = Math.atan2(P.eye - .5 - e.y, Math.max(1, d)); sp *= .3; }
    }
    // steering, height, collisions
    for (const q of D.list) if (q !== this && q.alive && q.kind === 'scout') { const ax = this.pos.x - q.pos.x, az = this.pos.z - q.pos.z, l = Math.hypot(ax, az); if (l < 3 && l > .01) { this.want.x += ax / l * (3 - l) * .4; this.want.z += az / l * (3 - l) * .4; sp = Math.max(sp, 1.5); } }
    this.vel.x = damp(this.vel.x, this.want.x * sp, 3.2, dt); this.vel.z = damp(this.vel.z, this.want.z * sp, 3.2, dt); this.move(dt); if ((this.altT = (this.altT || 0) - dt) <= 0) { this.altT = .2; this.altW = this.ceil(); } this.alt = damp(this.alt, this.altW, 3, dt); this.fall = 0;
    this.yaw += clamp(wrap(face - this.yaw) * (1 - Math.exp(-6 * dt)), -4 * dt, 4 * dt); I.yaw = this.yaw; I.alt = this.aimY = this.alt; I.eyeYaw = eyeY; I.eyePitch = eyeP; const u = this.callT / SCOUT.call; I.lit = this.called && this.wait2 > SCOUT.again - 2 ? 8 : Math.ceil(u * 8 - .001);
    this.body.glow(calling ? 7 + Math.sin(this.age * 24) * 2 : this.alerted ? 4.5 : 3.2); this.body.heat = this.called && this.wait2 > SCOUT.again - 2 ? (this.age * 8 % 1 < .5 ? 12 : 3) : 7 + 5 * u;
    const near = this.pos.distanceToSquared(pl.pos) < 2500; this.beam.set(e, this.anim.dir, near ? calling ? 1.25 : sweep ? 1 : .55 : 0, 1, calling ? .16 : .62, calling ? .08 : .42, dt, calling ? .17 : .26);
  }
  next(known, sweep) {
    const D = this.D, N = this.nav, P = D.player; if (!known && this.route) { const q = this.route[this.ri]; this.ri = (this.ri + 1) % this.route.length; return this.go(q[0], q[1], SCOUT.cruise); }
    const cx = known ? sweep ? P.x : D.kx : this.home.x, cz = known ? sweep ? P.z : D.kz : this.home.z, r = known ? 5 + sweep * 2 : 7; // a sweep does not know where you are. It knows which rooms to look in
    for (let k = 0; k < 10; k++) { const a = R() * 6.28, l = rr(1.5, r), x = cx + Math.cos(a) * l, z = cz + Math.sin(a) * l; if (N.ok(x, z)) return this.go(x, z, SCOUT.cruise); } this.wait = .5;
  }
}
