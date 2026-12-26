// The clicker: hold F on a machine you can see and it changes sides for a while, then burns out. Simulation only; the look is weapons', the turned machine's behaviour is enemies'.
// events: hack:start{target} hack:stop{target} hack:turn{enemy,dur} hack:slip{enemy} (hardened: a pulse grenade strips the collar) hack:none{} hack:ready{} hack:end{enemy}
export const HACK = { range: 22, hold: 1.3, dur: 18, refill: 24, cone: .16 };
export class Hack {
  constructor(G) { this.G = G; this.have = false; this.charge = 1; this.lock = 0; this.target = null; this.v = new G.THREE.Vector3(); this.on = false; G.events.on('mission:respawn', () => { this.charge = 1; this.drop(); }); }
  aim() { // the machine nearest the middle of the view
    const G = this.G, P = G.player; let best = null, bs = HACK.cone * (this.target ? 1.6 : 1); for (const e of G.enemies.list) { if (!e.alive || e.turned || e.kind === 'reaper' || e.nohack || e.ride && !e.held) continue; const v = this.v.set(e.pos.x, e.pos.y + (e.aimY || 1.2), e.pos.z).sub(P.eyePos), d = v.length(); if (d > HACK.range || d < .3) continue; const a = Math.acos(Math.min(1, v.dot(P.forward) / d)) * (e === this.target ? .6 : 1); if (a > bs) continue; v.set(e.pos.x, e.pos.y + (e.aimY || 1.2), e.pos.z); if (!G.physics.clear(P.eyePos, v)) continue; bs = a; best = e; } return best;
  }
  drop() { if (this.target) this.G.events.emit('hack:stop', { target: this.target }); this.target = null; this.lock = 0; }
  update(dt) {
    const G = this.G, P = G.player; if (this.charge < 1) { this.charge = Math.min(1, this.charge + dt / (this.refill || HACK.refill)); if (this.charge === 1 && this.have) G.events.emit('hack:ready', {}); }
    this.held = G.input.hack ? (this.held || 0) + dt : 0; const want = this.have && P.alive && !P.frozen && !G.people?.carried && G.input.hack && this.held > (this.delay || 0); this.on = want; if (!want) { this.said = false; if (this.target) this.drop(); return; }
    if (this.charge < 1) { if (!this.said) { this.said = true; G.events.emit('hack:none', {}); } this.drop(); return; } const t = this.aim(); if (t !== this.target) { this.drop(); this.target = t; if (t) G.events.emit('hack:start', { target: t }); } if (!t) return;
    this.lock += dt / HACK.hold; if (this.lock < 1) return; this.target = null; this.lock = 0;
    if (t.hard > 0 && !(t.stunT > 0)) { this.charge = .5; this.said = true; G.events.emit('hack:slip', { enemy: t }); return; }
    this.charge = 0; this.said = true; this.count = (this.count || 0) + 1; const dur = this.long || HACK.dur; t.turn ? t.turn(dur) : this.fallback(t); G.events.emit('hack:turn', { enemy: t, dur }); G.axiom.mind.kill({ by: 'hack' });
  }
  fallback(e) { e.stun(6, e.pos); } // until the machines module can really change sides
}
