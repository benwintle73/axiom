// Sent back as broken, you are one of them, as long as you move like one. They walk. They do not run, do not aim, do not stand close, do not jump. What gives you away adds up and fades again.
// Takes the place of hide.js: k(d) scales how fast a machine notices you. mode: 'off' | 'pass' (one of them) | 'stealth' (nobody knows you are here: only the eye in the display)
// events: pass:hot{} pass:blown{}
export class Disguise {
  constructor(G) { this.G = G; this.on = true; this.mode = 'off'; this.heat = this.seen = this.deep = this.v = 0; this.hidden = false; this.name = 'One of them'; this.why = ''; const E = G.events, add = n => { if (this.pass) this.heat += n; }; E.on('weapon:fire', () => add(2)); E.on('player:jump', () => add(this.near(18) ? .45 : 0)); E.on('player:dodge', () => add(this.near(18) ? .5 : 0)); E.on('emp:burst', () => add(2)); }
  set(mode) { this.mode = mode; this.heat = this.seen = 0; this.hidden = false; this.warnT = 0; }
  get pass() { return this.mode === 'pass'; }
  k() { return this.pass ? 0 : 1; }
  near(r) { const G = this.G, P = G.player.pos; let b = r, hit = null; for (const e of G.enemies.list) { if (!e.alive || e.turned) continue; const d = Math.hypot(e.pos.x - P.x, e.pos.z - P.z); if (d < b && G.enemies.nav.los(e.pos.x, 1.4, e.pos.z, P.x, 1.3, P.z)) { b = d; hit = e; } } return hit ? b : 0; }
  update(dt) {
    const G = this.G, P = G.player; if (this.mode === 'off') { this.seen = 0; this.hidden = false; this.warn = ''; return; }
    if (this.mode === 'stealth') { this.warn = ''; let m = 0; for (const e of G.enemies.list) if (e.alive && !e.turned) m = Math.max(m, e.alerted ? 1 : Math.min(.98, e.pool === 'scout' ? e.seeK || 0 : Math.max(e.smell || 0, e.seeAcc || 0))); this.seen += (m - this.seen) * Math.min(1, dt * 9); return; }
    let r = 0; this.why = ''; const d = this.near(16); if (d && P.alive && !P.frozen) { if (P.sprinting || P.speed > 4.7) { r += 1.3; this.why = 'Walk'; } if (P.ads > .4) { r += 1; this.why = 'Lower the gun'; } if (P.crouch > .5) { r += .55; this.why ||= 'Stand up'; } if (d < 1.5) { r += .6; this.why ||= 'Not so close'; } r *= d > 10 ? .55 : 1; }
    this.heat = Math.max(0, this.heat + (r ? r : -.32) * dt); if (r && !this.warnT && this.heat > .4) { this.warnT = 6; G.events.emit('pass:hot', {}); } this.warnT = Math.max(0, (this.warnT || 0) - dt); this.warn = this.why; this.hidden = this.heat < .3; this.seen += (Math.min(1, this.heat) - this.seen) * Math.min(1, dt * 9);
    if (this.heat >= 1) this.blow();
  }
  blow() { this.set('off'); const G = this.G, P = G.player.pos; for (const e of G.enemies.list) if (e.alive && !e.turned && Math.hypot(e.pos.x - P.x, e.pos.z - P.z) < 34) e.alert?.(P); G.events.emit('pass:blown', {}); }
}
