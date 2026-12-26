// Chapter 10: machines that nobody speaks to any more. Frozen, stiff, drawn to whatever is warm. They do not stop for anybody now, so each one shows its hand first: the lamp goes from red to white, and the ice on it cracks.
// api: stray.warm(p | null)  where the heat is   stray.wake(squad)  stray.settle(e)  it has come to the fire and stays   stray.lamp  the one that is about to shoot   stray.miss()  what is left of the pause
//      stray.tin(x, z, yaw°)  the one that is ours: .rest 1 it has given its battery away, .gone() it walks off   stray.guest  the big one from the hill, let in once; .job { x, z, dive } sends it under, .slow it limps   stray.lie(e)  goes and lies down in the warm
// events: guest:in guest:dive guest:up guest:out   stray:lamp{enemy,pos} stray:crack{enemy,pos,arm} stray:wake{enemy} stray:warm{enemy,n}
import { damp, wrap } from './pose.js';
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, R = Math.random, TELL = .7;
export function createStrays(G, { dir, nav, list, pool, rm }) {
  const E = G.events, V = new G.THREE.Vector3(), at = (x, z) => G.layout.land.at(x, z); let fire = null, n = 0, times = 0;
  const free = e => { dir.release(e); e.leaveCover?.(); e.cancelPath?.(); Object.assign(e, { goal: null, burst: 0, charge: 0, role: null, stunT: 0 }); };
  const still = (e, dt, k = 6) => { e.vel.x = damp(e.vel.x, 0, k, dt); e.vel.z = damp(e.vel.z, 0, k, dt); };
  const api = {
    lamp: null, get settled() { return n; }, warm(p) { fire = p; },
    wake(squad) { const P = G.player.pos; for (const e of list) if (e.alive && e.asleep && (!squad || e.squad === squad)) { e.asleep = false; e.stiff = 4.5; e.alertAt?.(P.x, P.z, .8 + R() * 1.4, true); E.emit('stray:wake', { enemy: e }); } },
    tin(x, z, yaw = 0) {
      let e = list.find(q => q.squad === 'tin' && q.alive); if (!e) { e = G.enemies.spawn({ kind: 'sentinel', pos: [x, at(x, z), z], yaw: yaw * Math.PI / 180, squad: 'tin', mode: 'guard', kit: {}, mods: {} }); if (!e) return null; e.turn(9999); }
      free(e); e.pos.set(x, at(x, z), z); e.yaw = e.home9 = yaw * Math.PI / 180; e.ours = 1; e.rest = 0; e.leave = null; e.asleep = false; e.stiff = 0; e.watch = true; e.gone = () => { e.leave = { x: e.pos.x + 5.5, z: e.pos.z + 9, t: 0 }; }; return e;
    },
    get guest() { return list.find(q => q.squad === 'guest' && q.alive) || null; },
    lie(e) { if (!fire) return; const a = n * 1.25 + 1.2; e.turned = 9999; api.settle(e, { x: fire.x + Math.sin(a) * 1.9, z: fire.z + Math.cos(a) * 1.7 }); n++; },
    settle(e, spot) { free(e); e.drawn = spot; e.drawnT = 0; },
    // the first three times there is still the breath of it, and nothing behind the breath
    miss() { times++; if (times > 3) return false; E.emit('hesitate:half', { n: times }); return false; }, get missed() { return times; },
  };
  E.on('enemy:hit', p => {
    const e = p.enemy; if (!e) return; if (e.asleep) api.wake(e.squad);
    if (e.pool === 'sentinel' && e.ice > 0 && (p.part === 'limb' || p.part === 'arm' || p.zone === 'padR' || p.part === 'torso' && R() < .22)) { e.ice -= .5; if (e.ice <= 0 && e.lock !== undefined) { e.lock = 7; dir.release(e); e.charge = e.burst = 0; } E.emit('stray:crack', { enemy: e, pos: e.pos, arm: e.ice <= 0 }); }
  });
  const pathTo = (e, x, z, sp, dt) => { // over the snow to somewhere, round what is in the way
    if (!e.walkReq) e.walkReq = { live: false }; const q = e.walkReq, d = Math.hypot(x - e.pos.x, z - e.pos.z); if ((e.pathT = (e.pathT || 0) - dt) <= 0 && !q.live) { e.pathT = 1.1; q.x0 = e.pos.x; q.z0 = e.pos.z; q.x1 = x; q.z1 = z; q.danger = 0; q.cb = o => { e.way = o ? o.slice() : null; }; nav.request(q); }
    const w = e.way; let tx = x - e.pos.x, tz = z - e.pos.z; if (w?.length) { while (w.length > 2 && Math.hypot(w[0] - e.pos.x, w[1] - e.pos.z) < .6) w.splice(0, 2); tx = w[0] - e.pos.x; tz = w[1] - e.pos.z; } const l = Math.hypot(tx, tz) || 1, v = Math.min(sp, d * 1.4); e.vel.x = damp(e.vel.x, tx / l * v, 5, dt); e.vel.z = damp(e.vel.z, tz / l * v, 5, dt); return d;
  };
  // ---- nobody here can hurt the two that came to help
  for (const e of pool) { const damage = e.damage; e.damage = function (n, i) { return this.ours ? false : damage.call(this, n, i); }; }
  // ours: it stands where it was put, looks at you when you are near, sinks down once it has nothing left to run on
  function tinTick(e, dt) {
    const I = e.inp, P = G.player.pos, dx = P.x - e.pos.x, dz = P.z - e.pos.z, d = Math.hypot(dx, dz); e.age += dt; e.dim = damp(e.dim ?? 1, e.rest ? 0 : 1, .5, dt); let y = d < 9 && !e.rest ? Math.atan2(-dx, -dz) : e.home9, go = false;
    if (e.leave) { const q = e.leave; q.t += dt; go = pathTo(e, q.x, q.z, 1.25, dt) > .6; if (go) y = Math.atan2(-e.vel.x, -e.vel.z); if (!go || q.t > 14) { e.ours = 0; rm(e); return; } } else still(e, dt);
    e.yaw += clamp(wrap(y - e.yaw) * (1 - Math.exp(-3 * dt)), -2 * dt, 2 * dt); I.yaw = e.yaw; e.advance(dt, e.girth); I.look.yaw = d < 9 && !go ? Math.atan2(-dx, -dz) : e.yaw; I.look.pitch = go ? -.08 : -.5 * (1 - e.dim) + clamp((G.player.eyePos.y - e.pos.y - 1.7) / Math.max(d, 1), -.4, .4) * e.dim;
    Object.assign(I, { aim: damp(I.aim, 0, 6, dt), aimYaw: e.yaw, crouch: damp(I.crouch, e.rest ? 1 : 0, 1.2, dt), high: 0, lean: 0, slack: .15 + .5 * (1 - e.dim), stumble: 0, reload: -1 }); e.body.glow(.25 + 5.5 * e.dim);
  }
  // the guest: in from the tunnel on two feet, stooping; down on all fours into the water; out the way it came
  const ARM = { hang: new G.THREE.Vector3(.17, -1.30, -.12) }, LOOK = new G.THREE.Vector3();
  function guestTick(e, dt) {
    const I = e.inp, P = G.player, g = e.part9 ||= { n: 'in', t: 0, x: e.pos.x, z: e.pos.z }; g.t += dt; e.age += dt; Object.assign(I, { top: false, air: false, wall: undefined, wind: 0, slam: 0, still: false, last: false, sit: 0, gripK: 0, arms: ARM.hang }); if (e.up) { e.up = false; e.nrm.set(0, 1, 0); e.frame(0, 1); e.place(); e.anim.reset(I.pos, e.yaw); } const slow = e.slow ? .55 : 1, dx = P.pos.x - e.pos.x, dz = P.pos.z - e.pos.z;
    let cloak = 0, yaw = Math.atan2(-dx, -dz), stand = 1, low = 0, glow = 1.3; const next = k => { g.n = k; g.t = 0; }, reach = (x, z, v) => { const d = pathTo(e, x, z, v * slow, dt); if (d > .35) yaw = Math.atan2(-e.vel.x, -e.vel.z); return d; }; I.limp = e.slow && Math.hypot(e.vel.x, e.vel.z) > .3 ? .45 : 0;
    if (g.n === 'in') { if (!g.told) { g.told = 1; e.cloak = 1; E.emit('guest:in', { pos: e.pos }); } cloak = g.t < .8 ? 1 : 0; still(e, dt); if (e.job) next('walk'); }
    else if (g.n === 'walk') { if (reach(e.job.x, e.job.z, 1.5) < .5) { next('down'); E.emit('guest:dive', { pos: e.pos }); } }
    else if (g.n === 'down') { still(e, dt); yaw = e.yaw; stand = 1 - ss(g.t / 1.4); low = ss((g.t - .6) / 1.2); glow = .3; I.lean = .7 * ss(g.t / 1.4); if (g.t > 5.2 / slow) { next('up'); E.emit('guest:up', { pos: e.pos }); } }
    else if (g.n === 'up') { still(e, dt); stand = ss(g.t / 1.6); low = 1 - stand; if (g.t > 4.2) next('out'); }
    else if (reach(g.x, g.z, 1.3) < .6 || g.t > 16) { cloak = 1; if (e.cloak > .97) { E.emit('guest:out', {}); e.ours = 0; rm(e); return; } }
    I.stand = stand; I.low = low; if (g.n !== 'down') I.lean = .2; e.pos.x += e.vel.x * dt; e.pos.z += e.vel.z * dt; const m = 2 * dt; e.yaw += clamp(wrap(yaw - e.yaw), -m, m); I.yaw = e.yaw; e.nrm.set(0, 1, 0); e.frame(dt, 1 - Math.exp(-12 * dt)); e.place(); e.lookAt.copy(g.n === 'down' ? LOOK.set(e.pos.x - Math.sin(e.yaw), e.pos.y, e.pos.z - Math.cos(e.yaw)) : LOOK.set(P.pos.x, P.pos.y + 1.5, P.pos.z)); e.cloak += clamp(cloak - e.cloak, -dt * .8, dt * .8); e.veil(dt); e.body.glow(glow * (1 - e.cloak));
  }
  return {
    api,
    init(e, o) { if (e.pool !== 'stalker') { e.base = at(e.pos.x, e.pos.z); if (e.pool !== 'scout') e.pos.y = e.base; } else e.base = 0; Object.assign(e, { asleep: !!o.asleep, stiff: o.asleep ? 0 : 1.5, ice: 1, lock: 0, tell: TELL, lit9: 0, drawn: null, white: 0, seen9: false, way: null }); Object.assign(e, { ours: o.guest ? 1 : 0, part9: null, job: null, slow: 0, leave: null, rest: 0, dim: 1, gone: null, watch: false }); if (o.guest) e.turned = 9999; if (e.walkReq) e.walkReq.dead = e.walkReq.live; e.walkReq = null; },
    clear() { n = 0; api.lamp = null; for (const e of pool) { e.ours = 0; e.asleep = false; e.watch = false; e.drawn = null; e.tell = 0; } },
    tick(e, dt) {
      if (e.pool === 'stalker') { guestTick(e, dt); return true; } if (e.squad === 'tin' && e.ours) { tinTick(e, dt); return true; }
      const I = e.inp, P = G.player.pos, scout = e.pool === 'scout', dog = e.pool === 'hunter'; if (e.lock > 0) { e.lock -= dt; e.charge = e.burst = 0; dir.release(e); }
      if (e.stunT > 0) return false;
      if (e.turned && !e.drawn && fire && !scout) { const a = n * 1.1 + 2.2; api.settle(e, { x: fire.x + Math.sin(a) * 2.6, z: fire.z + Math.cos(a) * 2.2 }); n++; for (const q of list) if (q !== e && q.alive && !q.drawn && !q.asleep && q.pool !== 'scout' && Math.hypot(q.pos.x - e.pos.x, q.pos.z - e.pos.z) < 26) { const b = n * 1.1 + 2.2; q.turned = true; api.settle(q, { x: fire.x + Math.sin(b) * 2.6, z: fire.z + Math.cos(b) * 2.2 }); n++; } }
      if (e.asleep) { e.age += dt; still(e, dt); e.advance(dt, e.girth); if (dog) Object.assign(I, { low: 1, jump: false, limp: 0, shiver: .25 + .25 * Math.sin(e.age * 5 + e.id), printK: 0 }); else { I.look.yaw = e.yaw; I.look.pitch = -.5; Object.assign(I, { aim: 0, aimYaw: e.yaw, crouch: .8, high: 0, lean: 0, slack: .3, stumble: 0, reload: -1 }); } e.body.glow(.10 + .08 * Math.sin(e.age * .7 + e.id)); if (Math.hypot(P.x - e.pos.x, P.z - e.pos.z) < (G.player.crouch > .5 ? 2.2 : 5.5) && G.player.speed > .6) api.wake(e.squad); return true; }
      if (e.drawn) { // come in to the fire
        e.age += dt; e.drawnT += dt; const s = e.drawn, d = pathTo(e, s.x, s.z, dog ? 2.6 : 1.5, dt), go = d > .7; if (!go) still(e, dt); if (!go && !e.told9) { e.told9 = 1; E.emit('stray:warm', { enemy: e, n }); } const y = go ? Math.atan2(-e.vel.x, -e.vel.z) : fire ? Math.atan2(-(fire.x - e.pos.x), -(fire.z - e.pos.z)) : e.yaw; e.yaw += clamp(wrap(y - e.yaw) * (1 - Math.exp(-4 * dt)), -3 * dt, 3 * dt); I.yaw = e.yaw; e.advance(dt, e.girth);
        if (dog) Object.assign(I, { low: damp(I.low || 0, go ? 0 : 1, 2, dt), jump: false, limp: 0, shiver: 0, printK: 0 }); else { I.look.yaw = e.yaw; I.look.pitch = go ? -.1 : -.35; Object.assign(I, { aim: damp(I.aim, 0, 4, dt), aimYaw: e.yaw, crouch: damp(I.crouch, go ? 0 : .5, 2, dt), high: 0, lean: 0, slack: .2, stumble: 0, reload: -1 }); } e.body.glow(1.2); return true;
      }
      if (e.stiff > 0) { e.stiff -= dt; I.stumble = Math.max(I.stumble || 0, .3 * ss(e.stiff / 4)); e.vel.multiplyScalar(1 - .55 * ss(e.stiff / 4) * Math.min(1, dt * 60) * .12); } return false;
    },
    update(dt) {
      let best = null; for (const e of list) {
        if (!e.alive || e.pool === 'scout' || e.pool === 'stalker') continue; const y0 = e.base || 0; e.base = Math.abs(y0 - at(e.pos.x, e.pos.z)) > 2 ? at(e.pos.x, e.pos.z) : damp(y0, at(e.pos.x, e.pos.z), 14, dt); if (!e.enter && !(e.inp.air > 0) && !e.inp.jump) e.pos.y = e.base; if (e.asleep || e.drawn || e.turned) { e.white = 0; continue; }
        const on = e.charge > .02 || e.burst > 0 || e.pool === 'hunter' && (e.act === 'wind' || e.act === 'crouch'); if (on && !e.lit9) { e.lit9 = 1; E.emit('stray:lamp', { enemy: e, pos: V.set(e.pos.x, e.pos.y + 1.6, e.pos.z).clone() }); } if (!on && !e.burst) e.lit9 = 0; e.white = damp(e.white, on ? 1 : 0, on ? 22 : 7, dt); if (on) best = e;
      } api.lamp = best;
    },
  };
}
