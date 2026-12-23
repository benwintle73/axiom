// EMP grenades: throw, bounce, burst. Machines caught in the burst lose their shield and stand helpless. Looks and sound come from the events.
// events: emp:throw{g} emp:bounce{pos} emp:burst{pos,r} emp:none{}. g: { pos, vel, t, live }, pooled.
const FUSE = 1.15, R0 = 6.5, STUN = 4;
export class Emp {
  constructor(G) { this.G = G; this.have = false; this.count = 0; this.max = 4; this.wait = 0; const V = () => new G.THREE.Vector3(); this.pool = Array.from({ length: 4 }, () => ({ pos: V(), vel: V(), t: 0, live: false })); this.d = V(); }
  throw() {
    const G = this.G, P = G.player; if (this.wait > 0 || !P.alive || P.frozen || !this.have) return; if (this.count < 1) { G.events.emit('emp:none', {}); this.wait = .3; return; } const g = this.pool.find(q => !q.live); if (!g) return;
    this.count--; this.wait = .7; g.live = true; g.t = 0; g.pos.copy(P.eyePos).addScaledVector(P.forward, .35); g.pos.y -= .12; g.vel.copy(P.forward).multiplyScalar(15).addScaledVector(P.vel, .5); g.vel.y += 3.2; P.punch(.12, -.1, .1); G.events.emit('emp:throw', { g });
  }
  update(dt) {
    this.wait -= dt; const G = this.G; if (G.input.grenade) this.throw();
    for (const g of this.pool) {
      if (!g.live) continue; g.t += dt; g.vel.y -= 14 * dt; let left = g.vel.length() * dt;
      if (left > 1e-4) { this.d.copy(g.vel).normalize(); const h = G.physics.raycast(g.pos, this.d, left + .08); if (h) { g.pos.addScaledVector(this.d, Math.max(0, h.dist - .08)); const n = h.normal, k = g.vel.dot(n); g.vel.addScaledVector(n, -1.45 * k).multiplyScalar(.62); if (Math.abs(k) > 1) G.events.emit('emp:bounce', { pos: g.pos }); } else g.pos.addScaledVector(this.d, left); }
      if (g.pos.y < .07) { g.pos.y = .07; if (g.vel.y < -1) G.events.emit('emp:bounce', { pos: g.pos }); g.vel.y *= -.4; g.vel.x *= .7; g.vel.z *= .7; }
      if (g.t > FUSE || this.touch(g)) { g.live = false; this.burst(g.pos); }
    }
  }
  touch(g) { for (const e of this.G.enemies.list) if (e.alive && (e.pos.x - g.pos.x) ** 2 + (e.pos.z - g.pos.z) ** 2 < .5 && g.pos.y < e.pos.y + 2.4) return true; return false; }
  burst(pos) { const G = this.G, R = R0 * (this.reach || 1); for (const e of G.enemies.list) { if (!e.alive) continue; const d = Math.hypot(e.pos.x - pos.x, e.pos.z - pos.z); if (d < R) e.stun ? e.stun(STUN * (1 - .5 * d / R), pos) : e.stunT = STUN * (1 - .5 * d / R); } if (pos.distanceTo(G.player.pos) < R) G.player.addTrauma(.35); G.events.emit('emp:burst', { pos: pos.clone(), r: R }); }
}
