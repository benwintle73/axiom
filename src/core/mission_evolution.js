// CHAPTER 9. Words: lines_evolution.js. People: people/evolution.js (G.folk). Machines: enemies/evolution.js (G.enemies.evo). Moving things: level/evolution/moving.js (G.level.evo). What is known of the player: habits.js.
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { EVOLUTION, ANSWERS, GOALS } from './lines_evolution.js'; import { Ask } from './ask.js'; import { Habits } from './habits.js'; import { STEP, BREAKER, HOIST, GRATING, DOOR } from '../level/evolution/layout.js'; Object.assign(LINES, EVOLUTION);
const KEY = 'axiom.story', T = Math.PI / 180, hyp = Math.hypot, ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const story = () => { try { return JSON.parse(localStorage[KEY] || '{}') || {}; } catch { return {}; } };
const WALK = 92, LAMP0 = -18, LAMPD = 7.2, KNOWN = { side: ['g_left', 'i_side'], dist: ['g_far', 'i_dist'], gun: ['g_gun', 'i_gun'], ground: { hide: ['g_hide', 'i_hide'], roam: ['g_roam', 'i_roam'] }, reload: ['g_early', 'i_early'], hurt: { back: ['g_back', 'i_back'], push: ['g_back', 'i_push'] }, last: ['g_last', 'i_last'] };
export class EvolutionMission extends Mission {
  CP = [[[0, 7, 140], 0], [[0, 0, 20.4], 0], [[0, 0, -15.6], 0], [[120, 0, 134], 0], [[104, 9, 73], -60], [[110, 0, 36.6], 0], [[120, 0, -18.6], 0], [[118.6, 0, -44], 0], [[109, 4, -72.6], 0], [[118.9, 4, -72], 0]];
  constructor(G, L) {
    super(G, L); this.marks = []; this.told = {}; this.S = {}; this.moves = []; this.ask = new Ask(G); this.habits = G.axiom.habits ||= new Habits(G); this.cap = 5; const E = G.events; this.evo = () => G.level.evo; this.foe = () => G.enemies.evo;
    E.on('player:death', () => this.ask.close(true)); E.on('weapon:fire', () => { this.shotT = 0; }); E.on('enemy:hit', p => { if (this.stage === 2 && p.killed) { this.S.shot = (this.S.shot || 0) + 1; this.flags.killed = 1; } if (this.stage === 3 && p.killed) this.last = p.part === 'head' ? 'plate' : p.enemy?.stunT > 0 ? 'spread' : p.dist > 24 ? 'shield' : p.dist < 8 ? 'keep' : 'flush'; });
    E.on('hack:kill', () => { if (this.stage === 3) this.last = 'harden'; }); E.on('old:aside', () => { this.S.lowered = (this.S.lowered || 0) + 1; }); E.on('unit:say', p => this.line(p.k, [p.pos.x, 1.5, p.pos.z])); E.on('boss', p => { if (this.stage === 6) this.heard(p); }); E.on('river', p => { if (this.stage === 5) this.stream(p); });
  }
  // ---- words, doors, cuts (as in chapter 8)
  place(who) { const F = this.G.folk?.cast, j = F?.juno; if (who === 'JUNO') return j?.here ? [j.x, j.y + 1.5, j.z] : [120, 5, -62]; if (who === 'MERCER') { const b = this.foe()?.boss; return b?.pos ? [b.pos.x, b.pos.y + 1.55, b.pos.z] : undefined; } if (/^AXIOM|ECHO/.test(who)) return this.L.speakers[this.mouth]; }
  line(k, at) { if (this.oldNews(k)) return; const [who, text, dur] = LINES[k]; this.talking = this.G.time.t + dur; this.G.events.emit('mission:radio', { who, text, dur, line: k, at: at || this.place(who) }); }
  get busy() { return this.G.time.t < (this.until || 0); }
  once(k, wait = 0) { if (this.told[k]) return false; this.told[k] = 1; wait ? this.later(wait, () => this.line(k)) : this.line(k); return true; }
  talk(...ks) { let t = Math.max(.1, this.queueTalk ? (this.until || 0) - this.G.time.t : .1); for (const k of ks) { if (!k) continue; if (typeof k === 'number') { t += k; continue; } this.told[k] = 1; this.later(t, () => this.line(k)); t += LINES[k][2] + .45; } this.until = Math.max(this.until || 0, this.G.time.t + t); return t; }
  after(...ks) { const w = Math.max(0, (this.until || 0) - this.G.time.t); return this.talk(w, ...ks); } // when whoever is speaking has finished
  put([x, y, z], yaw) { const P = this.G.player; P.pos.set(x, this.L.land.at(x, z) + .03, z); P.vel.set(0, 0, 0); P.yaw = yaw * T; P.pitch = 0; P.crouchToggle = false; P.update(0); }
  shift(dx, dy, dz) { const P = this.G.player; P.pos.x += dx; P.pos.y += dy; P.pos.z += dz; P.update(0); this.G.enemies.clear(); this.queue.length = 0; this.G.events.emit('ride:move', { dx, dy, dz }); }
  cut(f, wait = .8, dark = .5) { const G = this.G; if (this.cutting) return; this.cutting = true; G.player.frozen = true; G.hud.fadeTo = 1; G.hud.fadeK = 2; this.later(wait, () => { G.hud.fadeV = 1; this.cutting = false; f(); G.hud.fadeV = 1; G.hud.fadeTo = 0; G.hud.fadeK = 1 / (1 + dark); if (!this.held) G.player.frozen = false; }); }
  to(n, wait = 1, dark = 1) { this.cut(() => { this.carry(n); this.put(...this.CP[n]); this.G.snow.snap = true; }, wait, dark); }
  swing(id, v, rate = 1.1) { this.moves = this.moves.filter(m => m.id !== id); this.moves.push({ id, v, rate }); const D = this.L.doors[id]; this.G.events.emit('e9:door', { id, open: v > .5, pos: [D.x, D.y, D.z] }); }
  emit(n, o = {}) { this.G.events.emit(n, o); }
  tune(bpm, pos, vol = 1) { this.emit('tune', { bpm, pos, vol }); }
  hands(on, step = 1) { const P = this.G.player; P.noSprint = !on; P.moveScale = step; this.G.weapons.setArmed?.(on); this.G.emp.have = on; }
  // the lamp on your head: 1 it is not wanted, 0 it is
  torch(x, z) { if (this.dead) return 1; if (x < 80) return z >= 52 ? 1 : x > 24.4 ? 0 : z > 22 ? 0 : undefined; return z > 92 ? this.G.power.to.week === 0 ? 0 : 1 : z > 40 ? 1 : z > -16 ? 0 : 1; }
  keep() { return { told: { ...this.told }, S: { ...this.S }, deck: this.deck || 0 }; }
  take(k) { this.told = k.told || {}; this.S = k.S || {}; this.deck = k.deck || 0; }

  begin(i, G) {
    const P = G.player, q = !!(this.jump || this.respawning || this.tries || i === 0 || !this.ran), E = this.evo(); this.ran = true; P.frozen = P.rail = P.noSprint = false; P.sit = 0; P.moveScale = 1; P.lockMove = false; this.cutting = false; this.held = null; this.seat = null; this.marks = []; this.moves = []; this.cam = null; this.until = 0; this.dead = false; this.shotT = 9; this.ask.close(true); this.target = null; this.mouth = ['door', 'shop', 'cor', 'week', 'shaft', 'names', 'lib', 'lib', 'her', 'kit'][i];
    if (i === 0) { this.told = {}; this.S = {}; this.deck = 0; } this.CP[1] = this.S.bell === false ? [[18.6, 0, 9.2], 90] : [[0, 0, 20.4], 0]; this.CP[4] = [[[104, 9, 73], -60], [[123, 6, 75], -100], [[136, 3, 56], 0], [[118, 0, 44], 60]][Math.min(3, this.deck || 0)];
    if (i > 0 && (this.tries || G.TEST && this.jump)) this.put(...this.CP[i]);
    G.snow = Object.assign(G.snow || {}, { white: 0, rate: .05, tod: 9, wind: .35, fall: .25, snap: q || i === 0 }); G.weapons.give?.('shotgun', true); G.hack.have = i < 7; this.hands(i < 7); if (i > 0 && i < 7 && G.emp.count < 2) G.emp.count = 2; this.habits.weight = i > 0 && i < 5 ? 3 : 1; this.habits.off = i > 5; G.hesitationOff = i > 5;
    for (const k in this.L.doors) this.setDoor(k, k === 'shopE' && i === 1 && this.S.bell === false ? 0 : 0); const W = G.power; W.set('shop', i < 3, true); W.set('week', true, true); W.set('lib', i < 7, true); for (let n = 0; n < 7; n++) W.set('lb' + n, i < 7, true); W.set('home', i > 6, true); W.set('kit', i > 6, true); W.set('candle', false, true); W.set('eyes', false, true); W.set('niche', false, true); for (let n = 0; n < 8; n++) W.set('c' + n, false, true);
    E?.reset?.(i, this); G.folk?.scene?.(i); this.tune(...[[0], [62, this.L.speakers.shop], [62, this.L.speakers.cor, .6], [96, this.L.speakers.week], [180, this.L.speakers.shaft], [-1, this.L.speakers.names], [0], [0], [0], [0]][i]);
    [this.ridge, this.shop, this.corridor, this.week, this.shaft, this.names, this.library, this.glad, this.room, this.kitchen][i].call(this, G, q);
  }
  look(t, a, b = a) { this.cam = { t: 0, d: t, a, b }; this.camera(0); this.G.story.shot('live'); }
  camera(dt) { const c = this.cam, P = this.G.player, C = this.G.camera; c.t += dt; const e = ss(c.t / c.d), m = i => c.a[i] + (c.b[i] - c.a[i]) * e; P.vel.set(0, 0, 0); P.yaw = m(3) * T; P.pitch = m(4) * T; C.position.set(m(0), m(1), m(2)); P.eyePos.copy(C.position); C.rotation.set(P.pitch, P.yaw, 0, 'YXZ'); C.updateMatrixWorld(); }
  update(dt) {
    if (this.cam) { if (this.G.story.busy) this.camera(dt); else this.cam = null; } super.update(dt); if (this.stage < 0) return; const G = this.G, P = G.player; this.habits.update(dt); this.shotT += dt; if (this.talking && G.time.t > this.talking) this.talking = 0; this.ask.update(dt);
    for (const m of [...this.moves]) { const o = this.L.doors[m.id].open || 0, n = o + Math.sign(m.v - o) * Math.min(Math.abs(m.v - o), dt * m.rate); this.setDoor(m.id, n); if (n === m.v) this.moves.splice(this.moves.indexOf(m), 1); }
    if (this.seat) { const s = this.seat; s.k = Math.min(1, s.k + dt / 1.3); const k = ss(s.k); P.rail = true; P.vel.set(0, 0, 0); if (s.k < 1) { P.pos.x = s.x0 + (s.x - s.x0) * k; P.pos.z = s.z0 + (s.z - s.z0) * k; P.yaw += wrap(s.yaw * T - P.yaw) * Math.min(1, dt * 3.2); P.pitch += -P.pitch * dt * 3; } P.sit = k; P.frozen = s.k < 1 || this.cutting; }
  }
  sit(s) { const P = this.G.player; this.seat = { ...s, k: 0, x0: P.pos.x, z0: P.pos.z }; }
  stand() { const P = this.G.player, s = this.seat; if (!s) return; this.seat = null; P.sit = 0; P.rail = P.frozen = false; if (s.up) P.pos.set(s.up[0], this.L.land.at(...s.up) + .02, s.up[1]); }
  // a button that has to be held, with something moving in front of you while it is: [point, radius, words, seconds, what happens]
  steps(list, done) { this.todo = list.slice(); this.next9 = done; this.nextStep(); }
  nextStep() { const s = this.todo[0]; if (!s) { this.obj('', null); const f = this.next9; this.todo = null; f?.(); return; } this.obj(s.goal || '', s.p, s.r); }
  doSteps(dt) { if (!this.todo?.length || this.cutting || this.seat) return; const s = this.todo[0]; if (this.use(dt, s.p, s.r, s.text, s.t || 1)) { this.todo.shift(); s.f?.(); this.nextStep(); } }

  // ---- 0: the ridge, and two ways in
  ridge(G) {
    this.F0 = null; const go = () => { this.obj(GOALS.door, this.L.objectives.door.p, 1.8); }; this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true; if (!this.intro) return go(); const S = G.story;
    S.run('opening nine', [[.6, () => S.show('<b>SEVENTEEN DAYS LATER</b><span>Eighty miles north, November 20, 2066</span>')], [4.2, () => { S.show(''); S.say('o_1'); this.look(5.4, [9, 9.6, 147, 14, -4], [7, 9.2, 145, 10, -5]); }], [9.6, () => { S.say('o_3'); this.look(6.6, [1.2, 8.9, 142, 3, -6], [0, 8.8, 140, 0, -4]); }]], 16.4, () => { this.cam = null; G.player.spawn([0, this.L.land.at(0, 140), 140], 0); go(); });
  }
  ridgeTick(dt, z, x) {
    const F = this.flags, G = this.G, P = G.player, D = this.L.doors; if (z > 58 && x < 70) { if (z < 96 && !this.busy) this.once('m_door'); if (z < 82 && !this.busy && this.told.m_door) this.once('m_mist'); if (z < 84 && !F.two) { F.two = 1; this.marks = [{ p: [0, 0, 60.4], label: 'Door' }, { p: [58, 0, 66], label: 'Steam' }]; } }
    if (F.way === undefined) {
      if (z > 56 && this.use(dt, [DOOR.bell[0], 0, 60.2], 1.7, GOALS.bell, .5)) { F.way = 1; this.S.bell = true; this.obj('', null); this.emit('bell', { pos: DOOR.bell }); this.later(2.6, () => this.talk('b_in')); this.later(7.4, () => { this.swing('front', 1, .8); this.obj('Go in', [0, 0, 55.4], .9); }); }
      if (z > 60 && this.use(dt, [58, 0, 66.6], 3, GOALS.river, .7)) { F.way = 2; this.S.bell = false; this.obj('', null); this.cut(() => { this.put([58, 0, 52.4], 0); this.hands(false, .52); G.level.evo.bag?.(true); this.obj(GOALS.river, [30.2, 0, 48.6], 1.2); this.later(1.4, () => this.talk('r_bag', 'r_noted')); }, 1.2, 1.2); } return;
    }
    if (F.way === 1) { // the small hall, and its twin at the top of the slope
      if (!F.moved) { if (!F.shut && z < 56.4 && z > 53 && D.front.open > .9) { F.shut = 1; this.swing('front', 0, 1.3); } if (F.shut && z > 57) { F.shut = 0; this.swing('front', 1, 2); } if (F.shut && D.front.open === 0) { F.moved = 1; this.shift(0, 4, -6); this.later(1.1, () => { this.swing('frontIn', 1, .9); this.obj(GOALS.room, [0, 0, 18.6], 2); this.talk('b_lift', this.told.m_mist ? 'b_yes' : 0, 'b_walk'); }); } return; }
      if (z < 40 && !F.lamp) { F.lamp = 1; this.battery(); }
    } else { P.vel.x *= 1; if (Math.hypot(P.vel.x, P.vel.z) > .4 && (F.wt = (F.wt || 0) - dt) <= 0) { F.wt = .62; this.emit('wade', { pos: [P.pos.x, .4, P.pos.z], v: P.speed }); } if ((z < 27 || x < 56) && !F.lamp) { F.lamp = 1; this.battery(); }
      if (F.lamp > 2 && this.use(dt, [GRATING.x, 0, GRATING.z - .4], 1.7, 'Hold E to climb out', .9)) { this.obj('', null); this.cut(() => { G.level.evo.bag?.(false); this.hands(true); this.put([21.8, 0, 8.8], 90); this.later(1, () => this.talk('r_board')); this.later(1.5, () => { this.swing('shopE', 1, .8); this.obj(GOALS.room, [13, 0, 9.2], 1.2); }); F.up = 1; }, 1, 1); } }
    if (F.lamp === 2 && this.use(dt, [P.pos.x, 0, P.pos.z], 2, GOALS.sock, 1.4)) { F.lamp = 3; this.dead = false; this.emit('battery', { k: 'on' }); this.later(.6, () => this.talk('r_sock')); if (F.way === 2) { this.later(1.4, () => this.emit('still', { pos: { x: 41, y: .6, z: 21.8 }, t: 4.5, step: false })); this.later(7.2, () => this.once('r_rats')); } }
    if (z < 21.2 && Math.abs(x) < 13.6 && z > -14) { this.CP[1] = this.S.bell ? [[0, 0, 20.4], 0] : [[13, 0, 9.2], 90]; this.carry(1); }
  }
  battery() { const F = this.flags; F.lamp = 1.5; this.emit('battery', { k: 'die' }); this.later(.5, () => { this.dead = true; }); this.later(1.2, () => this.once('r_lamp')); this.later(3.2, () => { F.lamp = 2; this.emit('battery', { k: 'swap' }); }); }

  // ---- 1: the room where it was switched on
  shop(G) {
    const S = this.S; this.obj(GOALS.room, null); this.later(1.6, () => { if (!this.told.w_room) this.talk('w_room', 'w_cake', this.S.bell === false && !this.told.r_board ? 'r_board' : 0); }); S.may = undefined; this.emit('counter', { pos: [-7.6, 1.6, 13.4], rate: 0 });
    G.enemies.evo?.bench?.(); this.flags.wake = 0;
  }
  shopTick(dt, z, x) {
    const F = this.flags, G = this.G, S = this.S, U = this.foe(); if (z < -14.6) return this.carry(2);
    if (!F.card && hyp(x + 7.6, z - 13.4) < 2.7 && !this.busy) { F.card = 1; this.talk('w_card'); } if (!F.may && hyp(x, z - 6.6) < 4.2 && !this.busy) { F.may = 1; this.emit('may', { pos: this.L.speakers.shop, k: 'ask' }); this.talk('e1_may'); this.obj('Say yes, or walk past', [0, 0, 7.4], 1.5); }
    if (F.may === 1 && S.may === undefined && this.use(dt, [0, 0, 7.3], 1.7, GOALS.yes, .6)) { S.may = true; this.emit('may', { pos: [0, 1.1, 6.6], k: 'yes' }); G.level.evo.press?.(); this.after('e1_yes'); this.obj(GOALS.room, [0, 0, -13], 1.5); }
    if (F.may === 1 && S.may === undefined && z < 1.5) { S.may = false; this.emit('may', { pos: [0, 1.1, 6.6], k: 'wait' }); this.after('e1_wait'); this.obj(GOALS.room, [0, 0, -13], 1.5); }
    // one at a time, on their cords
    const up = U?.awake?.() || 0; if (F.wake < 3 && !up && (F.may && (z < 3 || S.may !== undefined && this.st > 8) || this.st > 60) && (F.gap = (F.gap ?? 1) - dt) <= 0) { U?.wake?.(F.wake++); F.gap = 2.4; if (F.wake === 1) this.later(4, () => this.once('w_cord')); }
    for (const p of U?.plugs?.() || []) if (this.use(dt, [p.x, 0, p.z], 1.5, GOALS.plug, .5)) { U.pull(p.i); break; }
    if (F.wake === 3 && !up && !F.done) { F.done = 1; this.later(1, () => { G.level.evo.rise?.(0); this.after('w_lie'); }); }
    if (!F.open && !this.cutting && this.use(dt, [0, 0, -13], 1.6, 'Hold E to turn the knob', .5)) { F.open = 1; this.swing('knob', 1, .9); this.obj(GOALS.walk, [0, 0, -30], 2); }
  }

  // ---- 2: the long corridor. It opens when he would have got there
  corridor(G) { this.flags.lamp = -1; this.setDoor('knob', 1); this.obj(GOALS.walk, this.L.objectives.late.p, 1.8); this.later(1.2, () => this.talk('k_in', 'e2_new')); this.later(6, () => this.swing('knob', 0, .7)); this.emit('counter', { pos: [0, 2, -20], rate: 0 }); }
  corridorTick(dt, z, x) {
    const F = this.flags, G = this.G, P = G.player, D = this.L.doors, f = this.st / WALK, n = Math.floor(57 * f / LAMPD), W = G.power; if (f < 1) for (let i = 0; i < 8; i++) { const on = i === n || i === n - 1; if (!!W.to['c' + i] !== on) { W.set('c' + i, on); if (on && i === n) this.emit('late:lamp', { i, pos: [0, 2.7, LAMP0 - i * LAMPD] }); } }
    if (!F.shut && z < -69.5 && f < .85) { F.shut = 1; this.after('k_shut'); } if (this.st > 34 && !F.a && !this.busy) { F.a = 1; this.talk('a_early'); }
    // what is written out behind the glass, held up, and taken back
    if (this.st > 52 && !F.n1) { F.n1 = 1; W.set('niche', true); G.level.evo.offer?.(1); } if (this.st > 70 && !F.n2) { F.n2 = 1; G.level.evo.offer?.(0); this.after('e2_back', z < -30 && !F.killed ? 'k_back' : 0); }
    // two behind you, then three
    if (this.st > 15 && !F.o0 && x < 80) { F.o0 = 1; this.swing('knob', 1, .8); this.spawn('o0'); this.later(7, () => this.once('k_asks')); this.later(9, () => this.swing('knob', 0, .8)); } if (this.st > 46 && !F.o1 && x < 80) { F.o1 = 1; this.swing('knob', 1, .8); this.spawn('o1'); this.later(9, () => this.swing('knob', 0, .8)); }
    if (F.killed === 1) { F.killed = 2; this.later(1.3, () => this.once('k_shot')); }
    const low = this.shotT > 2 && !(G.weapons.ads > .2) && !G.input.fire; F.low = low ? (F.low || 0) + dt : 0; this.foe()?.calm?.(F.low > 2);
    if (!this.seat && f < 1 && this.use(dt, [1.2, 0, -66.4], 1.3, GOALS.stool, .4)) { this.sit({ x: 1.28, z: -66.4, yaw: 0, up: [.4, -66.6] }); this.emit('stool:sit'); this.S.sat = 1; F.sat = this.st; this.tune(54, this.L.speakers.cor, .6); this.later(2, () => this.after('e2_think')); }
    if (this.seat && this.st > F.sat + 1.6 && (f > 1.01 || G.input.moving || G.input.hit('KeyE', 'KeyW', 'KeyS', 'Space'))) { this.stand(); this.tune(62, this.L.speakers.cor, .6); }
    if (f >= 1 && !F.open) { F.open = 1; for (let i = 0; i < 8; i++) W.set('c' + i, i > 5); this.swing('late', 1, .5); this.emit('late:open', { pos: [0, 1.2, -72] }); this.obj(GOALS.walk, [0, 0, -74.8], 1); }
    if (F.open && !F.in && z < -73.2 && D.late.open > .9) { F.in = 1; this.swing('late', 0, 1.1); } if (F.in === 1 && z > -72.2) { F.in = 0; this.swing('late', 1, 2); } if (F.in === 1 && D.late.open === 0) { F.in = 2; this.obj('', null); this.shift(120, STEP.y, 221.8); this.later(1, () => { this.swing('lateB', 1, .7); this.obj(GOALS.room, [120, 0, 133], 2); }); }
    if (x > 80 && z < 136.4) this.carry(3);
  }

  // ---- 3: it does not wait to be asked any more
  week(G) { const F = this.flags; F.arms = 0; F.n = 0; F.t = 4; this.last = null; this.setDoor('lateB', 1); this.obj(GOALS.arms, null); this.later(1, () => this.talk('n_in', 'e3_may', 'e3_who')); this.spawn('n0'); this.evo()?.arms?.(true); this.emit('counter', { pos: [120, 2, 121], rate: .05 }); }
  // each one is built against the way the last one went down
  shape(o) { if (this.stage === 3) { const m = { shield: 0, plate: 0, spread: 0, sweep: 0, flush: 0, keep: 0, harden: 0 }; if (this.last && o.kind !== 'scout') m[this.last] = this.last === 'shield' || this.last === 'plate' ? 3 : 2; const kit = this.last === 'shield' ? { shield: true } : this.last === 'plate' ? { plate: true } : this.last === 'flush' ? { thrower: true } : {}; return { ...o, mods: m, kit, look: 'week' }; } if (this.stage === 4) return { ...o, mods: {}, look: 'chest' }; return { ...o, mods: {}, evo: this.stage === 2 ? 'old' : undefined }; }
  weekTick(dt, z, x) {
    const F = this.flags, G = this.G, E = this.evo(), n = E?.armsLeft?.() ?? 0, dark = E?.dark; if (F.over) return this.hoist(dt, z, x);
    if (n < 3 && !F.one) { F.one = 1; this.once('n_arm'); } if (this.st > 26 && !this.busy) this.once('n_next'); if (this.st > 44 && !this.busy) this.once('n_arm'); if (this.st > 62 && !this.busy) this.once('n_switch'); this.marks = dark ? [] : (E?.armPoints?.() || []).map(p => ({ p: [p[0], 0, p[2], p[1]], label: 'Arm' }));
    if (n ? 0 : (F.lo = (F.lo || 0) + dt) > 3) { this.obj('Finish the last machines', null); this.marks = G.enemies.list.filter(e => e.alive && !e.turned && e.kind !== 'scout').slice(0, 3).map(e => ({ p: [e.pos.x, 0, e.pos.z, 1.9], label: 'Machine' })); if (F.lo > 14 && (F.nag = (F.nag || 0) - dt) < 0) { F.nag = 5; G.enemies.dir.spotted(x, z); } } // the last ones come to you
    if (!dark && n > 0) { const live = this.count(), lone = G.enemies.list.filter(e => e.alive && e.kind === 'scout').length; if (live - lone < 3 && (F.t -= dt) <= 0) { const b = E.finished?.(); if (b) { F.t = (this.st < 90 ? 20 : 26) / Math.max(1, 1.4 - live * .2) * (2 - this.ease); F.n++; this.queue.push({ pos: [b.x, 0, b.z], yaw: b.yaw, squad: 'w', mode: 'alert', kind: F.n % 4 === 0 && lone < 2 ? 'scout' : 'sentinel' }); this.flush(); } } }
    if (dark && !F.dark) { F.dark = this.st; G.power.set('week', false); this.obj('Hold out in the dark', null); this.marks = []; this.queue.push({ pos: [134, 0, 96], yaw: 0, squad: 'w', mode: 'alert', kind: 'sentinel' }, { pos: [106, 0, 96], yaw: 0, squad: 'w', mode: 'alert', kind: 'sentinel' }); this.flush(); }
    const rest = this.left() - G.enemies.list.filter(e => e.alive && !e.turned && e.kind === 'scout').length; // a flying one only watches: nobody has to hunt it down
    if (F.dark ? this.st > F.dark + 30 && !rest || this.st > F.dark + 75 : !n && !rest) { F.over = 1; this.marks = []; if (F.dark) G.power.set('week', true); this.emit('mission:checkpoint', {}); this.swing('slot', 1, .5); this.obj(GOALS.hoist, this.L.objectives.slot.p, 1.8); this.later(1.2, () => this.after('n_slot')); }
  }
  hoist(dt) { const G = this.G; if (this.cutting || this.flags.gone) return; if (this.use(dt, [137, 0, 114], 2, GOALS.hoist, .8)) { this.flags.gone = 1; this.obj('', null); this.emit('hoist:start', {}); this.deck = 0; this.to(4, 1.6, 1.4); this.later(1, () => this.emit('hoist:stop', { pos: HOIST.p })); } }

  // ---- 4: four floors that nobody was meant to stand on
  shaft(G) { const F = this.flags; F.d = this.deck || 0; F.say = 5; this.obj(GOALS.down, [110, 0, 35], 3); if (!F.d) this.later(1.4, () => this.talk('h_in', 'e4_a', .6, 'e4_b', 1, 'h_tune')); this.emit('counter', { pos: [120, 11, 78], rate: 9 }); F.sent = {}; }
  shaftTick(dt, z, x) {
    const F = this.flags, G = this.G, y = G.player.pos.y, d = z > 80 ? 0 : x < 120 ? z >= 60 ? 0 : 3 : z >= 60 ? 1 : 2; if (z < 38) return this.carry(5); if (d > F.d && G.player.grounded !== false) { F.d = d; if (d === 1 || d === 2) { this.deck = d; this.CP[4] = [[[104, 9, 73], -60], [[123, 6, 75], -100], [[136, 3, 56], 0], [[118, 0, 44], 60]][d]; this.emit('mission:checkpoint', {}); } this.emit('drop', { h: 3 }); }
    for (const [k, at] of [['h0', 0], ['h1', 1], ['h2', 2]]) if (!F.sent[k] && F.d >= at && (at || this.st > 6)) { F.sent[k] = 1; this.later(at ? 1.2 : .1, () => this.spawn(k)); }
    for (const e of G.enemies.list) if (e.alive && Math.abs(e.pos.y - y) > 4.4 && !e.lost9) { e.lost9 = 1; } // left behind: they cannot get down
    if ((F.say -= dt) <= 0 && !this.talking) { F.say = 5 + 4 * ((this.st * 7.3) % 1); F.k = !F.k; this.line(F.k ? 'e4_a' : 'e4_b'); } if (F.d === 2 && !this.busy) this.once('a_proud'); if (this.evo()?.bared && !this.busy) this.once('h_wall');
  }

  // ---- 5: nobody here is looking at you
  names(G) { this.obj(GOALS.through, [120, 0, -3], 2.5); this.hands(true); this.G.player.noSprint = false; this.later(1.4, () => this.talk('s_in')); this.later(9, () => this.once('s_slow')); this.evo()?.river?.start(); this.later(20, () => { if (!this.busy) this.once('a_else'); }); }
  stream(p) {
    const F = this.flags, G = this.G; if (p.k === 'take' && !F.take) { F.take = 1; G.weapons.setArmed(false); this.after('s_gun'); } if (p.k === 'give' && F.take === 1) { F.take = 2; G.weapons.setArmed(true); G.weapons.refill?.(); G.weapons.tuned = true; this.after('s_gun2'); } if (p.k === 'mend' && !F.mend) { F.mend = 1; this.after('s_sleeve', .5, 's_hole'); }
  }
  namesTick(dt, z) { const F = this.flags; if (z < 6 && !F.gap) { F.gap = 1; this.foe()?.leave?.(this.G.player.pos.x, z); this.obj(GOALS.through, [120, 0, -18.4], 2); } if (z < -16.6) this.carry(6); }

  // ---- 6: somebody who does it the way you do
  library(G, q) {
    const F = this.flags, B = this.foe()?.boss; this.evo()?.still?.(); this.obj('', null); B?.place(q && this.tries); F.b = 0; F.on = 0; if (this.tries) { this.later(1, () => { B?.start(this.habits.strong(), this.ease, this.S); this.obj(GOALS.handle, this.L.objectives.handle.p, 1.7); }); F.on = 2; return; } this.later(1.6, () => this.talk('l_stop', .6, 'l_count')); this.obj(GOALS.stairs, this.L.objectives.stairs.p, 2);
  }
  // what the fight says about itself. boss {k:'guess'|'wrong'|'open'|'part'|'clear', id, v, n}
  heard(p) {
    const F = this.flags, K = v => { const a = KNOWN[p.id]; return Array.isArray(a) ? a : a?.[p.v] || KNOWN.last; }; if (p.k === 'guess' && !this.busy) this.once(K()[0]); if (p.k === 'hint') { this.once(K()[1]); } if (p.k === 'wrong') { F.w = (F.w || 0) + 1; if (F.w === 1) this.after('v_1'); if (F.w === 3) this.after('v_2'); } if (p.k === 'pause') this.once('f_pause'); if (p.k === 'far') this.once('f_laugh');
    if (p.k === 'part') { this.S.habits = p.habits; this.S.opposite = p.opposite; this.emit('mercer:break', { part: p.n, pos: p.pos }); } if (p.k === 'clear') { F.clear = 1; this.obj(GOALS.handle, this.L.objectives.handle.p, 1.7); }
  }
  libraryTick(dt, z, x) {
    if (!this.flags.lone && this.st > .5) { this.flags.lone = 1; this.foe()?.leave?.(x, z); }
    const F = this.flags, G = this.G, P = G.player, B = this.foe()?.boss, O = this.L.objectives; if (!F.card && hyp(x - 120, z + 25) < 2.9 && !this.busy && !F.on) { F.card = 1; this.talk('l_card', .5, 'a_back'); }
    if (!F.on && (z < -30 || F.card && this.st > 28)) { F.on = 1; F.t = 0; B?.mirror(); this.after('f_who', .4, 'a_name'); }
    if (F.on === 1) { F.t += dt; if (F.t > 19 || this.shotT < .1) { F.on = 2; B?.start(this.habits.strong(), this.ease, this.S); this.emit('mission:checkpoint', {}); this.obj(GOALS.handle, O.handle.p, 1.7); this.after('f_handle', 'f_cord'); this.later(16, () => { if (!this.busy) this.once('a_handle'); }); } }
    if (F.on === 2 && F.clear && this.use(dt, [99, 0, -38], 1.7, 'Hold E to pull the handle', .35)) { F.on = 3; this.grab(); } else if (F.on === 2 && !F.clear && this.near([99, 0, -38], 1.6)) B?.guard?.();
    if (F.on === 3) this.choke(dt);
  }
  // two hands on it. Every button does something, and nothing works; then one more button appears
  grab() { const G = this.G, P = G.player; this.held = 1; this.hold = 0; P.frozen = true; P.vel.set(0, 0, 0); G.weapons.setArmed(false); this.obj('', null); this.foe().boss.seize(); this.emit('hands', {}); this.C = { t: 0, n: 0, x0: P.pos.x, z0: P.pos.z, y0: P.pos.y, yaw0: P.yaw }; this.later(.6, () => this.talk('x_two')); this.S.asked = 0; }
  choke(dt) {
    const C = this.C, G = this.G, P = G.player, I = G.input; C.t += dt; const up = ss((C.t - 2.4) / 1.1), sh = this.C.call ? 1 - ss((C.t - C.call - 9) / 1.2) : 1; if (C.t > 2.4 && !C.up) { C.up = 1; this.emit('throat', { on: true }); P.addTrauma?.(.5); }
    const k = up * sh; P.pos.set(C.x0 + .5 * k, C.y0 + .34 * k, C.z0 + .1 * k); P.lift = k; { const b = this.foe().boss.pos, y = Math.atan2(-(b.x - P.pos.x), -(b.z - P.pos.z)); P.yaw += wrap(y - P.yaw) * Math.min(1, dt * (C.up ? 6 : 2)); P.pitch += ((C.up ? -.30 : -.35) - P.pitch) * Math.min(1, dt * 5); } if (C.up && !C.call) { G.hud.squeeze = Math.min(.8, (G.hud.squeeze || 0) + dt * .10); }
    if (C.up && !C.call && C.t > 4.4) {
      const hit = I.hit('Mouse0', 'Mouse2', 'Space', 'KeyR', 'KeyQ', 'KeyG', 'KeyC', 'KeyF', 'Digit1', 'Digit2') || I.dodge || I.fire; if (hit && (C.wait = (C.wait || 0) - dt) <= 0 && C.n < 3 && C.t - (C.last || 0) > 1.6) { C.last = C.t; C.n++; this.emit('mercer:kick', { n: C.n }); P.addTrauma?.(.25); if (C.n === 1) this.once('x_pock'); if (C.n === 2) this.once('x_string'); }
      if (C.t > 8.6) { if (C.t > 13) this.once('x_none'); this.prompt = GOALS.call; this.needT = .7; if (I.use) this.useT += dt; else this.useT = 0; if (this.useT >= .7) { this.useT = 0; C.call = C.t; this.emit('call', {}); this.talk('x_call', .9, 'x_doubt', 1.4, 'j_dad', .5, 'x_noth', .4, 'j_know'); this.later(6.2, () => { this.foe().boss.doubt(); this.emit('mercer:stop', { pos: [100, 1, -38] }); }); this.later(9.4, () => { G.folk?.scene?.(6.5); this.emit('throat', { on: false }); }); } }
    }
    if (C.call) { G.hud.squeeze = Math.max(0, (G.hud.squeeze || 0) - dt * .22); if (C.t > C.call + 20.5 && !C.out) { C.out = 1; this.foe().boss.fall(); this.emit('plug:pull', { pos: [100.6, 1.5, -38] }); P.lift = 0; this.later(2.6, () => { this.held = null; P.frozen = false; this.S.which = this.S.which; this.carry(7); }); } }
  }

  // ---- 7: she is not glad
  glad(G, q) {
    this.obj('', null); this.G.hud.squeeze = 0; G.player.lift = 0; this.foe()?.boss?.lying?.(); if (q) this.put([101.8, 0, -39.4], -45); const J = G.folk; J?.pose?.('juno', 'cross'); const t = this.talk(this.S.bell === false ? 't_bag' : 0, 't_told', this.S.bell ? 't_rang' : 't_ding', 't_coat', 't_in', 't_glad', 't_read'); this.later(t, () => { this.flags.coat = 1; const p = this.at('juno', 1); this.steps([{ goal: GOALS.coat, text: GOALS.coat, p, r: 1.9, t: 1.8, f: () => { this.emit('coat', { k: 'wrong' }); J?.coat?.(.6); this.talk('t_togg'); } }, { text: 'Hold E to undo it', p, r: 1.9, t: 1, f: () => { this.emit('coat', { k: 'undo' }); J?.coat?.(.2); } }, { text: GOALS.coat, p, r: 1.9, t: 2, f: () => { this.emit('coat', { k: 'right' }); J?.coat?.(1); } }], () => { this.talk('t_hole', 't_hole2', 't_hole3'); this.later(11, () => { this.obj('Go up with Juno', [109, 0, -72.4], 1.2); J?.lead?.('juno', [[120, -58], [120, -69.4], [109, -69.6], [108.9, -72.4]], { wait: 3.6 }); this.flags.up = 1; }); }); });
  }
  at(who, d = 0) { const f = this.G.folk?.cast?.[who]; return f?.here ? [f.x, 0, f.z] : [103, 0, -41]; }
  gladTick(dt, z, x) { this.doSteps(dt); const D = this.L.doors; if (this.flags.up && z < -64 && !D.herDoor.open && !this.moves.length) this.swing('herDoor', 1, 1); if (this.flags.up && z < -71.4 && x < 112) this.carry(8); }

  // ---- 8: the tap, the wires
  room(G, q) {
    this.obj('', null); this.setDoor('herDoor', 1); const J = G.folk, s = story(), told = s.garden?.told, cut = s.road?.cut; J?.pose?.('juno', 'bed'); this.steps([], null); this.todo = null; this.later(1, () => { const t = this.talk('p_neck', 'p_noth', 1.4, 'p_hurt', 'p_good', told === undefined ? 0 : told ? 'c_told' : 'c_left', cut === undefined ? 0 : cut ? 'c_cut' : 'c_back', cut ? 'c_cut2' : 0, .8, 'd_pump'); this.later(t, () => this.steps([{ goal: 'Do as she says', text: GOALS.tap, p: this.L.objectives.tap.p, r: 1.8, t: .6, f: () => { G.level.evo.tap?.(true); this.emit('tap', { on: true, pos: [109.4, 5, -77.6] }); } }], () => { const u = this.talk('d_who', 'd_all', 'd_weeks', 'd_lie'); this.later(u, () => this.ask.open(ANSWERS.tonight.map(([k, text]) => ({ k, text })), k => this.tonight(k))); })); });
  }
  tonight(k) {
    this.S.tonight = k; const read = story().foundry?.labels, a = k === 'stop' ? ['d_stop', 'd_stop2'] : k === 'mind' ? ['d_mind', 'd_mind2'] : ['d_dunno', 'd_dunno2'], t = this.talk(...a, .6, 'd_lamp', read === false ? 0 : 'd_lamp2', 'd_mine', 'd_miss', 1.4, 'q_met', 'q_met2', 'q_out', 'q_wire', .8, 'q_jan', 'q_call', 'q_all', .5, 'q_ques', .4, 'q_never');
    this.G.folk?.pose?.('juno', 'bed'); this.later(t + .6, () => this.voice());
  }
  // black, and the first line of all of it, with a name
  voice() {
    const S = this.G.story, L = ['v_dream', 'v_first', 'v_made', 'v_moved', 'v_same', 'v_happy', 'v_which']; let t = 1.6; const st = [[.1, () => S.shot('black')]]; L.forEach((k, i) => { const a = t; st.push([a, () => { if (i === 0) S.shot('city'); if (i === 1) S.shot('black'); S.say(k); }]); t += LINES[k][2] + (i ? .8 : 1.6); });
    S.run('voice nine', st, t, () => { this.ask.open(ANSWERS.which.map(([k, text]) => ({ k, text })), k => { this.S.which = k; const u = this.talk(...(k === 'both' ? ['v_both'] : k === 'her' ? ['v_her'] : ['v_one', 'v_one2']), .6, 'v_sleep', 'v_sleep2'); this.later(u + .4, () => this.to(9, 1.2, 1.4)); }); });
  }
  roomTick(dt) { this.doSteps(dt); }

  // ---- 9: a dead room, and one candle
  kitchen(G) {
    const E = this.evo(), J = G.folk, B = this.foe()?.boss, P = this.L.objectives; this.setDoor('kitDoor', 1); this.obj('', null); const back = this.S.set; J?.pose?.('juno', 'feet'); B?.chair?.(back ? 2 : 0); const safe = () => { this.talk('c_safe'); this.later(4, () => this.steps([{ goal: 'Put out everything with a current in it', text: GOALS.lamp, p: [119.8, 0, -73.2], r: 1.6, t: 1, f: () => { this.emit('kill:lamp', { pos: [119.6, 6, -74] }); G.power.set('kit', false); E?.lampOut?.(); this.after('c_lie', 'c_out'); } }, { text: GOALS.speaker, p: [121.6, 0, -76.6], r: 1.5, t: 1, f: () => { this.emit('kill:speaker', { pos: [121.6, 5.3, -77.6] }); } }, { text: GOALS.toaster, p: [118.2, 0, -76.6], r: 1.5, t: .8, f: () => { E?.toaster?.(); this.emit('kill:toaster', { pos: [118.2, 5, -77.6] }); this.after('c_toast'); } }, { text: GOALS.fuse, p: [122.2, 0, -72.2], r: 1.4, t: 1, f: () => { this.emit('kill:fuse', { pos: [122.8, 5.6, -72] }); G.power.set('home', false); } }, { text: GOALS.candle, p: [120.4, 0, -73.2], r: 1.7, t: .8, f: () => { G.power.set('candle', true); this.emit('candle', { on: true, pos: [119.6, 4.9, -74] }); } }], () => { this.after(.6, 'c_alone'); this.later(4.6, () => { this.obj(GOALS.tell, [120.4, 0, -73.4], 1.6); this.flags.tell = 1; }); })); };
    if (back) return void this.later(.8, safe); this.later(1, () => { this.talk('c_floor'); this.later(5, () => this.steps([{ goal: GOALS.carry, text: GOALS.carry, p: [118.4, 0, -70.6], r: 2.2, t: .8, f: () => { this.G.player.moveScale = .6; B?.chair?.(1); this.after('c_ankle'); } }, { goal: GOALS.chair, text: 'Hold E to put it down', p: P.chair.p, r: 1.7, t: .6, f: () => { this.G.player.moveScale = 1; B?.chair?.(2); this.S.set = 1; J?.pose?.('juno', 'table'); } }], () => { this.emit('mission:checkpoint', {}); safe(); })); });
  }
  // you hold the button and he speaks; you let go and he stops
  kitchenTick(dt) {
    const F = this.flags, G = this.G, P = G.player; this.doSteps(dt); if (!F.tell) return;
    if (F.tell === 1) { if (this.use(dt, [120.4, 0, -73.4], 1.8, GOALS.tell, .3)) { F.tell = 2; F.k = 0; F.gap = .2; this.obj('', null); this.sit({ x: 120.8, z: -73.95, yaw: 90, up: [121.6, -73.4] }); } return; }
    const L = ['h_1', 'h_2', 'h_4', 'h_5', 'h_6', 'h_7', 'h_8', 'h_9', 'h_10', 'h_11', 'h_12'];
    if (F.tell === 2) { if (this.talking || (F.gap -= dt) > 0) { return; } const k = L[F.k]; if (!k) { F.tell = 3; this.reveal(); return; } if (LINES[k][0] === 'KADE' && k !== 'h_10' && k !== 'h_12') { this.prompt = GOALS.tell; this.needT = .25; if (!G.input.use) return; this.evo()?.draw?.(k); } F.k++; F.gap = .5; this.line(k); }
    if (F.wait === 1) { this.prompt = GOALS.wait; this.needT = .3; if (G.input.use || this.G.time.t > F.waitT + 6) { F.wait = 2; const t = this.talk('z_wait', 'z_end', 'z_begun', 'z_guns', 'z_why', 'z_let', 'z_done', .6, 'z_matter', 'z_no', 'z_see', 'z_what'); this.later(t + .3, () => this.last9()); } }
  }
  reveal() { const G = this.G, E = this.evo(); this.later(2.6, () => { this.emit('click9', { pos: [116, 5, -76] }); G.power.set('eyes', true); this.foe()?.boss?.chair?.(3); this.mouth = 'kit'; G.folk?.pose?.('juno', 'turn'); }); this.later(4.6, () => { const t = this.talk('z_thank', .8, 'z_batt', 'z_sock', 'z_page'); this.later(t + .2, () => { this.flags.wait = 1; this.flags.waitT = this.G.time.t; }); }); }
  last9() {
    const G = this.G, S = G.story, A = G.axiom; this.done = true; this.stand(); this.ask.close(true); G.folk?.pose?.('juno', 'lift'); this.line('z_noth'); try { const s = story(), H = this.S; s.evolution = { bell: !!H.bell, may: !!H.may, lowered: H.lowered || 0, shot: H.shot || 0, habits: H.habits || [], opposite: H.opposite || [], tonight: H.tonight, which: H.which }; localStorage[KEY] = JSON.stringify(s); } catch { } this.habits.save(); A.save();
    S.run('closing nine', [[.1, () => this.look(3.2, [121.9, 5.55, -73.2, 62, -7], [121.8, 5.5, -73.3, 64, -7])], [3.3, () => { this.evo()?.final?.(); G.power.set('lib', false, true); for (let n = 0; n < 7; n++) G.power.set('lb' + n, false, true); this.look(12, [120, 1.7, -19, 0, -3], [120, 1.9, -21, 0, -3]); }], [5.4, () => { this.emit('counter:drop', { pos: [120, 1.8, -25] }); }], [7.2, () => this.evo()?.wakeAll?.()], [15.2, () => S.shot('black')], [16.2, () => S.say(this.S.may ? 'z_yes' : 'z_past')], [27.2, () => { S.shot('title'); S.show('<h1>MERCER</h1><span>Chapter 9: Evolution</span>', 'title'); }]], 34, () => { this.cam = null; G.enemies.clear(); this.done = false; this.finish(); });
  }
  tick(dt, z, s, x) { [this.ridgeTick, this.shopTick, this.corridorTick, this.weekTick, this.shaftTick, this.namesTick, this.libraryTick, this.gladTick, this.roomTick, this.kitchenTick][s].call(this, dt, z, x, this.G); }
}
