// Chapter 7: one machine, the same one all the way. It cannot be killed here: hurt, it falls, shows itself, is gone, and stays away for a while.
//   mode 'off'    nowhere
//        'trail'  out in the snow it walks in your footprints, one step late, and what it leaves in them is longer than a boot
//        'vault'  under the ceiling of the archive: stalker.js as it is
//        'hunt'   down the hill behind you, on all fours, hardly hidden any more. It waits for nothing except that you slow down
//        'guest'  a part played by the clock: a board in the ceiling, the wall, the floor, a chair (see GUEST), and later the way out
// events: signal:hurt{n,pos} (n: how often)   signal:gone{}   signal:near{d} (trail: it has caught up)   signal:sit{}   signal:out{}
import * as THREE from 'three';
import { damp, wrap } from './pose.js'; import { BOOT, LONG, BRUSH, FALL, DRAG } from '../level/signal/prints.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, hyp = Math.hypot, R = Math.random, rr = (a, b) => a + (b - a) * R(), t1 = V(), t2 = V(), t3 = V(), q1 = new THREE.Quaternion(), m4 = new THREE.Matrix4(), UP = V(0, 1, 0);
export const ONE = { lag: 15, close: 8, back: 34, away: [16, 24], angry: [9, 13], run: 7.1, stay: 5.6, strike: 2.5 };
export const SEAT = { x: 0, z: -36.30 }, WALL = -34.12;
export function createSignal(G, { dir, list, pool }) {
  const E = G.events, L = G.layout, e = pool.find(q => q.pool === 'stalker'), floor = (x, z) => L.land.at(x, z), way = []; // way: every step you took out here
  let mode = 'off', at = 0, k = 1, hurtN = 0, quiet = 0, lagW = ONE.lag, stepT = 0, still = 0, seen = 0, flee = null, G0 = null, side = 1; const pose = V(), from = V(), look = V(), GR = [V(), V()];
  const snow = (x, z) => x < 90 && G.physics.surfaceAt(x, z, floor(x, z)) === 'snow', live = () => e.alive && list.includes(e);
  E.on('weapon:fire', () => { dir.shotAt = G.time.t; });
  // ---- your own feet
  let foot = 1; E.on('player:step', s => { const P = G.player; if (P.pos.x > 90) return; foot = -foot; const v = P.vel, m = hyp(v.x, v.z), y = m > .5 ? Math.atan2(-v.x, -v.z) : P.yaw, back = Math.abs(wrap(y - P.yaw)) > 1.9, w = back ? y + Math.PI : Math.abs(wrap(y - P.yaw)) > .9 ? P.yaw : y + clamp(wrap(P.yaw - y), -.5, .5) * .4, x = P.pos.x + Math.cos(P.yaw) * foot * .11, z = P.pos.z - Math.sin(P.yaw) * foot * .11, on = snow(x, z);
    if (on) G.prints.add(BOOT, x, z, w + foot * -.09, { side: foot, dep: s.crouch ? .75 : s.sprint ? 1.12 : 1, l: s.sprint ? 1.06 : 1 }); way.push({ x, z, yaw: y, side: foot, on }); if (way.length > 1400) { way.splice(0, 200); at = Math.max(0, at - 200); } });
  E.on('player:land', q => { const P = G.player; if (!snow(P.pos.x, P.pos.z)) return; for (const s of [-1, 1]) G.prints.add(BOOT, P.pos.x + Math.cos(P.yaw) * s * .12, P.pos.z - Math.sin(P.yaw) * s * .12, P.yaw - s * .1, { side: s, dep: 1.25 }); });

  // ---- it never dies here
  if (e) { e.turn = null; const damage = e.damage, stun = e.stun;
    e.damage = function (n, i = {}) { if (!this.alive || mode === 'off' || mode === 'guest') return false; if (flee) return false; if (mode === 'trail') { hurt(); return false; } if (this.hp - n * (this.stunT > 0 ? 1.4 : 1) > 0) return damage.call(this, n, i); this.anim.hit(i.dir || V(0, 0, 1), i.part || 'torso', 1.4); if (i.dir) for (const q of ['back', 'hip']) if (R() < .5) this.plates.tear(q, i.dir, rr(.5, 1)); hurt(); return false; };
    e.stun = function (s, p) { if (mode === 'off' || mode === 'guest' || flee) return; if (mode === 'trail') return hurt(); stun.call(this, s, p); }; e.turnSide = () => { }; }
  function hurt() { hurtN++; E.emit('signal:hurt', { n: hurtN, pos: e.pos.clone(), mode }); if (mode === 'vault' && e.up) e.let(true); flee = { t: 0, d: null, y: e.pos.y }; e.stunT = 0; e.inp.wind = e.inp.slam = 0; }
  // on its side, then up, then away from you, thinning out as it runs
  function fleeing(dt) {
    const I = e.inp, P = G.player.pos, F = flee; F.t += dt; I.top = false; I.still = false; I.wind = I.slam = I.sit = 0; if (I.air) { e.vy -= 21 * dt; e.by += e.vy * dt; if (e.by <= e.gy + .3) { I.air = false; F.t = 0; E.emit('enemy:land', { enemy: e, how: 'fall', pos: e.pos.clone(), wet: false }); e.thud(V(e.pos.x, e.gy + .05, e.pos.z), 1.4); } I.limp = .8; I.stand = 0; e.up = false; e.vel.multiplyScalar(1 - 2 * dt); return body(dt, 0, e.yaw + dt * 2, 9); }
    if (F.t < 1.15) { if (!F.m) { F.m = 1; if (snow(e.pos.x, e.pos.z)) G.prints.add(FALL, e.pos.x, e.pos.z, e.yaw, {}); } I.stand = 0; I.limp = 1 - ss((F.t - .6) / .5); e.vel.set(0, 0, 0); e.shock?.(dt); return body(dt, 0, e.yaw + Math.sin(F.t * 30) * .04, 6); }
    if (!F.d) { const a0 = Math.atan2(e.pos.x - P.x, e.pos.z - P.z); let b = -99, y = a0; for (let i = 0; i < 9; i++) { const a = a0 + (i - 4) * .5, c = G.physics.raycast(V(e.pos.x, e.gy + .8, e.pos.z), V(Math.sin(a), 0, Math.cos(a)), 14), s = (c ? c.dist : 14) - Math.abs(i - 4) * 1.4; if (s > b) { b = s; y = a; } } F.d = [Math.sin(y), Math.cos(y)]; }
    I.limp = 0; I.stand = 0; I.low = .3; const v = 8.6; e.vel.x = damp(e.vel.x, F.d[0] * v, 6, dt); e.vel.z = damp(e.vel.z, F.d[1] * v, 6, dt); body(dt, ss((F.t - 1.5) / 1.0), Math.atan2(-e.vel.x, -e.vel.z), 9); if (F.t > 3.1) { flee = null; quiet = rr(...(hurtN > 2 ? ONE.away : ONE.angry)) * (mode === 'hunt' ? .25 : 1); e.hp = 120; hide(); E.emit('signal:gone', {}); if (mode === 'trail') { at = Math.max(0, way.length - 60); lagW = ONE.back; } if (mode === 'vault') far(); }
  }
  // back to the ceiling, somewhere you are not
  function far() { const P = G.player.pos, z = P.z > -10 ? -26 : 8, x = P.x > 120 ? 108 : 132, n = e.nav.near(x, z), p = n >= 0 ? [e.nav.cx(n % e.nav.w), e.nav.cz((n / e.nav.w) | 0)] : [x, z]; roof(p[0], p[1]); }
  function roof(x, z) { e.pos.set(x, 0, z); e.up = true; e.cy = e.ceil(x, z); e.nrm.set(0, -1, 0); Object.assign(e.inp, { top: true, air: false, stand: 0, wind: 0, slam: 0, limp: 0, low: 1, still: true, last: false, sit: 0, gripK: 0, arms: null }); e.go2('hang'); e.frame(0, 1); e.place(); e.anim.reset(e.inp.pos, e.yaw); }
  function hide() { e.cloak = 1; e.vel.set(0, 0, 0); e.veil(0); e.body.glow(0); }
  // the part every mode shares: where the body goes and what is seen of it
  function body(dt, cloak, yaw, turn, o = {}) {
    const I = e.inp; if (!o.free) { e.pos.x += e.vel.x * dt; e.pos.z += e.vel.z * dt; } const m = turn * dt; e.yaw += clamp(wrap(yaw - e.yaw), -m, m); I.yaw = e.yaw; if (!o.frame) { e.nrm.copy(UP); e.frame(dt, 1 - Math.exp(-12 * dt)); } e.place(); const P = G.player; e.lookAt.set(P.pos.x, P.pos.y + 1.5, P.pos.z); if (o.look) e.lookAt.copy(o.look); e.cloak += clamp(cloak - e.cloak, -dt * 3, dt * 2); e.veil(dt); if (o.glow !== undefined) e.body.glow(o.glow); else e.body.glow(e.cloak < .5 ? (flee && flee.t < 1.2 ? R() * 5 : 4) * (1 - e.cloak) : 0); return true; }

  // ---- in your footsteps
  let turnA = 0; function trail(dt) {
    const P = G.player, I = e.inp; if (!way.length) return body(dt, 1, e.yaw, 4); const n = way.length - 1, dist = (n - at) * .82, dx = e.pos.x - P.pos.x, dz = e.pos.z - P.pos.z, d = hyp(dx, dz), a = (-Math.sin(P.yaw) * dx - Math.cos(P.yaw) * dz) / (d || 1), watched = a > .35 && d < 60; seen = watched ? seen + dt : 0; quiet = Math.max(0, quiet - dt); if (d < ONE.close + 1 && !watched && turnA < G.time.t) { turnA = G.time.t + 14; E.emit('signal:near', { d, pos: e.pos.clone() }); }
    lagW = Math.max(ONE.close, lagW - dt * (watched ? 0 : .10)); const go = P.speed > .5; still = go ? 0 : still + dt; stepT -= dt; const want = dist > lagW, last = !go && still < .7 && still > .3 && !trail.did; if (go) trail.did = false;
    if (quiet <= 0 && stepT <= 0 && at < n - 4 && !watched && (go && want || last)) { if (last) trail.did = true; const far2 = dist > lagW + 9, jump = far2 ? 3 : 1; at = Math.min(n - 4, at + jump); const w = way[at]; stepT = far2 ? .2 : P.sprinting ? .28 : .36; I.step = { x: w.x, z: w.z };
      if (w.on) G.prints.add(LONG, w.x - Math.sin(w.yaw) * -.03, w.z - Math.cos(w.yaw) * -.03, w.yaw + w.side * -.05, { side: w.side, dep: 1.05 }); E.emit('stalker:step', { enemy: e, pos: V(w.x, floor(w.x, w.z), w.z), last, snow: w.on, d }); }
    const w = way[at], lx = w.x - Math.cos(w.yaw) * w.side * .11, lz = w.z + Math.sin(w.yaw) * w.side * .11; e.vel.set((lx - e.pos.x) * 4, 0, (lz - e.pos.z) * 4).clampLength(0, 7); I.top = I.air = false; I.stand = 1; I.low = 0; I.still = false; I.limp = 0; I.lean = .1; return body(dt, 1, w.yaw, 4);
  }

  // ---- down the hill
  function hunt(dt) {
    const S = e.st, I = e.inp, P = G.player; if (S === 'rise' || S === 'hit' || S === 'reel' || S === 'stun') { e.cloakMin = 0; return false; }
    if (S !== 'run') { e.go2('run'); side = -side; k = 1; if (S === 'slip') e.restT = 1.6; } e.age += dt; e.t += dt; quiet = Math.max(0, quiet - dt); e.restT = Math.max(0, (e.restT || 0) - dt); e.up = false; I.top = I.air = false; I.stand = 0; I.low = .2; I.limp = I.wind = I.slam = 0; I.still = false; I.lean = 0; I.sit = 0;
    const dx = P.pos.x - e.pos.x, dz = P.pos.z - e.pos.z, d = hyp(dx, dz), run = P.speed > 4.6, keep = e.restT > 0 ? 7 : run ? ONE.stay : 1.2, sp = quiet > 0 ? 0 : clamp((d - keep) * 1.6 + (run ? P.speed : 2), 0, d > 16 ? 9.4 : ONE.run); e.want.set(0, 0, 0); e.steer(P.pos.x, P.pos.z, dt); if (e.want.lengthSq() > 1) e.want.normalize(); const c = Math.sin(e.age * 1.3) * .28 * clamp((d - 3) / 6, 0, 1), wx = e.want.x + e.want.z * c, wz = e.want.z - e.want.x * c;
    e.vel.x = damp(e.vel.x, wx * sp, 6, dt); e.vel.z = damp(e.vel.z, wz * sp, 6, dt); const ox = e.pos.x, oz = e.pos.z; body(dt, quiet > 0 ? 1 : d < 9 ? .28 : .5, Math.atan2(-dx, -dz), 7); e.collide(); if (snow(e.pos.x, e.pos.z)) { e.stepN = (e.stepN || 0) + hyp(e.pos.x - ox, e.pos.z - oz); if (e.stepN > .95) { e.stepN = 0; foot2 = -foot2; const y = e.yaw; G.prints.add(LONG, e.pos.x + Math.cos(y) * foot2 * .22, e.pos.z - Math.sin(y) * foot2 * .22, y, { side: foot2, dep: 1.2 }); E.emit('stalker:step', { enemy: e, pos: e.pos.clone(), run: true, d }); } }
    if (d < ONE.strike && e.restT <= 0 && quiet <= 0 && P.alive && !P.frozen && !(P.safeT > G.time.t)) { e.go2('rise'); e.flick = 1; E.emit('stalker:show', { enemy: e }); } return true;
  } let foot2 = 1;

  // ---- company. A list of moments: [until, function(u 0..1, dt)]. The way in ends seated, the way out ends in the field
  const cx = 1.62, seat = V(SEAT.x, 0, SEAT.z);
  const frameTo = (up, fwd, j) => { t2.copy(fwd).addScaledVector(up, -fwd.dot(up)).normalize(); t3.crossVectors(t2, up); q1.setFromRotationMatrix(m4.makeBasis(t3, up, t2.clone().negate())); e.fr.slerp(q1, j); };
  const C = L.ceil(0, -36), guest = {
    // flat against the ceiling where a board was; it lets go of being a board
    board(g, dt) { const I = e.inp, u = ss(g.t / 2.6); I.top = true; I.air = false; I.low = 1 - .7 * u; I.still = g.t < 1.2; e.vel.set(0, 0, 0); if (g.t > 1.3) { const w = ss((g.t - 1.3) / 2.6); const x = cx * w, z = -35.0 + .42 * Math.sin(w * Math.PI) * -1; e.vel.set((x - e.pos.x) / Math.max(dt, .004), 0, (z - e.pos.z) / Math.max(dt, .004)).clampLength(0, 1.6); } e.pos.x += e.vel.x * dt; e.pos.z += e.vel.z * dt; e.cy = C; e.nrm.set(0, -1, 0); g.yaw = g.t < 1.3 ? Math.PI / 2 : -Math.PI / 2 - .5 * ss((g.t - 2.6) / 1.2) * 2; if (g.t > 4.2) next('wall'); return { yaw: g.yaw, turn: 1.7 }; },
    // down the wall, head first, a hand at a time
    wall(g, dt) { const I = e.inp, w = ss(g.t / 1.1); if (g.t - dt <= 0) { g.y0 = C - .5; g.z0 = e.pos.z; } I.top = false; I.air = g.t < .75; I.wall = g.t < .75 ? undefined : WALL; const down = ss((g.t - .6) / 3.4), y = g.y0 + (.98 - g.y0) * down; e.vel.set(0, 0, 0); e.pos.x = damp(e.pos.x, cx, 3, dt); frameTo(V(0, -Math.cos(w * Math.PI / 2), -Math.sin(w * Math.PI / 2)), V(0, -Math.sin(w * Math.PI / 2), Math.cos(w * Math.PI / 2) * .99 + .01), 1 - Math.exp(-7 * dt)); g.by = y; g.z = g.z0 + (WALL - (I.air ? .5 : 0) - g.z0) * (I.air ? w : 1); e.pos.z = g.z; I.still = false; I.low = .5; if (g.t > 4.1) next('floor'); return { frame: 1, wallY: y }; },
    // off the wall, and up on two feet, stooping, because of the ceiling
    floor(g, dt) { const I = e.inp; I.wall = undefined; I.air = g.t < .55; I.top = false; const w = ss(g.t / .9); g.by = .98 + (.5 - .98) * ss(g.t / .5); I.low = 0; I.stand = g.t > .7 ? 1 : 0; I.lean = .30; I.arms = ARM.hang; e.pos.z = damp(e.pos.z, -35.0, 4, dt); if (g.t < .9) { frameTo(V(0, Math.sin(w * Math.PI / 2), -Math.cos(w * Math.PI / 2)), V(0, -Math.cos(w * Math.PI / 2), -Math.sin(w * Math.PI / 2)), 1 - Math.exp(-9 * dt)); e.yaw = 0; } if (g.t > 3.4) next('chair'); return { frame: g.t < .9, yaw: .55, turn: 1.2, by: g.by, look: g.t > 2 ? SEATLOOK : null }; },
    // it looks at the chair. It pulls it out
    chair(g, dt) { const I = e.inp; I.stand = 1; I.lean = .30; I.arms = g.t > 1.4 ? null : ARM.hang; const A = G.level.art.A, pull = ss((g.t - 1.6) / 1.2); A.chair.position.z = g.cz = -36.72 + .42 * pull; I.gripK = g.t > .8 && g.t < 3.0 ? 1 : 0; GR[0].set(-.16, .93, A.chair.position.z + .2); GR[1].set(.16, .93, A.chair.position.z + .2); I.grip = GR; go(.12, -35.45 + .0, .7, dt); if (g.t > 3.4) next('sit'); return { yaw: 0, turn: 1.4, look: SEATLOOK }; },
    sit(g, dt) { const I = e.inp, u = ss((g.t - .9) / 1.7); I.stand = 1; I.sit = u > .02 ? 1 : 0; I.lean = .30 - .06 * u; if (g.t < .9) go(.62, -36.0, .9, dt); else { e.vel.set((seat.x - e.pos.x) * 2.2, 0, (seat.z - e.pos.z) * 2.2); } I.arms = u > .3 ? null : ARM.hang; I.gripK = g.t > 2.4 ? 1 : 0; const c = G.time.t * 1.9, m = MUG; GR[0].set(-.30, .80, -37.06); GR[1].set(m.x + Math.cos(c) * .038 * api.ring, .885 + (api.ring ? 0 : -.05), m.z + Math.sin(c) * .038 * api.ring); if (!api.ring) GR[1].set(.26, .80, -37.02); I.grip = GR; I.tilt = api.tilt; if (api.sniff) { I.lean = .62; } if (g.t > 3 && !g.said) { g.said = 1; E.emit('signal:sit', {}); } return { yaw: 0, turn: 1.6, look: api.sniff ? MUG : null, glow: api.glow }; },
    // up, and out along the passage, with its arms held out like somebody in another person's shoes
    up(g, dt) { const I = e.inp; I.sit = 0; I.stand = 1; I.lean = .3; I.gripK = 0; I.arms = ARM.hang; I.tilt = 0; if (g.t > .8) go(.62, -35.7, .8, dt); else e.vel.set(0, 0, 0); if (g.t > 2.6) next('out'); return { yaw: g.t > 1.2 ? Math.PI : 0, turn: 1.9, look: g.t > 1.2 ? null : undefined }; },
    out(g, dt) { const I = e.inp, W = api.path, w = W[g.i || 0]; I.stand = 1; I.sit = 0; I.gripK = 0; const open = e.pos.z > -3.6; I.lean = open ? .04 : .26; I.arms = open ? ARM.out : ARM.hang; if (!w) { e.vel.multiplyScalar(1 - 5 * dt); if (!g.end) { g.end = 1; E.emit('signal:out', {}); } return { yaw: e.yaw, turn: 1 }; } const d = hyp(w[0] - e.pos.x, w[1] - e.pos.z), v = w[2] || 1.05; if (g.hold > 0) { g.hold -= dt; e.vel.multiplyScalar(1 - 8 * dt); w[3] === 'slipper' && stoop(g, I); if (g.hold <= 0) g.i++; return { yaw: g.hy ?? e.yaw, turn: 1.6, look: g.hold > 0 ? SLIP : null }; } if (d < .3) { if (w[3]) { g.hold = 4.4; g.hy = Math.atan2(-(SLIP.x - e.pos.x), -(SLIP.z - e.pos.z)); E.emit('signal:slipper', {}); } else g.i = (g.i || 0) + 1; return { yaw: e.yaw, turn: 1 }; } go(w[0], w[1], v, dt); steps(dt); return { yaw: Math.atan2(-(w[0] - e.pos.x), -(w[1] - e.pos.z)), turn: 2.2, look: t3.set(w[0], floor(w[0], w[1]) + 1.2, w[1]).clone() }; },
  };
  const ARM = { hang: V(.17, -1.30, -.12), out: V(1.02, -.42, -.06) }, MUG = V(.30, .84, -37.12), SEATLOOK = V(0, .7, -36.5), SLIP = V(.62, .05, -2.5);
  function stoop(g, I) { const u = Math.sin(Math.PI * clamp((4.4 - g.hold) / 4.4, 0, 1)), s = G.level.art.A.slipper, h = 4.4 - g.hold; I.lean = .04 + .85 * ss(u * 1.3); I.gripK = h > .7 && h < 3.5 ? 1 : 0; const k2 = ss((h - 1.9) / 1.2), lift = Math.sin(Math.PI * k2) * .12; if (h > 1.9) { s.position.set(.62 + .02 * k2, .016 + lift + .10 * k2, -2.5 - 1.16 * k2); s.rotation.set(-1.32 * k2, 2.2 + (Math.PI - 2.2) * k2, 0); } GR[1].set(s.position.x + .05, s.position.y + .10, s.position.z); GR[0].set(e.pos.x - .4, .5, e.pos.z - .3); I.grip = GR; }
  let sn = 0; function steps(dt) { if (e.pos.z < -3.4) return; sn += hyp(e.vel.x, e.vel.z) * dt; if (sn > .62) { sn = 0; foot2 = -foot2; if (snow(e.pos.x, e.pos.z)) G.prints.add(LONG, e.pos.x + Math.cos(e.yaw) * foot2 * .15, e.pos.z - Math.sin(e.yaw) * foot2 * .15, e.yaw, { side: foot2 }); E.emit('stalker:step', { enemy: e, pos: e.pos.clone(), guest: true }); } else return; }
  function go(x, z, v, dt) { const dx = x - e.pos.x, dz = z - e.pos.z, d = hyp(dx, dz), s = Math.min(v, d * 2.4); e.vel.x = damp(e.vel.x, d > .02 ? dx / d * s : 0, 5, dt); e.vel.z = damp(e.vel.z, d > .02 ? dz / d * s : 0, 5, dt); return d; }
  function next(n) { G0 = { n, t: 0 }; E.emit('signal:guest', { n }); }
  function company(dt) {
    e.age += dt; if (!G0) return body(dt, 1, e.yaw, 1); const g = G0; g.t += dt; const n = g.n, r = guest[n](g, dt), I = e.inp; if (n === 'wall' || I.air) { e.by = r.wallY ?? r.by ?? e.pos.y; } if (n === 'board') { body(dt, 0, r.yaw, r.turn, { free: 1, glow: api.glow, frame: 1 }); e.frame(dt, 1 - Math.exp(-9 * dt)); return true; }
    if (n === 'wall') { I.yaw = e.yaw; I.pos.set(e.pos.x, 0, e.pos.z); I.y = r.wallY; e.pos.y = r.wallY - .4; e.cloak = 0; e.veil(dt); e.body.glow(api.glow); e.lookAt.set(G.player.pos.x, 1.3, G.player.pos.z); return true; }
    return body(dt, 0, r.yaw ?? e.yaw, r.turn || 2, { free: n === 'wall', frame: r.frame, look: r.look, glow: api.glow });
  }

  const api = { e, way, ring: 0, tilt: 0, sniff: 0, glow: 1.3, path: [], get mode() { return mode; }, get hurt() { return hurtN; }, set hurt(v) { hurtN = v; }, get lag() { return (way.length - 1 - at) * .82; }, get state() { return G0?.n; }, get fleeing() { return !!flee; },
    set(m, o = {}) {
      mode = m; flee = null; quiet = o.wait || 0; e.body.hue = null; if (m === 'off') { if (live()) G.enemies.drop?.(e); return; } if (!live()) G.enemies.spawn({ kind: 'stalker', pos: o.pos || [0, 0, 0], yaw: o.yaw || 0, squad: 'one', mode: 'guard' }); Object.assign(e.inp, { sit: 0, gripK: 0, arms: null, wall: undefined, limp: 0 }); e.hp = 120; e.alerted = true;
      if (m === 'trail') { at = Math.max(0, way.length - Math.round((o.lag || 26) / .82)); lagW = o.lag || ONE.lag + 6; e.up = false; e.inp.top = false; hide(); if (way[at]) e.pos.set(way[at].x, 0, way[at].z); }
      if (m === 'vault') { roof(...(o.at || [132, -4])); hide(); e.nerve = o.nerve ?? 5; }
      if (m === 'hunt') { e.up = false; Object.assign(e.inp, { top: false, air: false }); e.pos.set(o.pos[0], 0, o.pos[2]); e.yaw = o.yaw || 0; e.go2('run'); e.nrm.copy(UP); e.frame(0, 1); e.place(); e.anim.reset(e.inp.pos, e.yaw); hide(); }
      if (m === 'guest') { if (o.at === 'seat') { Object.assign(e.inp, { top: false, air: false, stand: 1, sit: 1 }); e.up = false; e.pos.set(seat.x, 0, seat.z); e.yaw = 0; e.nrm.copy(UP); e.frame(0, 1); e.place(); e.anim.reset(e.inp.pos, 0); e.anim.stand = 1; e.anim.sit = 1; e.cloak = 0; G0 = { n: 'sit', t: 2.7 }; } else { roof(0, -35.0); e.yaw = Math.PI / 2; hide(); G0 = null; } }
    },
    guest(n) { if (n === 'board') { e.cloak = .9; } next(n); }, clearWay() { way.length = 0; at = 0; },
    keep: () => way.slice(-300).map(w => [+w.x.toFixed(2), +w.z.toFixed(2), +w.yaw.toFixed(2), w.side, w.on ? 1 : 0]), take(L2) { way.length = 0; for (const w of L2 || []) way.push({ x: w[0], z: w[1], yaw: w[2], side: w[3], on: !!w[4] }); at = 0; },
  };
  return { api, init() { }, clear() { flee = null; G0 = null; }, update() { },
    tick(q, dt) { if (q !== e) return false; if (mode === 'off') return true; if (flee) { e.age += dt; fleeing(dt); return true; } if (mode === 'trail') { e.age += dt; return trail(dt); } if (mode === 'guest') return company(dt); if (mode === 'hunt') return hunt(dt); quiet = Math.max(0, quiet - dt); if (quiet > 0 && e.st === 'hang') { e.nerve = Math.max(e.nerve, 1.5); e.age += dt; e.inp.still = true; hide(); e.place(); return true; } return false; } };
}
