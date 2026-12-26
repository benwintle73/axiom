import * as THREE from 'three';
import { rnd } from './util.js';
// What a machine does when it is hit and when it dies. No blood: sparks, white ceramic chips, loose panels, smoke dark with burnt oil.
//  shield  a sheet of blue hexagons ripples out from the hit, nothing gets through     plate   a hard bright ricochet and a glowing dent
//  armour  ceramic chips and a few sparks                                                core    it opens: white heat, arcs, burning oil
const V = () => new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
export function createMachineFx(G, K) {
  const { events: E, camera, physics } = G, { spark, puff, arc, disc, amb, basis, cone, few, light } = K, clear = p => Math.min(1, Math.max(.2, p.distanceTo(camera.position) / 3.6)), glow = (p, s, l, r, g, b, a = 1) => { const n = clear(p); K.glow(p, s * n, l, r * n * n, g * n * n, b * n * n, a); }, flare = (p, s, l, n) => K.flare(p, s * clear(p), l, n), // at arm's length the light of it must not hide the thing itself
    P = V(), Nn = V(), R = V(), A = V(), B = V(), Z = V();
  const wet = p => !!K.flood?.wet(p.x, p.z), floorAt = p => K.ground(p.x, p.z, p.y + .05, .02), kindOf = e => e?.role0 || e?.kind || 'sentinel', far = p => p.distanceToSquared(camera.position) > 4900;
  // building blocks. basis(n) has to be called before any of them
  const sparksAt = (p, n, c, s0, s1, spread, life, h, fl) => { for (let i = 0; i < c * few; i++) { const k = Math.random(); spark(p, cone(n, spread, rnd(s0, s1)), rnd(life * .35, life), .0052, rnd(.014, .036), h[0] * (.7 + k * .6), h[1] * (.6 + k * .8), h[2] * (.5 + k), 10.5, 1.3, fl); } };
  const chips = (p, n, c, sp, sz, L, fl, tint = 1) => { for (let i = 0; i < c * few; i++) { const k = rnd(.55, 1.05) * L; puff(p, cone(n, .95, rnd(sp * .3, sp)), rnd(.7, 1.5), rnd(sz * .8, sz * 1.7), sz * .8, .78 * k * tint, .79 * k * tint, .77 * k * tint, 1, 2, 9.8, .5, 15, fl); } };
  const panels = (p, n, c, sp, L, fl) => { for (let i = 0; i < c * few; i++) { const w = Math.random() < .6, k = rnd(.6, 1) * L; puff(p, cone(n, 1.1, rnd(sp * .4, sp)), rnd(1.4, 2.6), rnd(.045, .12), .05, (w ? .74 : .09) * k, (w ? .75 : .095) * k, (w ? .74 : .10) * k, 1, 2, 9.8, .35, 11, fl); } };
  const oil = (p, n, c, sp, s1, L, life = 1.4, a = .7) => { for (let i = 0; i < Math.max(1, c * few); i++) { const k = rnd(.010, .026) + L * .022; puff(p, cone(n, .7, rnd(sp * .3, sp)), rnd(life * .6, life), s1 * .22, s1 * rnd(.7, 1.2), k, k * .94, k * .88, a, 0, -.45, 2.4, .9); } };
  const fire = (p, c, s) => { for (let i = 0; i < c * few; i++) { const k = Math.random(); A.set(rnd(-1, 1), rnd(.2, 1.4), rnd(-1, 1)).multiplyScalar(s * 1.4); puff(p, A, rnd(.22, .5), s * .25, s * rnd(.7, 1.1), 1.5 + k * 1.6, .16 + k * .30, .012 + k * .02, .7, 0, -1, 3, 1.5); } };
  const HOT = [12, 4.6, 1.1], WHITE = [11, 8.5, 5.5], COLD = [2.6, 6, 11], RED = [9, 1.6, .5];

  function classOf(e) { // the enemies' own words, read loosely
    const en = e.enemy || {}, h = en.lastHit || {}, w = `${e.part || ''} ${e.zone || ''} ${h.zone || ''} ${h.kind || ''} ${en.zone || ''}`.toLowerCase();
    if (/shield/.test(w)) return 'shield'; if (/core|reactor/.test(w)) return 'core'; if (/plate|visor|door|\bpad/.test(w)) return 'plate'; if (e.part === 'head' || /eye|sensor|optic/.test(w)) return 'head'; if (/limb|leg|arm\b|joint/.test(w)) return 'limb'; return 'armour';
  }
  function hit(e) {
    const p = e.point; if (!p || far(p)) return; if (e.normal) Nn.copy(e.normal); else Nn.copy(e.dir).negate(); if (Nn.lengthSq() < .1) Nn.set(0, 0, 1); basis(Nn); P.copy(p).addScaledVector(Nn, .03); const L = amb(p), fl = floorAt(p), c = classOf(e); R.copy(e.dir).addScaledVector(Nn, -2 * e.dir.dot(Nn)).lerp(Nn, .4).normalize();
    if (c === 'shield') { Z.copy(e.dir).negate(); disc(P, Z, .36, .30, 0, .55, 2.0, 4.6); glow(P, .2, .08, 1, 3, 6, 0); sparksAt(P, R, 8, 1.5, 6, .9, .3, COLD, fl); light(P, '#5fb0ff', 3.5, .09); }
    else if (c === 'plate') { flare(P, .34, .055, 6); glow(P, .3, .08, 10, 6.5, 3.5, .6); sparksAt(P, R, 30, 5, 14, .5, .5, WHITE, fl); disc(P, Nn, .055, 1.1, 2, 9, 2.2, .35); chips(P, Nn, 3, 4, .012, L * .35, fl); puff(P, cone(Nn, .3, .7), .5, .03, .2, .3 * L, .3 * L, .31 * L, .3); light(P, '#ffc080', 2.6, .05); }
    else if (c === 'core' || c === 'head') { flare(P, c === 'core' ? .42 : .26, .07, 7); glow(P, c === 'core' ? .9 : .4, .16, 9, 2.3, .45, .5); sparksAt(P, Nn, c === 'core' ? 30 : 18, 3, 11, .8, .65, HOT, fl); for (let i = 0; i < (c === 'core' ? 4 : 2); i++) { A.copy(P).add(B.set(rnd(.34), rnd(.34), rnd(.34))); arc(P, A, .010, .12, 3, 7, 12); } oil(P, Nn, 3, 1.4, .34, L); chips(P, Nn, 5, 5, .020, L, fl); panels(P, Nn, 1, 4, L, fl); light(P, '#ff9a50', c === 'core' ? 9 : 4, .1); }
    else if (c === 'limb') { sparksAt(P, R, 13, 2, 8, .7, .45, HOT, fl); chips(P, Nn, 4, 4, .014, L * .6, fl); for (let i = 0; i < 4 * few; i++) puff(P, cone(Nn, .7, rnd(.6, 2.6)), rnd(.5, .9), rnd(.005, .012), .008, .012, .011, .010, 1, 1, 9.8, .4, 6, fl); oil(P, Nn, 1, .8, .2, L, .8, .5); }
    else { glow(P, .16, .07, 9, 3.4, .9); sparksAt(P, R, 14, 2, 9, .75, .42, HOT, fl); chips(P, Nn, 14, 5.5, .019, L, fl); for (let i = 0; i < 2; i++) puff(P, cone(Nn, .4, rnd(.4, 1.2)), rnd(.4, .8), .03, rnd(.16, .26), .55 * L, .55 * L, .54 * L, .42); }
    if (e.killed) { sparksAt(P, e.dir, 18, 3, 12, .6, .7, HOT, fl); oil(P, e.dir, 2, 1.6, .4, L); panels(P, e.dir, 2, 5, L, fl); }
  }

  // ---- deaths: a burst now, then a tail that follows the wreck. Fixed slots, the oldest gives way
  const tails = Array.from({ length: 8 }, () => ({ e: null, kind: '', p: V(), t: 9, dur: 0, n: 0, next: 0, h: 1 })); let ti = 0;
  function burst(p, s, L, fl, blue) { basis(UP); flare(p, .7 * s, .08, 7); glow(p, 1.5 * s, .22, blue ? 3 : 11, blue ? 7 : 3.2, blue ? 13 : .6, .6); sparksAt(p, UP, 34 * s, 3, 11, 1.4, .95, HOT, fl); panels(p, UP, 8 * s, 6.5, L, fl); chips(p, UP, 12 * s, 7, .03, L, fl); fire(p, 6 * s, .42 * s); oil(p, UP, 5 * s, 2.2 * s, .8 * s, L, 2.0, .8); light(p, '#ff8a40', 15 * s, .18); }
  function death({ enemy, pos }) {
    const e = enemy || {}, k = kindOf(e), q = pos || e.pos; if (!q || far(q)) return; const h = Math.max(.25, (e.aimY || q.y + (k === 'hunter' ? .6 : 1.2)) - q.y), p = P.set(q.x, k === 'scout' && q.y > .8 ? q.y : q.y + h, q.z), L = amb(p), fl = floorAt(p);
    const T = tails[ti++ % 8]; T.e = enemy; T.kind = k; T.p.copy(p); T.t = T.n = 0; T.h = h; T.next = .05; T.dur = k === 'reaper' ? 9 : k === 'scout' ? 1.6 : k === 'hunter' ? 3.2 : 4.5;
    if (k === 'scout') burst(p, .75, L, fl, true); // pops in the air and rains down
    else if (k === 'hunter') { basis(UP); flare(p, .4, .07, 6); sparksAt(p, UP, 20, 2, 9, 1.3, .7, HOT, fl); panels(p, UP, 6, 5, L, fl); oil(p, UP, 3, 1.5, .5, L); light(p, '#ff7a40', 8, .12); }
    else if (k === 'reaper') { basis(UP); flare(p, .8, .09, 7); sparksAt(p, UP, 30, 4, 12, 1.2, .9, WHITE, fl); panels(p, UP, 5, 6, L, fl); light(p, '#ff9a50', 16, .2); }
    else { basis(UP); glow(p, .9, .16, 10, 2.5, .5, .6); sparksAt(p, UP, 22, 2, 9, 1.2, .8, HOT, fl); chips(p, UP, 8, 5, .028, L, fl); panels(p, UP, 3, 4.5, L, fl); oil(p, UP, 3, 1.4, .5, L); light(p, '#ff8a40', 7, .12); }
  }
  function tail(T, dt) {
    if (T.t >= T.dur) { T.e = null; return; } T.t += dt; if ((T.next -= dt) > 0) return; const e = T.e, u = T.t / T.dur; if (e && e.alive) { T.e = null; T.t = 99; return; }
    const c = e?.wreckPos || e?.pos, low = T.kind === 'reaper' ? .9 : .32; if (c) P.set(c.x, c.y + (T.kind === 'reaper' && T.t < 1.7 ? T.h : low), c.z); else P.copy(T.p).setY(low); if (far(P)) { T.next = .3; return; } const L = amb(P), fl = floorAt(P); basis(UP); T.n++;
    if (T.kind === 'reaper' && T.t < 1.7) { // three failures, each worse, then the core goes
      T.next = [.42, .34, .30, .26, .22][T.n % 5]; A.copy(P).add(B.set(rnd(.7), rnd(.7), rnd(.7))); if (T.t > 1.38) { T.t = 1.71; T.next = .12; burst(P, 2.3, L, fl); disc(Z.set(P.x, fl + .04, P.z), UP, 6.5, .7, 1, 2.2, .45, .06); fire(P, 16, 1.1); oil(P, UP, 12, 4, 2.2, L, 3.4, .85); G.player.addTrauma?.(.5 * Math.max(0, 1 - P.distanceTo(camera.position) / 25)); return; }
      flare(A, .5, .08, 6); sparksAt(A, UP, 18, 3, 11, 1.3, .7, HOT, fl); arc(P, A, .02, .14, 3, 7, 12); fire(A, 3, .4); light(A, '#ff9a50', 12, .12); return; }
    if (T.kind === 'hunter' && T.t < .9) { T.next = rnd(.05, .12); A.copy(P).add(B.set(rnd(.55), rnd(-.1, .35), rnd(.55))); arc(P, A, .012, .1, 3, 7, 12); sparksAt(A, UP, 4, 1, 5, .9, .4, COLD, fl); if (T.n % 3 === 0) light(P, '#8fc4ff', 4, .06); return; } // the current runs out through its legs
    T.next = rnd(.10, .2) * (1 + u) * (T.kind === 'reaper' ? .8 : 1.3) / Math.max(.6, few); const s = T.kind === 'reaper' ? 1.5 : T.kind === 'scout' ? .6 : 1.05; oil(A.copy(P).add(B.set(rnd(.15), 0, rnd(.15))), UP, 1, 1.1 * s, s, L, 1.9 * s + .5, .8 * (1 - u)); if (Math.random() < .3 * (1 - u)) { sparksAt(P, UP, 6, 1, 5, .9, .5, HOT, fl); light(P, '#ffb070', 2.5, .06); } if (T.kind === 'reaper' && Math.random() < .6) fire(P, 2, .5 * (1 - u) + .15);
  }

  E.on('enemy:hit', hit); E.on('enemy:death', death);
  const at = (e, up = 0) => { const n = e?.enemy, q = e?.pos || n?.pos; return q ? P.set(q.x, e?.pos ? q.y : (n.aimY || q.y + 1.2) + up, q.z) : null; };
  E.on('shield:break', e => { const p = at(e); if (!p) return; Z.copy(camera.position).sub(p).normalize(); disc(p, Z, 1.5, .55, 0, 1.6, 5, 11); glow(p, 1.8, .2, 2.5, 6, 12, .5); basis(UP); for (let i = 0; i < 26 * few; i++) puff(A.copy(p).add(B.set(rnd(.5), rnd(.8), rnd(.5))), cone(UP, 1.4, rnd(1, 4.5)), rnd(.5, 1.1), rnd(.02, .05), .01, .6, 1.6, 3.2, .8, 2, 9.8, .8, 14, 0); sparksAt(p, UP, 16, 2, 8, 1.4, .5, COLD, 0); light(p, '#6fc0ff', 14, .16); });
  E.on('reaper:plate', e => { const p = at(e); if (!p) return; const L = amb(p), fl = floorAt(p); Z.copy(camera.position).sub(p).setY(.8).normalize(); basis(Z); flare(p, .7, .08, 7); sparksAt(p, Z, 34, 4, 14, .9, .9, WHITE, fl); panels(p, Z, 11, 7, L, fl); chips(p, Z, 14, 7, .035, L, fl); oil(p, Z, 3, 2, .6, L); light(p, '#ffb070', 14, .14); });
  let ch = null, chT = 0, chD = 1; E.on('reaper:charge', e => { ch = e.enemy; chT = 0; chD = e.t || 1.2; });
  E.on('reaper:fire', e => { ch = null; const p = at(e); if (p) { flare(p, 1.1, .09, 7); glow(p, 2.4, .2, 14, 3, 1, 1); light(p, '#ff5a30', 22, .16); } });
  E.on('scout:spot', e => { const p = at(e); if (p) glow(p, .9, .3, 12, 1.2, .5, 1); });
  E.on('hunter:leap', e => { const n = e.enemy?.pos; if (!n || far(n)) return; P.set(n.x, n.y + .05, n.z); basis(UP); if (wet(P)) return; const L = amb(P); for (let i = 0; i < 6 * few; i++) puff(P, cone(UP, 1.6, rnd(.8, 2.4)), rnd(.5, .9), .08, rnd(.3, .5), .42 * L, .40 * L, .37 * L, .45, 0, 0, 3.4); sparksAt(P, UP, 6, 2, 6, 1.5, .3, HOT, n.y); });
  E.on('flush:drop', e => { const p = at(e); if (p) glow(p, .5, .25, 12, 2, .6, .5); });
  E.on('flush:burst', e => { const p = at(e); if (!p) return; p.y = Math.max(p.y, .15); const L = amb(p); burst(p, 1.5, L, 0); if (wet(p)) return; disc(Z.set(p.x, .05, p.z), UP, e.r || 4, .5, 1, 2.2, .45, .06); for (let i = 0; i < 10 * few; i++) puff(p, cone(UP, 2, rnd(2, 6)), rnd(.9, 1.8), .2, rnd(.8, 1.5), .4 * L, .38 * L, .35 * L, .5, 0, -.1, 2.6); });
  // the lift jerks: dust sifts out of the ceiling, a few sparks run down the wall
  const jolt = n => { const c = camera.position, L = amb(c) * .6 + .1; basis(UP); for (let i = 0; i < n * few; i++) { P.set(c.x + rnd(1.3), c.y + 1.1, c.z + rnd(1.5)); puff(P, A.set(rnd(.1), -.2, rnd(.1)), rnd(1.4, 2.6), .05, rnd(.2, .4), .5 * L, .49 * L, .46 * L, .22, 0, .25, 1.5); } P.set(c.x + (Math.random() < .5 ? 1.5 : -1.5), c.y + .8, c.z + rnd(1)); sparksAt(P, UP, 7, .5, 2.5, 1.2, .8, HOT, 0); };
  E.on('ride:start', () => jolt(12)); E.on('ride:stop', () => jolt(16));
  E.on('mission:stage', () => { for (const T of tails) { T.t = 99; T.e = null; } ch = null; });
  let acc = 0;
  return { hit, death, classOf, burst, update(dt) {
    for (const T of tails) if (T.t < T.dur) tail(T, dt);
    if (ch) { chT += dt; if (!ch.alive || chT > chD + 1) ch = null; else if ((acc += dt) > .045) { acc = 0; const k = Math.min(1, chT / chD), q = ch.pos; P.set(q.x, ch.aimY || q.y + 1.5, q.z); glow(P, .3 + k * .9, .09, 5 + 10 * k, 1.4 + 2 * k, .4 + k, k, .5); basis(UP); for (let i = 0; i < 2; i++) { A.set(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalize(); B.copy(A).multiplyScalar(-3.2); A.multiplyScalar(.9).add(P); spark(A, B, .28, .004, .05, 9, 2, .6, 0, .5, -9); } } } } };
}
