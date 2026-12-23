// The people you came for, and Pip and Button. Simulation only: src/people/ draws them from this list, audio gives them voices.
// person: { id, name, kind 'adult'|'elder'|'child'|'scout', pos, vel, yaw, speed, state, low 0..1, alt (Button) , lamp 0..1, look:{x,y,z}|null, held (by the player), pin (the Hunter holding them), t (seconds in this state) }
// states: wait (at home) follow cower pinned carried walk (to a set point) idle safe board gone, chapter 3: post (at a gun) down (hurt, waiting for help)
// events: person:state{p,from} person:pin{p,enemy} person:free{p} person:lift{p} person:down{p} person:board{p}
export const CAST = {
  teo: ['Teo', 'elder'], lena: ['Lena', 'adult'], rana: ['Rana', 'adult'], idris: ['Idris', 'adult', .97], ilse: ['Ilse', 'adult'], oyelaran: ['Mr. Oyelaran', 'elder'],
  pip: ['Pip', 'child', .8], button: ['Button', 'scout'], okoro: ['Okoro', 'adult', 1.04], crew1: ['Wen', 'adult'], crew2: ['Sol', 'adult', 1.03], reyes: ['Reyes', 'adult', 1.01],
};
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), SPEED = { adult: 4.5, elder: 3.1, child: 4.9, scout: 7 }, PIN_TIME = 12;
export class People {
  constructor(G) { this.G = G; this.list = []; this.by = {}; this.carried = null; this.pinT = 0; this.lame = 'teo'; }
  clear() { if (this.carried) this.putDown(true); for (const p of this.list) { p.req.dead = p.req.live; p.state = 'gone'; } this.list.length = 0; this.by = {}; this.pinT = 0; }
  // at: [x, z, yawDeg]
  add(id, at, state = 'wait') {
    const [name, kind, size = 1] = CAST[id], V = () => new this.G.THREE.Vector3(); let p = this.by[id]; if (!p) { p = { id, name, kind, size, pos: V(), vel: V(), yaw: 0, speed: 0, low: 0, alt: 2.2, lamp: 0, look: null, state, t: 0, path: [], req: { live: false }, askT: 0, slot: this.list.length, heldT: 0, seed: (this.list.length * .618) % 1 }; this.by[id] = p; this.list.push(p); }
    p.pos.set(at[0], 0, at[1]); p.vel.set(0, 0, 0); p.yaw = (at[2] || 0) * Math.PI / 180; p.low = 0; p.pin = null; p.goal = null; p.path.length = 0; this.set(p, state); return p;
  }
  set(p, s) { if (p.state === s) return; const from = p.state; p.state = s; p.t = 0; p.path.length = 0; p.askT = 0; this.G.events.emit('person:state', { p, from }); }
  walk(p, x, z, yaw) { p.goal = [x, z]; p.goalYaw = yaw; this.set(p, 'walk'); p.path.length = 0; p.askT = 0; }
  lift(p) { this.carried = p; p.held = true; this.set(p, 'carried'); this.G.weapons.setArmed?.(false); this.G.player.load = .7; this.G.events.emit('person:lift', { p }); }
  putDown(quiet) {
    const p = this.carried, P = this.G.player; if (!p) return; this.carried = null; p.held = false; P.load = 1; const sn = Math.sin(P.yaw), cs = Math.cos(P.yaw), ph = this.G.physics; p.pos.set(P.pos.x, 0, P.pos.z); for (const [a, b] of [[.75, -.25], [-.75, -.25], [0, -.9], [0, .9]]) { const x = P.pos.x + cs * a + sn * b, z = P.pos.z - sn * a + cs * b; if (!ph.blockedAt(x, z, .3, .3, 1.2)) { p.pos.set(x, 0, z); break; } }
    this.set(p, 'cower'); this.G.weapons.setArmed?.(true, true); if (!quiet) this.G.events.emit('person:down', { p });
  }
  // who a hunting machine may go for: the nearest person out in the open
  prey(x, z, r = 24) { let b = null, bd = r; for (const p of this.list) if (p.kind !== 'scout' && !p.pin && (p.state === 'follow' || p.state === 'cower')) { const d = Math.hypot(p.pos.x - x, p.pos.z - z); if (d < bd) { bd = d; b = p; } } return b; }
  ask(p, x, z) { const N = this.G.enemies.nav, r = p.req; if (!N || r.live) return; r.x0 = p.pos.x; r.z0 = p.pos.z; r.x1 = x; r.z1 = z; r.danger = 0; r.cb = o => { p.path = o ? o.slice() : []; if (!o) p.askT = 1.5; }; N.request(r); }
  go(p, x, z, sp, dt) { // straight when the way is open, along the paths when not. Returns the distance left
    const N = this.G.enemies.nav, dx = x - p.pos.x, dz = z - p.pos.z, d = Math.hypot(dx, dz); let tx = dx, tz = dz; if (d > .5 && N && !(p.straight = (p.lineT = (p.lineT || 0) - dt) > 0 ? p.straight : (p.lineT = .2, N.line(p.pos.x, p.pos.z, x, z)))) { if ((p.askT -= dt) <= 0) { p.askT = .7; this.ask(p, x, z); } while (p.path.length > 2 && Math.hypot(p.path[0] - p.pos.x, p.path[1] - p.pos.z) < .55) p.path.splice(0, 2); if (p.path.length) { tx = p.path[0] - p.pos.x; tz = p.path[1] - p.pos.z; } else tx = tz = 0; } else p.path.length = 0;
    const l = Math.hypot(tx, tz) || 1; p.vel.x = damp(p.vel.x, tx / l * sp, 7, dt); p.vel.z = damp(p.vel.z, tz / l * sp, 7, dt); return d;
  }
  threat(p) { const N = this.G.enemies.nav; let best = null, bd = 99; for (const e of this.G.enemies.list) { if (!e.alive || e.turned || e.stunT > 0 || e.kind === 'scout') continue; const d = Math.hypot(e.pos.x - p.pos.x, e.pos.z - p.pos.z); if (d < bd && d < (e.alerted ? 15 : 9) && (d < 5 || N.los(p.pos.x, 1.1, p.pos.z, e.pos.x, 1.1, e.pos.z))) { best = e; bd = d; } } return best; }
  update(dt) {
    const G = this.G, P = G.player; if (this.carried && (G.input.fire || !P.alive)) this.putDown(); this.pinT = 0; let n = 0;
    for (const p of this.list) {
      p.t += dt; let sp = 0, low = 0, face = null; const dx = P.pos.x - p.pos.x, dz = P.pos.z - p.pos.z, d = Math.hypot(dx, dz);
      if (p.kind === 'scout') { this.button(p, dt, d); continue; } if (p.state === 'gone') continue;
      if (p.state === 'carried') { p.pos.copy(P.pos); p.yaw = P.yaw; p.vel.copy(P.vel); p.speed = P.speed; continue; }
      if (p.state === 'follow' || p.state === 'cower') {
        if ((p.seeT = (p.seeT || 0) - dt) <= 0) { p.seeT = .25; p.fear = this.threat(p); } if (p.fear) p.calmT = 1.1; else p.calmT = (p.calmT || 0) - dt;
        if (p.fear || p.calmT > 0) { if (p.state !== 'cower') this.set(p, 'cower'); low = 1; } else if (p.state === 'cower' && p.id !== this.lame) this.set(p, 'follow');
        if (p.state === 'cower' && p.id === this.lame) low = .8;
        // a Hunter that stands over somebody long enough has them
        const h = p.fear; if (h && h.kind === 'hunter' && Math.hypot(h.pos.x - p.pos.x, h.pos.z - p.pos.z) < 2.1) { if ((p.nearT = (p.nearT || 0) + dt) > .8) { p.pin = h; h.hold = p; p.pinT = PIN_TIME; p.nearT = 0; this.set(p, 'pinned'); G.events.emit('person:pin', { p, enemy: h }); } } else p.nearT = 0;
      }
      if (p.state === 'down') low = 1; if (p.state === 'post') { const t = G.posts.list.find(q => q.who === p.id); low = t && t.hitT > G.time.t - .8 ? .7 : 0; if (t?.target?.alive) face = Math.atan2(-(t.target.pos.x - p.pos.x), -(t.target.pos.z - p.pos.z)); else if (t) face = t.face * Math.PI / 180; }
      if (p.state === 'pinned') { const h = p.pin; low = 1; p.pinT -= dt * (G.mission.ease ?? 1); this.pinT = Math.max(this.pinT, 1 - p.pinT / PIN_TIME); this.pinned = p; if (!h || !h.alive || h.turned || h.stunT > 0 || Math.hypot(h.pos.x - p.pos.x, h.pos.z - p.pos.z) > 3.4) { if (h) h.hold = null; p.pin = null; this.set(p, 'cower'); p.calmT = 1.2; G.events.emit('person:free', { p }); } else if (p.pinT <= 0 && !this.lost) { this.lost = p; G.events.emit('person:lost', { p }); } }
      if (p.state === 'follow') { // a loose string behind the player, never in front of the gun
        const a = P.yaw + (n % 2 ? .5 : -.5), r = 2 + n * .9; n++; const x = P.pos.x + Math.sin(a) * r, z = P.pos.z + Math.cos(a) * r, ok = G.enemies.nav?.ok(x, z), gx = ok ? x : P.pos.x, gz = ok ? z : P.pos.z, gd = Math.hypot(gx - p.pos.x, gz - p.pos.z); if (gd > (p.speed > .4 ? .7 : 1.8) && d > 1.3) { sp = Math.min(SPEED[p.kind] * (gd > 8 ? 1.15 : 1), 1.4 + gd * 1.1); this.go(p, gx, gz, sp, dt); } else sp = -1; face = Math.atan2(-dx, -dz);
      } else if (p.state === 'walk') { const g = p.goal, l = this.go(p, g[0], g[1], SPEED[p.kind] * .72, dt); sp = 1; if (l < .35) { sp = -1; const y = p.goalYaw, then = p.then; p.then = null; this.set(p, 'idle'); if (y !== undefined) p.yawT = y * Math.PI / 180; then?.(p); } }
      if (sp <= 0) { p.vel.x = damp(p.vel.x, 0, 9, dt); p.vel.z = damp(p.vel.z, 0, 9, dt); }
      p.pos.x += p.vel.x * dt; p.pos.z += p.vel.z * dt; if (p.state !== 'safe' && p.state !== 'wait' && p.speed > .02) this.collide(p); p.speed = Math.hypot(p.vel.x, p.vel.z); p.low = damp(p.low, low, 7, dt);
      if (p.speed > .5) face = Math.atan2(-p.vel.x, -p.vel.z); else if (p.yawT !== undefined && (p.state === 'idle')) face = p.yawT; else if (d < 7 && (p.state === 'wait' || p.state === 'idle' || p.state === 'safe')) face = Math.atan2(-dx, -dz); if (face !== null) p.yaw += wrap(face - p.yaw) * (1 - Math.exp(-6 * dt));
    }
  }
  collide(p) { const ph = this.G.physics, r = .28; for (const b of ph.near(p.pos.x, p.pos.z)) { if (b.y - b.hy > 1.5 || b.y + b.hy < .3) continue; const dx = p.pos.x - b.x, dz = p.pos.z - b.z, lx = dx * b.c - dz * b.s, lz = dx * b.s + dz * b.c, qx = Math.max(-b.hx, Math.min(b.hx, lx)), qz = Math.max(-b.hz, Math.min(b.hz, lz)), ex = lx - qx, ez = lz - qz, d2 = ex * ex + ez * ez; if (d2 >= r * r || d2 < 1e-9) continue; const l = Math.sqrt(d2), k = (r - l) / l; p.pos.x += (ex * b.c + ez * b.s) * k; p.pos.z += (-ex * b.s + ez * b.c) * k; } }
  // Button keeps to the player's left shoulder and looks where you ought to go; `goal` sends it somewhere
  button(p, dt, d) {
    const G = this.G, P = G.player; if (p.state === 'gone') return; let x, z, sp = 0; if (p.state === 'follow') { const a = P.yaw + 1.05, r = 2.3; x = P.pos.x - Math.sin(a) * r; z = P.pos.z - Math.cos(a) * r; } else if (p.goal) { x = p.goal[0]; z = p.goal[1]; } else { x = p.pos.x; z = p.pos.z; }
    const gx = x - p.pos.x, gz = z - p.pos.z, gd = Math.hypot(gx, gz); sp = Math.min(SPEED.scout, gd * 1.7); p.vel.x = damp(p.vel.x, gd > .05 ? gx / gd * sp : 0, 3.2, dt); p.vel.z = damp(p.vel.z, gd > .05 ? gz / gd * sp : 0, 3.2, dt); p.pos.x += p.vel.x * dt; p.pos.z += p.vel.z * dt; p.speed = Math.hypot(p.vel.x, p.vel.z);
    const dry = G.layout.dry?.some(q => p.pos.x > q.x0 && p.pos.x < q.x1 && p.pos.z > q.z0 && p.pos.z < q.z1), want = p.altT ?? (dry ? 1.9 : 2.35); p.alt = damp(p.alt, want + Math.sin(p.t * 2.2) * .06, 3, dt);
    const t = p.look || (G.mission.target?.p ? { x: G.mission.target.p[0], z: G.mission.target.p[2] } : null), f = t ? Math.atan2(-(t.x - p.pos.x), -(t.z - p.pos.z)) : P.yaw; p.yaw += wrap(f - p.yaw) * (1 - Math.exp(-3 * dt)); p.lamp = damp(p.lamp, p.lampT ?? .5, 4, dt);
  }
}
