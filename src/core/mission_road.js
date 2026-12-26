// CHAPTER 5, "The Long Road": five trailers, one night. Everything happens on a train that stands still while the world goes by (level/road). Words: lines_road.js.
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { ROAD } from './lines_road.js'; import { RoadTitan } from '../enemies/road_titan.js'; import { BRAKES, PIN, LADDERS, ROADY } from '../level/road/layout.js';
Object.assign(LINES, ROAD);
const KEY = 'axiom.story', hyp = Math.hypot, rr = (a, b) => a + (b - a) * Math.random(), SIGNS = ['dist', 'mile1', 'speed', 'exit', 'mile2', 'diner', 'chains', 'mile3', 'curve']; export const HITCH = 105, WIND = 3.4; const TIN = { dmg: 6, hit: .42, range: 15, rest: 1.3 }, HUSH = { ...TIN, range: 0 }; // it helps on its own trailer. It is not there to win the night for you
export class RoadMission extends Mission {
  CP = [[[-.1, 0, -24], 180], [[-.2, 0, 8.9], 180], [[-.2, 0, 8.9], 0], [[-.9, 0, -5.4], 180], [[1.25, 0, 23.0], 180], [[-.2, 0, 8.9], 0]];
  constructor(G, L) {
    super(G, L); this.marks = []; this.told = {}; this.titan = G.titan = new RoadTitan(G); this.trucks = []; this.quiet = true; this.cut = false; this.brakes = [0, 0, 0]; this.pin = 0; this.signT = 0; this.signI = 0; this.decks = L.decks; this.rear = L.boxes.filter(b => b.z > 25.95);
    const E = G.events; E.on('held:wake', ({ enemy }) => this.woke(enemy)); E.on('hack:end', () => { this.G.hack.long = 0; }); E.on('truck:burn', ({ t }) => this.burnt(t)); E.on('truck:gone', ({ t }) => { this.trucks = this.trucks.filter(q => q !== t); });
    E.on('weapon:fire', () => { if (this.stage === 3 && this.flags.dark && this.titan.mode !== 'off') { this.quiet = false; this.once('d_heard'); for (const e of G.enemies.list) if (e.ride) e.ride.hold = false; } }); E.on('titan:listen', ({ on }) => { if (this.stage === 3 && on) this.once('d_rule'); });
    E.on('hunter:land', ({ enemy }) => { if (enemy.pos.z < -6 && enemy.pos.z > -21) this.once('r_in', .4); });
  }
  // ---- shared words
  line(k) { if (this.oldNews(k)) return; const [who, text, dur] = LINES[k]; this.G.events.emit('mission:radio', { who, text, dur, line: k }); }
  once(k, wait = 0) { if ((this.told ||= {})[k]) return false; this.told[k] = 1; wait ? this.later(wait, () => this.line(k)) : this.line(k); return true; }
  talk(...ks) { let t = .1; for (const k of ks) { this.later(t, () => this.line(k)); t += LINES[k][2] + .35; } return t; }
  shape(o) { return this.G.axiom.shape(o); }
  count(...s) { return this.G.enemies.list.filter(e => e.alive && !e.turned && !e.held && !(e.ride?.hold) && (!s.length || s.includes(e.squad))).length; }
  keep() { return { told: { ...this.told }, quiet: this.quiet, cut: this.cut, tin: this.tin?.alive ? 1 : 0 }; }
  take(k) { this.told = k.told || {}; this.quiet = k.quiet !== false; this.cut = !!k.cut; this.tinAlive = k.tin; }
  machine(kind, via, o = {}) { const p = o.at || [0, 0]; return this.G.enemies.spawn(this.shape({ kind, via, pos: [p[0], 0, p[1]], yaw: o.yaw || 0, squad: o.squad || 's' + this.stage, mode: 'alert', ...o })); }
  // Hunters out of the dark behind, on the road beside the train
  pack(n, sides = 0, o = {}) { for (let i = 0; i < n; i++) { const side = sides || (i % 2 ? -1 : 1); this.later(i * .5, () => this.machine('hunter', 'pace', { side, lane: (i % 3) * .55 * (side > 0 ? .4 : 1), z: 56 + i * 3, dz: rr(-5, 5), wait: rr(.9, 2.2) + i * .8, ...o })); } this.line(sides < 0 ? 'r_left' : sides > 0 ? 'r_right' : 'r_both'); }
  shells() { const G = this.G; for (const w of G.weapons.slots || []) w.reserve = w.def.reserveMax; G.emp.count = Math.max(G.emp.count, 3); if (G.folk) G.folk.give = 2.2; G.events.emit('ammo:get', { r: 60, s: 12, p: { x: G.player.pos.x, z: G.player.pos.z } }); }
  begin(i, G) {
    const R = G.road, W = G.level.weather; G.player.frozen = false; this.holding = false; this.marks = []; this.target = null; this.cap = 12; if (i === 0) { this.told = {}; this.quiet = true; this.cut = false; this.tinAlive = false; } if (this.respawning || this.st === 0 && (i === 0 || G.TEST && this.jump || this.tries)) G.level.verge.clear?.();
    this.titan.off(); this.trucks = []; G.weapons.give?.('shotgun', true); if (i === 0) G.weapons.select?.(0); G.weapons.setArmed?.(true); G.player.load = 1; G.emp.have = true; G.emp.count = Math.max(G.emp.count, 2); G.hack.have = true; G.hack.charge = 1; G.hack.long = 0; { const D = G.enemies.dir; if (D?.far1) { D.far0 = 40; D.far1 = 60; } }
    // the world as this part should find it
    this.whole(!(i === 5 && this.cut)); R.keep = null; R.darkWant = 0; R.want = 17; R.dawn = 0; R.drag = 0; W.want = 1; if (G.folk) G.folk.song = 0; if (i > 0 && (this.tries || this.jump || !this.tin)) this.ally(); [this.leaving, this.riders, this.toll, this.dark, this.last, this.dawn][i].call(this, G); if (this.tries || this.jump) { R.v = R.want; R.dark = R.darkWant; W.amount = W.want; }
  }
  // the last trailer: there, or gone
  whole(on) { const G = this.G, R = G.road, ph = G.physics, D = ph.decks = on ? this.decks : this.decks.filter(d => d.z1 < 26.5 && !d.narrow || d.narrow && d.z1 < 25); R.tail = on ? 0 : 200; R.loose = !on; R.tailV = 0; for (const b of this.rear) { const has = ph.boxes.includes(b); if (on && !has) ph.add(b); else if (!on && has) ph.remove(b); } ph.build(); this.L.decks = D; }
  // Tin Man, once it is yours
  ally() { const G = this.G; if (this.tin?.alive && G.enemies.list.includes(this.tin)) return; if (this.tinAlive === 0) return; const e = this.tin = G.enemies.spawn({ kind: 'sentinel', pos: [.2, 0, .2], yaw: Math.PI, squad: 'tin', mode: 'guard', kit: {}, mods: {} }); e.turn(9999); e.hp = 520; e.soft = TIN; }
  woke(e) { this.tin = e; e.soft = TIN; this.tinAlive = 1; const F = this.flags; F.tin = 1; this.G.hack.charge = 1; this.talk('l_wake', 'l_gun', 'l_gun2'); this.later(9.4, () => this.line('l_far')); this.obj('Go back to the last trailer', this.L.objectives.tail.p, 2.6); }
  haul() { // off the train: a hand, a second of black, and the deck again
    const G = this.G, P = G.player, N = G.enemies.nav, z = Math.max(-33, Math.min(this.cut || G.road.loose ? 23 : 38, P.pos.z)); let b = [0, z], bd = 1e9; for (let a = -1.3; a <= 1.31; a += .325) for (let c = -7; c <= 7; c += .5) { const x = a, q = z + c; if (!N.ok(x, q) || G.physics.decks.every(d => q < d.z0 + .5 || q > d.z1 - .5)) continue; const d = Math.abs(c) + Math.abs(x - P.pos.x) * .4; if (d < bd) { bd = d; b = [x, q]; } }
    P.pos.set(b[0], 0, b[1]); P.vel.set(0, 0, 0); G.hud.fadeV = 1; G.hud.fadeTo = 0; this.falls = (this.falls || 0) + 1; G.events.emit('road:haul', {}); P.damage(35); P.safeT = G.time.t + 1.4;
  }
  update(dt) {
    super.update(dt); const G = this.G, P = G.player, R = G.road; if (this.stage < 0) return; this.titan.update(dt); if (this.done) return; if (P.alive && P.pos.y < -.8 && !(this.respawnT > 0)) this.haul();
    if (this.tin?.alive) this.tin.soft = this.stage === 3 ? HUSH : TIN;
    // the ladders at both ends of the tanker
    if (P.alive && !P.frozen) for (const [x, z, s] of LADDERS) if (Math.abs(P.pos.x - x) < .42 && (z - P.pos.z) * s < .62 && (z - P.pos.z) * s > -.35 && P.pos.y < 1.96) { const fz = -Math.cos(P.yaw) * s, I = G.input, go = (I.axis?.y || (I.has('KeyW', 'ArrowUp') ? 1 : 0)) * fz; if (go > .35) { P.vel.y = 2.7; P.grounded = false; if ((this.rungT = (this.rungT || 0) + dt) > .34) { this.rungT = 0; G.events.emit('player:step', { surface: 'metal', sprint: false, crouch: false, foot: 0, ladder: true }); } } else if (go < -.35 && P.pos.y > .05) P.vel.y = -1.8; }
    // an overpass has no patience
    const o = this.over; if (o?.visible && !o.userData.done) { if (o.position.z > P.pos.z - 7.6) { o.userData.done = true; if (P.pos.y > 1.15 && P.crouch < .5) { P.damage(75, P.pos.clone().setZ(P.pos.z - 4)); P.vel.z += 9; P.addTrauma(1); } } }
    if ((this.signT -= R.v * dt) < 0) { this.signT = rr(260, 460); G.level.pass(SIGNS[this.signI++ % SIGNS.length], 215); }
  }
  // ---- 0: out of the yard, front to back
  leaving(G) {
    const R = G.road, W = G.level.weather; W.want = 0; R.want = 7; R.v = 5.5; G.level.yard(0); this.signT = 900; this.machine('sentinel', 'held', { at: [.85, 2.02], yaw: 0, squad: 'tin', kit: {}, mods: {} }); this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true; const go = () => { this.talk('l_go', 'l_walk'); this.later(2, () => this.obj('Walk the train, front to back', this.L.objectives.ilse.p, 2)); }; if (this.intro) this.open(go); else go();
  }
  open(done) { const S = this.G.story; this.G.events.emit('story:open5', {}); S.run('opening five', [[.8, () => S.show('<b>ONE WEEK LATER</b><span>The freight yard, April 9, 2066</span>')], [4.4, () => { S.show(''); S.say('o_1'); }], [9.6, () => S.say('o_2')], [15.4, () => { S.shot('live'); S.say('o_3'); }], [17.4, () => S.say('o_4')]], 22.8, () => done?.()); }
  leavingTick(dt, z, x, G) {
    const F = this.flags, O = this.L.objectives, R = G.road; if (this.st > 9) this.once('l_flat'); if (!R.yard && !F.out) { F.out = 1; R.want = 17; } if (z > -19.5) this.once('l_pip'); if (z > -14.5) this.once('l_teo', .6);
    if (!F.shells && z > -10.4 && z < -6) { F.shells = 1; this.shells(); this.talk('l_ilse', 'l_kade', 'l_sing'); this.later(5, () => this.obj('Wake the Sentinel in the clamp', O.clamp.p, 0)); } if (z > -2.4 && !F.cl) { F.cl = 1; this.talk('l_tin', 'l_clamp'); this.obj('Hold F to turn it', [.85, 0, 2], 0); G.hack.long = 99999; G.hack.charge = 1; }
    if (F.tin && !F.farm && z > 6.6 && z < 9.6) { F.farm = 1; G.level.life.farm(); }
    if (F.tin && z > 10) G.level.weather.want = 1; if (F.farm) { const L = G.level.life; if (L.lit > .5 && L.farmZ > z - 122) this.once('l_farm'); if (L.lit < .1 && this.told.l_farm) this.once('l_farm2', .9); }
    if (F.tin && !F.wen && !F.elk && z > 25.6 && (!F.farm || G.level.life.farmZ > z + 24)) { F.elk = 1; F.elkT = 0; this.target = null; this.obj('', null); G.level.life.elk(); this.once('l_elk', 1.3); this.once('l_elk2', 5.4); }
    if (F.elk && !F.wen && (F.elkT += dt) > 8.4) { F.wen = 1; this.target = null; this.obj('', null); const t = this.talk('l_wen', 'l_rain', 'l_see', 'l_no'); this.later(t - 5.2, () => { for (const s of [1, -1]) this.machine('hunter', 'pace', { side: s, z: 60, dz: 5, hold: true, squad: 'first' }); }); this.later(t + .4, () => this.carry(1)); }
  }
  // ---- 1: they run beside the train
  riders(G) { G.level.weather.want = 1; this.obj('Keep them off the train', null); for (const e of G.enemies.list) if (e.ride) e.ride.hold = false; if (!this.told.r_run) this.talk('r_run', 'r_jump'); this.told.r_run = 1; if (!this.count()) this.later(1.5, () => this.pack(2)); this.flags.w = 1; this.flags.t = 0; }
  ridersTick(dt, z, x, G) {
    const F = this.flags; F.t += dt; if (this.timers.some(q => q.spawn)) return; const n = this.count(); if (F.t < 5 || n) return; F.t = 0; F.w++; if (F.w === 2) { this.pack(3); this.later(6, () => this.once('a_run')); }
    else if (F.w === 3) { this.line('r_bridge'); this.over = G.level.pass('over', 15 + G.road.v * 3.6, 8); this.over.userData.done = false; const at = [[-.6, -24.4], [.9, 8.6]]; this.later(3.4, () => { at.forEach((p, i) => this.machine('sentinel', 'fall', { at: p, yaw: i ? 0 : Math.PI })); }); this.later(5.2, () => this.once('r_drop')); }
    else if (F.w === 4) { this.once('r_ammo'); G.level.life.field(); this.once('r_field', 5.6); this.obj('Shells from Ilse, or hold on here', this.L.objectives.ilse.p, 2); this.later(9, () => { this.obj('Keep them off the train', null); this.pack(4); this.later(3, () => { for (const s of [1, -1]) this.spawnFly(s); }); }); F.t = -10; }
    else if (F.w === 5) { this.once('r_song'); if (G.folk) G.folk.song = 1; this.obj('', null); this.later(7, () => this.carry(2)); F.t = -99; }
  }
  spawnFly(s) { const p = this.G.player.pos; this.G.enemies.spawn(this.shape({ kind: 'scout', pos: [s * 8, 0, p.z - 22], yaw: 0, squad: 'fly', mode: 'alert' })); }
  // ---- 2: driverless trucks
  toll(G) { this.flags.n = 0; this.flags.next = 3.5; this.obj('', null); if (!this.told.t_lights) { this.told.t_lights = 1; this.later(1, () => this.talk('t_lights', 't_truck', 't_cell')); } }
  truck(side, tz, n) { const T = this.G.enemies.riders.truck({ side, tz, z: 88, hp: 240 }); this.trucks.push(T); const lz = [[.6], [-.8, 2.2], [-1.4, .8, 3]][n - 1]; lz.forEach((q, i) => this.machine('sentinel', 'truck', { truck: T, lz: q, lx: 0, hop: 9 + i * 5 })); this.marks = this.trucks.filter(t => t.cell.alive).map(t => ({ p: t.label, label: 'Power cell' })); this.target = null; this.G.events.emit('mission:objective', { text: 'Burn the power cells on the trucks', p: null, r: 0 }); return T; }
  burnt(T) { if (this.stage === 2) { const F = this.flags; F.n++; this.marks = this.marks.filter(m => m.p !== T.label); if (F.n < 3) { F.next = Math.min(F.next, 5); this.later(.8, () => this.line(F.n === 1 ? 't_one' : 't_two')); } } else if (this.stage === 4 && T.tail) { this.flags.burnt = 1; this.freeing(); } }
  tollTick(dt, z, x, G) {
    const F = this.flags; F.k ||= 0; if (F.k < 3 && (F.next -= dt) < 0) { const [s, tz, n] = [[1, 3, 2], [-1, 17, 2], [1, -28, 3]][F.k++]; this.truck(s, tz, n); F.next = 34; if (F.k === 2) this.later(4, () => this.once('a_toll')); if (F.k === 3) this.later(8, () => this.pack(2, -1)); }
    if (!F.brd && G.enemies.list.some(e => e.alive && e.ride?.via === 'fly' && e.pool === 'sentinel')) { F.brd = 1; this.once('t_board', .5); } if (F.n >= 3 && !F.end) { this.marks = []; if (!F.clr) { F.clr = 1; this.obj('Clear the train', null); } if (!this.count() && this.st > 20) { F.end = 1; this.obj('', null); this.later(this.talk('t_three', 't_here') + .6, () => this.carry(3)); } }
  }
  // ---- 3: lamps out
  dark(G) {
    const F = this.flags, R = G.road, T = this.titan; R.want = 5.2; if (G.folk) G.folk.song = 0; this.obj('', null); const again = this.tries > 0, t0 = again ? .5 : this.talk('d_hush', 'd_off') - 1.2; R.keep = new Set(['clampW', 'eEnd']);
    this.later(t0, () => { R.darkWant = 1; F.dark = 1; G.events.emit('road:dark', { on: true }); T.start(44, -46); T.send(25, -16, 5); }); this.later(t0 + 2.4, () => { if (!again) this.line('d_lamp'); this.obj('Put out the lamp by the clamp', [1.2, 0, 2.6], 1.8); F.lamp = 1; }); this.later(t0 + (again ? 3 : 8.6), () => { G.events.emit('road:bolt', { x: 60, z: -50, k: 1.2 }); this.once('d_beside', .5); }); this.later(t0 + (again ? 6 : 15), () => { T.send(13, -2, 3.2); T.hunt(true); for (const s of [1, -1]) this.machine('hunter', 'pace', { side: s, z: 50, dz: s * 3, hold: true, squad: 'watch' }); });
  }
  darkTick(dt, z, x, G) {
    const F = this.flags, T = this.titan, R = G.road; if (F.lamp === 1 && this.use(dt, [1.3, 0, 2.7], 1.7, 'Hold E to put out the lamp', 1.1)) { F.lamp = 2; R.keep.delete('clampW'); G.events.emit('road:lamp', { p: [1.55, 2.6, 2.75] }); this.once('d_one'); this.obj('Put out the lamp at the very back', [.9, 0, 36.0], 1.8); this.later(2, () => { T.send(-.4, 10, 3.4); this.once('d_over', 5); }); this.later(16, () => T.send(-.4, 27, 1.6)); }
    if (F.lamp === 2 && this.use(dt, [1.0, 0, 36.0], 1.8, 'Hold E to put out the lamp', 1.1)) { F.lamp = 3; R.keep.delete('eEnd'); G.events.emit('road:lamp', { p: [1.0, 2.5, 35.95] }); this.line('d_two'); this.obj('Stay still', null); this.target = null; this.later(5.4, () => G.events.emit('still', { t: 5.2, step: false })); T.send(7, 52, 6); this.later(3.4, () => this.once('d_child')); this.later(6.4, () => this.once('d_child2')); this.later(8.6, () => { T.deaf = true; this.line('d_go'); }); this.later(11, () => { const p = G.player; p.safeT = G.time.t + 4; G.events.emit('road:bolt', { x: 20, z: 60, k: 1.5 }); T.strikeAt(0, 25.2, () => { G.events.emit('road:hitch', {}); this.later(.9, () => this.carry(4)); }); }); }
  }
  // ---- 4: the last trailer
  last(G) {
    const R = G.road, F = this.flags; this.brakes = [0, 0, 0]; this.pin = 0; F.left = HITCH + 18 * Math.min(3, this.tries); R.want = 9; R.drag = 1; for (const e of [...G.enemies.list]) if (e.ride?.hold) e.ride.hold = false; if (this.titan.mode !== 'off') { this.titan.deaf = true; this.titan.mode = 'far'; this.titan.send(-46, 120, 16); this.later(9, () => this.titan.off()); }
    const T = G.enemies.riders.truck({ tail: true, side: 0, tz: 46.3, z: 96, hp: 560 }); this.trucks.push(T); this.tailT = T; this.machine('reaper', 'truck', { truck: T, lz: 1.2, squad: 'big' }); this.choose(); if (this.tries) return; const t = this.talk('h_hit', 'h_pull', 'h_wen', 'h_reap'); this.later(t, () => this.once('h_say'));
  }
  choose() { this.target = null; this.marks = [{ p: [PIN[0], 0, PIN[1]], label: 'Pin' }, ...BRAKES.map(([x, z], i) => ({ p: [x, 0, z], label: 'Brake', i })).filter(m => this.brakes[m.i] < 1)]; this.G.events.emit('mission:objective', { text: 'The last trailer is locked. Pull the pin, or wind its brakes off', p: null, r: 0 }); }
  lastTick(dt, z, x, G) {
    const F = this.flags, R = G.road; if (F.free) return; const D = this.brakes.every(b => b >= 1); if (!D) { const o = F.left; F.left -= dt; this.left_ = F.left; if (o > 55 && F.left <= 55) this.once('h_half'); if (o > 16 && F.left <= 16) this.once('h_last'); R.tear = 1 - Math.max(0, F.left) / HITCH; if (F.left <= 0) return this.tear(); this.holding = true; this.hold = Math.max(0, F.left / HITCH); }
    if (!D && this.near([PIN[0], 0, PIN[1] - .5], 1.25) && z < 25.6) { this.prompt = 'Hold E to pull the pin'; this.needT = 2.4; if (G.input.use) this.useT += dt; else this.useT = Math.max(0, this.useT - dt * 3); this.pin = Math.min(1, this.useT / 2.4); if (this.useT >= 2.4) return this.pull(); }
    else { let on = -1; for (let i = 0; i < 3; i++) if (this.brakes[i] < 1 && hyp(x - BRAKES[i][0] + .4, z - BRAKES[i][1]) < 1.05) on = i; if (on >= 0) { this.prompt = 'Hold E to wind the brake off'; this.needT = WIND; if (G.input.use) { this.brakes[on] = Math.min(1, this.brakes[on] + dt / WIND); if ((this.clickT = (this.clickT || 0) - dt) < 0) { this.clickT = .24; G.events.emit('road:ratchet', { p: [BRAKES[on][0], 1, BRAKES[on][1]] }); } } this.useT = this.brakes[on] * WIND; if (this.brakes[on] >= 1) { this.useT = 0; const n = this.brakes.filter(b => b >= 1).length; G.events.emit('road:brake', { i: on, n }); this.choose(); if (n < 3) this.line(n === 1 ? 'h_one' : 'h_two'); else { this.holding = false; R.drag = 0; R.want = 15; this.freeing(); } } } else { this.useT = 0; this.pin = Math.max(0, this.pin - dt); } }
    if ((F.packT = (F.packT ?? 16) - dt) < 0 && !F.burnt) { F.packT = 26; this.pack(2); }
  }
  freeing() { const F = this.flags; if (F.free || this.stage !== 4) return; const D = this.brakes.every(b => b >= 1); if (!D) return; if (!F.burnt) { this.marks = [{ p: this.tailT.label, label: 'Power cell' }]; this.target = null; this.G.events.emit('mission:objective', { text: 'Burn the truck behind her', p: null, r: 0 }); return; } F.free = 1; this.marks = []; this.holding = false; this.cut = false; this.obj('', null); this.G.road.tear = 0; const t = this.talk('h_free', 'h_free2'); this.later(t + .5, () => this.once('a_kept')); this.later(t + 7.4, () => this.carry(5)); }
  pull() { this.leave(false); }
  tear() { const G = this.G; if (G.player.pos.z > 25.7) { G.player.safeT = 0; G.player.damage(999); this.holding = false; return; } this.leave(true); }
  leave(tore) { const G = this.G, F = this.flags, R = G.road; F.free = 1; this.cut = true; this.holding = false; this.useT = 0; this.marks = []; this.obj('', null); this.whole(false); R.tail = 0; R.tailV = 0; R.drag = 0; R.tear = 0; R.want = 16; G.events.emit('road:cut', { tore }); for (const e of [...G.enemies.list]) if (e.alive && e.pos.z > 25.9 && !e.ride) G.enemies.riders.fell(e); if (this.tailT) this.tailT.follow = true; const t = tore ? this.talk('h_tore', 'h_cut', 'h_cut2', 'h_cut3') : this.talk('h_cut', 'h_cut2', 'h_cut3'); this.later(t + 1.4, () => this.once('a_cut')); this.later(t + 10.4, () => this.carry(5)); }
  // ---- 5: morning
  dawn(G) { const R = G.road; G.level.weather.want = 0; R.dawn = 1; R.want = 15; this.trucks.length = 0; for (const e of [...G.enemies.list]) if (e.ride || !e.alive || !e.turned) G.enemies.drop(e); this.later(2, () => this.once('w_rain')); this.later(5, () => this.once(this.cut ? 'w_count2' : 'w_count')); if (!this.cut && G.folk) this.later(12, () => { G.folk.song = 1; }); this.later(3, () => this.obj('Walk up to the front', this.L.objectives.front.p, 2.4)); }
  dawnTick(dt, z, x, G) { const F = this.flags; if (z < -17) this.once('w_pip', .5); if (z < -20.8 && !F.look) { F.look = 1; this.obj('', null); this.target = null; const t = this.talk('w_kade', 'w_look'); this.later(t + 3.4, () => this.end(G)); } }
  end(G) {
    G.axiom.save(); this.done = true; try { const s = JSON.parse(localStorage[KEY] || '{}'); s.road = { cut: this.cut, dark: this.quiet }; localStorage[KEY] = JSON.stringify(s); } catch { } const S = G.story;
    S.run('closing five', [[.2, () => S.shot('black')], [2, () => { S.shot('title'); S.show('<h1>MERCER</h1><span>Chapter 5: The Long Road</span>', 'title'); }]], 8, () => { G.enemies.clear(); this.done = false; this.finish(); });
  }
  tick(dt, z, s, x) { [this.leavingTick, this.ridersTick, this.tollTick, this.darkTick, this.lastTick, this.dawnTick][s].call(this, dt, z, x, this.G); }
}
