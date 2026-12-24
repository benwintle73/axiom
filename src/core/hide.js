// Tall grass. Crouched in it you cannot be seen from further than arm's length; standing, only half as well. A shot gives you away for a moment.
// layout.grass: [x, z, half width, half depth, yaw]. k(d, alerted) scales how fast a machine notices you at distance d: 0 = not at all.
// events: hide:in{} hide:out{} hide:rustle{pos} (deep in the grass and moving)
const ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export class Hide {
  constructor(G) { this.G = G; this.on = !!G.layout.grass; this.L = (G.layout.grass || []).map(([x, z, a, b, y = 0]) => ({ x, z, a, b, c: Math.cos(y), s: Math.sin(y) })); this.deep = this.v = this.show = this.seen = 0; this.hidden = false; if (this.on) G.events.on('weapon:fire', () => { this.show = 2.2; }); G.events.on('mission:respawn', () => { this.show = 0; }); }
  // how deep in the grass a point is, 0 outside .. 1 well inside. The art thins out over the same edge
  at(x, z) { let m = 0; for (const g of this.L) { const dx = x - g.x, dz = z - g.z, u = (dx * g.c - dz * g.s) / g.a, v = (dx * g.s + dz * g.c) / g.b, r = Math.sqrt(u * u + v * v); if (r < 1) m = Math.max(m, ss((1 - r) * 5)); } return m; }
  // under a Titan nothing looks at you
  k(d, alerted) { if (this.on && this.G.titan?.over(this.G.player.pos)) return d > (alerted ? 7 : 4) ? 0 : 1; if (!this.on || this.deep < .05) return 1; const low = this.v; return 1 - this.deep * (low > .8 ? d > (alerted ? 5 : 3.2) ? 1 : .55 : .45 * low + .3) * (this.show > 0 ? .25 : 1); }
  update(dt) {
    if (!this.on) return; const G = this.G, P = G.player; this.deep = this.at(P.pos.x, P.pos.z); this.v = P.crouch; this.show = Math.max(0, this.show - dt); const h = P.alive && this.deep > .6 && P.crouch > .8 && this.show <= 0; if (h !== this.hidden) { this.hidden = h; G.events.emit(h ? 'hide:in' : 'hide:out', {}); }
    // the nearest any of them is to noticing you, for the display and the sound
    let m = 0; for (const e of G.enemies.list) if (e.alive && !e.turned && e.pool !== 'architect') m = Math.max(m, e.alerted ? e.sees ? 1 : .5 : Math.min(.98, e.pool === 'scout' ? e.seeK || 0 : e.pool === 'hunter' ? Math.max(e.smell || 0, e.seeAcc || 0) : e.seeAcc || 0)); this.seen += (m - this.seen) * Math.min(1, dt * 9);
    if (this.deep > .4 && P.speed > .6) { this.rT = (this.rT || 0) - dt * Math.min(2, P.speed / 2); if (this.rT <= 0) { this.rT = .45; G.events.emit('hide:rustle', { pos: P.pos, fast: P.speed > 3 }); } }
  }
}
