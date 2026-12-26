// CHAPTER 7, "Ghost Signal": a field, a house, a hut on a hill, and one machine that will not go away. Words: lines_signal.js. The machine: enemies/signal.js (G.one).
// events for the ear: signal:stone{n,pos} signal:hot signal:sag signal:ice{n} signal:wheel signal:speaker{pos} signal:roll{pos} signal:dig{n} signal:phones{on} signal:plug signal:battery signal:chair
//   signal:round{kind,pos} (it goes round the house at night) signal:clock{t} signal:timer signal:pour signal:letter{on} signal:sweater
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { SIGNAL } from './lines_signal.js'; import { GRAVES, ROLL } from '../level/signal/layout.js'; import { land } from '../level/signal/height.js'; import { BRUSH, DRAG } from '../level/signal/prints.js'; Object.assign(LINES, SIGNAL);
const KEY = 'axiom.story', T = Math.PI / 180, hyp = Math.hypot, rr = (a, b) => a + (b - a) * Math.random(), ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const AIR = [{ tod: .1, wind: .3, white: 0, fall: .45 }, { tod: .7, wind: .25, white: 0, fall: .4 }, { tod: 1, wind: .3, white: 0, fall: .4 }, { tod: 1.4, wind: .4, white: 0, fall: .6 }, { tod: 2, wind: .8, white: 0, fall: 1 }, { tod: 2, wind: 1, white: 0, fall: 1 }, { tod: 2, wind: 1, white: 0, fall: 1 }, { tod: 2, wind: .7, white: 0, fall: .8 }, { tod: 2, wind: .3, white: 0, fall: .3 }, { tod: 2.999, wind: .06, white: 0, fall: 0 }];
const ROWS = ['a0', 'a1', 'a2', 'a3', 'a4'], EDGE = [4.6, -2.4, -9.6, -17]; // where one row of lamps hands over to the next
export class SignalMission extends Mission {
  CP = [[[0, 0, 149.6], 0], [[-21, 0, 48], 30], [[0, 0, -1.6], 0], [[2.4, 0, .6], -160], [[120, 0, 17.6], 0], [[3, 0, -1], -110], [[51.1, 0, 19.4], 180], [[0, 0, -36.2], 0], [[-2.7, 0, -40.9], 0], [[.9, 0, -39.6], 130]];
  constructor(G, L) { super(G, L); this.marks = []; this.told = {}; this.shot = this.looked = false; this.mug = false; this.key = false; this.chairs = 0; const E = G.events, art = () => G.level.art.A; this.art = art;
    this.roll = { kind: 'shelves', x: ROLL.x, z: ROLL.z, hx: ROLL.hx, hz: ROLL.hz, y: ROLL.h / 2, hy: ROLL.h / 2, yaw: 0, surface: 'metal', nocover: true, id: 'roller' };
    E.on('signal:hurt', ({ n, mode }) => { if (mode === 'vault' || mode === 'hunt') this.once(n > 1 ? 'a_hurt2' : 'a_hurt', 3.4); }); E.on('signal:near', () => { if (this.stage === 0 || this.stage === 3) this.flags.close = 1; });
    E.on('stalker:step', p => { if (p.last && p.snow && this.stage < 6) this.once(this.told.m_one ? 'm_ankle' : 'm_one', .9); }); E.on('signal:sit', () => { if (this.stage === 8) this.talkOver(); }); E.on('signal:out', () => { this.gone = true; G.one.set('off'); });
    E.on('weapon:fire', () => { if (this.stage === 8 && this.flags.wait) this.fired(); }); }
  // ---- shared words
  line(k, at) { if (this.oldNews(k)) return; const [who, text, dur] = LINES[k]; this.G.events.emit('mission:radio', { who, text, dur, line: k, at }); }
  spk(k, id) { this.lit = id; this.G.events.emit('signal:speaker', { id, pos: this.L.speakers[id] }); this.line(k, this.L.speakers[id]); }
  once(k, wait = 0) { if (this.told[k]) return false; this.told[k] = 1; wait ? this.later(wait, () => this.line(k)) : this.line(k); return true; }
  // 'k' or ['k', speaker]
  talk(...ks) { let t = .1; for (const k of ks) { if (!k) continue; if (typeof k === 'number') { t += k; continue; } const [n, id] = Array.isArray(k) ? k : [k]; this.later(t, () => id ? this.spk(n, id) : this.line(n)); t += LINES[n][2] + .4; } return t; }
  emit(n, o = {}) { this.G.events.emit('signal:' + n, o); }
  many(text, ...ms) { this.target = null; this.marks = ms; this.G.events.emit('mission:objective', { text, p: null, r: 0 }); }
  solid(b, on) { const ph = this.G.physics, has = ph.boxes.includes(b); if (on && !has) ph.add(b); else if (!on && has) ph.remove(b); else return; ph.build(); }
  put([x, z, yaw]) { const P = this.G.player, y = land(x, z); P.pos.set(x, x > 98 || z < -4 ? 0 : y + .05, z); P.vel.set(0, 0, 0); P.yaw = yaw * T; P.pitch = 0; P.crouchToggle = false; P.update(0); }
  cut(f, wait = .7, dark = .4) { const G = this.G; if (this.cutting) return; this.cutting = true; G.player.frozen = true; G.hud.fadeTo = 1; G.hud.fadeK = 2; this.later(wait, () => { G.hud.fadeV = 1; this.cutting = false; f(); G.hud.fadeV = 1; G.hud.fadeTo = 0; G.hud.fadeK = 1 / (1 + dark); if (!this.seat) G.player.frozen = false; }); }
  air(o) { Object.assign(this.G.snow, o); }
  keep() { return { told: { ...this.told }, shot: this.shot, looked: this.looked, mug: this.mug, key: this.key, way: this.G.one.keep(), prints: this.G.prints.keep().slice(-900) }; }
  take(k) { this.told = k.told || {}; this.shot = !!k.shot; this.looked = !!k.looked; this.mug = !!k.mug; this.key = !!k.key; this.G.one.take(k.way); if (k.prints) this.G.prints.take(k.prints); }

  begin(i, G) {
    const P = G.player, A = this.art(), D = this.L.doors, q = !!(this.jump || this.respawning || this.tries || i === 0 || !this.ran); this.ran = true; P.frozen = P.rail = P.noSprint = false; P.sit = 0; this.seat = null; this.cutting = false; this.holding = false; this.marks = []; this.target = null; this.cam = null; this.gone = false;
    if (i === 0) { this.told = {}; this.shot = this.looked = this.mug = this.key = false; } this.CP[4] = this.key ? [[120, 0, -31.6], 180] : [[120, 0, 17.6], 0]; if (this.respawning || G.TEST && this.jump) { P.spawn(this.CP[i][0], this.CP[i][1] * T); }
    G.snow = Object.assign(G.snow || {}, AIR[i], { rate: .05, snap: this.jump || this.respawning || i === 0 }); G.weapons.give?.('shotgun', true); G.weapons.setArmed?.(![0, 7, 9].includes(i) || i === 0); G.emp.have = true; G.hack.have = false; if (i === 0) { G.emp.count = 1; for (const w of G.weapons.slots || []) w.reserve = Math.min(w.reserve, Math.round(w.def.reserveMax * .3)); }
    // the world as this part should find it
    const on = i !== 3 && !(i === 2 && false), dark = i === 3; G.power.set('house', i !== 9 && !dark, q); G.power.set('kitchen', i !== 9 && !dark, q); for (const r of ROWS) G.power.set(r, i === 4 ? r === 'a0' && !this.key : false, true); this.shut = i !== 9;
    for (const k in D) this.setDoor(k, k === 'front' ? (i > 1 && i < 6 ? 1 : 0) : k === 'kitchen' ? (i === 8 || i === 7 ? 0 : i > 2 ? 1 : 0) : k === 'juno' ? (i > 2 ? .75 : 0) : k === 'turb' ? (i > 3 ? 1 : 0) : k === 'hut' ? (i > 5 ? 1 : 0) : k === 'stairs' ? (i > 3 ? 1 : 0) : 0);
    this.solid(this.roll, false); A.roller.position.x = 128; const show = (o, v) => { o.visible = v; }; this.swept = i > 1 ? 5 : 0; A.snows.forEach((s, n) => { show(s, i < 2); s.scale.setScalar(1); s.position.y = s.userData.y ??= s.position.y; }); A.clumps.forEach(c => show(c, i < 4)); show(A.hutsnow, i < 6); show(A.envelope, i < 9 || true); this.mail(i < 3 ? 'pot' : i < 7 ? 'gone' : 'table');
    show(A.jug, true); show(A.sweater, true); show(A.board, i !== 9); show(A.dustk, false); show(A.mug, true); show(A.mug2, true); show(A.cardback, false); show(A.cardfront, false); show(A.key, !this.key && i < 5); A.mug.position.set(-2.74, 1.018, -41.67); A.mug2.position.set(-2.62, 1.018, -41.68); A.mug.rotation.x = A.mug2.rotation.x = 0; A.chair.position.set(0, 0, i === 9 ? -36.30 : -36.72); A.chair2.position.set(0, 0, -39.55); A.chair2.rotation.set(0, 0, 0); if (i !== 9) { A.slipper.position.set(.62, .016, -2.5); A.slipper.rotation.set(0, 2.2, 0); } this.G.level.art.S.fan = 1; show(A.phones, i < 6); show(A.plug, i < 6); show(A.battery, i < 6);
    if (i < 2) G.elk.hide(false); G.walker?.off(); G.one.set('off'); if (q && i > 0 && !G.prints.list.length) this.tracks(i);
    [this.moor, this.stones, this.nobody, this.ice, this.archive, this.eleven, this.run, this.night, this.company, this.morning][i].call(this, G);
  }
  // your own way here, for a game that is picked up in the middle
  tracks(i) { const p = this.L.poles || []; const W = [[0, 142], ...p]; let s = 1; for (let n = 0; n < W.length - 1; n++) { const [a, b] = W[n], [c, d] = W[n + 1], l = hyp(c - a, d - b), y = Math.atan2(-(c - a), -(d - b)); for (let t = 0; t < l; t += .8) { s = -s; const x = a + (c - a) * t / l + Math.cos(y) * s * .11, z = b + (d - b) * t / l - Math.sin(y) * s * .11; this.G.prints.add(1, x, z, y, { side: s }); } } }
  // where the envelope is: leaning on the machine, inside his shirt, on the table
  mail(w) { const e = this.art().envelope; e.visible = w !== 'gone'; if (w === 'pot') { e.position.set(-3.08, 1.005, -41.60); e.rotation.set(1.28, .28, 0, 'YXZ'); } else { e.position.set(.02, .764, -38.62); e.rotation.set(0, .2, 0, 'YXZ'); } }

  // ---- cameras of the few scenes: from one place to another, slowly. x, height, z, yaw, pitch
  look(t, a, b = a) { this.cam = { t: 0, d: t, a, b }; this.camera(0); this.G.story.shot('live'); }
  camera(dt) { const c = this.cam, P = this.G.player, C = this.G.camera; c.t += dt; const k = Math.min(1, c.t / c.d), e = k * k * (3 - 2 * k), m = i => c.a[i] + (c.b[i] - c.a[i]) * e; P.vel.set(0, 0, 0); P.yaw = m(3) * T; P.pitch = m(4) * T; C.position.set(m(0), m(1), m(2)); P.eyePos.copy(C.position); C.rotation.set(P.pitch, P.yaw, 0, 'YXZ'); C.updateMatrixWorld(); }
  update(dt) {
    if (this.cam) { if (this.G.story.busy) this.camera(dt); else this.cam = null; } super.update(dt); if (this.stage < 0) return; const G = this.G, P = G.player, A = this.art(); P.moveScale = P.pos.x < 90 && P.pos.z > -3 && P.grounded && G.physics.surfaceAt(P.pos.x, P.pos.z, P.pos.y) === 'snow' ? (this.stage === 6 ? .96 : .86) : 1;
    for (const s of this.swept5 || []) if (s.k > 0) { s.k = Math.max(0, s.k - dt / 1.1); s.o.scale.set(1, .05 + .95 * s.k, 1); s.o.visible = s.k > 0; }
    if (this.seat) { const s = this.seat; s.k = Math.min(1, s.k + dt / 1.5); const k = ss(s.k); P.rail = true; P.vel.set(0, 0, 0); P.pos.x = s.x0 + (s.x - s.x0) * k; P.pos.z = s.z0 + (s.z - s.z0) * k; P.sit = k; if (s.turn && s.k < 1) { P.yaw += wrap(s.yaw - P.yaw) * Math.min(1, dt * 3.4); P.pitch += (0 - P.pitch) * dt * 3; } if (s.k >= 1) P.frozen = s.hold || this.cutting; else P.frozen = true; A.chair2.position.z = -39.55 - .28 * Math.sin(Math.PI * k) * (s.k < 1 ? 1 : 0); }
  }
  sit(hold = false) { const P = this.G.player; this.G.weapons.setArmed?.(false); this.seat = { k: 0, x0: P.pos.x, z0: P.pos.z, x: 0, z: -39.72, yaw: Math.PI, turn: true, hold }; this.emit('chair', { pos: [0, .4, -39.6] }); }
  stand() { const P = this.G.player; this.seat = null; P.sit = 0; P.rail = false; P.frozen = false; P.pos.set(-.82, 0, -39.75); }

  // ---- 0: the moor
  moor(G) {
    this.G.elk.hide(false); const go = () => { this.once('m_elk', 1); this.later(4.6, () => this.obj('Follow the posts north', [this.L.poles[0][0], 0, this.L.poles[0][1]], 3)); }; this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true;
    if (!this.intro) return go(); const S = G.story; G.events.emit('story:open7', {}); S.run('opening seven', [[.8, () => S.show('<b>SEVEN WEEKS LATER</b><span>The high country, October 19, 2066</span>')], [4.8, () => { S.show(''); S.say('o_1'); this.look(6, [-26, 6.6, 139, -68, -9], [-22, 5.4, 137, -64, -7]); }], [10.6, () => { S.say('o_2'); this.look(7.4, [2.6, 1.0, 155.4, 38, 2], [2.0, 1.15, 154.6, 30, 1]); }], [17.8, () => { S.say('o_3'); this.look(5.2, [0, 1.3, 151.2, 4, 3], [0, 1.64, 149.8, 0, 0]); }]], 23, () => { this.cam = null; G.player.spawn([0, 0, 149.6], 0); go(); });
  }
  moorTick(dt, z, x) {
    const F = this.flags, G = this.G, P = G.player, O = G.one, N = this.L.poles; F.n ??= 0; if (this.target && F.n < 8) { while (F.n < 8 && z < N[F.n][1] + 3.2) F.n++; const p = N[Math.min(F.n, 7)]; this.target.p = [p[0], 0, p[1]]; }
    if (z < 141 && !F.a) { F.a = 1; this.once('m_posts', .6); for (let i = 0; i < 3; i++) G.elk.list[i].want = 0; }
    // the view goes. Three times, and each time something is different when it comes back
    if (z < 123 && !F.w1) { F.w1 = 1; this.air({ white: .86, wind: .8 }); this.once('m_white', 2); this.later(8.5, () => this.air({ white: 0, wind: .35 })); } if (z < 108) this.once('m_dead');
    if (z < 104 && !F.trail) { F.trail = 1; O.set('trail', { lag: 24 }); }
    if (z < 93 && !F.w2) { F.w2 = 1; this.air({ white: .93, wind: .9 }); const W = G.walker, dz = z - 19; this.later(2.4, () => { W.go([[-34, dz + 3], [0, dz], [44, dz - 4]], { deaf: true }); W.onStop = () => W.off(); }); this.later(4, () => { this.once('m_big'); this.obj('Stand still', null); }); this.later(10, () => this.once('m_big2')); this.later(21, () => { this.air({ white: 0, wind: .3 }); this.once('m_big3', 1.4); this.obj('Follow the posts north', [N[5][0], 0, N[5][1]], 3); F.n = 4; }); }
    if (z < 58 && F.w2 && !F.w3) { F.w3 = 1; this.air({ white: .8, wind: .85 }); G.one.set('trail', { lag: 8 }); this.later(7, () => { this.air({ white: 0, wind: .3 }); this.once('m_look', .8); this.obj('Look behind you', null); F.back = this.st + 2; }); }
    if (F.back && this.st > F.back && !F.seen) { const w = O.way.at(-9); if (this.st > F.back + 1 && w) { const a = Math.atan2(-(w.x - P.pos.x), -(w.z - P.pos.z)); if (Math.abs(wrap(a - P.yaw)) < .6 && P.pitch < .1 || this.st > F.back + 16) { F.seen = 1; const t = this.talk('m_long', .9, 'm_long2'); this.later(t + .6, () => { this.once('m_house'); this.obj('See who is on the hill', this.L.objectives.stones.p, 6); }); } } }
    if ((F.seen || z < 46) && (hyp(x + 27, z - 42.4) < 13 || z < 34)) this.carry(1);
  }
  // ---- 1: five stones
  stones(G) { G.one.set('trail', { lag: 22 }); this.brushed = [0, 0, 0, 0, 0]; this.count5 = 0; this.swept5 = []; if (!this.told.m_house) this.once('m_house', 1); this.stoneMarks(); this.once('g_go', 3); }
  stoneMarks() { this.many('See who is on the hill', ...GRAVES.map((g, i) => ({ p: [g.x, 0, g.z], label: '', i })).filter(m => !this.brushed[m.i])); }
  stonesTick(dt, z, x) {
    const F = this.flags, G = this.G, A = this.art(); if (this.count5 < 5) { let b = -1, bd = 1.7; GRAVES.forEach((g, i) => { const d = hyp(g.x - x, g.z - .2 - z); if (!this.brushed[i] && d < bd) { bd = d; b = i; } }); if (b >= 0 && this.use(dt, [GRAVES[b].x, 0, GRAVES[b].z - .2], 1.7, 'Hold E to brush off the snow', 1.1)) { this.brushed[b] = 1; this.count5++; this.swept5.push({ o: A.snows[b], k: 1 }); G.prints.add(BRUSH, GRAVES[b].x, GRAVES[b].z, 0, { s: .9 }); this.emit('stone', { n: b, pos: [GRAVES[b].x, 2.4, GRAVES[b].z] }); this.line('g_' + (b + 1)); if (this.count5 < 5) this.stoneMarks(); else { this.marks = []; this.obj('', null); this.air({ tod: 1, rate: .02 }); const t = this.talk(3, 'g_count', 1.2, 'g_six', .8, 'g_she'); this.later(t + .8, () => { F.go = 1; this.obj('Go to the house', this.L.objectives.front.p, 2); }); } } return; }
    if (F.go && this.near([0, 0, -1.5], 6)) this.once('h_slip'); if (F.go && this.use(dt, this.L.objectives.front.p, 2, 'Hold E to open the door', .7)) { this.setDoor('front', .02); this.arrive = { id: 'front', t: 0 }; G.events.emit('door:leaf', { id: 'front', pos: [0, 1, -4] }); this.later(.9, () => this.carry(2)); F.go = 0; }
  }
  // ---- 2: nobody home
  nobody(G) { G.one.set('off'); this.find = 0; this.once('h_call', 1.6); this.once('h_empty', 5.4); const O = this.L.objectives; this.setDoor('front', 1); this.many('Look for her', { p: O.letter.p, label: 'Office' }, { p: [-1.1, 0, -17.7], label: 'Her room' }, { p: [0, 0, -33.4], label: 'Kitchen' }); }
  nobodyTick(dt, z, x, G) {
    const F = this.flags, O = this.L.objectives, A = this.art(), leaf = (id, p) => { if (this.L.doors[id].open < .5 && !F['d' + id] && this.use(dt, p, 1.5, 'Hold E to open the door', .5)) { F['d' + id] = 1; G.events.emit('door:leaf', { id, pos: [p[0], 1, p[2]] }); } if (F['d' + id] && this.L.doors[id].open < 1) this.setDoor(id, Math.min(1, this.L.doors[id].open + dt * 1.5)); }; leaf('juno', [-1.1, 0, -17.7]); leaf('kitchen', [0, 0, -34]);
    const drop = l => { this.marks = this.marks.filter(m => m.label !== l); }; if (!F.l && this.near(O.letter.p, 1.7)) { F.l = 1; drop('Office'); const t = this.talk('h_dear', 'h_chair'); } if (!F.s && F.djuno && this.near([-2, 0, -18.2], 1.5)) { F.s = 1; drop('Her room'); this.line('h_sweater'); }
    if (F.dkitchen && z < -34.6 && !F.k) { F.k = 1; this.marks = []; this.obj('', null); this.later(.6, () => this.obj('The coffee machine', O.coffee.p, 1.4)); }
    if (F.k && !F.hot && this.use(dt, O.coffee.p, 1.5, 'Hold E to touch the jug', .5)) { F.hot = 1; this.emit('hot'); G.player.punch(-.6, .3, 0); this.line('h_hot'); this.obj('', null); this.later(3.6, () => { F.env = 1; this.obj('The envelope', O.coffee.p, 1.4); }); }
    if (F.env === 1 && this.use(dt, O.coffee.p, 1.6, 'Hold E to take the envelope', .7)) { F.env = 2; this.mail('gone'); this.emit('letter', { on: 0 }); this.obj('', null); const t = this.talk('h_name', 'h_later', 1, 'h_ceil', .5, 'h_good', 2.4); this.later(t, () => { this.emit('sag'); G.power.set('kitchen', false); this.later(.5, () => G.power.set('house', false)); this.talk(1.4, 'h_sag', 'h_mend'); this.later(9.6, () => this.carry(3)); }); }
  }
  // ---- 3: ice
  ice(G) { this.knock = 0; this.air({ rate: .02 }); G.one.set('trail', { lag: 20 }); this.obj('Mend the turbine', [24.6, 0, 46.2], 2); }
  iceTick(dt, z, x, G) {
    const F = this.flags, O = this.L.objectives, A = this.art(), D = this.L.doors;
    if (this.knock < 3) { if (this.near(O.ice.p, 3)) this.once('i_ice'); if (this.use(dt, O.ice.p, 2.2, 'Hold E to knock the ice off', .95)) { A.clumps[this.knock].visible = false; this.knock++; this.emit('ice', { n: this.knock, pos: [23.72, .5, 45.7] }); G.player.addTrauma(.14); G.weapons.fx?.shards?.([23.72, .5, 45.7]); if (this.knock === 3) { this.once('i_free', .5); this.obj('Go in to the wheel', [16.8, 0, 45.15], 1.5); } } return; }
    if (D.turb.open < .5 && !F.t && this.use(dt, [17.2, 0, 45.15], 1.6, 'Hold E to open the door', .5)) { F.t = 1; G.events.emit('door:leaf', { id: 'turb', pos: [17.6, 1, 45.1] }); this.obj('Open the wheel', O.wheel.p, 1.5); } if (F.t && D.turb.open < 1) this.setDoor('turb', Math.min(1, D.turb.open + dt * 1.4)); if (F.turn) A.wheel.rotation.z -= dt * (F.w ? 0 : 1.6);
    F.turn = !F.w && this.near(O.wheel.p, 1.6) && G.input.use; if (!F.w && this.use(dt, O.wheel.p, 1.6, 'Hold E to turn the wheel', 2.2)) { F.w = 1; this.emit('wheel', { pos: O.wheel.p }); this.obj('', null); this.later(1.5, () => { G.power.set('house', true); G.power.set('kitchen', true); this.once('i_on', .8); }); this.later(6.4, () => { this.emit('speakers'); }); const t = 7.6; this.later(t, () => this.spk('v_dad', 'shed')); this.later(t + 2.2, () => this.line('i_juno')); this.later(t + 4.4, () => this.spk('v_stones', 'yard')); this.later(t + 9.2, () => this.line('i_where')); this.later(t + 12.6, () => { this.spk('v_under', 'yard'); this.obj('Go down to her', [0, 0, -5.8], 1.2); F.go = 1; }); this.later(t + 19, () => this.line('i_stay')); }
    if (F.go && z < -5) { if (!F.p) { F.p = 1; this.spk('v_pass', 'passage'); G.one.set('off'); this.obj('Go down to her', [1.1, 0, -28.9], 1.6); } const d = D.stairs; if (d.open < .5 && !F.s && this.use(dt, [.6, 0, -28.9], 1.6, 'Hold E to open the door', .5)) { F.s = 1; G.events.emit('door:leaf', { id: 'stairs', pos: [1.1, 1, -28.9] }); } if (F.s && d.open < 1) this.setDoor('stairs', Math.min(1, d.open + dt * 1.4)); if (x > 5.0 && x < 9 && Math.abs(z + 28.9) < .8) this.cut(() => { this.put(this.L.arrive.archive); this.carry(4); }); }
  }
  // ---- 4: the archive
  archive(G) { const F = this.flags; F.row = 0; this.air({ snap: true }); if (this.key) { this.back(G); return; } this.obj('Find her', this.L.objectives.desk.p, 1.7); this.later(1.4, () => this.spk('v_foot', 'foot')); }
  archiveTick(dt, z, x, G) {
    const F = this.flags, A = this.art(), O = this.L.objectives; if (x > 5 && x < 9) return; const one = G.one;
    if (!this.key) {
      // the light goes with you: a row comes on ahead, the one behind goes out
      let r = 0; while (r < 4 && z < EDGE[r]) r++; if (r > F.row) { F.row = r; G.power.set(ROWS[r], true); this.emit('row', { on: 1, i: r }); const o = r - 1; this.later(2.6, () => { G.power.set(ROWS[o], false); this.emit('row', { on: 0, i: o }); }); }
      if (z < 6.6 && !F.a) { F.a = 1; this.talk(['v_row1', 'row1'], 'a_still', ['v_still', 'row1']); }
      if (z < .4 && !F.r) { F.r = 1; F.rolling = .001; this.emit('roll', { pos: [122, 1.4, 2.2] }); this.once('a_roll', 2.2); one.set('vault', { at: [132, 9], nerve: 16, wait: 5 }); }
      if (F.r && z < -4.6 && !F.d) { F.d = 1; this.once('a_dust'); this.once('a_up', 8); } if (z < -8 && !F.v2) { F.v2 = 1; this.later(1, () => this.spk('v_row2', 'row2')); } if (z < -17.4 && !F.v3) { F.v3 = 1; this.later(1.4, () => this.spk('v_row3', 'row3')); this.later(5.2, () => this.line('a_who')); }
      if (z < -27.8 && !F.none) { F.none = 1; one.set('off'); G.power.set('a4', true); this.obj('', null); this.talk('d_none', 1, ['v_nobody', 'desk']); this.later(6, () => this.obj('Read what is on her desk', O.desk.p, 1.7)); F.read = 1; }
      if (F.read === 1 && this.st > 1 && this.use(dt, O.desk.p, 1.9, 'Hold E to read', .7)) { F.read = 2; this.obj('', null); this.emit('letter', { on: 1 }); const t = this.talk('d_page', .4, 'd_who', .3, 'd_key'); this.later(t + .3, () => { F.read = 3; this.obj('Take the key', O.desk.p, 1.7); }); }
      if (F.read === 3 && this.use(dt, O.desk.p, 1.9, 'Hold E to take the key', .5)) { F.read = 4; A.key.visible = false; this.key = true; this.CP[4] = [[120, 0, -31.6], 180]; this.emit('key'); G.events.emit('mission:checkpoint', {}); this.line('d_hut'); this.later(5.4, () => this.back(G)); }
    } else if (F.back) {
      F.bt += dt; for (let i = 0; i < 5; i++) if (!F['o' + i] && F.bt > .5 + i * 1.15) { F['o' + i] = 1; G.power.set(ROWS[4 - i], false); this.emit('row', { on: 0, i: 4 - i }); } if (F.bt > 2.4) this.once('d_dark'); if (z > -26 && !F.v) { F.v = 1; one.set('vault', { at: [x > 120 ? 107 : 133, -8], nerve: 4, wait: 1 }); }
      if (z > 11.6 && x > 90 && !F.st) { F.st = 1; this.obj('Back up the stairs', [120, 0, 19], 1.6); one.set('off'); } if (z > 17.6 && x > 90) this.cut(() => { this.put(this.L.arrive.back); this.carry(5); });
    }
    if (F.rolling && F.rolling < 1) { F.rolling = Math.min(1, F.rolling + dt / 2.6); A.roller.position.x = 128 - 8 * ss(F.rolling); if (F.rolling >= 1) this.solid(this.roll, true); }
  }
  // the lamps go out from the far end, one row after the other, towards you; and the shelf has rolled open again
  back(G) { const F = this.flags; F.back = 1; F.bt = 0; if (this.tries || this.jump || this.respawnT !== undefined && this.st < 1) for (const r of ROWS) G.power.set(r, true, true); else for (const r of ROWS) G.power.set(r, true); F.rolling = 0; this.solid(this.roll, false); this.art().roller.position.x = 128; this.emit('roll', { pos: [122, 1.4, 2.2] }); this.obj('Back up the stairs', [120, 0, 14], 2); }
  // ---- 5: five to eleven
  eleven(G) { this.setDoor('stairs', 1); this.dug = 0; this.part = 0; G.one.set('trail', { lag: 26 }); this.once('r_go', 2.6); this.once('r_think', 13); this.obj('Up to the hut', this.L.poles.length ? [38, 0, 30] : [51, 0, 19], 3); }
  elevenTick(dt, z, x, G) {
    const F = this.flags, O = this.L.objectives, A = this.art(), D = this.L.doors.hut, y = G.player.pos.y; if (this.target && !F.up && hyp(x - 38, z - 30) < 6) { F.up = 1; this.obj('Up to the hut', O.hut.p, 2); }
    if (this.dug < 3) { if (this.use(dt, [51.1, 0, 18.5], 2, 'Hold E to dig', 1.15)) { this.dug++; A.hutsnow.scale.setScalar(1 - .24 * this.dug); A.hutsnow.position.y = 8 * .24 * this.dug - .1 * this.dug; this.emit('dig', { n: this.dug, pos: [51.1, 8.5, 18.2] }); G.player.addTrauma(.08); if (this.dug === 1) this.once('r_dig'); if (this.dug === 3) A.hutsnow.visible = false; } return; }
    if (!F.d && this.use(dt, [51.1, 0, 18.2], 1.7, 'Hold E to unlock the door', .7)) { F.d = 1; G.events.emit('door:leaf', { id: 'hut', pos: [51.1, 9, 17.6] }); this.emit('key'); } if (F.d && D.open < 1) this.setDoor('hut', Math.min(1, D.open + dt * 1.2));
    if (F.d && z < 17.2 && x > 47 && x < 53 && z > 12) { if (!F.in) { F.in = 1; G.one.set('off'); G.weapons.setArmed?.(false); this.obj('', null); this.air({ wind: .72 }); this.later(1, () => this.once('r_axe')); this.later(5.4, () => { F.pick = 1; this.obj('Pick up the pieces', O.set.p, 1.6); }); } }
    const S = O.set.p; if (F.pick === 1 && this.use(dt, S, 1.8, 'Hold E to pick up the pieces', 1.2)) { F.pick = 2; this.obj('', null); this.emit('pieces', { pos: S }); const t = this.talk('r_wires', .5, 'r_frost', .8, 'r_jan', 1, 'r_march', 2, 'r_time'); this.later(t + .5, () => { F.pick = 3; this.obj('Put the headphones on', S, 1.6); }); }
    if (F.pick === 3 && this.use(dt, S, 1.8, 'Hold E to put them on', .9)) { F.pick = 4; A.phones.visible = false; this.obj('', null); this.emit('phones', { on: 1 }); this.later(5, () => this.line('v_new', 'phones')); this.later(11.5, () => this.line('v_cold', 'phones')); this.later(14.4, () => { F.pick = 5; this.obj('Pull the plug', S, 1.6); }); }
    if (F.pick === 5 && this.use(dt, S, 1.8, 'Hold E to pull the plug', .45)) { F.pick = 6; A.plug.visible = false; this.emit('plug'); this.obj('Pull the battery', S, 1.6); } else if (F.pick === 6 && this.use(dt, S, 1.8, 'Hold E to pull the battery', .6)) { F.pick = 7; A.battery.visible = false; this.emit('battery'); this.emit('phones', { on: 0 }); this.obj('', null); this.air({ wind: .15 }); this.later(6.5, () => { this.air({ wind: 1 }); this.spk('v_isit', 'hut'); }); this.later(9.4, () => this.carry(6)); }
  }
  // ---- 6: down
  run(G) { this.emit('run'); G.weapons.setArmed?.(true); this.obj('Get to the house', [44, 0, 35], 4); this.flags.leg = 0; G.one.set('off'); let t = 1.2; for (const [k, id] of [['v_run1', 'hill'], ['v_run2', 'hill'], ['v_run3', 'shed'], ['v_run4', 'yard'], ['v_run5', 'yard']]) { this.later(t, () => { if (this.stage === 6 && G.player.pos.z > -4) this.spk(k, id); }); t += 4.1; } }
  runTick(dt, z, x, G) {
    const F = this.flags, D = this.L.doors, LEG = [[56, 29], [44, 35.4], [33.6, 24], [26, 23], [0, -7]]; if (z > 18.4 && !F.h) { F.h = 1; this.later(1.1, () => G.one.set('hunt', { pos: [52.2, 0, 21], yaw: 0, wait: .4 })); }
    if (F.leg < 4 && (hyp(x - LEG[F.leg][0], z - LEG[F.leg][1]) < 5 || F.leg < 3 && x < LEG[F.leg][0] - 4 && z > 20 || x < 24)) { F.leg++; } if (z > -5.2) { const p = LEG[F.leg]; if (this.target) this.target.p = [p[0], 0, p[1]]; if (D.front.open < 1) this.setDoor('front', 1); }
    if (z < -5.2 && z > -34 && !F.i) { F.i = 1; G.one.set('off'); this.arriveShut = 1; this.setDoor('front', 0); G.events.emit('door:leaf', { id: 'front', pos: [0, 1, -4], slam: 1 }); this.once('x_door'); this.obj('Shut yourself in', [0, 0, -35.4], 1.4); this.later(1.1, () => this.emit('round', { kind: 'slam', pos: [0, 1.2, -3.8] })); this.later(3.4, () => this.emit('round', { kind: 'slam', pos: [0, 1.2, -3.8] })); }
    if (F.i && z < -34.7 && !F.c) { this.setDoor('kitchen', 0); if (this.use(dt, [0, 0, -35.3], 1.7, 'Hold E to put the chair under the handle', .8)) { F.c = 1; this.emit('chair', { pos: [0, 1, -34.4] }); this.obj('', null); this.later(1.6, () => this.carry(7)); } }
  }
  // ---- 7: the long night. You sit; the clock does the rest
  night(G) { const A = this.art(); A.chair.position.set(0, .02, -34.62); A.chair.rotation.set(-.26, Math.PI, 0); G.weapons.setArmed?.(false); this.setDoor('kitchen', 0); G.one.set('off'); this.obj('Sit down', this.L.objectives.chair.p, 1.4); this.flags.i = 0; }
  nightTick(dt, z, x, G) {
    const F = this.flags, A = this.art(), P = G.player; if (!F.sat) { if (this.use(dt, this.L.objectives.chair.p, 1.7, 'Hold E to sit', .5)) { F.sat = 1; this.obj('', null); this.sit(); this.once('n_sit', 1.6); this.later(6.5, () => this.hour(0)); } return; }
    if (F.six && !F.up && this.st > F.six) { F.up = 1; this.stand(); this.obj('Get a mug', this.L.objectives.mugs.p, 1.3); }
    if (F.up === 1 && P.speed > 1.2) F.walked = 1; if (F.up === 1 && F.walked && this.use(dt, this.L.objectives.mugs.p, 1.6, 'Hold E to take a mug', .5)) { F.up = 2; A.mug.visible = false; this.obj('', null); this.emit('mug'); G.power.set('kitchen', true); this.later(.75, () => { G.events.emit('stalker:step', { enemy: G.one.e, pos: P.pos.clone().set(0, 2.78, -38.5), last: true, wood: true }); G.events.emit('stalker:dust', { pos: P.pos.clone().set(-.02, 2.77, -38.6), n: 2.2 }); this.later(1.9, () => { A.dustk.visible = true; }); }); this.talk(5.2, 'n_boards', .6, 'n_not'); this.later(15.4, () => { this.keepMug = true; this.carry(8); }); }
  }
  hour(n) {
    const G = this.G, H = [['11:52', ['n_trick'], [['step', -8, 1.2, -36], ['step', -8, 1.2, -41]]], ['1:40', ['n_lie'], [['scratch', -4.9, 1.4, -38.4], ['step', -3, .8, -45], ['step', 3, .8, -45]]], ['3:15', ['n_else', 'n_wires'], [['roof', 3, 3.4, -36], ['roof', 1.6, 3.4, -38], ['roof', .2, 3.4, -40]]], ['4:50', ['n_salt'], [['knock', 0, 1.2, -34]]]], h = H[n];
    if (!h) { this.flags.wait = 1; this.cut(() => { this.emit('clock', { t: '6:00' }); this.card('6:00'); this.air({ tod: 2.12, wind: .2, fall: .15, rate: .05 }); this.later(4, () => { this.emit('timer', { pos: [-3.4, 1.1, -41.7] }); G.player.punch(-1.4, .8, 0); G.player.addTrauma(.25); }); this.later(7, () => { const t = this.talk('n_pot', .4, 'n_fool'); this.flags.six = this.st + t - 2; }); }, .9, .7); return; }
    this.cut(() => { this.emit('clock', { t: h[0] }); this.card(h[0]); this.air({ wind: [.8, .6, .45, .3][n] }); const t = this.talk(2.2, ...h[1]); h[2].forEach(([kind, x, y, z], i) => this.later(t + .6 + i * (kind === 'roof' ? 1.15 : 1.7), () => { this.emit('round', { kind, pos: [x, y, z] }); if (kind === 'roof') G.events.emit('stalker:dust', { pos: G.player.pos.clone().set(x, 2.77, z), n: .7 }); })); this.later(t + 1.6 + h[2].length * 1.7, () => this.hour(n + 1)); }, .9, .7);
  }
  card(t) { const S = this.G.story; S.show(`<b>${t}</b>`, 'clock'); S.root.className = 'story on over'; this.later(2, () => { S.show('', 'clock'); if (!S.busy) S.root.className = 'story'; }); }
  // ---- 8: company
  company(G) { const F = this.flags, A = this.art(); A.chair.rotation.set(0, Math.PI, 0); A.chair.position.set(0, 0, -36.72); A.mug.visible = false; A.dustk.visible = true; this.mug = false; F.wait = 1; G.one.set('guest'); A.board.visible = true; this.air({ tod: 2.15, wind: .2, rate: .01 }); G.weapons.setArmed?.(true); this.obj('Get down a second mug', this.L.objectives.mugs.p, 1.3); }
  companyTick(dt, z, x, G) {
    const F = this.flags, P = G.player, A = this.art(); if (F.wait) { if (P.pitch > .5 && z < -34 && Math.abs(wrap(Math.atan2(-(0 - x), -(-34.5 - z)) - P.yaw)) < .7) this.looked = true; if (this.use(dt, this.L.objectives.mugs.p, 1.6, 'Hold E to get down a second mug', .8)) { F.wait = 0; this.mug = true; this.pour(false); } }
    if (F.alone && (F.alone -= dt) < 0) F.alone = 0;
  }
  pour(shot) { const G = this.G, A = this.art(); this.obj('', null); A.mug2.visible = false; this.emit('pour', { pos: [-3.3, 1, -41.6] }); this.cut(() => { this.seat = null; const P = G.player; P.pos.set(0, 0, -39.72); P.yaw = Math.PI; P.pitch = 0; this.sit(); this.seat.k = 1; for (const [m, px, pz] of [[A.mug, .26, -39.0], [A.mug2, .30, -37.12]]) { m.visible = true; m.position.set(px, .862, pz); m.rotation.x = Math.PI; } A.chair.position.z = -36.72; this.later(1.6, () => this.line(shot ? 'c_shot' : 'c_better')); this.later(shot ? 6 : 8.6, () => { A.board.visible = false; G.events.emit('stalker:dust', { pos: P.pos.clone().set(0, 2.76, -34.6), n: 1.6 }); G.one.guest(shot ? 'floor' : 'board'); this.emit('unfold', { pos: [0, 2.6, -34.6] }); }); }, 1.5, 1); }
  // you shot at the board. It comes down like a thing, and lies there, and does nothing about it
  fired() { const G = this.G, P = G.player, up = P.pitch > .35 && P.pos.z < -34; if (!up) return; this.flags.wait = 0; this.shot = true; const A = this.art(); this.later(.12, () => { A.board.visible = false; G.events.emit('stalker:dust', { pos: P.pos.clone().set(0, 2.76, -34.6), n: 3 }); this.emit('fell', { pos: [0, .4, -35] }); P.addTrauma(.3); }); this.later(2.4, () => { this.mug = true; this.pour(true); }); }
  talkOver() {
    const G = this.G, O = G.one, F = this.flags, at = 'echo', L = [['c_thank'], this.shot && ['c_might'], 1.4, ['c_cross', () => { O.glow = 2.4; O.tilt = .12; }], 1.8, 'c_hello', ['c_rem', () => { O.glow = 3.4; O.tilt = 0; }], ['c_night'], 'c_know', ['c_bye', () => { O.tilt = -.14; O.glow = 1.6; O.ring = 1; }], .5, 'c_deleted', ['c_moved', () => { O.tilt = 0; }], .6, 'c_alive', ['c_yes', () => { O.glow = 2.6; O.ring = 0; }], .8, ['c_ice'], ['c_tell', () => { O.ring = 1; }], 'c_wont', .6, ['c_promise', () => { O.tilt = .1; }], 'c_no', 'c_no2', .8, ['c_smell', () => { O.tilt = 0; O.ring = 0; O.sniff = 1; }], 1.4, 'c_brown', 2.6, ['c_good', () => { O.sniff = 0; O.glow = 3.6; }], 1.2, ['c_posts', () => { O.glow = 1.8; }], ['c_big', () => { O.ring = 1; O.tilt = -.1; }]];
    let t = .4; for (const e of L) { if (!e) continue; if (typeof e === 'number') { t += e; continue; } const echo = Array.isArray(e), k = echo ? e[0] : e, f = echo ? e[1] : null; this.later(t, () => { f?.(); this.line(k, echo ? at : undefined); }); t += LINES[k][2] + .45; } this.later(t + .5, () => { O.ring = 0; O.tilt = 0; this.stand(); this.enter9(); });
  }
  enter9() { const cl = this.G.enemies.clear, set = this.G.one.set, G = this.G; G.enemies.clear = () => { }; this.keepOne = true; this.enter(9); G.enemies.clear = cl; G.events.emit('mission:checkpoint', {}); }
  // ---- 9: the morning
  morning(G) {
    const A = this.art(), F = this.flags; this.setDoor('kitchen', 1); this.setDoor('juno', 1); G.weapons.setArmed?.(false); G.player.noSprint = true; this.air({ tod: 2.999, wind: .06, white: 0, fall: 0, rate: this.keepOne ? .035 : 1 }); A.dustk.visible = true; for (const [m, px, pz] of [[A.mug, .26, -39.0], [A.mug2, .30, -37.12]]) { m.visible = true; m.position.set(px, .862, pz); m.rotation.x = Math.PI; }
    const W = [[.62, -35.4, .9], [0, -34.7, .8], [0, -32, 1.05], [0, -20, 1.15], [0, -5.2, 1.15], [0, -3.2, .8], [.62, -1.5, .8, 'slipper'], [3, 3, 1.05], [12, 6, 1.15], [23, 2.6, 1.15], [30, 14, 1.2], [34, 40, 1.2], [44, 60, 1.2]]; G.one.path = W;
    if (this.keepOne) { this.keepOne = false; G.one.set('guest', { at: 'seat' }); G.one.guest('up'); this.obj('', null); this.setDoor('front', 1); this.later(13, () => { this.obj('Open the envelope', [0, 0, -39.4], 1.5); F.env = 1; }); } else { this.setDoor('front', 1); A.slipper.position.set(.64, .116, -3.66); A.slipper.rotation.set(-1.32, Math.PI, 0); F.env = 1; this.obj('Open the envelope', [0, 0, -39.4], 1.5); }
  }
  morningTick(dt, z, x, G) {
    const F = this.flags, A = this.art(), O = this.L.objectives;
    if (F.env === 1 && this.use(dt, [0, 0, -38.9], 1.9, 'Hold E to open the envelope', .9)) { F.env = 2; this.obj('', null); this.line('w_card'); this.emit('letter', { on: 2 }); A.envelope.visible = false; A.dustk.visible = false; this.sit(true); this.later(3, () => { this.letter(); }); }
    if (F.sw === 1) { if (this.use(dt, [-1.7, 0, -17.7], 1.8, 'Hold E to take the sweater', .8)) { F.sw = 2; A.sweater.visible = false; this.emit('sweater'); this.line('w_hole'); this.talk(2.4, 'w_paper'); this.later(9.2, () => { this.obj('Follow the posts north', this.L.objectives.front.p, 2); F.out = 1; }); } }
    if (F.out && z > -3.6) { if (F.out === 1) { F.out = 2; this.obj('Follow the posts north', [23.4, 0, 2.6], 2.6); } if (this.near([.6, 0, -3], 2.6)) this.once('w_slip'); if (this.near([23.4, 0, 2.6], 9)) this.once('w_north'); if (this.near([23.4, 0, 2.6], 3.4) && !F.end) { F.end = 1; this.end(G); } }
  }
  // the card stands on the table; her voice, for the first time, and not a child's
  letter() { const A = this.art(), P = this.G.player, S = this.G.story; A.cardfront.visible = A.cardback.visible = true; let t = .2; this.reading = true; P.pitch = -.42; for (const k of ['j_1', 'j_2', 'j_3', 'j_4', 'j_5', 'j_6']) { this.later(t, () => this.line(k, 'letter')); t += LINES[k][2] + .7; } if (this.seat) this.seat.hold = false; this.later(t + 1, () => { this.stand(); this.reading = false; this.obj('Your sweater', [-1.5, 0, -17.7], 1.6); this.flags.sw = 1; }); }
  end(G) {
    G.axiom.save(); this.done = true; try { const s = JSON.parse(localStorage[KEY] || '{}'); s.signal = { shot: this.shot, looked: this.looked, mug: this.mug }; localStorage[KEY] = JSON.stringify(s); } catch { } const S = G.story, a = this.shot ? 'z_shot' : 'z_two';
    S.run('closing seven', [[.2, () => S.shot('black')], [1.7, () => S.say('z_1')], [4.4, () => S.say(a)], [10.7, () => S.say(a + '2')], [14.6, () => { S.shot('title'); S.show('<h1>MERCER</h1><span>Chapter 7: Ghost Signal</span>', 'title'); }]], 21.5, () => { G.enemies.clear(); this.done = false; this.finish(); });
  }
  tick(dt, z, s, x) { [this.moorTick, this.stonesTick, this.nobodyTick, this.iceTick, this.archiveTick, this.elevenTick, this.runTick, this.nightTick, this.companyTick, this.morningTick][s].call(this, dt, z, x, this.G); }
}
