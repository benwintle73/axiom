// What AXIOM has written down about how you play. Unlike learn.js it never forgets and never adapts: it only counts.
// axiom.habits: { side:[left,right] seconds and dodges while aimed at, dist:[near,mid,far] kills, gun:{rifle,shotgun,pulse,hack} kills, still, move seconds in a fight, left:[rounds in the magazine at each reload], hurt:[nearer,farther] }
// Events: player:dodge enemy:hit hack:kill weapon:reload player:damage. Chapter 9 weighs its own rooms three times, so a player without a past is known in time.
const KEY = 'axiom.habits', blank = () => ({ v: 1, side: [0, 0], dist: [0, 0, 0], gun: { rifle: 0, shotgun: 0, pulse: 0, hack: 0 }, still: 0, move: 0, left: { rifle: [], shotgun: [] }, hurt: [0, 0] });
const sum = a => a.reduce((s, v) => s + v, 0), band = d => d < 8 ? 0 : d < 28 ? 1 : 2;
export class Habits {
  constructor(G) {
    this.G = G; this.weight = 1; this.off = false; this.h = this.read(); this.mark = JSON.stringify(this.h); this.low = null; const E = G.events, W = () => this.off ? 0 : this.weight;
    E.on('player:dodge', e => { if (e.side && this.fighting) this.h.side[e.side < 0 ? 0 : 1] += .8 * W(); });
    E.on('enemy:hit', p => { if (!p.killed || (p.enemy?.role0 || p.enemy?.kind) === 'scout') return; this.h.dist[band(p.dist ?? 15)] += W(); this.h.gun[p.enemy?.stunT > 0 ? 'pulse' : this.gun] += W(); });
    this.gun = 'rifle'; E.on('weapon:fire', e => { this.gun = e.id === 'shotgun' ? 'shotgun' : 'rifle'; });
    E.on('hack:kill', () => { this.h.gun.hack += W(); });
    E.on('weapon:reload', e => { if (e.step !== 'start' || !this.fighting) return; const L = this.h.left[e.id === 'shotgun' ? 'shotgun' : 'rifle'], m = G.weapons.slots.find(s => s.def.id === e.id)?.mag; if (m === undefined) return; for (let i = 0; i < W(); i++) L.push(m); if (L.length > 60) L.splice(0, L.length - 60); });
    E.on('player:damage', e => { if (!(e.health > 0) || e.health > 45 || this.low) return; const f = this.nearest(); if (f) this.low = { t: 0, d: f.d }; });
    E.on('mission:checkpoint', () => { this.mark = JSON.stringify(this.h); this.save(); }); E.on('mission:respawn', () => { this.h = JSON.parse(this.mark); this.low = null; }); E.on('mission:complete', () => { this.mark = JSON.stringify(this.h); this.save(); }); // dying teaches it nothing
  }
  get fighting() { const p = this.G.player.pos; return this.G.enemies.list.some(e => e.alive && !e.turned && e.alerted !== false && e.pos.distanceToSquared(p) < 1600); }
  nearest() { const p = this.G.player.pos; let b = null, bd = 1e9; for (const e of this.G.enemies.list) if (e.alive && !e.turned) { const d = Math.hypot(e.pos.x - p.x, e.pos.z - p.z); if (d < bd) { bd = d; b = e; } } return b && { e: b, d: bd }; }
  update(dt) {
    if (this.off || !(dt > 0)) return; const G = this.G, P = G.player; this.t = (this.t || 0) + dt; if (this.t > .25) { this.t = 0; this.hot = this.fighting; } if (!this.hot) return; const w = dt * this.weight, v = Math.hypot(P.vel.x, P.vel.z), lat = P.vel.x * Math.cos(P.yaw) - P.vel.z * Math.sin(P.yaw);
    if (v < .6) this.h.still += w; else this.h.move += w; if (Math.abs(lat) > 2) this.h.side[lat < 0 ? 0 : 1] += w * .25;
    if (this.low) { this.low.t += dt; if (this.low.t > 3) { const n = this.nearest(); if (n && Math.abs(n.d - this.low.d) > 1) this.h.hurt[n.d < this.low.d ? 0 : 1] += this.weight; this.low = null; } }
  }
  // the ones that are strong enough to be used against you: [{ id, value, k 0..1 }], strongest first
  strong() {
    const h = this.h, out = [], add = (id, value, share, need, n, min) => { if (n >= min && share >= need) out.push({ id, value, k: (share - need) / (1 - need) + Math.min(.25, n / min * .03) }); };
    { const s = sum(h.side), l = h.side[0] / (s || 1); add('side', l > .5 ? 'left' : 'right', Math.max(l, 1 - l), .64, s, 5); }
    { const s = sum(h.dist), i = h.dist.indexOf(Math.max(...h.dist)); add('dist', ['near', 'mid', 'far'][i], h.dist[i] / (s || 1), .55, s, 6); }
    { const g = h.gun, s = sum(Object.values(g)), k = Object.keys(g).reduce((a, b) => g[b] > g[a] ? b : a); add('gun', k, g[k] / (s || 1), .55, s, 6); }
    { const s = h.still + h.move, q = h.still / (s || 1); if (s > 40) { if (q > .5) add('ground', 'hide', q, .5, s, 40); else if (q < .2) add('ground', 'roam', 1 - q, .8, s, 40); } }
    for (const id of ['rifle', 'shotgun']) { const L = h.left[id]; if (L.length < 6 || out.some(o => o.id === 'reload')) continue; const a = [...L].sort((x, y) => x - y), m = a[a.length >> 1], r = id === 'rifle' ? 5 : 1, n = L.filter(v => Math.abs(v - m) <= r).length; add('reload', { gun: id, at: m }, n / L.length, .65, L.length, 6); }
    { const s = sum(h.hurt), q = h.hurt[0] / (s || 1); add('hurt', q > .5 ? 'push' : 'back', Math.max(q, 1 - q), .65, s, 4); }
    return out.sort((a, b) => b.k - a.k);
  }
  read() {
    try { const s = JSON.parse(localStorage[KEY]); if (s?.v === 1) return { ...blank(), ...s }; } catch { } const h = blank(); // a game from before this was counted: what the other memory still knows
    try { const m = JSON.parse(localStorage['axiom.mind'] || 'null'); if (m?.sum) { const g = k => Math.max(0, +m.sum[k] || 0), w = Math.max(0, +m.weight || 0); h.dist = [g('close'), Math.max(0, w - g('close') - g('range') - g('hack')), g('range')]; h.gun.hack = g('hack'); h.gun.pulse = g('explosive'); h.gun.rifle = Math.max(0, w - g('hack') - g('explosive')) * .6; h.still = g('still'); h.move = Math.max(0, (+m.fight || 0) - h.still); h.side = [+m.side?.l || 0, +m.side?.r || 0]; } } catch { } return h;
  }
  save() { try { localStorage[KEY] = JSON.stringify(this.h); } catch { } }
}
