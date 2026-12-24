// Chapter 6: machines that have a job. They all stop and look at you when the line does. And the parts of the big one that a bullet can find.
import { damp, wrap } from './pose.js';
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export function createFoundry(G, { list, pool }) {
  let t = 0; for (const e of pool) if (e.pool === 'stalker') e.turn = e.turnSide;
  const api = {
    // every head turns: they stand, and look at you, and do nothing. off: they begin
    stare(on) { t = 0; for (const e of list) if (e.alive && !e.turned) { e.watch = on; if (!on) continue; G.enemies.dir.release(e); e.leaveCover?.(); e.goal = null; e.cancelPath?.(); e.burst = e.charge = e.aimT = 0; e.turnWait = .15 + ((e.id * .618) % 1) * 1.1; } }, 
    // n of those that stand and look begin after all, the nearest first
    release(n) { const P = G.player.pos, q = list.filter(e => e.alive && e.watch && !e.turned).sort((a, b) => Math.hypot(a.pos.x - P.x, a.pos.z - P.z) - Math.hypot(b.pos.x - P.x, b.pos.z - P.z)).slice(0, n); for (const e of q) { e.watch = false; e.alert?.(P); } return q.length; },
  };
  return {
    api, init(e, o) { e.watch = !!o.watch; e.turnWait = .1; }, clear() { for (const e of list) e.watch = false; }, update(dt) { t += dt; },
    tick(e, dt) {
      if (!e.watch) return false; const P = G.player.pos, I = e.inp, y = Math.atan2(-(P.x - e.pos.x), -(P.z - e.pos.z)); e.age += dt; e.vel.x = damp(e.vel.x, 0, 7, dt); e.vel.z = damp(e.vel.z, 0, 7, dt); e.stunT = 0; const on = t > e.turnWait; if (e.pool === 'hunter' && e.pos.y > 0) e.pos.y = Math.max(0, e.pos.y - 6 * dt);
      if (on) e.yaw += clamp(wrap(y - e.yaw) * (1 - Math.exp(-1.5 * dt)), -1.1 * dt, 1.1 * dt); I.yaw = e.yaw;
      if (e.pool === 'scout') { e.move(dt); I.power = 1; I.lit = 1; I.alt = e.aimY = e.alt; I.eyeYaw = on ? y : e.yaw; I.eyePitch = -.12; e.beam.set(e.anim.eye, e.anim.dir, 0, 1, 1, 1, dt); }
      else { e.advance(dt, e.girth); if (on) I.look.yaw = y; I.look.pitch = -.03; if (e.pool === 'sentinel') Object.assign(I, { aim: damp(I.aim, 0, 5, dt), aimYaw: e.yaw, crouch: damp(I.crouch, 0, 5, dt), high: 0, lean: 0, slack: 0, stumble: 0, reload: -1 }); else Object.assign(I, { low: damp(I.low || 0, 0, 4, dt), jump: false, limp: 0, shiver: 0, printK: 0 }); }
      return true;
    },
    ray(o, d, best) { return G.goliath?.ray(o, d, best) || null; },
  };
}
