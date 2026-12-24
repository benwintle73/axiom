// What the machines build here: pylons, the fence they hold up, a bridge, plates to stand behind. You can break them; an Architect puts them back, slowly, layer by layer.
// layout.builds[id]: { kind, x, z, hx, hz, hy, hp, sec (to build), up (at the start), needs [ids] (stands only while these do), solidDown (blocks the way while it is missing) }. The same objects stand in layout.doors, so that the path grid knows them.
// state: k 0..1 how much of it is there, hurt 0..1, by (the Architect at work). Level draws from these.
// events: build:hit{b,point,n} build:break{b} build:start{b,by} build:done{b}
export class Builds {
  constructor(G) {
    this.G = G; this.list = Object.values(G.layout.builds || {}); this.by = G.layout.builds || {}; for (const b of this.list) { b.max = b.hp; b.k = b.up ? 1 : 0; b.hurt = 0; b.worker = null; } if (!this.list.length) return; this.reset();
    G.events.on('impact', e => { if (e.box?.build && e.source === 'player') this.hit(e.box, e.damage || 20, e.point); }); G.events.on('emp:burst', e => { for (const b of this.list) if (b.max && b.k > .3 && Math.hypot(b.x - e.pos.x, b.z - e.pos.z) < 4.5) this.hit(b, 80, e.pos); });
  }
  reset(ids) { for (const b of this.list) if (!ids || ids.includes(b.id)) { b.build = true; b.hp = b.max; b.hurt = 0; b.worker = null; b.k = b.up ? 1 : 0; this.wall(b); } }
  set(id, up) { const b = this.by[id]; b.k = up ? 1 : 0; b.hp = b.max; b.hurt = 0; b.worker = null; this.wall(b); }
  whole(b) { return b.needs ? b.needs.every(n => this.by[n].k >= 1) : b.k >= 1; }
  wall(b) { const on = b.solidDown ? b.k < 1 : b.k > .55, P = this.G.physics; if (!!b.solid === on) return; b.solid = on; on ? P.add(b) : P.remove(b); P.build(); }
  hit(b, n, point) { if (!b.max || b.k < .3) return; b.hp -= n; b.hurt = 1 - Math.max(0, b.hp) / b.max; this.G.events.emit('build:hit', { b, point, n }); if (b.hp > 0) return; b.k = 0; b.hp = b.max; b.hurt = 0; b.worker = null; this.wall(b); this.G.events.emit('build:break', { b, point }); }
  // the nearest thing for this one to put up. mine: it works for you, and takes what you need first
  work(e, mine) { let best = null, bs = 1e9; const P = this.G.player.pos; for (const b of this.list) { if (!b.sec || b.k >= 1 || b.worker && b.worker !== e && b.worker.alive || b.solidDown && !mine || !mine && b.up === false) continue; const d = Math.hypot(b.x - e.pos.x, b.z - e.pos.z), s = d + (mine && b.solidDown ? -40 : mine ? Math.hypot(b.x - P.x, b.z - P.z) : 0); if (d < (mine ? 60 : 46) && s < bs) { bs = s; best = b; } } return best; }
  raise(b, e, dt) { if (b.k === 0 && b.worker !== e) { b.worker = e; this.G.events.emit('build:start', { b, by: e }); } b.worker = e; b.k = Math.min(1, b.k + dt / b.sec); if (b.k >= 1) { b.worker = null; b.hp = b.max; b.hurt = 0; this.G.events.emit('build:done', { b, by: e }); } this.wall(b); return b.k >= 1; }
  update(dt) { for (const b of this.list) if (b.needs) { const w = this.whole(b), was = b.k; b.k = Math.max(0, Math.min(1, b.k + (w ? dt * 1.6 : -dt * 5))); if (w && was < 1 && b.k >= 1) this.G.events.emit('build:done', { b }); if (!w && was >= 1) this.G.events.emit('build:break', { b }); this.wall(b); } }
}
