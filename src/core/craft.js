// Scrap and what it buys. Machines leave scrap where they fall, caches lie about; walk over it. Upgrades are made at the bench and kept for every later chapter.
// events: scrap:drop{s} scrap:get{n,p} scrap:cache{i,p} craft:made{id} craft:poor{}
const KEY = 'axiom.story', DROP = { sentinel: 6, broken: 4, hunter: 5, scout: 3, stalker: 8, reaper: 40 };
export const UPGRADES = [
  { id: 'lens', name: 'Lamp lens', text: 'Your lamp shows the outline of what is hiding', cost: 20 },
  { id: 'vest', name: 'Plate vest', text: 'A third more health', cost: 30 },
  { id: 'mag', name: 'Long magazine', text: 'Carbine: 42 rounds instead of 30', cost: 25 },
  { id: 'brake', name: 'Muzzle brake', text: 'Carbine: climbs half as much', cost: 20 },
  { id: 'coil', name: 'Wide coil', text: 'Pulse grenades reach half as far again', cost: 25 },
  { id: 'aerial', name: 'Long aerial', text: 'Clicker: machines stay on your side for 28 seconds', cost: 30 },
  { id: 'b_cell', name: 'New battery', text: 'For Button. His old one hums', cost: 15 },
  { id: 'b_hoop', name: 'A second guard', text: 'For Button. He likes it', cost: 10 },
];
export class Craft {
  constructor(G) { this.G = G; this.upgrades = UPGRADES; this.scrap = 0; this.on = !!G.layout.tools; this.made = new Set(); this.drops = []; this.caches = []; const E = G.events; if (G.chapter > 3) { try { this.made = new Set(JSON.parse(localStorage[KEY] || '{}').kit || []); } catch { } this.apply(); } if (!this.on) return; E.on('enemy:death', p => { const n = DROP[p.enemy.role0 || p.enemy.kind] || 5, s = { n, e: p.enemy, x: p.enemy.pos.x, z: p.enemy.pos.z, t: 0 }; this.drops.push(s); E.emit('scrap:drop', { s }); }); }
  reset() { this.scrap = 0; this.made.clear(); this.drops.length = 0; this.caches = (this.G.layout.caches || []).map(([x, z], i) => ({ i, x, z, got: false })); this.apply(); }
  has(id) { return this.made.has(id); }
  gain(n, p) { this.scrap += n; this.G.events.emit('scrap:get', { n, p }); }
  buy(u) { if (this.has(u.id)) return false; if (this.scrap < u.cost) { this.G.events.emit('craft:poor', {}); return false; } this.scrap -= u.cost; this.made.add(u.id); this.apply(); this.save(); this.G.events.emit('craft:made', { id: u.id }); return true; }
  // the numbers behind each upgrade. Always from the unchanged values, so it can be called again at any time
  apply() {
    const G = this.G, D = G.weapons.slots?.[0]?.def; if (D) { this.base ||= { magSize: D.magSize, climb: D.climb }; D.magSize = this.has('mag') ? 42 : this.base.magSize; D.climb = this.has('brake') ? this.base.climb.map(c => [c[0] * .5, c[1] * .5]) : this.base.climb; }
    G.player.maxHealth = this.has('vest') ? 133 : 100; if (G.player.alive) G.player.health = G.player.maxHealth; G.emp.reach = this.has('coil') ? 1.5 : 1; G.hack.long = this.has('aerial') ? 28 : 0;
  }
  save() { try { const s = JSON.parse(localStorage[KEY] || '{}'); s.kit = [...this.made]; localStorage[KEY] = JSON.stringify(s); } catch { } }
  mark() { this.m = { scrap: this.scrap, got: this.caches.map(c => c.got), made: [...this.made] }; }
  back() { if (!this.m) return; this.scrap = this.m.scrap; this.made = new Set(this.m.made); this.caches.forEach((c, i) => c.got = this.m.got[i]); this.drops.length = 0; this.apply(); }
  update(dt) {
    if (!this.on) return; const P = this.G.player.pos; if (!this.G.player.alive) return;
    for (let i = this.drops.length - 1; i >= 0; i--) { const s = this.drops[i]; s.t += dt; if (s.e && !s.e.alive && !s.e.free) { s.x = s.e.pos.x; s.z = s.e.pos.z; } else s.e = null; if (s.t > .8 && (P.x - s.x) ** 2 + (P.z - s.z) ** 2 < 5.8) { this.drops.splice(i, 1); this.gain(s.n, s); } }
    for (const c of this.caches) if (!c.got && (P.x - c.x) ** 2 + (P.z - c.z) ** 2 < 2.9) { c.got = true; this.G.events.emit('scrap:cache', { i: c.i, p: c }); this.gain(10, c); if (this.G.emp.count < this.G.emp.max && c.i % 3 === 0) this.G.emp.count++; }
  }
}
