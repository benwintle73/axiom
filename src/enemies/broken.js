// The first machine Kade meets: a street assistant with one arm dead and half its shell gone. It limps up with its good hand out, the way it always did.
// It is slow, it is weak, and if you let it reach you it leans on you too hard. It teaches shooting and nothing else.
import * as THREE from 'three';
import { damp, wrap } from './pose.js';
const { clamp } = THREE.MathUtils, R = Math.random;
export const BROKEN = { hp: 72, walk: .62, reach: 1.25, dmg: 8, gap: 2.4 };
export function plead(e, dt) {
  const D = e.D, P = D.player, I = e.inp, pl = e.G.player; e.age += dt; e.stats.t += dt; e.dmgT = Math.max(0, e.dmgT - dt); if (e.age < dt * 2) e.hp = Math.min(e.hp, BROKEN.hp); e.shoveT = (e.shoveT ?? 1) - dt; e.want.set(0, 0, 0); let sp = 0, faceT = e.yaw, w = 0; I.aim = I.high = I.lean = I.slack = 0; I.crouch = .10; I.reload = -1; I.look.pitch = -.12;
  const d = Math.hypot(P.x - e.pos.x, P.z - e.pos.z), ky = Math.atan2(-(P.x - e.pos.x), -(P.z - e.pos.z)), arm = e.anim.arms2[1];
  if (!e.alerted) { // it stands where it stopped, looking at its own hand, until something moves
    e.scan += dt; I.look.yaw = e.yaw - .45 + Math.sin(e.scan * .5) * .25; I.look.pitch = -.42; w = .55; arm.p.set(.05, -.42, -.48); e.sense(dt); if (d < 7 && pl.alive) e.alertAt(P.x, P.z, .5, true); if (e.alerted) e.G.events.emit('broken:wake', { enemy: e, pos: e.pos });
  } else if (e.st === 'react') { e.reactT -= dt; I.look.yaw = ky; if (e.reactT <= 0) e.st = 'open'; }
  else {
    I.look.yaw = ky; faceT = ky; w = clamp((9 - d) / 4, .25, 1) * (e.stag > 0 ? .3 : 1); arm.p.set(-.10, -.10 + Math.sin(e.age * 2.1) * .03, -.92);
    if (d > BROKEN.reach) { e.pathT = (e.pathT || 0) - dt; if (e.nav.line(e.pos.x, e.pos.z, P.x, P.z)) { e.want.set(-Math.sin(ky), 0, -Math.cos(ky)); e.goal = null; } else { if (e.pathT <= 0) { e.pathT = 1.5; e.go(P.x, P.z, BROKEN.walk); } if (e.pathOk) e.follow(dt, .5); if (e.want.lengthSq() > .01) faceT = Math.atan2(-e.want.x, -e.want.z); } sp = BROKEN.walk * (.75 + .5 * Math.max(0, Math.sin(e.anim.phase * Math.PI * 2 + .6))); }
    else if (e.shoveT <= 0 && pl.alive && Math.abs(wrap(ky - e.yaw)) < .7) { e.shoveT = BROKEN.gap; e.push = .45; e.G.events.emit('broken:reach', { enemy: e, pos: e.pos }); }
    if (e.push > 0) { e.push -= dt; arm.p.z = -.75; if (e.push <= 0 && d < BROKEN.reach + .35 && pl.alive) { pl.damage(BROKEN.dmg, e.pos.clone()); pl.vel.x -= Math.sin(ky) * 3; pl.vel.z -= Math.cos(ky) * 3; e.anim.hitBody.v.x -= 2.4; } }
  }
  if (e.stag > 0) { e.stag -= dt; sp *= .2; } if (e.down > 0) { e.down -= dt; I.crouch = .5; I.stumble = Math.sin(Math.min(1, e.down) * Math.PI) * .8; } else I.stumble = 0;
  arm.w = damp(arm.w, w, 3.5, dt); { const dx = e.pos.x - P.x, dz = e.pos.z - P.z; if (d < .95 && d > .01) { e.want.x += dx / d; e.want.z += dz / d; sp = Math.max(sp, .8); } }
  e.vel.x = damp(e.vel.x, e.want.x * sp, 6, dt); e.vel.z = damp(e.vel.z, e.want.z * sp, 6, dt); e.advance(dt, .33); e.yaw += clamp(wrap(faceT - e.yaw), -1.1 * dt, 1.1 * dt); I.yaw = I.aimYaw = e.yaw; I.aimPitch = 0;
  // its light cannot decide what it is: the old white keeps coming through
  e.flick = (e.flick || 0) - dt; if (e.flick <= 0) { e.flick = .06 + R() * R() * .9; e.soft = R() < .45 ? .85 : .1; e.dim = R() < .25 ? .3 : 1; } e.calm = damp(e.calm || 0, e.soft, 14, dt); e.body.glow(3.2 * e.dim * (e.stag > .1 ? R() * 2 : 1)); e.body.heat = .8; if (R() < dt * .7) e.shock(9);
}
