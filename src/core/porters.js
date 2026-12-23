// The porters: hospital trolleys that drive themselves. They were told to clear the corridors of anything that moves, and they go to light. Nothing here hurts anyone.
// events: porter:see{porter} porter:lose{porter} porter:take{porter} (it has you by the coat) porter:turn{porter}
const hyp = Math.hypot, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
export class Porters {
  constructor(G) { this.G = G; this.list = []; this.ease = 1; this.a = new G.THREE.Vector3(); }
  clear() { this.list.length = 0; }
  add(o) { const p = { id: this.list.length, path: o.path, i: 1, pos: new this.G.THREE.Vector3(o.path[0][0], 0, o.path[0][1]), vel: new this.G.THREE.Vector3(), yaw: 0, state: 'round', t: 0, look: 0, rush: !!o.rush }; const n = o.path[1 % o.path.length]; p.yaw = Math.atan2(-(n[0] - p.pos.x), -(n[1] - p.pos.z)); this.list.push(p); return p; }
  // your light can be seen from 15 m with a clear line; in a lit room you are seen anyway
  sees(p) { const G = this.G, P = G.player; if (P.frozen || !P.alive) return false; const d = hyp(P.pos.x - p.pos.x, P.pos.z - p.pos.z); if (!(G.torch?.on > .3) || d > 15) return false; if (d > 4.5 && p.state !== 'come' && (-Math.sin(p.yaw) * (P.pos.x - p.pos.x) - Math.cos(p.yaw) * (P.pos.z - p.pos.z)) / d < .1) return false; /* it looks ahead */ return G.physics.clear(this.a.set(p.pos.x, 1.2, p.pos.z), P.eyePos); }
  update(dt) {
    const G = this.G, P = G.player;
    for (const p of this.list) {
      p.t += dt; const see = p.rush || this.sees(p); let to, v = 1.15;
      if (see) { p.look = Math.min(1, p.look + dt / (.7 / this.ease)); p.last = [P.pos.x, P.pos.z]; if (p.look >= 1 && p.state !== 'come') { p.state = 'come'; p.t = 0; G.events.emit('porter:see', { porter: p }); } } else p.look = Math.max(0, p.look - dt * .5);
      if (p.state === 'come') { to = p.last; v = (p.rush ? 1.3 : 2.5) * this.ease; if (!see && (hyp(to[0] - p.pos.x, to[1] - p.pos.z) < .7 || p.t > 7)) { p.state = 'wait'; p.t = 0; G.events.emit('porter:lose', { porter: p }); } if (see && !p.rush) p.t = 0; }
      if (p.state === 'wait') { to = null; if (p.t > 2.2) { p.state = 'round'; let b = 1e9; p.path.forEach(([x, z], i) => { const d = hyp(x - p.pos.x, z - p.pos.z); if (d < b) { b = d; p.i = i; } }); } }
      if (p.state === 'round') { to = p.path[p.i]; if (hyp(to[0] - p.pos.x, to[1] - p.pos.z) < .35) { p.i = (p.i + 1) % p.path.length; to = p.path[p.i]; G.events.emit('porter:turn', { porter: p }); } if (see) v = .35; }
      let s = 0; if (to) { const dx = to[0] - p.pos.x, dz = to[1] - p.pos.z, w = wrap(Math.atan2(-dx, -dz) - p.yaw); p.yaw = wrap(p.yaw + Math.sign(w) * Math.min(Math.abs(w), dt * 2.2)); s = v * Math.max(0, 1 - Math.abs(w) * 1.1); }
      p.speed = (p.speed || 0) + (s - (p.speed || 0)) * Math.min(1, dt * 4); p.vel.set(-Math.sin(p.yaw) * p.speed, -.5, -Math.cos(p.yaw) * p.speed); G.physics.moveCylinder(p.pos, p.vel, dt, .42, 1.3); p.pos.y = 0;
      if (P.alive && !P.frozen && !this.held && hyp(P.pos.x - p.pos.x, P.pos.z - p.pos.z) < .88) { this.held = p; G.events.emit('porter:take', { porter: p }); }
    }
  }
}
