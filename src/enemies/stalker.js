// The Stalker (chapter 3). It changed the lamps in the stations at night, along the ceiling, so quietly that nobody woke. You never see it: you see the dust it knocks loose.
// It moves only while you move or fire, stops a moment after you do, and is always one step late. In reach it lets go, lands behind you, unfolds, and hits once, hard. Then it is gone again.
//   cloak 0..1   1: nobody can see it      up   it hangs on the ceiling      pos.y   stays 1.2 m under its body, so that pos.y + aimY is the thing itself
//   seen: hit (it falls), a pulse or the clicker, wherever a platform is lit, and with the lens in the beam of the lamp
// events: stalker:step{enemy,pos,last} stalker:dust{pos,n} stalker:drop{enemy} stalker:show{enemy} stalker:strike{enemy,hit} stalker:fall{enemy} stalker:slip{enemy}
import * as THREE from 'three';
import { Enemy } from './ai.js';
import { Body } from './rig.js';
import { Limb, damp, wrap } from './pose.js';
import { QuadWreck, QUAD_POINTS } from './quad.js';
import { collide } from './nav.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Qn = () => new THREE.Quaternion(), R = Math.random, rr = (a, b) => a + (b - a) * R(), hyp = Math.hypot, X = V(1, 0, 0), Y = V(0, 1, 0);
const t1 = V(), t2 = V(), t3 = V(), t4 = V(), t5 = V(), q1 = Qn(), q2 = Qn(), m4 = new THREE.Matrix4();
export const STALKER = {
  hp: 120, dmg: 37, post: 34, crawl: 3.7, run: 5.2, late: .34, sight: 26, ring: 6.5, reach: 3.0, hold: .42, wind: .55, hit: 2.45, arc: 1.0, rest: .75, scurry: .75, fall: 21, down: 2, reel: 1.0,
  nerve: { first: [1.2, 2.6], again: [5.5, 8.5], lit: 1.8 }, // seconds between attacks; how much longer where it can be seen
  veil: { lit: .46, lens: .40 }, dust: .8,
};
const N = STALKER, H = .5, HAND = .115;

// ------------------------------------------------ what you see of it: the shell, which dissolves, and a ghost: only its edges, and only where the lamp just fails to reach
const ghostMat = () => new THREE.ShaderMaterial({
  name: 'stalker_ghost', transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  uniforms: { uL: { value: V() }, uD: { value: V(0, 0, -1) }, uOn: { value: 0 }, uShow: { value: 0 }, uSolid: { value: 0 }, uT: { value: 0 } },
  vertexShader: `#include <common>
    #include <skinning_pars_vertex>
    varying vec3 vN, vW; uniform float uShow; void main(){
    #include <beginnormal_vertex>
    #include <skinbase_vertex>
    #include <skinnormal_vertex>
    #include <begin_vertex>
    #include <skinning_vertex>
    vec4 w = modelMatrix * vec4(transformed, 1.); vN = normalize(mat3(modelMatrix) * objectNormal); w.xyz += vN * distance(w.xyz, cameraPosition) * (.0021 + .0032 * uShow); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform vec3 uL, uD; uniform float uOn, uShow, uSolid, uT; varying vec3 vN, vW;
    void main(){ vec3 v = cameraPosition - vW; float d = length(v); v /= d; float e = 1. - abs(dot(normalize(vN), v)), rim = pow(e, 2.4);
      vec3 l = vW - uL; float ld = length(l), a = dot(l / ld, uD), ring = smoothstep(.76, .88, a) * (1. - .75 * smoothstep(.93, .985, a)) * uOn / (1. + ld * ld * .012); // brightest at the edge of the beam
      float shim = .72 + .28 * sin(vW.y * 46. + uT * 3.1 + sin(vW.x * 31. - uT * 2.3) * 2.);
      float faint = (.012 + .16 * ring) * shim, k = (rim * faint + pow(e, 1.5) * uShow * 2.1 + uShow * .05) * (1. - uSolid), dark = (pow(e, 1.1) * (.10 + .35 * ring) + uShow * 1.75) * (1. - uSolid);
      vec3 c = mix(vec3(.62, .80, .86), vec3(.80, .93, 1.), rim); gl_FragColor = vec4(c * k, clamp(dark, 0., .94)); }`,
});
export class StalkBody extends Body {
  constructor(rig, scene) {
    super(rig, scene); this.veil = 1; this.solid = 0; this.want = -1; this.uSolid = { value: 0 }; const own = src => { const worn = src.userData.wear ? src.onBeforeCompile : null, m = src.clone(); m.onBeforeCompile = (sh, r) => { worn?.(sh, r); sh.uniforms.uSolid = this.uSolid; sh.fragmentShader = 'uniform float uSolid;\n' + sh.fragmentShader.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n float stN = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy * .5), vec2(.06711056, .00583715)))); if (stN > uSolid) discard;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += vec3(.30, .55, .62) * step(uSolid - .10, stN) * step(uSolid, .985);'); }; m.customProgramCacheKey = () => 'stalker' + !!worn; return m; };
    this.lods[0][0].material = own(rig.mat); this.lods[1][0].material = own(rig.far);
    const g = this.ghost = new THREE.SkinnedMesh(rig.lod[0].body.geometry, ghostMat()); g.bindMode = 'detached'; g.bind(this.skel, new THREE.Matrix4()); g.boundingSphere = this.sphere; g.matrixAutoUpdate = false; g.visible = false; g.name = 'enemy_ghost'; g.renderOrder = 5; scene.add(g); this.u = g.material.uniforms;
  }
  // the machine itself is drawn only when some of it is there; the ghost only when some of it is not
  show(l) { const s = l < 0 ? 0 : this.solid, on = s > .01; if (this.want !== l || this.on !== on) { this.want = l; this.on = on; for (let i = 0; i < 2; i++) { this.lods[i][0].visible = i === l && on; this.lods[i][1].visible = i === l && on; } } this.lod = l; this.ghost.visible = l >= 0 && s < .99; }
  commit(root, sink) { super.commit(root, sink); if (this.ghost) { this.ghost.matrix.copy(this.lods[0][0].matrix); this.ghost.matrixWorld.copy(this.ghost.matrix); } }
}

// ------------------------------------------------ motion. Everything hangs on a frame F (right, up, back): `up` points away from whatever its hands hold
const PAIR = [0, 1, 1, 0]; // front left with back right, front right with back left
const POSE = { guard: V(.24, -.62, -.34), wind: V(.40, .80, .26), hit: V(.13, -.98, -1.10), hang: V(.17, -1.34, -.10) };
export class StalkAnim {
  constructor(rig, body) {
    this.rig = rig; this.body = body; this.P = body.P; this.Q = body.Q; this.S = 1; const I = this.I = { ...rig.idx, tail: rig.idx.rump }, at = rig.at, off = (a, b) => V().subVectors(at[I[a]], at[I[b]]);
    this.leg = ['FL', 'FR', 'BL', 'BR'].map((k, i) => { const front = i < 2, c = at[I['c' + k]]; return { k, i, front, sd: i & 1 ? 1 : -1, par: I[front ? 'body' : 'rump'], o: off('a' + k, front ? 'body' : 'rump'), L: new Limb(rig, I['a' + k], I['b' + k], I['c' + k]), c: I['c' + k], toe: V(0, -HAND, 0), hx: c.x, hz: c.z, p: V(), from: V(), to: V(), l: V(), n: V(0, 1, 0), arm: V(), planted: true, t: 1, dur: .2, h: 0, err: 0, last: false }; });
    this.o = { rump: off('rump', 'body'), neck: off('neck', 'body'), head: off('head', 'neck'), tail: V() }; this.nd = this.o.head.clone().normalize(); this.F = Qn(); this.up = V(0, 1, 0); this.rt = V(); this.bk = V(); this.O = V(); this.eye = V(); this.muzzle = V(); this.look = V(0, 0, -1); this.vel = V(); this.kick = V(); this.kv = V(); this.arms = V(); this.reset(V(), 0);
  }
  reset(at, yaw) { Object.assign(this, { yaw, lookYaw: yaw, fresh: 3, t: R() * 40, ph: 0, stand: 0, limp: 0, wind: 0, slam: 0, h: H, sway: 0, tilt: 0, hang: 0, low: 0, sit: 0, gk: 0, ak: 0 }); this.kick.set(0, 0, 0); this.kv.set(0, 0, 0); this.look.set(-Math.sin(yaw), 0, -Math.cos(yaw)); }
  hit(dir, part, k) { t1.copy(dir).applyQuaternion(q1.copy(this.F).invert()); this.kv.x += t1.z * 7 * k; this.kv.z -= t1.x * 9 * k; this.kv.y += rr(-4, 4) * k; }
  axes() { this.rt.set(1, 0, 0).applyQuaternion(this.F); this.up.set(0, 1, 0).applyQuaternion(this.F); this.bk.set(0, 0, 1).applyQuaternion(this.F); }
  home(f, out) { const s = f.front ? 0 : this.stand, w = 1 - .10 * this.low + this.limp * .35, x = lerp(f.hx * w, f.sd * .21, s), z = lerp(lerp(f.hz * (1 - .10 * this.low), .10 + f.sd * .10, s), -.36 + f.sd * .05, this.sit); out.copy(this.O).addScaledVector(this.rt, x).addScaledVector(this.bk, z); return this.hold(out, f.n); }
  hold(p, n) { if (this.i.air) { n.copy(this.up); return p; } if (this.i.top) { const y = this.i.ceil(p.x, p.z); p.y = Math.abs(y - this.O.y) < .9 ? y : this.O.y; } else if (this.i.wall !== undefined) p.z = this.i.wall; else p.y = this.i.floor ? this.i.floor(p.x, p.z) : 0; n.copy(this.up); return p; }
  // i: {pos, yaw, q frame, y height of what it holds or, in the air, of its body, top bool, air bool, ceil(x,z), vel, stand, wind, slam, limp, low 0..1, look Vector3 to look at, floor(x,z) height of the ground, wall: z of a wall it climbs (chapter 7), sit 0..1, grip [left, right] places its hands hold, gripK, arms Vector3 how it carries them, still, last (one late step), lean}
  update(i, dt) {
    this.i = i; const { P, Q, I, F, up, rt, bk, O } = this; this.t += dt; this.yaw = i.yaw; F.copy(i.q); this.axes(); const v = hyp(i.vel.x, i.vel.z); this.vel.copy(i.vel); this.stand = damp(this.stand, i.stand, i.stand > this.stand ? 7.5 : 9, dt); this.wind = damp(this.wind, i.wind, 9, dt); this.slam = damp(this.slam, i.slam, i.slam ? 30 : 7, dt); this.limp = damp(this.limp, i.limp, 9, dt); this.low = damp(this.low, i.low, 6, dt); this.hang = damp(this.hang, i.hang || 0, 2.6, dt); this.sit = damp(this.sit, i.sit || 0, 3.2, dt); this.gk = damp(this.gk, i.gripK || 0, 4, dt); this.ak = damp(this.ak, i.arms ? 1 : 0, 3, dt); if (i.arms) this.arms.copy(i.arms);
    for (let n = Math.ceil(dt / .01), h = dt / n; n-- > 0;) { this.kv.addScaledVector(this.kick, -150 * h).multiplyScalar(1 - 10 * h); this.kick.addScaledVector(this.kv, h); }
    const s = ss(this.stand, 0, 1), dead = this.limp, still = i.still ? 1 : 0; this.h = lerp(lerp(H - .05 * this.low, 1.13 - this.slam * .30 - this.wind * .04, s) - dead * .34, .60, this.sit); O.copy(i.pos); O.y = i.y; if (i.air) O.addScaledVector(up, -this.h);
    this.ph += v * dt * 3.1; this.sway = damp(this.sway, Math.min(1, v / 2), 8, dt); const br = Math.sin(this.t * 1.7) * .006, wv = Math.sin(this.ph) * this.sway, pit = s * (1.22 - this.slam * .95 + this.wind * .20) + (i.lean || 0) + dead * .12;
    // trunk: from the hips up. The waist lets the two halves swim against each other
    q1.setFromAxisAngle(X, pit + this.kick.x * .3); Q[I.body].copy(F).multiply(q1); q2.setFromAxisAngle(Y, wv * .12 + this.kick.y * .2 + dead * .3); Q[I.body].multiply(q2).multiply(q2.setFromAxisAngle(V0Z, this.kick.z * .3 + wv * .05));
    Q[I.rump].copy(F).multiply(q1.setFromAxisAngle(X, pit * .70 - this.low * .05 - this.slam * .2 * s)).multiply(q2.setFromAxisAngle(Y, -wv * .20));
    P[I.rump].copy(O).addScaledVector(up, this.h + br + Math.abs(Math.cos(this.ph)) * .012 * this.sway).addScaledVector(bk, lerp(.24, .10, s) - this.slam * .12 * s).addScaledVector(rt, -wv * .02); P[I.body].copy(this.o.rump).applyQuaternion(Q[I.body]).negate().add(P[I.rump]);
    // the face never tips over, whatever the body does. It swims after you, dead level
    P[I.neck].copy(this.o.neck).applyQuaternion(Q[I.body]).add(P[I.body]); t1.subVectors(i.look, P[I.neck]).normalize(); this.look.lerp(t1, 1 - Math.exp(-(i.still ? 2.2 : 7) * dt)).normalize(); if (dead > .05) { this.look.y -= dead * 3 * dt; this.look.normalize(); } t2.set(0, 0, -1).applyQuaternion(Q[I.body]); t3.copy(t2).multiplyScalar(1.1).addScaledVector(this.look, .75).addScaledVector(up, .32 - s * .5).normalize(); t4.copy(this.nd).applyQuaternion(Q[I.body]); q2.setFromUnitVectors(t4, t3); Q[I.neck].copy(Q[I.body]).premultiply(q2); P[I.head].copy(this.o.head).applyQuaternion(Q[I.neck]).add(P[I.neck]);
    const ly = Math.atan2(-this.look.x, -this.look.z), lp = Math.asin(clamp(this.look.y, -1, 1)); this.lookYaw = wrap(ly - this.yaw); this.tilt = damp(this.tilt, i.tilt || 0, 3, dt); Q[I.head].setFromEuler(eu.set(clamp(lp, -1.1, 1.1) - dead * .4, ly, this.tilt + this.kick.z * .5 + dead * .5)); this.eye.copy(P[I.head]).addScaledVector(this.look, .06); this.muzzle.copy(this.eye);
    this.steps(i, dt, v);
    const A = i.air ? 0 : ss(this.stand, .15, .6);
    for (const f of this.leg) {
      const L = f.L; P[L.a].copy(f.o).applyQuaternion(Q[f.par]).add(P[f.par]); t5.copy(f.p).addScaledVector(f.n, HAND + f.h);
      if (f.front && A > .001) { const w = this.wind, k = this.slam; t1.copy(POSE.guard).lerp(POSE.wind, ss(w, 0, 1)).lerp(POSE.hit, k).lerp(POSE.hang, Math.max(dead * .8, this.hang)); if (this.ak > .002) t1.lerp(this.arms, this.ak); t1.x *= f.sd; if (f.sd > 0) t1.y += .05 * (1 - k); t1.y += br * 3; t2.copy(P[I.body]).addScaledVector(up, .28).addScaledVector(rt, t1.x).addScaledVector(up, t1.y).addScaledVector(bk, t1.z); t2.y = Math.max(t2.y, (i.gy || 0) + .13); if (this.gk > .002 && i.grip?.[f.i]) t2.lerp(i.grip[f.i], this.gk); f.arm.lerp(t2, this.fresh > 0 ? 1 : 1 - Math.exp(-(k > .3 ? 60 : 24) * dt)); if (this.stand < .1) f.arm.copy(t2); t5.lerp(f.arm, A); }
      if (this.fresh > 0) f.l.copy(t5); else if (i.air) f.l.lerp(t5, 1 - Math.exp(-26 * dt)); else f.l.copy(t5); t1.copy(up).multiplyScalar(f.front ? 1 : lerp(1, .25, s)).addScaledVector(rt, f.sd * lerp(.55, .75, s)).addScaledVector(bk, f.front ? lerp(-.35, .55, A) : lerp(.35, -.8, s)); if (this.sit > .01) t1.addScaledVector(up, this.sit * (f.front ? -.5 : 1.3)).addScaledVector(rt, f.sd * this.sit * (f.front ? .8 : -.25)); L.solve(P, Q, f.l, t1);
      // the hand: flat on what it holds, or closed along the arm
      const g = f.front ? A : 0; t2.copy(rt).multiplyScalar(f.sd); q1.copy(F); t3.copy(f.n); if (i.air || g > 0) { t4.subVectors(P[L.b], P[f.c]).normalize(); t3.lerp(t4, i.air ? .6 : g).normalize(); } t4.set(0, 1, 0).applyQuaternion(q1); q2.setFromUnitVectors(t4, t3); Q[f.c].copy(q1).premultiply(q2);
    }
    if (this.fresh > 0) this.fresh--; this.plates?.update(dt);
  }
  steps(i, dt, v) {
    const leg = this.leg; if (this.fresh > 0 || i.air) { for (const f of leg) { this.home(f, f.p); f.planted = true; f.h = 0; f.t = 1; f.err = 0; f.fly = i.air; } return; }
    let going = 0, pair = -1; for (const f of leg) {
      if (f.fly) { f.fly = false; this.home(f, f.p); } if (f.front && this.stand > .3) { this.home(f, f.p); f.planted = true; f.h = 0; continue; }
      if (f.planted) { this.home(f, t1); f.err = t1.distanceTo(f.p); continue; } going++; pair = PAIR[f.i]; f.t = Math.min(1, f.t + dt / f.dur); const u = f.t; this.home(f, f.to); f.to.x += i.vel.x * .07; f.to.z += i.vel.z * .07; this.hold(f.to, f.n); f.p.lerpVectors(f.from, f.to, u * u * (3 - 2 * u)); f.h = Math.sin(Math.PI * u) * (.09 + .015 * v); if (u >= 1) { f.planted = true; f.h = 0; f.err = 0; this.onStep?.(f.p, v, f.last); f.last = false; }
    }
    if (i.still && !i.last) return; let b = null; for (const f of leg) if (f.planted && (!f.front || this.stand < .3) && (!b || f.err > b.err)) b = f; if (!b) return; const lift = (f, d) => { f.planted = false; f.t = 0; f.dur = d; f.from.copy(f.p); };
    if (i.last) { if (!going) { b.last = true; lift(b, .24); i.last = false; } return; }
    if (v > 1.4) { if (!going && b.err > .10) for (const f of leg) if (PAIR[f.i] === PAIR[b.i] && f.planted && !(f.front && this.stand > .3)) lift(f, .15); } else if (b.err > .14 && going < 1) lift(b, .19);
  }
}
const V0Z = V(0, 0, 1), eu = new THREE.Euler(0, 0, 0, 'YXZ');

// ------------------------------------------------ what is left: the Hunter's heap with other lengths
export class StalkWreck extends QuadWreck {
  constructor(rig, anim) {
    super(rig, anim); const at = rig.at, I = anim.I, b = this.b, d = (i, j) => b[i].distanceTo(b[j]); b[4] = V(0, .60, -.02); b[5] = at[I.head].clone().add(V(0, .12, -.06)); b[6] = V(0, .53, .62); this.r.fill(.03); for (let i = 0; i < 5; i++) this.r[i] = .055; this.con = []; const rod = (i, j) => this.con.push([i, j, d(i, j), d(i, j), 1]), rng = (i, j, lo, hi, s = 1) => this.con.push([i, j, lo, hi, s]);
    for (let i = 0; i < 5; i++) for (let j = i + 1; j < 5; j++) rod(i, j); for (const i of [0, 1, 4]) rng(5, i, d(5, i) * .7, d(5, i) * 1.04, .8); for (const i of [2, 3]) rng(6, i, d(6, i) * .9, d(6, i) * 1.02, .8); for (let k = 0; k < 4; k++) { const q = 7 + k * 3; rod(k, q); rod(q, q + 1); rod(q + 1, q + 2); rng(k, q + 1, .22, d(k, q + 1) * 1.12); rng(q, k ^ 1, .34, 9, .6); rng(q, 4, .34, 9, .6); rng(q + 2, 4, .3, 9, .5); }
    this.inv = this.fr(V().subVectors(b[1], b[0]).normalize(), V(0, 0, -1)).invert(); this.mid = V().addVectors(b[0], b[1]).multiplyScalar(.5).sub(at[I.body]).negate(); this.n5 = b[5].clone().sub(at[I.neck]);
  }
  live(i, out) { const { P, Q, leg, I, rig } = this.an; if (i < 4) return out.copy(P[leg[i].L.a]); if (i < 7) { const k = I[i === 4 ? 'body' : i === 5 ? 'neck' : 'rump']; return out.copy(this.b[i]).sub(rig.at[k]).applyQuaternion(Q[k]).add(P[k]); } const f = leg[(i - 7) / 3 | 0], k = (i - 7) % 3; return k === 0 ? out.copy(P[f.L.b]) : k === 1 ? out.copy(P[f.c]) : out.copy(f.toe).applyQuaternion(Q[f.c]).add(P[f.c]); }
  start(...a) { super.start(...a); const { Q, I } = this.an; this.hq.copy(Q[I.neck]).invert().multiply(Q[I.head]); }
  pose(dt) {
    const { P, Q, I, leg, o } = this.an, x = this.x; t3.subVectors(x[1], x[0]).normalize(); t1.addVectors(x[0], x[1]).multiplyScalar(.5); t4.addVectors(x[2], x[3]).multiplyScalar(.5); t5.subVectors(t1, t4).normalize(); q1.copy(this.fr(t3, t5)).multiply(this.inv); Q[I.body].copy(q1); P[I.body].copy(this.mid).applyQuaternion(q1).add(t1); Q[I.rump].copy(q1); P[I.rump].copy(o.rump).applyQuaternion(q1).add(P[I.body]);
    P[I.neck].copy(o.neck).applyQuaternion(q1).add(P[I.body]); t1.subVectors(x[5], P[I.neck]).normalize(); t2.copy(this.n5).normalize().applyQuaternion(q1); Q[I.neck].copy(q1).premultiply(q2.setFromUnitVectors(t2, t1)); P[I.head].copy(o.head).applyQuaternion(Q[I.neck]).add(P[I.neck]); Q[I.head].copy(Q[I.neck]).multiply(this.hq);
    for (const f of leg) { const k = 7 + f.i * 3, L = f.L; P[L.a].copy(f.o).applyQuaternion(q1).add(P[f.par]); P[L.b].copy(x[k]); P[f.c].copy(x[k + 1]); t1.subVectors(P[L.b], P[L.a]); t2.subVectors(P[f.c], P[L.b]); t4.crossVectors(t1, t2); if (t4.lengthSq() < 1e-6) t4.set(1, 0, 0).applyQuaternion(q1); L.orient(P, Q, hinge.copy(t4).normalize()); t1.subVectors(x[k + 2], x[k + 1]).normalize(); Q[f.c].copy(q1); t2.set(0, -1, 0).applyQuaternion(q1); Q[f.c].premultiply(q2.setFromUnitVectors(t2, t1)); }
    this.an.plates?.update(dt);
  }
}
const hinge = V();

// ------------------------------------------------ behaviour
export class Stalker extends Enemy {
  constructor(D, body, anim, doll) {
    super(D, body, anim, doll); this.kind = this.role0 = 'stalker'; this.girth = .34; const L = this.G.layout; this.ceil = L.ceil || (() => 3); this.fr = Qn(); this.nrm = V(0, -1, 0); this.lookAt = V(); this.spot = V();
    this.gy = 0; this.floor = L.land ? (x, z) => L.land.at(x, z) : null; this.inp = { floor: this.floor, pos: V(), vel: this.vel, yaw: 0, q: this.fr, y: 0, top: false, air: false, ceil: this.ceil, stand: 0, wind: 0, slam: 0, limp: 0, low: 0, still: false, last: false, lean: 0, tilt: 0, look: this.lookAt }; anim.onStep = (p, v, last) => this.step(p, v, last);
  }
  kitUp() { this.kind = this.role0 = 'stalker'; this.plates.reset(); this.body.heat = 0; }
  init(o) {
    super.init(o); Object.assign(this, { hp: N.hp, role: 'stalker', home2: o.goal === 'home', up: true, cloak: 1, st: 'hang', t: 0, liveT: 0, was: false, nerve: rr(...N.nerve.first), aimY: 1.2, vy: 0, seenK: 0, turned: 0, turnT: 0, tgt: null, thT: 0, wayT: 0, stepN: 0, side: R() < .5 ? 1 : -1, flick: 0, ang: rr(-.8, .8), lit: 0, spark: 0 });
    this.cy = this.ceil(this.pos.x, this.pos.z); this.nrm.set(0, -1, 0); this.frame(0, 1); this.place(); this.anim.reset(this.inp.pos, this.yaw); Object.assign(this.inp, { top: true, air: false, hang: 0, stand: 0, wind: 0, slam: 0, limp: 0, low: 1, still: true, last: false, lean: 0, tilt: 0, y: this.cy }); this.lookAt.set(this.pos.x - Math.sin(this.yaw) * 5, 1.4, this.pos.z - Math.cos(this.yaw) * 5); this.veil(0); this.body.glow(0);
  }
  alertAt() { this.alerted = true; } // it tells nobody
  // where the body is: hanging, standing, or between
  place() { const I = this.inp; I.pos.set(this.pos.x, 0, this.pos.z); const g = this.gy = I.gy = this.floor ? this.floor(this.pos.x, this.pos.z) : 0; I.y = I.air ? this.by : I.top ? this.cy : g; const b = I.air ? this.by : I.top ? this.cy - H : null; this.pos.y = b === null ? g : Math.max(g, b - 1.2); }
  // the frame its body follows: heading, and which way is away from the ceiling (or the floor). k: how fast
  frame(dt, k) {
    if (this.inp.top) { const x = this.pos.x, z = this.pos.z, c = this.ceil, e = .45, a = c(x + e, z) - c(x - e, z), b = c(x, z + e) - c(x, z - e); t1.set(Math.abs(a) < 1 ? a / (2 * e) : 0, -1, Math.abs(b) < 1 ? b / (2 * e) : 0).normalize(); if (!dt || this.nrm.y > 0) this.nrm.copy(t1); else this.nrm.lerp(t1, 1 - Math.exp(-6 * dt)).normalize(); } else t1.copy(Y), this.nrm.copy(Y);
    t2.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)); t2.addScaledVector(this.nrm, -t2.dot(this.nrm)).normalize(); t3.crossVectors(t2, this.nrm); q1.setFromRotationMatrix(m4.makeBasis(t3, this.nrm, t2.negate())); if (k >= 1) this.fr.copy(q1); else this.fr.slerp(q1, k);
  }
  // cloak -> what is drawn
  veil(dt) {
    const I = this.inp, U = this.body.u, G = this.G, c = this.cloak, s = ss(1 - c, .62, 1); this.body.solid = s; this.body.uSolid.value = s >= .985 ? 1.01 : s; U.uSolid.value = s; U.uShow.value = 1 - c; U.uT.value = this.age; const L = G.torch; U.uOn.value = damp(U.uOn.value, L ? (L.on ? 1 : 0) : 1, 8, dt || 1); if (L?.pos) U.uL.value.copy(L.pos); else U.uL.value.copy(G.camera.position); if (L?.dir) U.uD.value.copy(L.dir); else G.camera.getWorldDirection(U.uD.value);
  }
  reveal() { // is there light on it?
    const G = this.G, L = G.torch; this.lit = (G.power?.at?.(this.pos.x, this.pos.z) ?? 0) > .5 ? 1 : 0; let k = this.lit ? N.veil.lit : 1; if (L?.on && G.craft?.has?.('lens')) { t1.set(this.pos.x, this.pos.y + 1.2, this.pos.z).sub(L.pos); const d = t1.length(); if (d < 24 && t1.dot(L.dir) / d > .90) k = Math.min(k, N.veil.lens); } return k;
  }
  step(p, v, last) {
    if (!this.alive) return; const top = this.inp.top; if (top) { const now = this.age; if (now - this.stepN < .11 && !last) return; this.stepN = now; const pos = p.clone(), n = last ? 1.7 : v > 4.2 ? N.dust * 1.4 : N.dust; this.G.events.emit('stalker:step', { enemy: this, pos, last: !!last }); this.dust(pos, n); }
    else if (this.cloak < .6 || v > 2) this.G.events.emit('enemy:step', { pos: p.clone(), enemy: this, speed: v });
  }
  dust(pos, n) { this.G.events.emit('stalker:dust', { pos, n }); } // src/weapons/metrofx.js draws it
  collide() { const y = this.pos.y; this.pos.y = this.gy; collide(this.G.physics, this.pos, this.girth); this.pos.y = y; }
  go2(st) { this.st = st; this.t = 0; }
  // ---- whom it wants
  target() {
    const G = this.G; if (this.turned) { let b = null, bd = 30; for (const e of this.D.list) if (e !== this && e.alive && !e.turned && !e.off && !(e.cloak > .6)) { const d = hyp(e.pos.x - this.pos.x, e.pos.z - this.pos.z); if (d < bd) { bd = d; b = e; } } return b ? { x: b.pos.x, z: b.pos.z, e: b, yaw: b.yaw } : { x: G.player.pos.x, z: G.player.pos.z, yaw: G.player.yaw }; }
    const P = G.player; if (this.home2 && G.posts?.fight) { let b = null, bd = 60; for (const p of G.posts.list) if (p.what === 'who' && p.hp > 0 && !p.downT && G.people?.by[p.who]?.state === 'post') { const d = hyp(p.x - this.pos.x, p.z - this.pos.z); if (d < bd) { bd = d; b = p; } } if (b && hyp(P.pos.x - this.pos.x, P.pos.z - this.pos.z) > 5) return { x: b.x, z: b.z, post: b, yaw: b.face * Math.PI / 180 }; }
    return P.alive ? { x: P.pos.x, z: P.pos.z, p: true, yaw: P.yaw } : null;
  }
  // ---- pain
  damage(n, i = {}) {
    if (!this.alive) return false; if (this.stunT > 0) n *= 1.4; this.hp -= n; this.lastHit = null; const dir = i.dir || t1.set(0, 0, 1).clone(), k = clamp(n / 38, .45, 1.6); this.alerted = true; this.hitAcc = (this.hitAcc || 0) * Math.exp(-(this.age - (this.hitAt || 0)) * 4) + n; this.hitAt = this.age;
    if (this.hp <= 0) { this.die(i, dir, n); return true; } this.anim.hit(dir, i.part || 'torso', k);
    if (this.up || this.st === 'leap') this.let(true); else if (this.stunT <= 0 && this.hitAcc > 52 && this.st !== 'fall' && this.st !== 'reel') { this.go2('reel'); this.inp.wind = this.inp.slam = 0; } return false;
  }
  stun(sec, pos) { if (!this.alive || this.st === 'fall') return; const fresh = this.stunT <= 0; if (this.up || this.st === 'leap') { this.let(true); this.stunFor = Math.max(N.down, sec); } else { this.stunT = Math.max(this.stunT, sec); this.inp.wind = this.inp.slam = 0; this.go2('stun'); } if (fresh) this.G.events.emit('enemy:stun', { enemy: this, pos: this.pos, dur: sec }); }
  // it lets go. hurt: it falls like a thing, not like itself
  let(hurt) {
    const I = this.inp; if (this.up) { this.by = this.cy - H; this.dust(t1.set(this.pos.x, this.cy - .03, this.pos.z).clone(), hurt ? 3 : .5); } this.up = false; I.top = false; I.air = true; I.still = false; I.last = false; this.vy = hurt ? 0 : -3.5; this.go2(hurt ? 'fall' : 'drop'); if (hurt) { this.stunFor = N.down; this.vel.multiplyScalar(.4); this.flick = 1; this.G.events.emit('stalker:fall', { enemy: this }); } else this.G.events.emit('stalker:drop', { enemy: this });
  }
  die(i, dir, n) { const y = this.up ? this.cy - H : 0; if (this.up) this.dust(t1.set(this.pos.x, this.cy - .03, this.pos.z).clone(), 3); this.cloak = 0; this.veil(0); this.body.solid = 1; this.body.uSolid.value = 1.01; this.body.u.uSolid.value = 1; this.up = false; this.turned && this.G.events.emit('hack:end', { enemy: this, killed: true }); this.turned = 0; if (!i.point) i = { ...i, point: V(this.pos.x, Math.max(y, .8), this.pos.z) }; super.die(i, dir, n); for (const q of ['back', 'hip']) if (R() < .7) this.plates.tear(q, dir, rr(.5, 1)); }
  // changed sides: it comes down on other machines for you
  turnSide(sec) { if (!this.alive || this.turned) return; this.turned = this.turnDur = sec; this.turnT = 0; this.hp = Math.max(this.hp, N.hp); this.stunT = 0; this.nerve = .3; this.body.hue = AMBER; if (!this.up && this.st !== 'fall') this.slip(); }
  slip() { this.go2('slip'); this.nerve = rr(...N.nerve.again) * (this.turned ? .4 : 1); this.G.events.emit('stalker:slip', { enemy: this }); const T = this.G.player.pos, a0 = Math.atan2(this.pos.x - T.x, this.pos.z - T.z); let b = null, bs = -1; for (let i = 0; i < 9; i++) { const a = a0 + (i - 4) * .55, x = this.pos.x + Math.sin(a) * 4, z = this.pos.z + Math.cos(a) * 4, s = (this.nav.ok(x, z) && this.nav.line(this.pos.x, this.pos.z, x, z) ? 2 : 0) - Math.abs(i - 4) * .2 + R() * .3; if (s > bs) { bs = s; b = [x, z]; } } if (b && bs > .5) this.spot.set(b[0], 0, b[1]); else this.spot.copy(this.pos); }
  // ---- one tick
  tick(dt) {
    const D = this.D, G = this.G, I = this.inp, P = G.player, T = this.target(), S = this.st; this.age += dt; this.t += dt; if (D.count?.on) return D.count.stalker(this, dt);
    if (this.turned) { this.turnT += dt; this.turned = Math.max(.001, this.turnDur - this.turnT); if (this.turnT >= this.turnDur) { this.turned = 0; G.events.emit('hack:end', { enemy: this, killed: false }); this.hp = 0; this.die({ part: 'torso', force: .4 }, V(Math.sin(this.yaw), 0, Math.cos(this.yaw)), 6); return; } }
    if (T) { this.tx = T.x; this.tz = T.z; } const dx = (this.tx ?? P.pos.x) - this.pos.x, dz = (this.tz ?? P.pos.z) - this.pos.z, d = hyp(dx, dz), ky = Math.atan2(-dx, -dz); if (!this.alerted && hyp(P.pos.x - this.pos.x, P.pos.z - this.pos.z) < N.sight) this.alerted = true;
    // it moves under the cover of your own noise
    if (P.speed > .5 || D.shotAt > G.time.t - .12 || this.turned || G.posts?.fight) this.liveT = N.late; else this.liveT -= dt; const live = this.liveT > 0; let want = 1, turn = 5, sp = 0, face = this.yaw; this.want.set(0, 0, 0); I.tilt = 0; I.lean = 0; const open = this.reveal(); this.nerve -= dt * (live || this.turned ? 1 : .25) / (this.lit ? N.nerve.lit : 1);
    let ex = this.tx, ey = 1.45, ez = this.tz; if (S === 'hang') {
      // ---------------- above you
      want = this.turned ? .1 : open; I.top = true; I.air = false; I.low = live ? 0 : 1; I.stand = I.wind = I.slam = I.limp = 0; if (!live && this.was && this.alerted) I.last = true; if (live) I.last = false; I.still = !live; this.was = live;
      if (this.alerted && T && live) {
        const go = this.nerve <= 0 && !(T.p && (G.mission?.respawnT > 0 || P.frozen)); let gx, gz; if (go) { const a = T.yaw + (T.p ? this.ang : this.side * 1.2); gx = T.x + Math.sin(a) * 1.9; gz = T.z + Math.cos(a) * 1.9; if (!this.nav.ok(gx, gz) || !this.nav.line(gx, gz, T.x, T.z)) { this.ang += .7; gx = T.x; gz = T.z; } } else { const a = T.yaw + this.ang * 1.6, r = N.ring * (this.lit ? 1.4 : 1); gx = T.x + Math.sin(a) * r; gz = T.z + Math.cos(a) * r; if (!this.nav.ok(gx, gz)) { gx = T.x; gz = T.z; } }
        const l = this.steer(gx, gz, dt); sp = l < .25 ? 0 : (P.speed > 4.4 || d > 16 ? N.run : N.crawl) * clamp(l / 1.2, .3, 1) * (this.lit ? .8 : 1); if (!go && d < N.ring * .7) sp *= .5; if (this.want.lengthSq() > .01) face = Math.atan2(-this.want.x, -this.want.z);
        if (go && d < N.reach && l < .7) { this.go2('poise'); I.still = true; this.dust(V(this.pos.x, this.cy - .03, this.pos.z), 1.6); }
      } else if (this.alerted) I.tilt = Math.sin(this.age * .35 + this.id) * .3;
    } else if (S === 'poise') { want = open; I.still = true; I.last = false; I.low = 1; face = ky; turn = 6; if (d > N.reach + 2.2) this.go2('hang'); else if (this.t > N.hold) this.let(false); }
    else if (S === 'drop' || S === 'fall') {
      const hurt = S === 'fall'; this.vy -= N.fall * dt; this.by += this.vy * dt; I.air = true; I.limp = hurt ? .8 : 0; I.stand = 0; face = hurt ? this.yaw + 2 * dt : ky; turn = 9; want = hurt ? 0 : .75; if (this.by <= this.gy + (hurt ? .3 : H)) { I.air = false; this.vy = 0; const p = V(this.pos.x, this.gy + .05, this.pos.z); G.events.emit('enemy:land', { enemy: this, how: hurt ? 'fall' : 'drop', pos: p, wet: false }); this.thud(p, hurt ? 1.4 : .8); if (d < 8) P.addTrauma?.((hurt ? .22 : .14) * (1 - d / 8)); if (hurt) { this.stunT = this.stunFor || N.down; this.go2('stun'); } else { this.go2('rise'); this.flick = 1; G.events.emit('stalker:show', { enemy: this }); } }
    } else if (S === 'stun') { this.stunT -= dt; const u = clamp(this.stunT / .5, 0, 1); want = 0; I.limp = u; I.stand = 0; I.low = 0; I.still = true; face = this.yaw + Math.sin(this.age * 23) * .05 * u; this.shock(dt); if (this.stunT <= 0) { this.stunT = 0; if (d < 3.4 && T) { this.go2('rise'); G.events.emit('stalker:show', { enemy: this }); } else this.slip(); } }
    else if (S === 'rise') { // it unfolds: longer than you thought. Both arms go up and back
      want = 0; I.still = false; I.limp = 0; I.low = 0; I.stand = 1; I.wind = this.t > .12 ? 1 : 0; face = this.t < N.wind * .8 ? ky : this.yaw; turn = 4.2; I.lean = .06; if (this.t > .1 && d > 2 && d < 3.4) { this.want.set(dx / d, 0, dz / d); sp = 1.5; } if (this.t > N.wind) { this.go2('hit'); this.did = false; this.hitYaw = this.yaw; } }
    else if (S === 'hit') { want = 0; I.stand = 1; I.wind = 0; I.slam = this.t < .34 ? 1 : 0; if (this.t < .12 && d > 1.75) { this.want.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)); sp = 4.2; } if (!this.did && this.t > .085) { this.did = true; this.blow(T, d, ky); } if (this.t > N.rest) this.slip(); }
    else if (S === 'reel') { want = 0; const u = 1 - clamp(this.t / N.reel, 0, 1); I.limp = .75 * ss(u, 0, .5); I.stand = .35; I.wind = I.slam = 0; this.shock(dt); if (this.t > N.reel) this.slip(); }
    else if (S === 'slip') { // down on all fours, thinning out, already running
      I.stand = I.wind = I.slam = I.limp = 0; I.still = false; want = this.turned ? .1 : this.t > .12 ? open : 0; const l = hyp(this.spot.x - this.pos.x, this.spot.z - this.pos.z); if (l > .4) { this.want.set((this.spot.x - this.pos.x) / l, 0, (this.spot.z - this.pos.z) / l); sp = 6; face = Math.atan2(-this.want.x, -this.want.z); turn = 11; } if (this.t > N.scurry) { this.go2('leap'); this.by = this.gy + H; const c = this.ceil(this.pos.x, this.pos.z) - this.gy - H; this.vy = Math.sqrt(2 * 13 * Math.max(.3, c - H)) + 1.6; I.air = true; } }
    else if (S === 'leap') { want = open; this.vy -= 13 * dt; this.by += this.vy * dt; I.air = true; I.top = this.t > .06; const c = this.ceil(this.pos.x, this.pos.z); this.cy = c; if (this.by >= c - H || this.vy < .2) { this.up = true; I.air = false; I.top = true; this.go2('hang'); this.ang = rr(-.8, .8); this.side = -this.side; this.was = true; this.liveT = .2; const p = V(this.pos.x, c - .03, this.pos.z); this.dust(p, 2.4); G.events.emit('stalker:step', { enemy: this, pos: p, last: false }); } }
    // ---------------- body
    if (this.want.lengthSq() > 1) this.want.normalize(); const air = I.air; if (!air) { const k = S === 'hang' && !live ? 14 : 9; this.vel.x = damp(this.vel.x, this.want.x * sp, k, dt); this.vel.z = damp(this.vel.z, this.want.z * sp, k, dt); if (sp === 0 && this.vel.lengthSq() < .006) this.vel.set(0, 0, 0); } this.vel.y = 0;
    if (I.top && !air) { const x = this.pos.x + this.vel.x * dt, z = this.pos.z + this.vel.z * dt; if (this.nav.ok(x, z) || !this.nav.ok(this.pos.x, this.pos.z)) { this.pos.x = x; this.pos.z = z; } else if (this.nav.ok(x, this.pos.z)) { this.pos.x = x; this.vel.z = 0; } else if (this.nav.ok(this.pos.x, z)) { this.pos.z = z; this.vel.x = 0; } this.cy = damp(this.cy, this.ceil(this.pos.x, this.pos.z), 12, dt); }
    else { const y = this.pos.y; this.pos.y = this.gy; this.pos.x += this.vel.x * dt; this.pos.z += this.vel.z * dt; collide(G.physics, this.pos, this.girth); this.pos.y = y; }
    const m = turn * dt; this.yaw += clamp(wrap(face - this.yaw) * (1 - Math.exp(-turn * 1.7 * dt)), -m, m); I.yaw = this.yaw; this.frame(dt, air ? 1 - Math.exp(-(S === 'leap' ? 9 : 10) * dt) : 1 - Math.exp(-16 * dt)); this.place(); if (T?.p) ey = P.pos.y + (P.eye || 1.6); this.lookAt.set(ex ?? this.pos.x, ey, ez ?? this.pos.z);
    // ---------------- its light: two old tubes that take their time to start
    this.cloak = want < this.cloak ? Math.max(want, this.cloak - dt * (S === 'hang' ? 3 : 7)) : Math.min(want, this.cloak + dt * (S === 'slip' ? 1.7 : 2.2)); this.veil(dt); this.flick = Math.max(0, this.flick - dt * 2.2); const on = this.cloak < .5 && (S !== 'hang' || this.turned), g = !on ? 0 : S === 'stun' || S === 'fall' || S === 'reel' ? (R() < .5 ? R() * 4 : .2) : this.flick > .3 ? (R() < .4 ? 9 : .3) : S === 'rise' ? 5 + 6 * clamp(this.t / N.wind, 0, 1) : 4.5; this.body.glow(g * (1 - this.cloak));
  }
  steer(x, z, dt) {
    const n = this.nav; if (!n.ok(x, z)) { const i = n.near(x, z); if (i >= 0) { x = n.cx(i % n.w); z = n.cz((i / n.w) | 0); } } const dx = x - this.pos.x, dz = z - this.pos.z, d = hyp(dx, dz); if (n.line(this.pos.x, this.pos.z, x, z)) { if (d > .1) this.want.set(dx / d, 0, dz / d); this.goal = null; this.wayT = 0; return d; }
    if ((this.wayT -= dt) <= 0 && !this.req.live) { this.wayT = .8; this.go(x, z, 3); } if (this.pathOk) this.follow(dt, .4); return Math.max(d, 1.5);
  }
  blow(T, d, ky) {
    const G = this.G, P = G.player, f = Math.abs(wrap(ky - this.yaw)), p = V(this.pos.x - Math.sin(this.yaw) * 1.35, this.gy + .1, this.pos.z - Math.cos(this.yaw) * 1.35); let hit = false; const pd = hyp(P.pos.x - this.pos.x, P.pos.z - this.pos.z), pf = Math.abs(wrap(Math.atan2(-(P.pos.x - this.pos.x), -(P.pos.z - this.pos.z)) - this.yaw));
    if (!this.turned && P.alive && pd < N.hit && pf < N.arc && P.pos.y - this.gy < 1.5) { const h = P.health; P.damage(N.dmg * this.D.soft(), this.pos.clone()); if (hit = P.health < h) { P.vel.x -= Math.sin(this.yaw) * 6; P.vel.z -= Math.cos(this.yaw) * 6; } }
    if (T?.post && d < N.hit + .5) { G.posts.strike(T.post, N.post, this); hit = true; } if (T?.e && d < N.hit + .4 && f < 1.3) { hit = true; const e = T.e; if (e.damage(75, { part: 'torso', dir: V(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)), point: V(e.pos.x, e.pos.y + 1, e.pos.z), force: 1.4, source: 'hack' })) G.events.emit('hack:kill', { enemy: e, by: this }); }
    G.events.emit('stalker:strike', { enemy: this, hit, pos: p }); this.thud(p, 1); if (pd < 6) P.addTrauma?.(.3 * (1 - pd / 6));
  }
  thud(p, k) { const F = this.G.weapons?.fx; if (!F?.puff) return; const c = this.G.lighting?.ambientAt?.(p), A = .16 + Math.min(.6, (c?.r ?? c ?? .1) * .8); for (let i = 0; i < 12 * k; i++) { const a = R() * 6.28, s = rr(1, 2.6) * k; F.puff(p, t2.set(Math.cos(a) * s, rr(.1, .5), Math.sin(a) * s), rr(.5, 1.1), .05, rr(.22, .42), .5 * A, .48 * A, .45 * A, .4, 0, .2, 3.4, .7); } }
}
const AMBER = new THREE.Color(1, .33, .02);
export const POINTS = QUAD_POINTS;
export const caps = I => [[I.head, I.head, .16, .16, 'head', [0, 0, -.03]], [I.body, I.rump, .12, .11, 'torso'], [I.body, I.neck, .12, .08, 'torso'], ...['FL', 'FR', 'BL', 'BR'].flatMap(k => [[I['a' + k], I['b' + k], .055, .05, 'limb'], [I['b' + k], I['c' + k], .05, .04, 'limb']])];
