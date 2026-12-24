// The Titan that walks with the road. The train stands at the origin, so its body holds a station beside or above the train while its planted feet are carried away towards the tail and it steps them forward again.
//   mode: off | far (beside the road, not interested) | walk | listen | strike     send(x, z, speed): where it should be. It keeps walking whatever the mode
import * as THREE from 'three'; import { Titan, TITAN as T } from './titan.js'; import { damp } from './pose.js';
const { clamp, smoothstep: ss } = THREE.MathUtils, ORDER = [0, 3, 1, 2], STEP = .82;
export class RoadTitan extends Titan {
  constructor(G) { super(G); this.at = [0, 0, 3]; this.mood = 'far'; this.gap = [5.5, 3.4]; }
  start(x, z) { this.pos.set(x, 0, z); this.yaw = 0; this.at = [x, z, 3]; for (const l of this.legs) { this.home(l, 0, l.p); l.p.z += (l.i % 2 - .5) * 3; l.to.copy(l.p); l.n = 0; l.on = true; } this.lifted = null; this.fall = this.k = 0; this.heard = 0; this.mode = 'far'; this.t = 0; this.deaf = false; this.solve(0); }
  send(x, z, v = 3) { this.at = [x, z, v]; }
  // from now on it listens, every few steps
  hunt(on = true) { this.mode = on ? 'walk' : 'far'; this.t = 0; this.heard = 0; this.dur = 4.5; }
  strikeAt(x, z, then) { this.mode = 'strike'; this.t = 0; this.hitDone = false; this.aim.set(x, 0, z); this.then = then; this.G.events.emit('titan:heard', { pos: this.aim.clone(), dur: T.warn, r: T.blast, told: true }); }
  update(dt) {
    if (this.mode === 'off' || !(dt > 0)) return; const G = this.G, P = G.player, v = G.road.v; this.t += dt;
    { const dx = this.at[0] - this.pos.x, dz = this.at[1] - this.pos.z, d = Math.hypot(dx, dz), sp = Math.min(this.at[2], d * .5); this.sp = damp(this.sp || 0, sp, .8, dt); if (d > .01) { this.pos.x += dx / d * this.sp * dt; this.pos.z += dz / d * this.sp * dt; } }
    if (this.mode === 'walk') { if (this.t > this.dur) { this.mode = 'listen'; this.t = 0; this.heard = 0; this.dur = this.gap[1] + Math.random() * .8; G.events.emit('titan:listen', { on: true }); } }
    else if (this.mode === 'listen') {
      const quiet = this.deaf || this.t < T.grace; if (!quiet && P.alive && P.speed > .5) this.heard += dt * (P.crouch > .5 ? .22 : .85) * Math.min(1.4, P.speed / 3); else this.heard = Math.max(0, this.heard - dt * .25);
      if (this.heard >= 1) { this.mode = 'strike'; this.t = 0; this.hitDone = false; this.aim.copy(P.pos).addScaledVector(P.vel, .2).setY(0); this.then = null; G.events.emit('titan:heard', { pos: this.aim.clone(), dur: T.warn, r: T.blast }); }
      else if (this.t > this.dur) { this.mode = 'walk'; this.t = 0; this.dur = this.gap[0] + Math.random(); this.heard = 0; G.events.emit('titan:listen', { on: false }); }
    } else if (this.mode === 'strike') {
      if (this.t > T.warn && !this.hitDone) { this.hitDone = true; const d = Math.hypot(P.pos.x - this.aim.x, P.pos.z - this.aim.z), hit = d < T.blast; if (hit) P.damage(T.dmg * (1 - .4 * d / T.blast) * (G.enemies.dir.soft?.() ?? 1), this.eye.clone()); P.addTrauma(.9 * Math.max(.2, 1 - d / 34)); G.events.emit('titan:strike', { pos: this.aim.clone(), hit, from: this.eye.clone(), r: T.blast }); this.then?.(); }
      if (this.t > T.warn + 1.4) { this.mode = this.deaf ? 'far' : 'walk'; this.t = 0; this.heard = 0; this.dur = 3; }
    }
    // the gait: each foot in turn; the ground takes the others away
    const up = this.lifted; for (const l of this.legs) if (l !== up) l.p.z += v * dt; const u = this.fall = Math.min(1, this.fall + dt / STEP); let l = up; if (!l) { l = this.lifted = this.legs[ORDER[this.k]]; l.on = false; l.from.copy(l.p); G.events.emit('titan:lift', { pos: l.to, dur: STEP, r: T.sole }); }
    this.home(l, v * STEP * 1.5, l.to); const e = u < .08 ? 0 : ss(u, .08, .94); l.p.lerpVectors(l.from, l.to, e); l.n = Math.sin(Math.PI * clamp((u - .03) / .97, 0, 1)) ** .8 * T.lift * .8; if (u > .84) l.n *= 1 - ss(u, .84, 1);
    if (u >= 1) { l.p.copy(l.to); l.n = 0; l.on = true; this.lifted = null; this.fall = 0; this.k = (this.k + 1) % 4; const d = Math.hypot(P.pos.x - l.p.x, P.pos.z - l.p.z); if (d < 70) P.addTrauma(.38 * Math.max(0, 1 - d / 55)); G.events.emit('titan:step', { pos: l.p.clone(), k: Math.max(0, 1 - d / 120), d, far: false }); this.dip = .7; }
    this.lit = damp(this.lit, this.mode === 'listen' ? 1 : 0, this.mode === 'listen' ? 5 : 2, dt); this.anger = damp(this.anger, this.mode === 'strike' ? 1 : this.heard * .5, 9, dt); this.solve(dt);
  }
}
