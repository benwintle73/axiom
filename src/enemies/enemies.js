// AXIOM's machines: pools, spawning, what each one carries, hit shapes, wrecks. Behaviour: ai.js (sentinel), broken.js, scout.js, hunter.js, reaper.js. Motion: pose.js, quad.js, ragdoll.js.
import * as THREE from 'three';
import { loadRig, Body, B } from './rig.js';
import { Animator } from './pose.js';
import { Ragdoll, PARTICLES } from './ragdoll.js';
import { Plates } from './plates.js';
import { Nav } from './nav.js';
import { Director, Enemy, KIT } from './ai.js';
import { Scout, ScoutBody, ScoutWreck } from './scout.js';
import { Hunter } from './hunter.js';
import { QuadAnim, QuadWreck, QUAD_POINTS } from './quad.js';
import { Reaper, CAPS as RCAPS } from './reaper.js';
import { Charges } from './charges.js'; import { createBusy } from './busy.js'; import { Adapt } from './adapt.js';
const LOD_NEAR = 13, MAX_WRECKS = 8, hash = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
const BASE = { sentinel: [12, Enemy, Animator, Ragdoll, PARTICLES], scout: [5, Scout, ScoutBody, ScoutWreck, 1], hunter: [7, Hunter, QuadAnim, QuadWreck, QUAD_POINTS], reaper: [1, Reaper, Animator, Ragdoll, PARTICLES] };
// [from bone, to bone, radius from, radius to, part]. Model space
const CAPS = [[B.head, B.head, .125, .125, 'head'], [B.hips, B.chest, .165, .185, 'torso'], [B.chest, B.neck, .195, .13, 'torso'], [B.uarmL, B.uarmR, .10, .10, 'torso'], [B.uarmL, B.farmL, .085, .065, 'limb'], [B.farmL, B.handL, .062, .055, 'limb'], [B.uarmR, B.farmR, .085, .065, 'limb'], [B.farmR, B.handR, .062, .055, 'limb'], [B.thighL, B.shinL, .105, .080, 'limb'], [B.shinL, B.footL, .078, .065, 'limb'], [B.thighR, B.shinR, .105, .080, 'limb'], [B.shinR, B.footR, .078, .065, 'limb']];

export async function createEnemies(G) {
  const S6 = G.chapter === 6 || G.chapter === 7 || G.chapter === 10, S3 = G.chapter === 3 || S6 ? await import('./stalker.js') : null, S11 = G.chapter === 11, S12 = G.chapter === 12, S13 = G.chapter === 13 || G.chapter === 14, S4 = G.layout.builds || S11 ? await import('./architect.js') : null, S9 = G.chapter === 9 ? (await import('./mercer.js')).Mercer : null, KINDS = S9 ? { sentinel: [6, Enemy, Animator, Ragdoll, PARTICLES], week: [6, Enemy, Animator, Ragdoll, PARTICLES], bench: [3, Enemy, Animator, Ragdoll, PARTICLES], hunter: [5, Hunter, QuadAnim, QuadWreck, QUAD_POINTS], scout: [3, Scout, ScoutBody, ScoutWreck, 1], mercer: [1, S9, Animator, Ragdoll, PARTICLES] } : S13 ? { sentinel: [12, Enemy, Animator, Ragdoll, PARTICLES], hunter: [1, Hunter, QuadAnim, QuadWreck, QUAD_POINTS], scout: [1, Scout, ScoutBody, ScoutWreck, 1] } : S3 ? { ...BASE, stalker: [S6 ? 1 : 4, S3.Stalker, S3.StalkAnim, S3.StalkWreck, S3.POINTS] } : S12 ? { sentinel: [14, Enemy, Animator, Ragdoll, PARTICLES], hunter: [7, Hunter, QuadAnim, QuadWreck, QUAD_POINTS], scout: [1, Scout, ScoutBody, ScoutWreck, 1], reaper: BASE.reaper, old: [4, Enemy, Animator, Ragdoll, PARTICLES] } : S11 ? { sentinel: [12, Enemy, Animator, Ragdoll, PARTICLES], assistant: [3, Enemy, Animator, Ragdoll, PARTICLES], scout: [4, Scout, ScoutBody, ScoutWreck, 1], hunter: [6, Hunter, QuadAnim, QuadWreck, QUAD_POINTS], architect: [1, S4.Architect, S4.ArchAnim, S4.ArchWreck, S4.POINTS] } : S4 ? { ...BASE, architect: [3, S4.Architect, S4.ArchAnim, S4.ArchWreck, S4.POINTS] } : BASE; // what only chapter 3 has is loaded only there
  const FILE = S9 ? { hunter: 'hunter9' } : S11 ? { assistant: 'sentinel' } : S12 ? { old: 'sentinel' } : {}, HUMAN = new Set(['sentinel', 'old', 'assistant', 'week', 'bench', 'mercer']), kinds = Object.keys(KINDS), rigs = Object.fromEntries((await Promise.all(kinds.map(k => loadRig(G, k, FILE[k])))).map((r, i) => [kinds[i], r])), nav = new Nav(G), dir = new Director(G, nav), pool = [], list = [], V = () => new THREE.Vector3(), hc = V(), os = V(), a = V(), b = V(), hp = V(), hw = V(), hn = V(), cam = V(), tv = V(), tq = new THREE.Quaternion(), HEAD = new THREE.Vector3(0, .105, -.012), frustum = new THREE.Frustum(), pm = new THREE.Matrix4(), sph = new THREE.Sphere(V(), 1.3);
  const HI = rigs.hunter.idx, HCAPS = [[HI.head, HI.head, .10, .10, 'head', [0, 0, -.10]], [HI.body, HI.rump, .155, .135, 'torso'], [HI.body, HI.head, .13, .09, 'torso'], ...['FL', 'FR', 'BL', 'BR'].flatMap(k => [[HI['a' + k], HI['b' + k], .07, .055, 'limb'], [HI['b' + k], HI['c' + k], .05, .04, 'limb']])], SI = rigs.scout.idx, SCAPS = [[SI.body, SI.body, .245, .245, 'torso'], [SI.eye, SI.eye, .10, .10, 'head']];
  const SHAPE = { mercer: CAPS, sentinel: CAPS, broken: CAPS, hunter: HCAPS, scout: SCAPS, reaper: RCAPS }; if (S3) SHAPE.stalker = S3.caps(rigs.stalker.idx); if (S4) SHAPE.architect = S4.caps(rigs.architect.idx);
  let id = 0; for (const k of kinds) { const [n, C, A, W, pts] = KINDS[k], count = G.mobile && !S11 ? Math.ceil(n * .8) : n; for (let i = 0; i < count; i++) {
    const rig = rigs[k], body = new (k === 'stalker' ? S3.StalkBody : Body)(rig, G.scene), anim = new A(rig, body); anim.plates = new Plates(rig, body, G.physics); const doll = new W(rig, anim), e = new C(dir, body, anim, doll); e.pool = k; e.prev = Array.from({ length: pts }, V); e.id = id++; pool.push(e);
    e.kitUp({ kit: { shield: 1, plate: 1, thrower: 1 } }); e.pos.set(-6 + (e.id % 9) * 1.4, 0, 30 - (e.id / 9 | 0) * 1.6); anim.reset(e.pos, 0); anim.update(e.inp, 1 / 60); body.commit(e.pos); body.show(i & 1); // parked in front of the start camera so that warm-up compiles every shader; hidden again on the first update
  } }
  G.busy = G.layout.busy ? createBusy(G) : null; const charges = new Charges(G), adapt = new Adapt(G); let warm = true, calm = 0, seq = 0; for (const o of charges.mesh) o.visible = true; for (const e of pool) { if (e.beam) e.beam.cone.visible = e.beam.pool.visible = true; if (e.line) { e.line.o.visible = true; } }
  const warmDone = () => { if (!warm) return; warm = false; charges.clear(); dir.x?.warmDone(); for (const e of pool) { if (e.free) e.body.show(-1); e.beam?.hide(); e.line?.hide?.(); e.bolt?.hide(); } };
  dir.list = list; const rm = e => { dir.x?.gone(e); const i = list.indexOf(e); if (i >= 0) list.splice(i, 1); e.free = true; e.alive = false; e.leaveCover(); dir.shoot.delete(e); e.body.show(-1); e.goal = null; e.cancelPath(); e.req.dead = e.req.live; e.beam?.hide(); e.line?.hide?.(); e.bolt?.hide(); if (dir.pack) { if (dir.pack.leaper === e) dir.pack.leaper = null; if (dir.pack.bait === e) dir.pack.bait = null; } };
  // The Hesitation. Every light goes back to the white it was built with, every trigger lets go; when it ends the red seeps back
  G.events.on('hesitate', () => { calm = 1; for (const e of list) if (e.alive) { e.burst = e.charge = 0; e.aimT = -.5; dir.release(e, .6); e.halt?.(); e.body.glow(4); e.body.boost(boostOf(e), 1); } });
  const boostOf = e => 1 + 4.5 * Math.min(1, Math.max(0, (cam.distanceTo(e.pos) - 9) / 20));
  // which of a squad carry what. Even spread, not dice: two in a row never both hide behind a screen at level 1
  const carry = m => { const n = ++seq, u = (n * .618034) % 1, w = (n * .754878 + .31) % 1, shield = u < KIT.shield.share[m.shield || 0]; return { shield, plate: w < KIT.plate.share[m.plate || 0], thrower: !shield && (n * .569840 + .1) % 1 < KIT.flush.share[m.flush || 0] * 1.3, greave: (n * .438579 + .55) % 1 < KIT.greave.share[m.greave || 0], tuned: m.gun && (n * .688 + .2) % 1 < KIT.tune.share[m.tune || 0] ? m.gun : null }; };
  const put = e => { const y = e.pos.y; e.body.base = e.base || 0; if (e.base) e.pos.y = Math.max(0, y - e.base); e.body.commit(e.pos, e.sink); e.pos.y = y; }; // P and Q are flat: the height of the floor is added last
  const extra = new Set(), X = G.chapter > 1 ? (await import('./fallen.js')).createFallen(G, { dir, nav, pool, list, rm, boostOf, cam }) : null; dir.x = X; const X3 = G.layout.foes ? await G.layout.foes(G, { dir, nav, list, pool, rm, X, cam }) : G.chapter === 9 ? (await import('./evolution.js')).createEvolution(G, { dir, nav, list, pool, rm, rigs, boostOf, cam }) : G.chapter === 8 ? (await import('./garden.js')).createOld(G, { dir, nav, list, pool }) : G.chapter === 7 ? (await import('./signal.js')).createSignal(G, { dir, nav, list, pool }) : S6 ? (await import('./foundry.js')).createFoundry(G, { dir, nav, list, pool }) : S3 ? (await import('./resistance.js')).createResistance(G, { dir, nav, pool, list, rm, X }) : S4 ? (await import('./country.js')).createCountry(G, { dir, list }) : G.layout.decks ? (await import('./riders.js')).createRiders(G, { dir, nav, pool, list, rm, X }) : null;
  const api = {
    adapt, list, dir, nav, rigs, rig: rigs.sentinel, pool, charges, perf: { ai: 0, anim: 0, doll: 0 },
    spawn(o) {
      warmDone(); const kind = o.kind || 'sentinel', which = kind === 'broken' ? 'sentinel' : o.look && KINDS[o.look] && kind === 'sentinel' ? o.look : KINDS[kind] ? kind : 'sentinel', own = pool.filter(q => q.pool === which); let e = own.find(q => q.free && !q.req.live) || own.find(q => q.free); if (!e) { e = list.filter(q => !q.alive && q.pool === which).sort((x, y) => y.bodyT - x.bodyT)[0] || list.find(q => q.pool === which); rm(e); }
      const p = G.player.pos, mods = o.mods || {}; dir.player.x = p.x; dir.player.z = p.z; if (mods.spread !== undefined) { dir.spreadL = mods.spread; dir.mods = mods; } e.init({ ...o, kind, kit: (which === 'sentinel' || which === 'week' || which === 'old') && kind !== 'broken' ? o.kit || (k => { if (o.jobs) k.shield = false; return k; })(carry(mods)) : {} }); e.calm = 0; e.wreckPos = null; X?.init(e, o); X3?.init(e, o); list.push(e); e.anim.update(e.inp, 1 / 60); e.doll.anchors(e.prev); put(e); e.body.show(1); this.sweep(o, mods); return e;
    },
    // AXIOM noticed that you hide indoors: a squad inside brings a lamp to look for you
    sweep(o, mods) { const z = o.pos.z ?? o.pos[2], x = o.pos.x ?? o.pos[0]; if (!mods.sweep || o.kind === 'scout' || o.kind === 'reaper' || extra.has(o.squad)) return; const Z = G.layout.zones.find(q => x >= q.x0 && x <= q.x1 && z >= q.z0 && z < q.z1); if (!Z?.indoor || Z.id === 'metro' || Z.id === 'platform' || Z.id === 'lobby') return; extra.add(o.squad); if (list.filter(e => e.alive).length < 7) this.spawn({ ...o, kind: 'scout', path: null, pos: [x, 0, z] }); },
    drop: rm, clear() { warmDone(); for (let i = list.length - 1; i >= 0; i--) rm(list[i]); extra.clear(); charges.clear(); X?.clear(); X3?.clear(); dir.reset(); if (dir.pack) { dir.pack.leaper = dir.pack.bait = null; dir.pack.t = 1.5; } },
    // nearest living machine (or live charge) along a ray (d normalised)
    raycast(o, d, max = 200) {
      let best = max, hit = null, part = null;
      for (const e of list) {
        if (!e.alive) continue; const S = e.body.s, P = e.body.P, Q = e.body.Q, h = P[0], R2 = e.body.rig.spec.r * 1.05; os.copy(o); if (e.base) os.y -= e.base; os.divideScalar(S); best /= S; const cx = h.x - os.x, cy = h.y + (e.pool === 'reaper' ? .1 : 0) - os.y, cz = h.z - os.z, t = cx * d.x + cy * d.y + cz * d.z, q = cx * cx + cy * cy + cz * cz - t * t; if (t < -R2 || t - R2 > best || q > R2 * R2) { best *= S; continue; } let cap = null;
        for (const c of SHAPE[e.kind]) { let A = P[c[0]], Z = P[c[1]]; if (c[4] === 'head') { if (c[5]) hc.fromArray(c[5]); else if (HUMAN.has(e.pool)) hc.copy(HEAD); else hc.set(0, 0, 0); hc.applyQuaternion(Q[c[0]]).add(A); A = Z = hc; } const s = rayCap(os, d, A, Z, c[2], c[3]); if (s >= 0 && s < best) { best = s; hit = e; part = cap = c[4]; hn.copy(hp).sub(b).normalize(); hw.copy(hp); } }
        if (cap && e.zoneAt) part = e.zoneAt(cap, hw, d);
        if (cap === 'torso' && e.plated) { const Qc = Q[B.chest]; tv.copy(hw).sub(P[B.chest]).applyQuaternion(tq.copy(Qc).invert()); if (tv.z < -.03 && Math.hypot(tv.x, tv.y - .075) < .115) part = 'core'; }
        if (e.screened) { // the screen: a flat plate in front of it, .31 m either side, shin to eye
          const s = e.plates.by.shield, C = P[s.bone]; tq.copy(Q[s.bone]).invert(); tv.copy(os).sub(C).applyQuaternion(tq); a.copy(d).applyQuaternion(tq); if (Math.abs(a.z) > 1e-4) { const t = (-.0 - tv.z) / a.z; if (t > 0 && t < best && Math.abs(tv.x + a.x * t) < .325) { const y = tv.y + a.y * t; if (y > -.47 && y < .65) { best = t; hit = e; part = 'shield'; hn.set(0, 0, -Math.sign(a.z) * -1).applyQuaternion(Q[s.bone]); if (hn.dot(d) > 0) hn.negate(); } } }
        }
        best *= S;
      }
      const x = X3?.ray?.(o, d, best); if (x) return { ...x, point: o.clone().addScaledVector(d, x.dist), normal: d.clone().negate() }; const c = charges.raycast(o, d, best); if (c) return { enemy: c.hit, part: 'torso', dist: c.dist, point: o.clone().addScaledVector(d, c.dist), normal: d.clone().negate() };
      return hit ? { enemy: hit, part, dist: best, point: o.clone().addScaledVector(d, best), normal: hn.clone() } : null;
    },
    update(dt) {
      warmDone(); if (!(dt > 0)) return; const T = performance.now(), p = G.player; dir.update(dt); if (dir.pack && !dir.pack.leaper) dir.pack.t -= dt; if (dir.known || list.length) nav.see(p.pos.x, dir.player.eye, p.pos.z, 700); nav.update(420); let bodies = 0; calm = Math.max(0, calm - dt / .4);
      for (let i = 0; i < list.length; i++) { const e = list[i]; if (e.alive) X3?.tick?.(e, dt) || e.tick(dt); else bodies++; } X?.update(dt); X3?.update(dt); G.busy?.update(dt); charges.update(dt); const T1 = performance.now();
      G.camera.getWorldPosition(cam); frustum.setFromProjectionMatrix(pm.multiplyMatrices(G.camera.projectionMatrix, G.camera.matrixWorldInverse)); const zoom = G.camera.fov / 78, F = G.weapons?.fx;
      for (let i = list.length - 1; i >= 0; i--) {
        const e = list[i], d = cam.distanceTo(e.pos) * zoom, kh = e.kind === 'reaper' ? 2 : 1; if (e.off) { if ((e.sw ? X3 : X).falling(e, dt)) rm(e); continue; }
        if (e.alive) { e.doll.anchors(e.prev); e.pdt = dt; const y = e.pos.y; if (e.base) e.pos.y = y - e.base; if (e.pos.y < 0) e.pos.y = 0; e.anim.update(e.inp, dt); e.after?.(dt); e.body.base = e.base || 0; e.body.commit(e.pos); e.pos.y = y; }
        else { // power down: the lights stutter out, sparks run over it, it falls, it sleeps; it sinks when there are too many or it is old and unseen
          e.bodyT += dt; const t = e.bodyT, g = t < .9 ? (Math.random() < .5 ? 6 * (1 - t) : .3) : t < 2.6 ? 1.1 * (1 - (t - .9) / 1.7) * (.7 + .3 * Math.sin(t * 40)) : 0; e.body.glow(g); e.body.heat = g * (kh > 1 ? 1.6 : .5); if (t < 1.6 * kh && F?.spark) e.shock(dt); const moving = !e.doll.asleep; e.doll.base = e.base || 0; if (moving) e.doll.step(dt, G.physics); else if (e.anim.plates.list.some(q => q.loose && q.rest < .5) && t < 9) { e.anim.plates.update(dt); put(e); } const h = e.body.P[0], S = e.body.s; e.pos.set(h.x * S, 0, h.z * S); const w = e.body.P[e.pool === 'hunter' || e.pool === 'scout' || e.pool === 'stalker' || e.pool === 'architect' ? 0 : B.chest]; (e.wreckPos ||= V()).set(w.x * S, Math.max(0, w.y * S - .35 * kh) + (e.base || 0), w.z * S); if (e.base) e.pos.y = e.base; // smoke follows the fall
          sph.center.set(e.pos.x, .4 + (e.base || 0), e.pos.z); if (!e.keep && !e.sink && e.doll.asleep && t > 4 && (bodies > MAX_WRECKS || t > 75) && (bodies > MAX_WRECKS || !frustum.intersectsSphere(sph))) { e.sink = .001; bodies--; } if (e.sink) { e.sink += dt * .22 * kh; if (e.sink > .5 * kh * kh) { rm(e); continue; } }
          if (moving || e.sink) put(e);
        }
        e.body.boost(boostOf(e), Math.max(e.alive ? Math.max(calm, e.white || 0) : 0, e.kind === 'broken' && e.alive ? e.calm || 0 : 0)); // far away a light is thinner than a pixel: keep it readable
        const near = (G.mobile ? 6 : LOD_NEAR) * (kh > 1 ? 1.6 : e.pool === 'scout' ? .8 : 1) + (e.body.lod === 0 ? 1.5 : 0); e.body.show(d < near ? 0 : 1);
      }
      adapt.draw(list); X?.draw(dt, zoom); api.perf.ai += (T1 - T - api.perf.ai) * .05; api.perf.anim += (performance.now() - T1 - api.perf.anim) * .05;
    },
  };
  // ray vs tapered capsule (radius interpolated at the closest axis point). leaves hp = hit point, b = axis point
  function rayCap(o, d, A, Z, r0, r1) {
    a.subVectors(Z, A); const L2 = a.lengthSq(), wx = o.x - A.x, wy = o.y - A.y, wz = o.z - A.z, de = d.x * a.x + d.y * a.y + d.z * a.z, dw = d.x * wx + d.y * wy + d.z * wz, ew = a.x * wx + a.y * wy + a.z * wz; let s = 0; if (L2 > 1e-8) { const den = L2 - de * de; s = den > 1e-8 ? (ew - dw * de) / den : 0; s = Math.min(1, Math.max(0, s)); }
    let t = s * de - dw; if (t < 0) return -1; if (L2 > 1e-8) { s = Math.min(1, Math.max(0, (ew + t * de) / L2)); t = s * de - dw; } b.copy(A).addScaledVector(a, s); const r = r0 + (r1 - r0) * s, x = o.x + d.x * t - b.x, y = o.y + d.y * t - b.y, z = o.z + d.z * t - b.z, q = x * x + y * y + z * z; if (q > r * r) return -1; t -= Math.sqrt(r * r - q); if (t < 0) return -1; hp.copy(o).addScaledVector(d, t); return t;
  }
  if (S13) api.prompt = X3.api; else if (S12) api.clean = X3.api; else if (S11) api.tok = X3.api; else if (G.chapter === 10) api.stray = X3.api; else if (G.chapter === 9) api.evo = X3.api; else if (G.chapter === 8) api.old = X3.api; else if (S4) api.country = X3.api; else if (G.chapter === 7) G.one = X3.api; else if (S6) api.foundry = X3.api; else if (G.layout.decks) api.riders = X3.api; else if (X3) Object.assign(api, X3.api); return api;
}
