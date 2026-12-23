// The defence: what you built, who you put where, and how it holds. Simulation only; layout.pads says where, level draws what stands there, people.js moves the people.
// pad: { ...layout.pads[id], what: null|'bar'|'turret'|'who', who (person id), hp, max, target (enemy), fireT, downT }
// events: post:build{pad} post:fire{pad,target,pos} post:hit{pad,n} post:break{pad} post:down{pad,p} post:up{pad,p} post:out{pad,p} post:pick{pad,i}
export const COST = { bar: 15, turret: 35 }, HP = { bar: 260, turret: 170, who: 120 };
const GUN = { turret: { r: 26, dmg: 6, t: .16 }, who: { r: 24, dmg: 8, t: .36 }, okoro: { r: 30, dmg: 18, t: .5 } };
const TEXT = { bar: ['Barricade', 'Slows them down and gives cover. It breaks.'], turret: ['Turret', 'A captured gun. Fires at anything it can see.'], okoro: ['Okoro', 'The best shot in the city.'], lena: ['Lena', 'Mends what stands near her.'], idris: ['Idris', 'Sees them before anyone. Steady with a rifle.'], ilse: ['Ilse', 'Gets people back on their feet.'], rana: ['Rana', 'Steady with a rifle.'], crew1: ['Wen', 'Okoro\'s second. Good with a rifle.'], crew2: ['Sol', 'Carries more ammunition than sense.'] };
export class Posts {
  constructor(G) { this.G = G; this.list = Object.values(G.layout.pads || {}).map(p => ({ ...p, box: G.layout.doors[p.id], what: null, who: null, hp: 0, max: 1, target: null, fireT: 0, downT: 0, i: 0 })); this.by = Object.fromEntries(this.list.map(p => [p.id, p])); this.crew = []; this.open = false; this.fight = false; this.card = null; this.home = 100; this.a = new G.THREE.Vector3(); this.b = new G.THREE.Vector3(); this.hurt = []; }
  clear() { for (const p of this.list) { p.what = p.who = p.target = null; p.hp = 0; this.wall(p, false); } this.home = 100; this.hurt.length = 0; this.open = this.fight = false; this.card = null; }
  wall(p, on) { const d = p.box, P = this.G.physics; if (!d || !!d.solid === on) return; d.solid = on; on ? P.add(d) : P.remove(d); P.build(); }
  free() { return this.crew.filter(id => !this.hurt.includes(id) && !this.list.some(p => p.who === id)); }
  choices(p) { return p.kind === 'bar' ? ['bar'] : ['turret', ...this.free()]; }
  strength(way) { let s = 0; for (const p of this.list) if (p.way === way && p.what && p.hp > 0 && !p.downT) s += p.hp / p.max * (p.what === 'bar' ? .7 : 1); return s; }
  build(p, what, quiet) { p.who = what === 'bar' || what === 'turret' ? null : what; p.what = p.who ? 'who' : what; p.max = p.hp = HP[p.what]; p.downT = 0; p.target = null; if (!p.who) this.wall(p, true); else if (this.G.people.by[p.who]) { const q = this.G.people.by[p.who]; if (quiet) this.G.people.add(p.who, [p.x, p.z, p.face], 'post'); else { this.G.people.walk(q, p.x, p.z, p.face); q.then = r => this.G.people.set(r, 'post'); } } this.G.events.emit('post:build', { pad: p, quiet: !!quiet }); }
  save() { this.m = this.list.map(p => p.who || p.what); } restore() { this.list.forEach((p, i) => this.m?.[i] && this.build(p, this.m[i], true)); }
  // machines, or whatever stands in for them, hurt a post through this
  strike(p, n, enemy) {
    if (!p.what || p.hp <= 0 || !this.fight) return; p.hp -= n * (this.G.mission.ease ?? 1); p.hitT = this.G.time.t; this.G.events.emit('post:hit', { pad: p, n, enemy }); if (p.hp > 0) return; p.hp = 0; p.target = null;
    if (p.who) { p.downT = 30; const q = this.G.people.by[p.who]; if (q) this.G.people.set(q, 'down'); this.G.events.emit('post:down', { pad: p, p: q }); } else { this.wall(p, false); this.G.events.emit('post:break', { pad: p }); p.what = null; }
  }
  update(dt, M) {
    if (!this.list.length) return; const G = this.G, I = G.input, P = G.player; this.card = null; I.modal = false; let near = null, nd = 2.1; if (P.alive && (this.open || this.fight) && !P.frozen) for (const p of this.list) { const d = Math.hypot(P.pos.x - p.x, P.pos.z - p.z) - (p.kind === 'bar' ? .9 : 0); if (d < nd) { nd = d; near = p; } }
    if (near) this.offer(dt, near, M); for (const p of this.list) if (p.what) this.tick(dt, p);
  }
  offer(dt, p, M) {
    const G = this.G, I = G.input, at = [p.x, 0, p.z], C = G.craft;
    if (p.downT) { const q = G.people.by[p.who]; if (M.use(dt, at, 3.4, `Hold E to help ${q?.name} up`, 1.6)) { p.downT = 0; p.hp = p.max * .7; if (q) G.people.set(q, 'post'); G.events.emit('post:up', { pad: p, p: q }); } return; }
    if (p.what) { const T = TEXT[p.who || p.what]; this.card = { title: T[0], text: T[1], at: p.name, hp: p.hp / p.max }; if (this.fight && !p.who && p.hp < p.max * .75 && C.scrap >= 5 && M.use(dt, at, 3.4, 'Hold E to repair: 5 scrap', .9)) { C.scrap -= 5; p.hp = p.max; G.events.emit('post:build', { pad: p }); } else if (this.open && !this.fight && M.use(dt, at, 3.4, 'Hold E to take it away', .9)) { if (p.who) { const q = G.people.by[p.who]; if (q) G.people.set(q, 'idle'); } else { C.scrap += COST[p.what]; this.wall(p, false); } p.what = p.who = null; p.hp = 0; M.useT = -.6; } return; }
    const L = this.choices(p), step = L.length > 1 ? I.cycle : 0; I.modal = L.length > 1; if (step) { p.i = (p.i + step + L.length) % L.length; G.events.emit('post:pick', { pad: p, i: p.i }); M.useT = 0; } p.i = Math.min(p.i, L.length - 1); const w = L[p.i], T = TEXT[w], cost = COST[w] || 0, ok = C.scrap >= cost; this.card = { title: T[0], text: T[1], at: p.name, cost, ok, n: L.length, i: p.i };
    if (!ok) { M.prompt = 'Not enough scrap'; M.useT = 0; } else if (M.use(dt, at, 3.4, cost ? 'Hold E to build' : `Hold E to ask ${T[0]}`, .7)) { C.scrap -= cost; this.build(p, w); M.useT = -.6; }
  }
  tick(dt, p) {
    const G = this.G; if (p.downT) { p.downT -= dt; if (p.downT <= 0) { const q = G.people.by[p.who]; this.hurt.push(p.who); G.events.emit('post:out', { pad: p, p: q }); if (q) G.people.walk(q, -24, -19, 180); p.what = p.who = null; p.downT = 0; } return; }
    const shoots = p.what !== 'bar'; if (!this.fight) return; if (p.who && G.people.by[p.who]?.state !== 'post') return;
    if (p.who === 'lena') for (const q of this.list) if (q.what && !q.who && q.hp > 0 && Math.hypot(q.x - p.x, q.z - p.z) < 14) q.hp = Math.min(q.max, q.hp + 5 * dt); if (p.who === 'ilse') for (const q of this.list) if (q.downT && Math.hypot(q.x - p.x, q.z - p.z) < 18 && (q.downT -= dt) < 24) { q.downT = 0; q.hp = q.max * .5; const r = G.people.by[q.who]; if (r) G.people.set(r, 'post'); G.events.emit('post:up', { pad: q, p: r }); }
    // who can it see
    p.seeT = (p.seeT || 0) - dt; const g = GUN[p.who] || GUN[p.what], R = g?.r || 3.4; if (p.seeT <= 0) { p.seeT = .22; let bd = R; p.target = null; this.a.set(p.x, 1.35, p.z); p.near = 0; for (const e of G.enemies.list) { if (!e.alive || e.turned || e.cloak > .6 && p.who !== 'idris') continue; const d = Math.hypot(e.pos.x - p.x, e.pos.z - p.z); if (d > R) continue; this.b.set(e.pos.x, e.pos.y + (e.aimY || 1.2), e.pos.z); if (shoots && !G.physics.clear(this.a, this.b)) continue; p.near++; if (d < bd) { bd = d; p.target = e; } } }
    if (!G.enemies.strikesPosts && p.near) this.strike(p, p.near * (shoots ? 4 : 18) * dt, p.target); // until the machines aim at them themselves
    if (!shoots || !p.target?.alive || !p.what) return; if ((p.fireT -= dt) > 0) return; p.fireT = g.t * (.8 + Math.random() * .5); const e = p.target; this.b.set(e.pos.x, e.pos.y + (e.aimY || 1.2), e.pos.z); this.a.set(p.x, 1.35, p.z); const d = this.b.clone().sub(this.a).normalize(), hit = Math.random() < (p.who === 'okoro' ? .85 : .66); G.events.emit('post:fire', { pad: p, target: e, hit, from: this.a, to: this.b }); if (hit) e.damage(g.dmg, { part: 'torso', point: this.b.clone(), dir: d, force: .6, source: 'post' }) && G.events.emit('post:kill', { pad: p, enemy: e });
  }
}
