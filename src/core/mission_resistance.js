// CHAPTER 3, "Resistance": Line 4, the power station, the dark Terminus lit one platform at a time, home, and the night it is attacked. Words: lines_resistance.js.
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { RESISTANCE } from './lines_resistance.js';
Object.assign(LINES, RESISTANCE);
const KEY = 'axiom.story', T = Math.PI / 180, WAYS = ['west', 'north', 'stairs'], PLAT = { A: 'west', B: 'north', C: 'stairs' }, hyp = Math.hypot;
// where people are: at the boats, in the hall once it is home, and by the hall doors while it is attacked
const BOATS = { okoro: [-2.6, 109.4, 10], pip: [-4.8, 110.6, -30], crew1: [3.6, 112.4, 40], crew2: [-5.8, 112.6, -60], teo: [-3.6, 112.8, 20], lena: [-2.2, 112.4, 0], rana: [1.4, 112.6, 10], idris: [.2, 113, 0], ilse: [4.8, 107.6, 60], oyelaran: [6, 108.4, 80] };
const HOME = { okoro: [-2.2, -31.4, 160], pip: [7, -27.4, 120], crew1: [-6.6, -29.4, 30], crew2: [8.6, -30.6, -20], teo: [-10.4, -23, 200], lena: [-12, -23.2, 170], rana: [14, -19, 180], idris: [17.6, -23, 180], ilse: [-25.2, -19, 180], oyelaran: [23.4, -23, 160], reyes: [3.6, -29.2, 60] };
const FAMILY = ['teo', 'lena', 'rana', 'idris', 'ilse', 'oyelaran'];
export class ResistanceMission extends Mission {
  CP = [[[1.6, 0, 111.6], 0], [[0, 0, 42.4], 0], [[0, 0, -17], 0], [[0, 0, -25], 0], [[0, 0, -33], 0]];
  constructor(G, L) {
    super(G, L); for (const k in L.doors) { L.doors[k].open = 0; L.doors[k].solid = false; } for (const k in L.rides) L.rides[k].id = k; this.marks = []; this.lit = new Set(); this.shut = new Set(); let taken = 'lena'; try { taken = JSON.parse(localStorage[KEY] || '{}').fallen?.taken || taken; } catch { } this.taken = taken; this.family = FAMILY.filter(p => p !== taken);
    const E = G.events; E.on('player:death', () => { this.back = true; }); E.on('scout:call', e => { if (this.stage === 2 && (this.helpN = (this.helpN || 0) + 1) < 2) this.spawn('b2'); }); E.on('enemy:death', p => { if ((p.enemy.role0 || p.enemy.kind) === 'stalker') this.later(1.2, () => this.once('l_kill')); }); E.on('stalker:step', () => this.stage === 0 && this.once('l_steps'));
    E.on('post:down', ({ p }) => this.line(LINES['x_down_' + p?.id] ? 'x_down_' + p.id : 'x_down_other')); E.on('post:out', () => this.line('x_out')); E.on('post:break', e => e.pad.what === 'bar' && this.line('x_break')); E.on('craft:made', () => { this.madeOne = true; this.once('h_made'); });
  }
  line(k) { if (this.oldNews(k)) return; const [who, text, dur] = LINES[k]; this.G.events.emit('mission:radio', { who, text, dur, line: k }); }
  once(k) { if ((this.told ||= {})[k]) return; this.told[k] = 1; this.line(k); }
  talk(...ks) { let t = .1; for (const k of ks) { this.later(t, () => this.line(k)); t += LINES[k][2] + .35; } return t; }
  shape(o) { return this.G.axiom.shape(o); }
  spawn(name, pick) { const S = this.L.squads[name], mode = Object.keys(S)[0]; for (const [x, z, yaw, path, kind = 'sentinel', how, jobs] of pick ? pick(S[mode]) : S[mode]) this.queue.push({ pos: [x, 0, z], yaw: yaw * T, squad: name, mode, path, kind, how, jobs, goal: this.stage === 4 ? 'home' : undefined }); this.flush(); }
  place(id, at, state = 'idle') { const p = this.G.people.add(id, at, state); p.yawT = (at[2] || 0) * T; return p; }
  keep() { const C = this.G.craft; return { lit: [...this.lit], shut: [...this.shut], told: { ...this.told }, made: this.madeOne, craft: C.m, posts: this.kept ? this.G.posts.m : null }; }
  take(k) { const C = this.G.craft; this.lit = new Set(k.lit); this.shut = new Set(k.shut); this.told = k.told || {}; this.madeOne = !!k.made; C.reset(); if (k.craft) { C.m = k.craft; this.back = true; } if (this.kept = !!k.posts) this.G.posts.m = k.posts; }
  begin(i, G) {
    const P = G.people, W = G.power, C = G.craft; G.player.frozen = false; this.holding = false; this.marks = []; this.target = null; this.setDoor('lockLow', 0); this.cap = i === 4 ? (G.mobile ? 8 : 10) : 7; this.setDoor('lockTop', i >= 2 ? 1 : 0); this.helpN = 0; if (i === 0) { this.told = {}; C.reset(); this.lit.clear(); this.shut.clear(); this.madeOne = false; } else if (this.back) C.back(); this.back = false; C.mark();
    G.weapons.give?.('shotgun', true); if (i === 0) G.weapons.select?.(0); G.weapons.setArmed?.(true); G.player.load = 1; G.emp.have = true; G.emp.count = Math.max(G.emp.count, 2); G.hack.have = true; G.hack.charge = 1; { const D = G.enemies.dir; if (D?.far1) { D.far0 = i < 1 ? 22 : 30; D.far1 = i < 1 ? 30 : 46; } }
    if (i === 2 && this.lit.has(this.plat)) this.lit.delete(this.plat); // died while holding it: that platform is to be done again
    // a stage entered by a test, or again after dying, finds the world as it was
    const on = { works: i >= 2, line: i >= 2, hall: i >= 3, A: i >= 3 || i === 2 && this.lit.has('A'), B: i >= 3 || i === 2 && this.lit.has('B'), C: i >= 3 || i === 2 && this.lit.has('C') }; for (const k in on) W.set(k, on[k], true);
    P.clear(); G.posts.clear(); G.posts.crew = ['okoro', this.taken === 'lena' ? 'rana' : 'lena', this.taken === 'idris' ? 'ilse' : 'idris', 'crew1']; P.add('button', [this.CP[i][0][0] - 1.4, this.CP[i][0][2] - 1, 0], 'follow'); const at = i < 2 ? BOATS : i > 2 ? HOME : null; if (at) for (const id of ['okoro', 'pip', 'crew1', 'crew2', ...this.family, ...(i > 2 ? ['reyes'] : [])]) this.place(id, at[id]);
    [this.line4, this.works, this.dark, this.home, this.attack][i].call(this, G);
  }
  // ---- 0: Line 4
  line4(G) { this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true; const go = () => { this.obj('Find the power station at the end of the line', this.L.objectives.train.p, 2); this.talk('l_go', 'l_lamp'); }; if (this.intro) this.open(go); else go(); }
  open(done) { const S = this.G.story; this.G.events.emit('story:open3', {}); S.run('opening three', [[.8, () => S.show('<b>ELEVEN NIGHTS LATER</b><span>Under the city, March 25, 2066</span>')], [4.4, () => { S.show(''); this.G.weapons.setArmed?.(false); S.shot('live'); S.say('rs_open1'); }], [9.6, () => S.say('rs_open2')], [14.4, () => S.say('rs_open3')]], 19.6, () => { this.G.weapons.setArmed?.(true); done?.(); }); }
  line4Tick(dt, z, x, G) {
    const F = this.flags; if (z < 101 && !F.a) { F.a = 1; this.spawn('t0'); this.later(5, () => this.once('l_dust')); this.later(26, () => this.line('l_name')); }
    if (z < 82 && !F.b) { F.b = 1; this.line('l_train'); } if (z < 77.4 && x > 1.7 && !F.q) { F.q = 1; this.still(5, () => { }, { pos: { x: 3, z: 60 } }); } // the train goes quiet, and the rats come out of it past your feet
    if (z < 72 && x > 1.4 && !F.c) { F.c = 1; G.events.emit('still:end', {}); this.line('l_roof'); G.events.emit('stalker:roof', { x: 3, z0: 70, z1: 60 }); G.player.addTrauma(.25); }
    if (z < 79 && !F.o) { F.o = 1; this.obj('Go through the train', [3, 0, 61], 1); } if (z < 62 && !F.d) { F.d = 1; this.spawn('t1'); this.spawn('t2'); this.obj('Reach the power station', this.L.objectives.works.p, 2.4); this.later(1.4, () => this.line('l_out')); this.later(12, () => this.line('a_line')); }
    if (F.d && this.near(this.L.objectives.works.p, 2.6)) this.carry(1);
  }
  // ---- 1: the power station
  works(G) { this.obj('Close the three breakers', null); this.target = null; this.shut.clear(); this.pickBreaker(); this.talk('k_in', 'k_breakers'); this.spawn('w0'); }
  pickBreaker() { const left = this.L.breakers.filter(b => !this.shut.has(b.id)); this.target = null; this.marks = left.map(b => ({ p: b.p, label: b.label })); this.G.events.emit('mission:objective', { text: left.length > 1 ? `Close the breakers: ${left.length} left` : 'Close the last breaker', p: null, r: 0 }); }
  worksTick(dt, G) {
    const F = this.flags, D = this.L.objectives.desk.p; if (this.shut.size < 3) { for (const b of this.L.breakers) if (!this.shut.has(b.id) && this.use(dt, b.p, 1.7, 'Hold E to close the breaker', 1.2)) { this.shut.add(b.id); const n = this.shut.size; G.events.emit('works:breaker', { id: b.id, n, p: b.p }); this.line(['k_one', 'k_two', 'k_three'][n - 1]); if (n < 3) this.later(1.6, () => this.spawn('w' + n)); else this.later(.8, () => this.still(3.8, () => this.spawn('w3'), { pos: { x: 0, z: 42 } })); if (n < 3) this.pickBreaker(); else this.obj('Start the turbines from the desk', D, 1.6); break; } return; }
    if (!F.go) { if (this.use(dt, D, 1.8, 'Hold E to start the turbines', 1.2)) { F.go = .001; this.line('k_start'); this.later(5, () => this.line('k_coming')); G.events.emit('works:start', { t: 45 }); this.obj('Hold on while the turbines spin up', D, 0); this.spawn('h1'); } return; }
    if (F.go < 45) { const o = F.go, t = F.go += dt; this.holding = true; this.hold = Math.min(1, t / 45); if (o < 17 && t >= 17) this.spawn('h2'); if (o < 32 && t >= 32) this.spawn('h3'); if (t >= 45) { this.holding = false; G.events.emit('works:run', {}); G.power.set('works', true); this.later(1.2, () => G.power.set('line', true)); this.later(.8, () => this.line('k_up')); this.later(4.6, () => this.line('k_okoro')); this.later(9.6, () => this.line('k_lock')); this.obj('Go through the pressure lock', this.L.objectives.lock.p, 1.3); F.g = 0; G.events.emit('door:open', { id: 'lockLow', pos: [0, 1.4, 8] }); } return; }
    if (F.g < 1) { F.g += dt; this.setDoor('lockLow', Math.min(1, F.g)); } else this.ride(dt, this.L.rides.lock, 2);
  }
  // ---- 2: the Terminus in the dark. Any order
  dark(G) { this.plat = null; if (!this.lit.size) { this.talk('y_1', 'y_2', 'y_3'); G.events.emit('station:enter', {}); } this.lit.size === 3 ? this.clearPlat(null, G) : this.pickPlat(); }
  pickPlat() { const S = this.L.switches, left = Object.keys(S).filter(k => !this.lit.has(k)); this.target = null; this.plat = null; this.marks = left.map(k => ({ p: S[k].p, label: S[k].label, id: k })); this.G.events.emit('mission:objective', { text: left.length > 1 ? 'Find the platform switches. Any order' : 'Light the last platform', p: null, r: 0 }); }
  darkTick(dt, G) {
    const F = this.flags, S = this.L.switches, q = G.player.pos, k = this.plat; if (!k) { for (const id in S) if (!this.lit.has(id)) { const p = S[id].p; if (!F['n' + id] && hyp(q.x - p[0], q.z - p[2]) < 21) { F['n' + id] = 1; this.spawn(id.toLowerCase() + '1'); } if (this.use(dt, p, 1.9, 'Hold E to throw the switch', 1.3)) { F['n' + id] || this.spawn(id.toLowerCase() + '1'); this.throw(id, G); return; } } return; }
    F.lt += dt; if (F.lt > 5 && !F.w) { F.w = 1; this.spawn(k.toLowerCase() + '2'); this.line(k === 'C' ? 'p_stairs' : 'p_tunnel'); } if (F.w && F.lt > 7) { let b = null, bd = 1e9; for (const e of G.enemies.list) if (e.alive && !e.turned) { const d = hyp(e.pos.x - q.x, e.pos.z - q.z); if (d < bd) { bd = d; b = e; } } if (b && this.target) this.target.p = [b.pos.x, 0, b.pos.z]; if (!this.left() || F.lt > 75 && bd > 25) this.clearPlat(k, G); }
  }
  throw(id, G) { const F = this.flags; this.plat = id; this.lit.add(id); F.lt = 0; F.w = 0; this.marks = []; G.power.set(id, true); if (this.lit.size === 2) this.later(1.4, () => this.still(3.5, () => { }, { pos: { x: { A: -16.5, B: 6.5, C: 42 }[id], z: id === 'C' ? -48.5 : -90 } })); /* the second one: they are heard not coming */ G.events.emit('station:switch', { id, n: this.lit.size, p: this.L.switches[id].p }); this.obj('Hold the platform', this.L.ways[PLAT[id]].p, 0); this.later(1.6, () => this.line(['p_first', 'p_second', 'p_third'][this.lit.size - 1])); if (this.lit.size === 2) this.later(12, () => this.line('a_light')); }
  clearPlat(id, G) { this.plat = null; this.flags.lt = 0; G.craft.mark(); G.events.emit('mission:checkpoint', {}); for (const w of G.weapons.slots || []) w.reserve = w.def.reserveMax; if (this.lit.size < 3) return this.pickPlat(); this.plat = 'end'; this.flags.w = 0; this.flags.lt = -1e9; this.obj('Go back to the hall', [0, 0, -29], 2); G.power.set('hall', true); G.events.emit('station:home', {}); this.place('reyes', [-1.4, -62, 180]); G.people.walk(G.people.by.reyes, HOME.reyes[0], HOME.reyes[1], HOME.reyes[2]); this.flags.end = 1; }
  // ---- 3: home. Nothing shoots at you here
  home(G) { this.step = 0; this.obj('Talk to the man at the wall', this.L.objectives.wall.p, 2); this.later(1, () => this.line('h_pip')); G.events.emit('home:start', {}); G.craft.gain(20, { x: 0, z: -25 }); }
  homeTick(dt, G) {
    const O = this.L.objectives, F = this.flags; this.tools(dt, G); if (this.step === 0 && this.near(O.wall.p, 2.6)) { this.step = 1; const t = this.talk('w_1', 'w_2', 'w_3', 'w_4', 'w_5'); G.events.emit('home:wall', {}); this.target.r = 0; this.later(t - 1, () => { this.step = 2; this.obj('See what the workshop can do', O.bench.p, 2.6); this.later(1.4, () => this.line('h_okoro')); }); }
    if (this.step === 2 && this.near(O.bench.p, 3)) { if (!F.b) { F.b = 1; this.line('h_bench'); this.obj('Make something at the bench', O.bench.p, 0); } F.bt = (F.bt || 0) + dt; if (this.madeOne || F.bt > 25) { this.step = 3; this.later(2.4, () => { this.line('h_echo'); G.events.emit('home:echo', {}); }); this.later(7.4, () => this.line('h_kade')); this.later(11, () => { G.events.emit('home:alarm', {}); const t = this.talk('d_warn', 'd_plan', 'd_bell'); this.later(t - 5, () => { G.posts.open = true; this.step = 4; G.craft.gain(70, { x: 0, z: -28 }); this.obj('Choose what goes where. Ring the bell when ready', O.bell.p, 1.8); }); }); } }
    if (this.step === 4 && this.use(dt, O.bell.p, 1.7, 'Hold E to ring the bell', 1.4)) { G.events.emit('home:bell', {}); G.posts.save(); this.kept = true; this.carry(4); }
  }
  // the bench: six things on the wall above it
  tools(dt, G) { const C = G.craft, P = G.player.pos; if (P.z < -19 || G.posts.card) return; let b = -1, bd = .75; this.L.tools.forEach(([x, z], i) => { const d = hyp(P.x - x, (P.z - z) * .4); if (d < bd) { bd = d; b = i; } }); if (b < 0) return; const u = this.tool = C.upgrades[b], have = C.has(u.id), ok = C.scrap >= u.cost; G.posts.card = { title: u.name, text: u.text, at: have ? 'Made' : 'Workshop', cost: have ? undefined : u.cost, ok, up: u.id }; if (have) return; if (!ok) { this.prompt = 'Not enough scrap'; this.useT = 0; } else if (this.use(dt, [P.x, 0, P.z], 1, 'Hold E to make it', .9)) { C.buy(u); this.useT = -.6; } }
  // ---- 4: the defence
  attack(G) {
    const B = G.posts; if (this.kept) B.restore(); else { B.build(B.by.barW, 'bar', true); B.build(B.by.n1, 'turret', true); B.build(B.by.s1, 'okoro', true); B.build(B.by.w2, B.crew[2], true); } this.helpers((this.tries || 0) * 2); if (G.craft.scrap < 20) G.craft.scrap = 20; G.events.emit('defence:start', {}); B.open = true; if (!this.tries) this.got = null; /* back after dying: on with the wave they had reached, not from the first */ const at = this.got?.n || 0; B.home = at ? Math.max(70, this.got.home) : 100; this.ease = Math.max(.3, .68 ** (this.tries || 0)); /* a long fight: every new try is clearly lighter */ this.wave = -1; this.waveT = 0; this.cutId = null; this.obj('They are coming. Last changes', [0, 0, -40], 0); for (const id in HOME) { const p = G.people.by[id]; if (p && p.state !== 'post') p.brave = false; }
    this.later(1, () => this.line('x_start')); this.later(9, () => { B.open = false; B.fight = true; this.next(at, G); });
  }
  // after a lost try people take posts of their own accord, two more each time: nobody is stuck here for having set up nothing
  helpers(n) { const B = this.G.posts; for (const id of ['n1', 'w1', 's1', 'barW', 'barN', 'barS', 'n2', 'w2', 's2']) { const p = B.by[id]; if (n <= 0) return; if (!p || p.what) continue; const f = B.free(); B.build(p, p.kind === 'bar' ? 'bar' : id === 'n1' ? 'turret' : f.includes('okoro') ? 'okoro' : f[0] || 'turret', true); n--; } }
  weak() { const B = this.G.posts; return WAYS.slice().sort((a, b) => B.strength(a) - B.strength(b))[0]; }
  far() { const q = this.G.player.pos; return WAYS.slice().sort((a, b) => hyp(this.L.ways[b].p[0] - q.x, this.L.ways[b].p[2] - q.z) - hyp(this.L.ways[a].p[0] - q.x, this.L.ways[a].p[2] - q.z))[0]; }
  next(n, G) {
    this.wave = n; this.waveT = 0; this.got = { n, home: G.posts.home }; const go = (w, ...ix) => { this.spawn(w, s => ix.map(i => s[i])); G.events.emit('defence:way', { way: w, n: ix.length }); }, w = this.weak(), others = WAYS.filter(k => k !== w), f = this.far(); G.events.emit('defence:wave', { n, of: 6 }); this.obj('Keep them out of the hall', this.L.ways[n === 2 ? f : w].p, 0);
    if (n === 0) { for (const k of WAYS) go(k, 0, 2); this.later(3, () => this.line('x_probe')); }
    if (n === 1) { go(w, 0, 1, 2, 3, 4); go(others[0], 0); go(others[1], 0); this.line('x_' + w); }
    if (n === 2) { go(f, 0, 1, 2, 3); this.later(9, () => { const g = this.far(); go(g, 0, 1, 2); this.line('x_away'); }); }
    if (n === 3) { const id = Object.keys(PLAT).find(k => PLAT[k] === w); this.cutId = id; G.power.set(id, false); this.line('x_cut'); G.events.emit('defence:cut', { id }); go(w, 4, 2); this.later(2, () => { const o = WAYS.filter(k => k !== w); go(o[0], 4, 0); go(o[1], 1, 3); }); }
    if (n === 4) { go(w, 0, 1, 2, 3); go(others[0], 0, 2, 4); this.later(12, () => { const k = this.weak(); go(k, 0, 1, 3); this.line('x_' + k); }); }
    if (n === 5) { for (const k of WAYS) go(k, 0, 1, 2); this.line('x_all'); this.later(8, () => { const k = this.weak(), p = this.L.squads[k].alert[0]; this.queue.unshift({ pos: [p[0], 0, p[1]], yaw: p[2] * T, squad: 'big', mode: 'alert', kind: 'reaper', goal: 'home' }); this.line('x_big'); }); this.later(16, () => { for (const k of WAYS) go(k, 1, 3, 4); }); }
  }
  attackTick(dt, G) {
    const F = this.flags, B = G.posts, q = G.player.pos; if (F.count) return this.countTick(dt, G); if (this.wave < 0) return; const t = this.waveT += dt; this.holding = true; this.hold = B.home / 100;
    if (this.cutId) { const S = this.L.switches[this.cutId]; if (this.use(dt, S.p, 1.9, 'Hold E to throw the switch', .9)) { G.power.set(this.cutId, true); this.line('x_lit'); G.events.emit('station:switch', { id: this.cutId, again: true, p: S.p }); this.cutId = null; this.marks = []; this.obj('Keep them out of the hall', this.L.ways[this.weak()].p, 0); } else if (this.target?.p !== S.p) this.obj('Get the lights back on', S.p, 1.6); }
    else { let b = null, bd = 1e9; for (const e of G.enemies.list) if (e.alive && !e.turned) { const d = hyp(e.pos.x - q.x, e.pos.z - q.z) - (e.pos.z > -31 ? 30 : 0); if (d < bd) { bd = d; b = e; } } if (b && this.target && !(b.cloak > .6)) this.target.p = [b.pos.x, 0, b.pos.z]; }
    // the hall: what stands in it hurts home
    let n = 0; for (const e of G.enemies.list) if (e.alive && !e.turned && !(e.stunT > 0) && e.pos.z > -30.5 && e.pos.z < -13 && e.kind !== 'scout') n++; if (n) { B.home -= n * 2.4 * dt * (this.ease ?? 1); if (!F.hall || G.time.t > F.hall) { F.hall = G.time.t + 14; this.line('x_hall'); G.events.emit('defence:hall', { n }); } if (B.home <= 0 && !(this.respawnT > 0)) { B.home = 0; this.line('x_lost'); G.player.frozen = true; G.events.emit('mission:lost', {}); this.respawnT = 3.4; this.back = true; return; } }
    const left = this.left(); if (this.wave < 5) { if (t > 6 && (left <= 1 || t > 46) && !this.cutId) { if (!F.rest) { F.rest = 1; this.later(left ? 1 : 6, () => { F.rest = 0; this.next(this.wave + 1, G); }); } } } else if (t > 48 || t > 26 && left <= 2) this.count_(G);
  }
  // halfway through, they stop
  count_(G) {
    const F = this.flags; F.count = .001; this.queue.length = 0; this.holding = false; this.obj('', null); this.target = null; if (this.cutId) { G.power.set(this.cutId, true); this.cutId = null; } if (this.count() < 5) for (const k of WAYS) this.spawn(k, s => [s[0], s[1]]); G.posts.fight = false; for (const p of G.posts.list) if (p.downT) { p.downT = 0; p.hp = p.max * .3; const q = G.people.by[p.who]; if (q) G.people.set(q, 'post'); } this.counting = true; G.events.emit('defence:count', { n: 41 }); if (G.enemies.tally) G.enemies.tally(); else for (const e of G.enemies.list) if (e.alive) e.stun?.(40, e.pos);
    this.talk('c_1', 'c_2', 'c_3', 'c_4'); this.later(15.4, () => { G.events.emit('defence:leave', {}); G.enemies.leave?.(this.L.ways); }); this.later(22, () => this.end(G));
  }
  countTick() { }
  end(G) {
    G.axiom.save(); const S = G.story, P = G.people, pose = (x, z, yaw, pitch = 0) => { const q = G.player; q.pos.set(x, 0, z); q.vel.set(0, 0, 0); q.yaw = yaw * T; q.pitch = pitch; q.crouchToggle = false; }; this.save(); this.done = true; G.enemies.clear(); G.weapons.setArmed?.(false); this.target = null; G.events.emit('home:after', {});
    S.run('closing three', [[.2, () => S.shot('black')], [1.8, () => { for (const [id, at] of Object.entries({ okoro: [4.6, -30.8, 70], reyes: [2.2, -28.6, -150], pip: [5.6, -29, 60] })) this.place(id, at); pose(4.6, -27, 24); S.shot('live'); S.say('c_5'); }], [5, () => S.say('c_6')], [8.6, () => S.say('c_7')], [12, () => S.say('c_8')], [16.2, () => { pose(2.6, -26.6, 180, .08); S.shot('live'); G.events.emit('home:names', {}); S.say('c_9'); }], [22, () => { S.shot('title'); S.show('<h1>MERCER</h1><span>Chapter 3: Resistance</span>', 'title'); }]], 27.6, () => { this.done = false; this.finish(); });
  }
  save() { try { const s = JSON.parse(localStorage[KEY] || '{}'); s.resistance = { hurt: [...this.G.posts.hurt], count: 41 }; localStorage[KEY] = JSON.stringify(s); } catch { } }
  tick(dt, z, s, x) {
    const G = this.G; G.posts.update(dt, this); if (s === 0) this.line4Tick(dt, z, x, G); else if (s === 1) this.worksTick(dt, G); else if (s === 2) { if (this.flags.end) { if (z > -33) this.carry(3); } else this.darkTick(dt, G); } else if (s === 3) this.homeTick(dt, G); else this.attackTick(dt, G);
  }
}
