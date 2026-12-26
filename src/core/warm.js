// The cold of chapter 10. Simulation only: places that lose their warmth, what you carry to them, what goes wrong, and what the cold does to you.
// Words on screen come from the mission (o.words). Drawn by level/winter and people/winter; the lamps of a place are its power regions (v0..v5, h0..h5, w0..w5).
// place: { id, k, v 0..100, on, loss, keeper, slow, out (seconds at nothing), low }   fault: { id, place, kind, p, r, hold, warn, live }
// events: warm:feed{place,kind,gain} warm:low{place} warm:out{place} warm:back{place} warm:warn{fault} warm:fault{fault} warm:fixed{fault,who} load:lift{kind,from} load:drop{kind,pos} load:put{kind,place} sled:on{n} sled:off sled:ride sled:stop chill:third chill:fell
export const PLACES = { vault: { k: 'v', loss: .33 }, hotel: { k: 'h', loss: .35 }, ward: { k: 'w', loss: .45 } };
export const GAIN = { battery: 30, can: 40, wood: 12, piano: 50 }, LOADS = { battery: { pace: .75 }, can: { pace: .75 }, wood: { pace: .88 }, sheet: { pace: .88 }, person: { pace: .8 }, piano: { pace: 1 } };
const EVERY = 75, WARN = 20, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), hyp = Math.hypot;
export class Warm {
  constructor(G) { this.G = G; this.places = {}; for (const id in PLACES) this.places[id] = { id, ...PLACES[id], v: 0, on: false, keeper: false, slow: 0, less: 0, out: 0, low: false, seen: -1 }; this.points = []; this.reset(); }
  reset() { for (const p of Object.values(this.places)) Object.assign(p, { v: 0, on: false, keeper: false, slow: 0, less: 0, out: 0, low: false, seen: -1 }); this.load = null; this.chill = 1; this.fell = 0; this.faults = []; this.next = EVERY * .6; this.nth = 0; this.run = false; this.outdoors = false; this.vest = false; this.rate = 1; this.sled = null; this.points = []; this.paid = { can: 0, wood: 0, battery: 0 }; this.dark = 0; this.never = { vault: true, hotel: true, ward: true }; }
  save() { return { v: Object.fromEntries(Object.values(this.places).map(p => [p.id, [p.v, p.on, p.keeper, p.less]])), paid: { ...this.paid }, never: { ...this.never } }; }
  load9(s) { for (const id in s.v) { const p = this.places[id]; [p.v, p.on, p.keeper, p.less] = s.v[id]; p.v = p.v > 0 && p.on ? Math.max(55, p.v) : p.v; p.seen = -1; } this.paid = { ...s.paid }; this.never = { ...s.never }; }
  light(id, v = 100) { const p = this.places[id]; p.on = true; p.v = v; p.seen = -1; p.low = false; p.out = 0; }
  put(id, on = false) { const p = this.places[id]; p.on = on; p.v = 0; p.seen = -1; }
  get count() { return Object.values(this.places).filter(p => p.on && p.v <= 0).length; }
  // ---- what is in your arms
  lift(kind, from, o = {}) { const P = this.G.player; if (this.load) return false; this.load = { kind, from, ...o }; P.noSprint = kind !== 'wood' && kind !== 'sheet'; P.moveScale = LOADS[kind].pace; this.G.weapons.setArmed?.(false); this.G.emp.have = false; this.G.events.emit('load:lift', { kind, from }); return true; }
  free() { const P = this.G.player; this.load = null; if (this.sled?.on) return; P.noSprint = false; P.moveScale = 1; this.G.weapons.setArmed?.(true); this.G.emp.have = true; }
  drop() { const l = this.load, P = this.G.player; if (!l) return; const at = { kind: l.kind, x: P.pos.x - Math.sin(P.yaw) * .9, z: P.pos.z - Math.cos(P.yaw) * .9, o: l }; if (this.G.physics.blockedAt(at.x, at.z, this.G.layout.land.at(at.x, at.z) + .3, .2, .4)) { at.x = P.pos.x; at.z = P.pos.z; } this.free(); this.points.push(at); this.G.events.emit('load:drop', { kind: l.kind, pos: [at.x, at.z], load: l }); return at; }
  feed(id, kind) { const p = this.places[id], g = GAIN[kind]; p.v = clamp(p.v + g, 0, 100); if (this.paid[kind] !== undefined) this.paid[kind]++; this.G.events.emit('warm:feed', { place: id, kind, gain: g }); }
  // ---- the sled: three up, slowly; ridden down
  tow(on, s = this.sled) { const P = this.G.player; this.sled = s; s.on = on; P.noSprint = on || !!this.load; P.moveScale = on ? .8 - .09 * s.items.length : this.load ? LOADS[this.load.kind].pace : 1; this.G.weapons.setArmed?.(!on && !this.load); this.G.emp.have = !on && !this.load; this.G.events.emit(on ? 'sled:on' : 'sled:off', { n: s.items.length }); }
  // ---- what goes wrong. list: [{ id, place, kind, p, r, hold }], taken in turn, never two in one place
  setFaults(list) { this.pool = list; this.faults = this.faults.filter(f => list.some(q => q.id === f.id)); }
  strike(id) { const q = this.pool?.find(f => f.id === id); if (!q || this.faults.some(f => f.id === id)) return null; const f = { ...q, warn: WARN, live: false, t: 0 }; this.faults.push(f); this.G.events.emit('warm:warn', { fault: f }); return f; }
  mend(f, who = 'you') { this.faults = this.faults.filter(q => q !== f); this.G.events.emit('warm:fixed', { fault: f, who }); }
  update(dt, ease = 1) {
    const G = this.G, P = G.player; if (!P.alive) return;
    if (this.load && G.input.fire && !this.load.tight) this.drop();
    if (this.run) {
      if (this.pool?.length && (this.next -= dt * ease) <= 0) { this.next = EVERY * (.85 + .3 * ((this.nth * .618) % 1)); if (this.faults.length < 2) for (let i = 0; i < this.pool.length; i++) { const q = this.pool[this.nth++ % this.pool.length]; if (this.places[q.place].on && !this.faults.some(f => f.place === q.place)) { this.strike(q.id); break; } } }
      for (const f of [...this.faults]) { f.t += dt; if (!f.live && (f.warn -= dt) <= 0) { f.live = true; G.events.emit('warm:fault', { fault: f }); } if (f.live && this.places[f.place].keeper && f.t > WARN + 26) this.mend(f, 'keeper'); }
      let dark = 0; for (const p of Object.values(this.places)) {
        if (!p.on) continue; const bad = this.faults.some(f => f.live && f.place === p.id); p.v = clamp(p.v - Math.max(.06, p.loss - p.less) * (p.keeper ? .6 : 1) * (bad ? 1.5 : 1) * ease * this.rate * dt, 0, 100);
        if (p.v < 33 !== p.low) { p.low = p.v < 33; if (p.low) G.events.emit('warm:low', { place: p.id }); } if (p.v <= 0) { if (!p.out) { this.never[p.id] = false; G.events.emit('warm:out', { place: p.id }); } p.out += dt; dark++; } else if (p.out) { p.out = 0; G.events.emit('warm:back', { place: p.id }); }
      }
      this.dark = dark > 1 ? this.dark + dt : 0;
    }
    for (const p of Object.values(this.places)) { const n = p.on ? Math.ceil(p.v / 100 * 6 - .001) : 0; if (n !== p.seen) { p.seen = n; for (let i = 0; i < 6; i++) G.power.set(p.k + i, i < n, true); } }
    // you
    const near = this.fire?.(P.pos.x, P.pos.z), out = this.outdoors && !near, k = this.vest ? .8 : 1; if (out) this.chill -= dt / (hyp(P.vel.x, P.vel.z) > 1 ? 160 : 100) * k * ease; else this.chill += dt / (near ? 7 : 16); this.chill = clamp(this.chill, 0, 1);
    if (this.chill < .33 !== !!this.third) { this.third = this.chill < .33; if (this.third) G.events.emit('chill:third', {}); } if (this.chill <= 0 && !this.fell) { this.fell = 1; G.events.emit('chill:fell', {}); }
    if (G.snow) G.snow.frost = clamp((.42 - this.chill) / .42, 0, 1);
  }
  // how much longer a job takes with cold hands
  get stiff() { return this.chill < .33 ? 1.5 : 1; }
}
