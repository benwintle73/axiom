// Hands. One button, close up: a hard shove with the gun, or, on a machine that is already failing, the end of it. Always a choice, never the only way.
// The end is quick (about half a second), comes in three kinds that do not repeat, and gives back health and rounds: when you are nearly done for, the way out is forward.
// events: strike{kind, enemy, dur}  strike:hit{enemy, pos, kind}  strike:finish{enemy, pos, kind, heal}  strike:none{}
import { B as BONE } from '../enemies/rig.js';
export const STRIKE = {
  reach: 2.5, end: 2.75, rise: 1.5, weak: 38, heal: 35, ammo: [16, 2], damage: 36, wait: .16,
  jab: { dur: .44, hit: .13 }, core: { dur: .72, touch: .16, hit: .37 }, slam: { dur: .60, touch: .20, hit: .20 }, shot: { dur: .58, touch: .13, hit: .29 },
};
const HUMAN = new Set(['sentinel', 'stalker', 'hunter']), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
// ready to be finished: hurt badly, knocked down on a knee, or helpless. Big ones, and any whose fate the story decides, never are
const foe = e => e.alive && !e.turned && !e.lured && !e.off && !e.enter && !(e.cloak > .6);
export const failing = e => foe(e) && !e.big && HUMAN.has(e.kind) && !e.prompt && !e.held && !e.sat && !e.asks && !e.tin12 && (e.hp <= STRIKE.weak || e.stunT > 0 || e.down > 0);
export class Strike {
  constructor(G) { this.G = G; this.t = -1; this.kind = ''; this.e = null; this.wait = 0; this.last = ''; this.near = null; this.o = new G.THREE.Vector3(); this.d = new G.THREE.Vector3(); this.n = 0; G.events.on('mission:respawn', () => { this.t = -1; this.e = null; G.player.pull = null; }); }
  get on() { return this.t >= 0; }
  get live() { const G = this.G, P = G.player; return P.alive && !P.frozen && !P.over && !P.rail && !!G.weapons.armed && !G.story.busy && !G.missing; }
  // where its chest really is this instant: it stoops, sways and stumbles
  chest(e, out) { const b = e.body, p = e.kind !== 'scout' && !e.big && b?.P?.[BONE.chest]; if (!p || !isFinite(p.x)) return out.set(e.pos.x, e.pos.y + (e.kind === 'scout' ? 0 : 1.25), e.pos.z); out.copy(p).multiplyScalar(b.s || 1); out.y += e.base || 0; if (Math.hypot(out.x - e.pos.x, out.z - e.pos.z) > 1.2) out.set(e.pos.x, e.pos.y + 1, e.pos.z); return out; }
  // who is in arm's reach, in front, with nothing in between. The one nearest the middle of the view wins
  find() {
    const G = this.G, P = G.player; let best = null, bs = 1e9; if (!this.live) return null;
    for (const e of G.enemies.list) {
      if (!foe(e) || e.kind === 'scout' && Math.abs(e.pos.y - P.eyePos.y) > 1) continue; const dx = e.pos.x - P.pos.x, dz = e.pos.z - P.pos.z, d = Math.hypot(dx, dz), f = failing(e); if (d > (f ? STRIKE.end : STRIKE.reach) + (e.big ? .7 : 0) || Math.abs(e.pos.y - P.pos.y) > STRIKE.rise) continue;
      const a = Math.abs(wrap(Math.atan2(-dx, -dz) - P.yaw)); if (a > (f ? .7 : .55) && d > .8) continue; const s = a * 1.4 + d * .5 - (f ? .6 : 0); if (s >= bs) continue; if (!G.physics.clear(P.eyePos, this.chest(e, this.o))) continue; bs = s; best = e;
    }
    return best;
  }
  go() {
    if (this.on || this.wait > 0 || !this.live || !this.mayStrike()) return; const G = this.G, P = G.player, e = this.near = this.find(), end = !!e && failing(e); this.e = e; this.t = 0; this.done = this.touched = false;
    if (!end) this.kind = 'jab'; else { const L = (G.weapons.oneHand ? ['slam'] : e.kind === 'hunter' ? ['slam', 'shot'] : ['core', 'slam', 'shot']).filter((k, i, a) => a.length < 2 || k !== this.last); this.kind = this.last = L[this.n++ % L.length]; }
    const D = STRIKE[this.kind]; P.slideT = 0; P.jumpT = 0; if (end) { P.safeT = Math.max(P.safeT || 0, G.time.t + D.dur + .3); e.stun?.(D.dur + .35, P.pos); } P.punch(end ? .25 : .35, -.35, -.3); G.events.emit('strike', { kind: this.kind, enemy: e, dur: D.dur, end });
  }
  mayStrike() { return this.G.emp.wait < .35; } // the throwing hand has to be back first
  update(dt) {
    const G = this.G, P = G.player; this.wait -= dt; if (!dt) return;
    if ((this.look = (this.look || 0) - dt) <= 0) { this.look = .06; const e = this.on ? null : this.find(); this.near = e && failing(e) ? e : null; if (this.live) for (const q of G.enemies.list) if (q.alive && !(q.stunT > 0) && q.hp <= STRIKE.weak && failing(q)) q.shock?.(.06); } // a failing machine leaks current: that is how you know
    if (G.input.strike) this.go(); if (!this.on) { P.pull = null; return; }
    if (!P.alive || P.frozen || !G.weapons.armed) { this.t = -1; P.pull = null; return; }
    this.t += dt; const D = STRIKE[this.kind], e = this.e, end = this.kind !== 'jab', alive = e && (e.alive || this.done);
    if (e && alive) { // close the last step and look it in the chest; the stick still has a say
      const c = this.chest(e, this.o), dx = e.pos.x - P.pos.x, dz = e.pos.z - P.pos.z, d = Math.hypot(dx, dz) || 1, k = end ? 15 : 6, on = this.t < (end ? D.hit + .06 : D.hit);
      if (on) { P.yaw += wrap(Math.atan2(-dx, -dz) - P.yaw) * (1 - Math.exp(-k * dt)); const ty = c.y + (this.kind === 'slam' ? .22 : 0); P.pitch = damp(P.pitch, Math.atan2(ty - P.eyePos.y, d), end ? 12 : 3, dt); }
      const gap = d - (end ? 1.0 : 1.15), v = on ? Math.max(end ? -2.5 : 0, Math.min(end ? 9 : 5, gap * (end ? 14 : 9))) : 0; P.pull = end || gap > 0 && on ? { x: dx / d * v, z: dz / d * v } : null;
    } else P.pull = null;
    if (end && !this.touched && this.t >= D.touch) { this.touched = true; if (e.alive) { e.stun?.(D.hit - D.touch + .4, P.pos); G.hold?.(.035); P.addTrauma(.12); G.events.emit('strike:hit', { enemy: e, pos: this.chest(e, this.o).clone(), kind: this.kind }); } }
    if (!this.done && this.t >= D.hit) { this.done = true; this.land(e, end); }
    if (this.t >= D.dur) { this.t = -1; this.wait = STRIKE.wait; P.pull = null; }
  }
  land(e, end) {
    const G = this.G, P = G.player, ev = G.events, o = P.eyePos.clone(), gun = this.kind === 'shot'; if (gun) G.weapons.flare?.();
    if (!e || !e.alive) { const h = !end && G.physics.raycast(o, P.forward, 1.5); if (h) { ev.emit('impact', { point: h.point, normal: h.normal, surface: h.surface, dir: P.forward.clone(), source: 'player', power: .5, box: h.box, damage: 0 }); P.addTrauma(.1); } else ev.emit('strike:none', {}); return; }
    this.d.copy(this.chest(e, this.o)).sub(o).normalize(); const far = o.distanceTo(this.o), r = G.combat.fire({ origin: o, dir: this.d.clone(), source: 'player', damage: end ? e.hp + 400 : STRIKE.damage, headMult: 1, limbMult: 1, range: far + 1.2, force: end ? 1.8 : 1.7, tracer: false, melee: true, on: e, through: end, part: this.kind === 'core' ? 'core' : this.kind === 'slam' ? 'head' : 'torso' });
    if (r.type !== 'enemy') return; const pos = r.point.clone(); if (!end || !r.killed) { P.addTrauma(.1); G.hold?.(.03); ev.emit('strike:hit', { enemy: r.enemy, pos, kind: 'jab' }); return; }
    const heal = Math.min(STRIKE.heal, P.maxHealth - P.health); P.health += heal; const got = G.weapons.addAmmo?.(...STRIKE.ammo) || [0, 0]; if (got[0] || got[1]) ev.emit('ammo:get', { r: got[0], s: got[1], p: { x: P.pos.x, z: P.pos.z } }); P.addTrauma(.26); P.punch(this.kind === 'core' ? .5 : -.6, this.kind === 'core' ? .6 : -.2, .4); G.hold?.(.075); this.count = (this.count || 0) + 1; ev.emit('strike:finish', { enemy: r.enemy, pos, kind: this.kind, heal });
  }
}
