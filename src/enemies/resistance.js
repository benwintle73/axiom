// CHAPTER 3: the attack on the Terminus, and how it ends. Loaded only there.
//   goal:'home'    they come for the hall and fight what stands in the way: Sentinels shoot at posts, Hunters go over a barricade or tear at it, everybody is slow beside one
//   tally()        they stop. Every light goes white. Every head goes from person to person, together, one at a time; you are the last. leave(ways): they turn and walk home
//   eyes           rows of lights deep in the tunnels behind them, while the attack lasts. One draw call
// events: count:look{i,n,id,pos} each time the heads move   count:done{}   count:turn{}
import * as THREE from 'three';
import { damp, wrap } from './pose.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), hyp = Math.hypot, t1 = V(), t2 = V(), RED = new THREE.Color(1, .05, .018), WHITE = new THREE.Color(.62, .84, 1);
export const HOME = {
  z: -30.5,                                       // past this line it is in the hall
  gun: { r: 28, k: 1.5 }, bite: { post: 1.2, bar: 2.0, r: 9 },     // how far a Sentinel looks for posts, and what a hit on one is worth
  thick: .5,                                      // how much of a post's shot gets through: posts hold them, you finish them
  tear: .4, slow: 1.5, by: 1.5, wear: 5, reaper: 26,             // share of Hunters that tear instead of leaping; top speed beside a barricade; how near is beside; what each one there costs it a second
  walk: { sentinel: 3.5, hunter: 5.2 }, player: { near: 10, far: 15 },
  count: { stop: 1.5, white: 1.6, first: 1.9, last: 7.4, min: .46, max: 1.05, walk: 1.32 },
};
export function createResistance(G, { dir, nav, pool, list, rm, X }) {
  const E = G.events, K = X.kit, W = K.W, L = G.layout, H = HOME, P = () => G.player, B = () => G.posts, tick0 = X.tick; E.on('weapon:fire', () => { dir.shotAt = G.time.t; });
  const bars = () => B().list, C = dir.count = { on: false, t: 0, k: -1, beat: 0, who: [], leaving: 0, pulse: 0, white: 0, stalker };

  // ------------------------------------------------ the pooled machines
  for (const e of pool) {
    const damage = e.damage, advance = e.advance; if (e.pool === 'stalker') e.turn = e.turnSide;
    e.damage = function (n, i = {}) { if (!C.on) return damage.call(this, i.source === 'post' ? n * H.thick : n, i); if (this.alive && i.dir && this.pool !== 'scout') this.anim.hit?.(i.dir, i.part || 'torso', .35, 1); this.lastHit = { zone: 'armour', kind: 'armour' }; return false; }; // they let it happen
    const stun = e.stun; e.stun = function (...a) { if (!C.on) stun.apply(this, a); };
    if (e.advance) e.advance = function (dt, g) { if (this.beside && this.act !== 'leap') this.vel.clampLength(0, H.slow); advance.call(this, dt, g); };
  }
  // what a post looks like to a machine: somebody to shoot at
  const stand = p => ({ kind: 'post', pad: p, pos: V(p.x, 0, p.z), vel: V(), yaw: 0, aimY: p.kind === 'bar' ? .7 : 1.15, get alive() { return !!p.what && p.hp > 0 && !p.downT; }, damage(n, i) { const by = i.source; B().strike(p, n * (by?.pool === 'hunter' ? (p.what === 'bar' ? H.bite.bar : H.bite.post) : H.gun.k), by); return false; } });
  const marks = new Map(), mark = () => { if (!marks.size && B()) for (const p of B().list) marks.set(p, stand(p)); return marks; }; // the posts are made after the machines
  // the near face of it, so that its own box does not stop the shot
  function face(e, p, out) { const b = p.box; if (!b?.solid) return out.set(p.x, 0, p.z); const dx = e.pos.x - b.x, dz = e.pos.z - b.z, x = clamp(dx, -b.hx, b.hx), z = clamp(dz, -b.hz, b.hz), l = hyp(dx - x, dz - z) || 1; return out.set(b.x + x + (dx - x) / l * .22, 0, b.z + z + (dz - z) / l * .22); }

  function look(e) { // twice a second: what is worth fighting from here
    const p = P().pos, dp = P().alive ? hyp(p.x - e.pos.x, p.z - e.pos.z) : 99, q = e.pool === 'hunter', hall = e.pos.z > H.z, sees = e.sees && P().alive; let b = null, bd = q ? H.bite.r : H.gun.r;
    if (!hall) for (const [pad, m] of mark()) { if (!m.alive) continue; if (pad.what === 'bar' && !(q && e.tear)) continue; const d = hyp(pad.x - e.pos.x, pad.z - e.pos.z) - (m === e.mark ? 3 : 0); if (d > bd) continue; face(e, pad, m.pos); if (!nav.los(e.pos.x, 1.3, e.pos.z, m.pos.x, m.aimY, m.pos.z)) continue; bd = d; b = m; }
    e.mark = b; const cut = q ? H.player.near : H.player.far, mine = e.dmgT > 0 && dp < cut * 1.5; return sees && dp < cut && (!b || mine || dp < bd * .8) || dp < 4 ? 'player' : b ? 'post' : hall ? 'hall' : 'march';
  }
  function spot(e) { e.hx = rr(-12, 12); e.hz = rr(-28.5, -23); const n = nav.near(e.hx, e.hz); if (n >= 0) { e.hx = nav.cx(n % nav.w); e.hz = nav.cz((n / nav.w) | 0); } }
  function vault(e) { // over it, if it can land
    for (const p of bars()) { if (p.what !== 'bar' || !(p.hp > 0)) continue; const b = p.box, thinX = b.hx < b.hz, dx = e.pos.x - b.x, dz = e.pos.z - b.z, n = thinX ? dx : dz, a = thinX ? dz : dx, s = Math.sign(n), out = thinX ? 1 : -1; if (s !== out || Math.abs(n) > 3.6 || Math.abs(n) < 1 || Math.abs(a) > (thinX ? b.hz : b.hx) + .6) continue; const k = clamp(a, -(thinX ? b.hz : b.hx) + .5, (thinX ? b.hz : b.hx) - .5), x = thinX ? b.x - s * 1.7 : b.x + k, z = thinX ? b.z + k : b.z - s * 1.7; if (!nav.ok(x, z)) continue; e.over = { t: 0, x0: e.pos.x, z0: e.pos.z, x1: x, z1: z, dur: .66 }; E.emit('hunter:leap', { enemy: e, pos: e.pos.clone(), dur: 0 }); return true; } return false;
  }
  function flying(e, dt) { const o = e.over, I = e.inp, u = Math.min(1, (o.t += dt) / o.dur); e.age += dt; const vx = (o.x1 - o.x0) / o.dur, vz = (o.z1 - o.z0) / o.dur; e.vel.set(vx, 0, vz); e.pos.set(lerp(o.x0, o.x1, u), 1.45 * 4 * u * (1 - u), lerp(o.z0, o.z1, u)); I.jump = true; I.air = u; I.vy = (1 - 2 * u) * 4; I.low = 0; e.yaw += clamp(wrap(Math.atan2(-vx, -vz) - e.yaw), -9 * dt, 9 * dt); I.yaw = I.look.yaw = e.yaw; e.body.glow(8); if (u >= 1) { e.over = null; e.pos.y = 0; I.jump = false; I.vy = 0; e.vel.multiplyScalar(.3); E.emit('hunter:land', { enemy: e, pos: e.pos.clone() }); e.slowT = .7; } }

  // true: dealt with here
  function home(e, dt) {
    if (e.over) { flying(e, dt); return true; } if (e.enter || e.off || e.turned || e.stunT > 0 || e.lured || e.duel || e.hold || e.take || e.act === 'leap' && e.mode3 === 'player') return false;
    if ((e.lookT -= dt) <= 0) { e.lookT = rr(.4, .6); if (e.act !== 'leap' && e.act !== 'wind') { const m = look(e); if (m !== e.mode3) { if (e.pool === 'sentinel' && m === 'player' && !e.alerted) e.alertAt(P().pos.x, P().pos.z, .2, true); K.free(e); e.st = 'open'; e.thinkT = .2; e.chkT = 0; e.shotOk = false; e.mode3 = m; if (m === 'player') dir.spotted(P().pos.x, P().pos.z); } } }
    if (e.mode3 === 'player') return false; const q = e.pool === 'hunter'; e.age += dt; e.tokT -= dt; e.dmgT = Math.max(0, e.dmgT - dt); e.sense(dt); e.alerted = true;
    if (e.mode3 === 'post' && e.mark) { const m = e.mark; if (!m.alive) { e.lookT = 0; e.mark = null; } else { face(e, m.pad, m.pos); q ? K.hound(e, m, dt, false) : K.engage(e, m, dt, false); if (!q) glow(e, dt); return true; } }
    // on, to the hall; and once there, there
    const d = hyp(e.hx - e.pos.x, e.hz - e.pos.z), on = e.mode3 !== 'hall' || d > 1.2; if (q) {
      if (on && !e.tear && vault(e)) return true; const I = e.inp; e.want.set(0, 0, 0); I.shiver = 0; e.weave += dt; let sp = 0, y = e.yaw; if (on) { K.steer(e, e.hx, e.hz, dt, 5); sp = e.slowT > 0 ? 2 : H.walk.hunter; if (e.want.lengthSq() > .01) y = Math.atan2(-e.want.x, -e.want.z); } else { if ((e.wait -= dt) < 0) { e.wait = rr(2, 4); spot(e); } } I.look.yaw = y + Math.sin(e.age * 1.3) * .5; I.look.pitch = -.05; K.bound(e, y, 8, dt, on ? 0 : .35, 4.5, sp);
    } else { K.calm(e); if (on) { K.steer(e, e.hx, e.hz, dt, 3.5); W.sp = H.walk.sentinel; W.face = e.want.lengthSq() > .01 ? Math.atan2(-e.want.x, -e.want.z) : e.yaw; W.turn = 7; W.high = .5; W.lookY = W.face + Math.sin(e.age * 1.1 + e.id) * .4; } else { e.scan += dt; W.face = e.yawT + Math.sin(e.scan * .5) * .02; W.aim = .4; W.lookY = e.yaw + Math.sin(e.scan * 1.2) * .9; if ((e.wait -= dt) < 0) { e.wait = rr(3, 6); spot(e); } } K.legs(e, dt); glow(e, dt); }
    if (e.slowT > 0) e.slowT -= dt; return true;
  }
  function glow(e, dt) { e.glow = damp(e.glow, e.burst > 0 ? 8 : e.charge > 0 ? lerp(4, 13, e.charge) : 3.6, 18, dt); e.body.glow(e.glow); }
  X.tick = (e, dt) => { if (C.on) { counted(e, dt); return true; } if (e.toHome && B()?.fight && (e.pool === 'sentinel' && e.kind !== 'broken' || e.pool === 'hunter') && home(e, dt)) return true; return tick0(e, dt); };

  // ------------------------------------------------ the count
  function begin(e) { // whatever it was doing, it stops
    if (!e.alive || e.pool === 'stalker') return; e.enter && (e.pos.y = 0); e.enter = e.over = e.duel = e.lured = e.hold = e.take = e.grab = null; e.turned = 0; e.body.hue = null; e.stunT = e.stag = e.down = 0; K.free(e); e.vel.set(0, 0, 0); e.halt?.(); e.line?.hide?.(); e.bolt?.hide(); e.leg = 0; e.out = null; e.wayK = 0; e.lagT = rr(0, .35);
    if (e.pool === 'sentinel' || e.pool === 'reaper') { e.reloadT = -1; for (const a of e.anim.arms2 || []) a.w = 0; } if (e.pool === 'reaper') { e.phase = 'walk'; e.open_ = 0; }
  }
  function tally() {
    if (C.on) return; Object.assign(C, { on: true, t: 0, k: -1, leaving: 0, white: 0, pulse: 0 }); const T = H.count, q = P().pos; C.who = (G.people?.list || []).filter(p => p.kind !== 'scout' && p.state !== 'gone' && p.pos).map(p => ({ id: p.id, pos: p.pos, h: p.kind === 'child' ? 1.05 : p.low > .5 ? .8 : 1.5 })); C.who.sort((a, b) => Math.atan2(a.pos.x - 0, a.pos.z + 60) - Math.atan2(b.pos.x - 0, b.pos.z + 60)); const most = Math.floor((T.last - T.first) / T.min); while (C.who.length > most) C.who.splice(1 + Math.floor(R() * (C.who.length - 1)), 1); C.who.push({ id: 'player', pos: q, h: 1.55 }); C.beat = clamp((T.last - T.first) / (C.who.length - 1), T.min, T.max); for (const e of list) begin(e);
  }
  const at = V(0, 1.4, -26); // where the heads are
  function count(dt) { // the lights beat once with every head
    C.t += dt; C.pulse = Math.max(0, (C.pulse || 0) - dt * 3.2); const T = H.count; C.white = ss(C.t, .5, .5 + T.white); if (C.leaving) { C.leaving += dt; return; } const k = Math.min(C.who.length - 1, Math.floor((C.t - T.first) / C.beat)); if (k > C.k) { C.k = k; C.pulse = 1; const w = C.who[k]; for (const e of list) if (e.anim.lookHold !== undefined) e.anim.lookHold = 0; E.emit('count:look', { i: k, n: C.who.length, id: w.id, pos: w.pos.clone() }); if (k === C.who.length - 1) E.emit('count:done', {}); } if (C.k >= 0) { const w = C.who[C.k]; at.set(w.pos.x, (w.pos.y || 0) + w.h, w.pos.z); }
  }
  const lookFrom = (e, y) => { e.ly = Math.atan2(-(at.x - e.pos.x), -(at.z - e.pos.z)); e.lp = Math.atan2(at.y - y, Math.max(1, hyp(at.x - e.pos.x, at.z - e.pos.z))); };
  // on the way out: to the nearest way, then down it
  function route(e) { if (!e.out) { let b = null, bd = 1e9; for (const k in C.ways) { const w = C.ways[k].p, d = hyp(w[0] - e.pos.x, w[2] - e.pos.z); if (d < bd) { bd = d; b = k; } } const w = C.ways[b].p, j = ((e.id * .618) % 1 - .5) * 2.6; e.out = b === 'stairs' ? [[w[0] + 1, w[2] + j * .6], [44, w[2] + j * .6]] : [[w[0] + j, w[2]], [w[0] + j, -95]]; if (b === 'stairs' ? e.pos.x > w[0] : e.pos.z < w[2]) e.out.shift(); } const o = e.out[0], d = K.steer(e, o[0], o[1], 1 / 60, 1.3); if (d < 1) { if (e.out.length > 1) { e.out.shift(); e.wayT = 0; } else e.quit = true; } }
  function counted(e, dt) {
    if (!e.alive) return; if (e.leg === undefined) begin(e); e.age += dt; e.white = Math.max(e.white || 0, C.white); const go = C.leaving > e.lagT * .5, I = e.inp, settled = C.t > e.lagT; e.pos.y = Math.max(0, e.pos.y - 5 * dt); lookFrom(e, e.pool === 'reaper' ? 3 : e.pool === 'hunter' ? .8 : e.pool === 'scout' ? e.alt : 1.6); const hallY = Math.atan2(-(0 - e.pos.x), -(-26 - e.pos.z)), first = C.k < 0;
    if (e.pool === 'scout') { e.want.set(0, 0, 0); if (go) route(e); const sp = go ? H.count.walk : 0; e.vel.x = damp(e.vel.x, e.want.x * sp, 3, dt); e.vel.z = damp(e.vel.z, e.want.z * sp, 3, dt); e.pos.x += e.vel.x * dt; e.pos.z += e.vel.z * dt; const y = go ? Math.atan2(-e.want.x, -e.want.z) : hallY; e.yaw += clamp(wrap(y - e.yaw), -2 * dt, 2 * dt); I.power = 1; I.lit = 8; I.yaw = e.yaw; I.eyeYaw = go || first ? e.yaw : e.ly; I.eyePitch = go || first ? -.1 : e.lp; I.alt = e.aimY = e.alt; e.body.glow(4); e.body.heat = 4; e.beam.set(e.anim.eye, e.anim.dir, .35, .8, .92, 1, dt, .2); return; }
    if (e.pool === 'hunter') { e.want.set(0, 0, 0); I.shiver = I.rear = I.gripW = 0; I.jump = false; I.vy = 0; I.limp = damp(I.limp || 0, 0, 5, dt); let y = settled ? hallY : e.yaw, sp = 0; if (go) { route(e); sp = H.count.walk; if (e.want.lengthSq() > .01) y = Math.atan2(-e.want.x, -e.want.z); } I.look.yaw = go || first ? y : e.ly; I.look.pitch = go || first ? 0 : e.lp; K.bound(e, y, go ? 1.6 : 2.2, dt, 0, 4 + 10 * C.pulse, sp); return; }
    K.calm(e); W.crouch = 0; W.turn = go ? 1.7 : 1.9; W.face = settled ? hallY : e.yaw; W.lookP = 0; if (go) { route(e); W.sp = H.count.walk; if (e.want.lengthSq() > .01) W.face = Math.atan2(-e.want.x, -e.want.z); } else if (!first) { W.lookY = e.ly; W.lookP = e.lp; } K.legs(e, dt); I.slack = 0; I.high = 0; e.body.glow(damp(e.body.ember, 4 + 12 * C.pulse, 14, dt)); e.body.heat = 1; if (e.pool === 'reaper') { e.open_ = damp(e.open_, 0, 4, dt); e.body.glow(5); }
  }
  // a Stalker stops hiding. It lets itself down, stands up as tall as it is, and lets its arms hang
  function stalker(e, dt) {
    const I = e.inp; e.white = Math.max(e.white || 0, C.white); if (e.up || e.st === 'leap') { if (C.t < .4 + (e.id % 3) * .25) { e.cloak = Math.max(0, e.cloak - dt * 2); e.veil(dt); return; } e.up = false; e.by = I.air ? e.by : e.cy - .5; I.top = false; I.air = true; I.still = false; e.vy = -.5; e.st = 'count'; e.turned = 0; e.body.hue = null; }
    e.st = 'count'; e.stunT = 0; e.want.set(0, 0, 0); const go = C.leaving > 0, hallY = Math.atan2(e.pos.x, 26 + e.pos.z); let face = Math.atan2(-(0 - e.pos.x), -(-26 - e.pos.z)), sp = 0; if (I.air) { e.vy = Math.max(-3.2, e.vy - 9 * dt); e.by += e.vy * dt; if (e.by <= .5) { I.air = false; e.vy = 0; } }
    else { I.stand = I.hang = 1; I.limp = I.wind = I.slam = 0; I.lean = 0; if (go) { route(e); sp = H.count.walk; if (e.want.lengthSq() > .01) face = Math.atan2(-e.want.x, -e.want.z); } } e.vel.x = damp(e.vel.x, e.want.x * sp, 5, dt); e.vel.z = damp(e.vel.z, e.want.z * sp, 5, dt); e.pos.x += e.vel.x * dt; e.pos.z += e.vel.z * dt; e.yaw += clamp(wrap(face - e.yaw), -1.7 * dt, 1.7 * dt); I.yaw = e.yaw; I.still = false; e.frame(dt, I.air ? 1 - Math.exp(-4 * dt) : 1 - Math.exp(-12 * dt)); e.place();
    if (go || C.k < 0) e.lookAt.set(e.pos.x - Math.sin(e.yaw) * 6, 1.7, e.pos.z - Math.cos(e.yaw) * 6); else e.lookAt.copy(at); e.cloak = Math.max(0, e.cloak - dt * 2); e.veil(dt); e.body.glow(5 + 6 * C.pulse);
  }

  // ------------------------------------------------ eyes in the dark behind them
  const spots = [], high = () => { const u = R(); return u < .60 ? rr(1.52, 1.74) : u < .82 ? rr(.70, .92) : rr(2.7, 3.5); }; // on two legs, on four, and some that hang
  for (const x of [-16.5, 6.5]) for (let r = 0; r < 6; r++) for (let i = 0; i < 3; i++) spots.push([x + (i - 1) * 1.15 + (r % 2 ? .45 : -.3) + rr(-.25, .25), high(), -88.6 - r * 1.25 + rr(-.3, .3), r]); for (let r = 0; r < 4; r++) for (let i = 0; i < 3; i++) spots.push([40.2 + r * 1.2 + rr(-.2, .2), high(), -48.5 + (i - 1) * 1.7 + (r % 2 ? .5 : -.35) + rr(-.2, .2), r]);
  const geo = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1)); geo.setAttribute('aE', new THREE.InstancedBufferAttribute(new Float32Array(spots.flat()), 4)); geo.instanceCount = spots.length;
  const eyes = new THREE.Mesh(geo, new THREE.ShaderMaterial({ name: 'enemy_eyes', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 }, uK: { value: 0 }, uC: { value: RED.clone() }, uGo: { value: 0 }, uLook: { value: V() } },
    vertexShader: `attribute vec4 aE; uniform float uT, uK, uGo; uniform vec3 uLook; varying vec2 vU; varying float vK; void main(){ vec3 p = aE.xyz; float d = distance(p, cameraPosition), s = fract(aE.x * 7.31 + aE.z * 3.17); vU = position.xy * 2.; p.y += sin(uT * (.5 + s * .3) + s * 40.) * .015;
      vK = uK * smoothstep(11., 17., d) * (1. - smoothstep(0., 1., uGo - aE.w * .55)) * (.75 + .25 * s) * (step(.012, fract(uT * .09 + s)) ); vec4 m = viewMatrix * vec4(p, 1.); m.xy += position.xy * vec2(.62, .34) * (1. + d * .012); gl_Position = projectionMatrix * m; }`,
    fragmentShader: `uniform vec3 uC; varying vec2 vU; varying float vK; void main(){ vec2 q = abs(vU); float core = smoothstep(.17, .10, abs(q.x - .17)) * smoothstep(.12, .05, q.y), halo = pow(max(0., 1. - length(vU * vec2(1., 1.1))), 3.); gl_FragColor = vec4(uC * vK * (core * 5. + halo * .55), 1.); }` }));
  eyes.frustumCulled = false; eyes.name = 'enemy_eyes'; eyes.renderOrder = 6; G.scene.add(eyes); let eyeK = 0; const eyeU = eyes.material.uniforms;

  return {
    init(e, o) { Object.assign(e, { toHome: o.goal === 'home', mode3: null, mark: null, lookT: 0, over: null, slowT: 0, beside: false, tear: R() < H.tear, white: 0, leg: undefined, out: null, lagT: rr(0, .35) }); if (e.toHome) spot(e); if (C.on) begin(e); },
    update(dt) {
      if (C.on) count(dt); const A = B(); if (A?.fight) { // beside a barricade: slow, and it wears
        for (const e of list) e.beside = false; for (const p of A.list) { if (p.what !== 'bar' || !(p.hp > 0)) continue; const b = p.box; for (const e of list) { if (!e.alive || e.turned || e.stunT > 0 || e.pool === 'stalker' || e.pool === 'scout' || e.over) continue; const d = hyp(Math.max(0, Math.abs(e.pos.x - b.x) - b.hx), Math.max(0, Math.abs(e.pos.z - b.z) - b.hz)); if (d < H.by) { e.beside = e.pool !== 'reaper'; A.strike(p, (e.pool === 'reaper' ? H.reaper : H.wear) * dt, e); } } }
        for (const e of list) if (e.alive && e.pool === 'reaper' && !(e.stunT > 0)) for (const p of A.list) if (p.what && p.what !== 'bar' && p.hp > 0 && hyp(p.x - e.pos.x, p.z - e.pos.z) < 4) A.strike(p, H.reaper * dt, e);
      }
      const want = G.mission?.stage === 4 && (A?.fight || C.on) ? 1 : 0; eyeK = want > eyeK ? Math.min(1, eyeK + dt * .4) : Math.max(0, eyeK - dt); eyes.visible = eyeK > 0; if (eyes.visible) { eyeU.uT.value += dt; eyeU.uK.value = eyeK; eyeU.uGo.value = C.leaving ? C.leaving * .8 : 0; eyeU.uC.value.lerpColors(RED, WHITE, C.on ? C.white : 0).multiplyScalar(1 + (C.on ? C.pulse || 0 : 0)); }
    },
    clear() { C.on = false; C.leaving = 0; C.k = -1; eyeK = 0; eyes.visible = false; for (const e of pool) { e.white = 0; e.beside = false; } },
    api: { strikesPosts: true, tally, leave(ways) { if (!C.on) tally(); C.ways = ways || L.ways; if (!C.leaving) { C.leaving = .001; for (const e of list) { e.wayT = 0; e.goal = null; } E.emit('count:turn', {}); } }, HOME: Object.assign(H, { clock: () => C.t }) },
  };
}
