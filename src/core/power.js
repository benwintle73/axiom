// Which rooms have electricity. layout.regions says where, G.power.v[id] is 0 dark .. 1 lit and glides; render, level, enemies and audio read it.
// events: power:on{id} power:off{id} (the moment the switch is thrown; quiet: set without a show, at a checkpoint)
export class Power {
  constructor(G) { this.G = G; this.R = G.layout.regions || []; this.v = {}; this.to = {}; for (const r of this.R) this.v[r.id] = this.to[r.id] = r.id === 'landing' ? 1 : 0; }
  set(id, on, quiet = false) { const t = on ? 1 : 0; if (quiet) this.v[id] = t; if (this.to[id] === t) return; this.to[id] = t; this.G.events.emit(on ? 'power:on' : 'power:off', { id, quiet }); }
  region(x, z) { for (const r of this.R) if (x >= r.x0 && x <= r.x1 && z >= r.z0 && z < r.z1) return r; return null; }
  // layout.lit: zones without a switch that are lit all the same
  lit(x, z) { const L = this.G.layout; return L.lit?.some(id => { const q = L.zones.find(w => w.id === id); return x >= q.x0 && x <= q.x1 && z >= q.z0 && z < q.z1; }) ? 1 : 0; }
  // how lit this spot is. Chapters without regions are always lit
  at(x, z) { if (!this.R.length) return 1; const r = this.region(x, z); return r ? this.v[r.id] : this.lit(x, z); }
  update(dt) { for (const k in this.v) { const d = this.to[k] - this.v[k]; if (d) this.v[k] += Math.sign(d) * Math.min(Math.abs(d), dt * (d > 0 ? .7 : 4)); } }
}
