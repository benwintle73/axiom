// Chapter 8: machines from before. They are what they were on the first night: white, blue lamps, the old manners, and no idea of any other way to do it.
// They come one at a time and in the open, they say what they are about to do, and one order still reaches every one of them.
// api: old.stop()  all of them, for good   old.wake(squad)  those that stood in the snow begin   old.phrase  what one says (events: old:say {enemy, k})
import { damp, wrap } from './pose.js';
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, R = Math.random;
export const SAY = ['x_who', 'x_o2', 'x_o3', 'x_who', 'x_o4', 'x_o5'];
export function createOld(G, { dir, list }) {
  const E = G.events, at = (x, z) => G.layout.land.at(x, z); let off = false, t = 0, sayT = 0, n = 0;
  const halt = e => { dir.release(e); e.leaveCover?.(); e.cancelPath?.(); Object.assign(e, { goal: null, burst: 0, charge: 0, aimT: 0, role: null, stunT: 0, still: true, stillT: 0, lag: ((e.id * .618) % 1) * 1.4 }); };
  const api = { get stopped() { return off; }, stop() { off = true; t = 0; dir.known = false; dir.seenT = 99; for (const e of list) if (e.alive) halt(e); E.emit('old:stop', {}); }, wake(squad) { const P = G.player.pos; for (const e of list) if (e.alive && e.asleep && (!squad || e.squad === squad)) { e.asleep = false; e.alertAt?.(P.x, P.z, .4 + R() * 1.6, true); } } };
  E.on('enemy:hit', p => { if (p.enemy?.asleep) api.wake(p.enemy.squad); });
  return {
    api, init(e, o) { e.white = 0; e.still = false; e.asleep = !!o.asleep; if (off) halt(e); }, clear() { off = false; for (const e of list) { e.still = e.asleep = false; e.white = 0; } },
    tick(e, dt) {
      if (!e.still && !e.asleep) return false; const I = e.inp, P = G.player.pos; e.age += dt; e.stunT = 0; e.vel.x = damp(e.vel.x, 0, 6, dt); e.vel.z = damp(e.vel.z, 0, 6, dt); I.yaw = e.yaw;
      if (e.asleep) { e.advance(dt, e.girth); I.look.yaw = e.yaw; I.look.pitch = -.38; Object.assign(I, { aim: 0, aimYaw: e.yaw, crouch: 0, high: 0, lean: 0, slack: .25, stumble: 0, reload: -1 }); e.body.glow(.12 + .1 * Math.sin(e.age * .9 + e.id)); return true; }
      // told to: the weapon goes down, the head turns to whoever turned the key, the light goes from blue to white, and out
      e.stillT += dt; const q = e.stillT - e.lag, y = Math.atan2(-(P.x - e.pos.x), -(P.z - e.pos.z)); if (q < 0) { e.advance(dt, e.girth); return true; } e.white = Math.max(e.white, ss(q / .8)); const low = ss((q - 4.2) / 2.2);
      if (e.pool === 'scout') { e.alt = damp(e.alt, .35, .55, dt); e.move(dt); I.power = 1 - low; I.lit = 0; I.alt = e.aimY = e.alt; I.eyeYaw = y; I.eyePitch = -.1; e.beam.set(e.anim.eye, e.anim.dir, 0, 1, 1, 1, dt); }
      else { e.yaw += clamp(wrap(y - e.yaw) * (1 - Math.exp(-1.6 * dt)), -1.4 * dt, 1.4 * dt) * (1 - low); e.advance(dt, e.girth); I.look.yaw = y; I.look.pitch = -.04 - .42 * low; if (e.pool === 'sentinel') Object.assign(I, { aim: damp(I.aim, 0, 4, dt), aimYaw: e.yaw, crouch: damp(I.crouch, 0, 4, dt), high: 0, lean: 0, slack: .30 * low, stumble: 0, reload: -1 }); else Object.assign(I, { low: damp(I.low || 0, .7 * low, 3, dt), jump: false, limp: 0, shiver: 0, printK: 0 }); }
      e.body.glow(3.2 * (1 - low) + .1); return true;
    },
    update(dt) {
      t += dt; sayT -= dt; const P = G.player.pos; let who = null, bd = 26; for (const e of list) { if (!e.alive || e.pool === 'scout') continue; if (!e.enter && !(e.inp.air > 0) && !e.inp.jump) e.pos.y = damp(e.pos.y, at(e.pos.x, e.pos.z), 14, dt); if (e.still || e.asleep || !e.alerted || e.pool !== 'sentinel') continue; const d = Math.hypot(e.pos.x - P.x, e.pos.z - P.z); if (d < bd) { bd = d; who = e; } }
      if (who && sayT <= 0) { sayT = 7 + R() * 5; E.emit('old:say', { enemy: who, k: SAY[n++ % SAY.length], pos: who.pos }); }
    },
  };
}
