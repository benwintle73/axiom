// Chapter 4: machines of the open country. They lose you when you are out of sight long enough, and go back to what they were doing. And once, all of them stop.
// events: alarm:raise{} alarm:clear{} truce{on}
import * as THREE from 'three';
import { damp, wrap } from './pose.js';
const { clamp } = THREE.MathUtils, R = Math.random, rr = (a, b) => a + (b - a) * R();
export const LOSE = { hidden: 6, away: 11, far: 26 };
export function createCountry(G, { dir, list }) {
  let lost = 0, alarm = false, truce = false, look = null; const E = G.events; E.on('weapon:fire', () => { lost = Math.min(lost, 0); });
  const isArch = e => e.pool === 'architect';
  function calm(e) {
    if (!e.alive || !e.alerted) return; dir.release(e); e.leaveCover(); Object.assign(e, { alerted: false, sees: false, seeAcc: 0, seeK: 0, smell: 0, ears: 0, role: e.pool === 'sentinel' ? null : e.kind, burst: 0, charge: 0, aimT: 0, called: false, callT: 0, wait2: 0, goal: null, wait: rr(.5, 2) }); e.cancelPath(); if (e.pool === 'hunter') { e.act = 'roam'; e.actT = 0; e.inp.jump = false; e.inp.shiver = 0; }
    if (e.pool === 'sentinel') { e.route ||= [[e.home.x, e.home.z], [e.pos.x, e.pos.z]]; e.st = 'patrol'; } else if (e.pool === 'scout') e.st = e.route ? 'patrol' : 'guard'; Object.assign(e.inp, e.pool === 'sentinel' ? { aim: 0, crouch: 0, lean: 0, high: 0 } : {});
  }
  const api = {
    calm() { for (const e of list) calm(e); dir.known = false; dir.seenT = 99; lost = 0; if (alarm) { alarm = false; E.emit('alarm:clear', {}); } }, get alarm() { return alarm; },
    truce(at) { truce = !!at; look = at || null; for (const e of list) { calm(e); e.white = truce ? 1 : 0; } if (truce) { dir.known = false; dir.seenT = 99; alarm = false; } E.emit('truce', { on: truce }); },
  };
  return {
    api, init(e) { e.white = 0; if (truce) e.white = 1; }, clear() { lost = 0; alarm = false; truce = false; },
    // everything has stopped to let something go by
    tick(e, dt) {
      if (!truce) return false; const I = e.inp, y = Math.atan2(-(look.x - e.pos.x), -(look.z - e.pos.z)); e.age += dt; e.vel.x = damp(e.vel.x, 0, 5, dt); e.vel.z = damp(e.vel.z, 0, 5, dt); e.stunT = 0; if (e.pool === 'hunter' && e.pos.y > 0) e.pos.y = Math.max(0, e.pos.y - 6 * dt); e.yaw += clamp(wrap(y - e.yaw) * (1 - Math.exp(-2.2 * dt)), -2 * dt, 2 * dt); I.yaw = e.yaw;
      if (e.pool === 'scout') { e.move(dt); I.power = 1; I.lit = 0; I.alt = e.aimY = e.alt; I.eyeYaw = y; I.eyePitch = -.1; e.beam.set(e.anim.eye, e.anim.dir, 0, 1, 1, 1, dt); }
      else { e.advance(dt, e.girth); I.look.yaw = y; I.look.pitch = -.05; if (e.pool === 'sentinel') Object.assign(I, { aim: damp(I.aim, 0, 5, dt), aimYaw: e.yaw, crouch: damp(I.crouch, 0, 5, dt), high: 0, lean: 0, slack: 0, stumble: 0, reload: -1 }); else Object.assign(I, { low: damp(I.low, 0, 4, dt), jump: false, limp: 0, shiver: 0, printK: 0 }); }
      e.body.glow(3.2); return true;
    },
    update(dt) {
      if (truce) return; let any = false, sees = false, d = 1e9; const P = G.player; for (const e of list) if (e.alive && !e.turned && !isArch(e) && e.alerted) { any = true; if (e.sees) sees = true; d = Math.min(d, Math.hypot(e.pos.x - P.pos.x, e.pos.z - P.pos.z)); }
      if (any && !alarm) { alarm = true; E.emit('alarm:raise', {}); } if (!any) { if (alarm) { alarm = false; E.emit('alarm:clear', {}); } lost = 0; return; }
      if (G.mission.noCalm) return; if (sees || !P.alive) lost = Math.max(0, lost - dt * 3); else lost += dt * (G.hide.hidden ? 1 : d > LOSE.far ? LOSE.hidden / LOSE.away : .35); if (lost > LOSE.hidden) api.calm();
    },
  };
}
