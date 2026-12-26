// Mission scripts. Stages run in order; dying restarts the current stage. Mission holds what every level shares.
const T = Math.PI / 180, ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export class Mission {
  constructor(G, layout) { this.G = G; this.L = layout; this.stage = -1; this.time = 0; this.deaths = 0; this.done = false; this.hold = 0; this.useT = 0; G.events.on('player:death', () => { this.deaths++; this.respawnT = 3.2; }); }
  start(i = 0) { this.holdAt = 0; this.power = undefined; this.time = i ? this.time : 0; this.jump = i > 0; this.enter(i); this.jump = false; }
  spawn(name) { const S = this.L.squads[name], mode = Object.keys(S)[0]; for (const [x, z, yaw, path, kind = 'sentinel', jobs] of S[mode]) this.queue.push({ pos: [x, 0, z], yaw: yaw * T, squad: name, mode, path, kind, jobs }); this.flush(); }
  // Never more than 7 alive, and never pop in where the player can see: queued spawns wait their turn.
  flush() {
    const G = this.G; for (let i = 0; i < this.queue.length && G.enemies.list.reduce((n, e) => n + (e.alive ? 1 : 0), 0) < (this.cap || 7); i++) {
      const o = this.queue[i], v = new G.THREE.Vector3(o.pos[0], 1.3, o.pos[2]); if (this.st > .5 && v.distanceTo(G.player.eyePos) < 45 && G.physics.clear(G.player.eyePos, v) && (o.wait = (o.wait || 0) + 1) < 240) continue;
      this.queue.splice(i--, 1); G.enemies.spawn(this.shape ? this.shape(o) : o);
    }
  }
  left(...s) { return this.count(...s) + this.queue.length; }
  count(...s) { return this.G.enemies.list.filter(e => e.alive && !e.turned && (!s.length || s.includes(e.squad))).length; }
  say(who, text, dur = 4.2) { this.G.events.emit('mission:radio', { who, text, dur }); }
  // back after dying: what was said on the way in is not said again. Warnings in the middle of a fight still are
  oldNews(k) { const H = this.told0 ||= new Set(), id = this.stage + k, had = H.has(id); H.add(id); return had && this.tries > 0 && this.st < 14; }
  // a door is solid until it is mostly open. The level reads door.open (0 shut .. 1 open) to move the mesh
  setDoor(id, v) { const d = this.L.doors[id], P = this.G.physics, solid = v < .8; d.open = v; if (solid !== !!d.solid) { d.solid = solid; solid ? P.add(d) : P.remove(d); P.build(); } }
  // the held breath before something bad: everything the city does stops for t seconds, then f. Twice, three times in a chapter at most
  still(t, f, o = {}) { if (this.tries > 0) return this.later(t * .3, f); /* it only works once */ this.G.events.emit('still', { t, ...o }); this.later(t, () => { this.G.events.emit('still:end', {}); f(); }); }
  obj(text, p, r) { this.target = p ? { p, r } : null; if (p && this.marks) this.marks = []; this.G.events.emit('mission:objective', { text, p, r }); }
  later(t, f) { this.timers.push({ t, f }); }
  enter(i) {
    this.stage = i; this.timers = []; this.queue = []; this.st = 0; this.flags = {}; this.hold = 0; this.holding = false; this.useT = 0; this.prompt = null; const G = this.G; G.enemies.clear(); G.events.emit('mission:stage', { stage: i, stages: this.CP.length });
    this.tries = this.respawning ? (this.tries || 0) + 1 : 0; this.ease = Math.max(.5, .82 ** this.tries);
    if (i === 0 || this.respawning || G.TEST && this.jump) { G.player.spawn(this.CP[i][0], this.CP[i][1] * T); G.player.crouchToggle = false; if (this.respawning) { G.weapons.refill?.(); G.player.safeT = G.time.t + 2.5; } } this.respawning = false; this.going = this.arrive = null; this.begin(i, G);
  }
  // hold E for t seconds inside r metres of p; returns true once
  use(dt, p, r, text, t = 1.2) { if (!this.near(p, r)) return false; this.prompt = text; this.needT = t; if (this.G.input.use) this.useT += dt; else this.useT = 0; if (this.useT < t) return false; this.useT = 0; return true; }
  carry(next) { // keep living enemies when moving forward instead of clearing them
    const G = this.G, live = G.enemies.list.filter(e => e.alive), cl = G.enemies.clear; G.enemies.clear = () => { }; this.enter(next); G.enemies.clear = cl; for (const e of live) e.alert?.(G.player.pos); for (const w of G.weapons.slots || []) w.reserve = w.def.reserveMax; G.events.emit('mission:checkpoint', {});
  }
  near(p, r) { const q = this.G.player.pos; return Math.hypot(q.x - p[0], q.z - p[2]) < r; }
  update(dt) {
    if (this.done || this.stage < 0) return; const G = this.G; this.time += dt; this.st += dt; const q = G.player.pos, Z = this.L.zones.find(z => q.x >= z.x0 && q.x <= z.x1 && q.z >= z.z0 && q.z < z.z1); if (Z && G.zone !== Z) { G.zone = Z; G.events.emit('zone', { id: Z.id, zone: Z }); }
    if (this.respawnT > 0) { this.respawnT -= dt; if (this.respawnT <= 0) { this.respawning = true; G.events.emit('mission:respawn', {}); this.enter(this.stage); } return; }
    for (let i = this.timers.length - 1; i >= 0; i--) if (this.timers[i] && (this.timers[i].t -= dt) <= 0) { const f = this.timers[i].f; this.timers.splice(i, 1); f(); }
    if (this.queue.length) this.flush(); this.prompt = null; if (this.arrive) { const A = this.arrive; A.t += dt; this.setDoor(A.id, ss(A.t)); if (A.t > 1.1) this.arrive = null; } this.tick(dt, G.player.pos.z, this.stage, G.player.pos.x);
  }
  // Two identical cabs stand for one place: step in, the door shuts, you are moved to the twin while you cannot see out, it hums, the far door opens.
  // The next stage starts just before the far door opens, so its fight never begins while you are boxed in.
  ride(dt, L, next) {
    const G = this.G, P = G.player.pos; if (!this.going) { if (Math.abs(P.x - L.x) < 1.15 && Math.abs(P.z - L.z) < 1.35) { this.going = { t: 0, L }; G.events.emit('ride:start', { id: L.id, lift: L.t > 6, pos: [L.x, 1.5, L.z] }); } return; }
    const R = this.going, a = R.t; R.t += dt; if (a < 1.1) this.setDoor(L.from, 1 - ss(R.t));
    if (!R.moved && R.t < 1.1 && Math.abs(P.z - L.z) > 1.7) { this.going = null; this.setDoor(L.from, 1); return; } // stepped back out in time
    if (!R.moved && R.t >= 1.15) { R.moved = 1; G.enemies.clear(); this.queue.length = 0; this.setDoor(L.to, 0); P.z += L.dz; G.player.update(0); G.events.emit('ride:move', { id: L.id, dz: L.dz }); }
    if (L.t > 6 && R.moved && R.t < L.t - .4) G.player.addTrauma(dt * 1.6);
    if (R.t > L.t) { G.events.emit('ride:stop', { id: L.id }); this.going = null; this.carry(next); this.setDoor(L.to, 0); this.arrive = { id: L.to, t: 0 }; }
  }
  // what this chapter must remember to be picked up again at a later section: see save.js
  keep() { return {}; }
  take() { }
  finish() { this.done = true; const c = this.G.combat.stats; this.G.events.emit('mission:complete', { time: this.time, deaths: this.deaths, ...c }); }
}

