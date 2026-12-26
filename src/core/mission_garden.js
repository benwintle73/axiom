// CHAPTER 8, "The Garden": a streetcar, a town, a fire to sit by, and a mountain pass. Words: lines_garden.js. People: people/garden.js (G.folk). The machines on the pass: enemies/garden.js (G.enemies.old).
// events for the ear: garden:door{id,open,pos} garden:ride{on} garden:bell{pos} garden:give garden:sit garden:music{on} garden:squeak{pos} garden:knock{pos} garden:ticket{pos} garden:lever{n,pos} garden:key garden:lock{pos} garden:train{pos} garden:wind garden:mic{on} ask:*
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { GARDEN } from './lines_garden.js'; import { Ask } from './ask.js'; import { BENCHES, PLAIN, POINTS } from '../level/garden/layout.js'; Object.assign(LINES, GARDEN);
const KEY = 'axiom.story', T = Math.PI / 180, hyp = Math.hypot, ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), near2 = (a, b, r) => hyp(a[0] - b[0], a[2] - b[2]) < r;
const AIR = [{ tod: 0, wind: .3, fall: .9 }, { tod: 3, wind: .15, fall: 0 }, { tod: 4.4, wind: .12, fall: 0 }, { tod: 5, wind: .1, fall: 0 }, { tod: 6, wind: .1, fall: 0 }, { tod: 7, wind: .1, fall: 0 }, { tod: 3, wind: .15, fall: 0 }, { tod: 3.2, wind: .15, fall: 0 }, { tod: 8, wind: .6, fall: .5 }, { tod: 9, wind: .3, fall: .25 }];
const WHO = { VANE: 'vane', GRACE: 'grace', JOSS: 'joss', MAREN: 'maren', GORDON: 'gordon' }, WALK = [[1.3, 21], [1.5, 8], [1.2, -6], [1.6, -18], [-1.4, -24.8], [-5.8, -30.4], [-5, -38.2], [-13.6, -43.4], [-18.9, -47.8]];
// what can be asked: the question, the answer, and what it leads to
const Q = { many: ['q_many', ['a_many', 'k_many', 'a_many2']], why: ['q_why', ['a_why', 'a_why2'], 'hand'], hand: ['q_hand', ['a_hand']], check: ['q_check', ['a_check'], 'since'], since: ['q_since', ['a_since', 'a_hip'], 'after'], after: ['q_after', ['a_after'], 'which'], which: ['q_which', ['a_which'], 'still'], still: ['q_still', ['a_still', 1.2, 'a_wait']], sorry: ['q_sorry', ['a_sorry'], 'file'], file: ['q_file', [.8, 'a_file']], like: ['q_like', ['a_like']], stop: ['q_stop', ['a_stop', 'a_matter', 'k_not', 'a_some', 'k_tonight', 'a_course']], song: ['q_song', ['a_song']] }, ROOT = ['many', 'why', 'check', 'sorry', 'like', 'stop', 'song'], NQ = Object.keys(Q).length;
const CHAIR = { x: 69.95, z: -31.95, yaw: -47, up: [70.7, -31.0] }, CARSEAT = { x: 109.55, z: -3.2, yaw: -14, up: [110.4, -2.4] }, BENCH = { x: 90.42, z: -28.2, yaw: 95, up: [89.4, -28.1] };
export class GardenMission extends Mission {
  CP = [[[113.6, .3, 2.6], 60], [[1.9, 0, 31.4], 4], [[-3.2, 0, -37.4], -18], [[69.4, 0, -27.5], -90], [[70.7, 0, -31], -47], [[78.6, 0, -26.9], -90], [[3.6, 0, -27], 14], [[.5, 0, 3.4], 180], [[5, 0, 83.4], 200], [[3, 0, 88], 20]];
  constructor(G, L) {
    super(G, L); this.marks = []; this.told = {}; this.asked = []; this.saw = {}; this.tell = null; this.pts = [0, 0]; this.moves = []; this.ask = new Ask(G); this.art = () => G.level.art.A; const E = G.events;
    E.on('old:say', ({ k, pos, enemy }) => { if (this.stage === 8 && !this.talking) this.line(k, [pos.x, pos.y + 1.5, pos.z]); }); E.on('player:death', () => this.ask.close(true)); E.on('war:guns', () => { if (this.stage === 2 && this.st > 14 && !this.busy && !(this.talking > G.time.t) && G.player.pos.x < 50) this.once('s_war', 1.6); }); E.on('enemy:hit', () => { if (this.stage === 8) this.flags.shot = 1; });
  }
  // ---- words
  // the one you follow is where the marker is; without them it is where they would have gone
  follow(text, end) { this.obj(text, end, 3); this.guide = this.target; }
  place(who) { const F = this.G.folk.cast, f = F?.[WHO[who]]; if (f?.here) return [f.x, f.y + (f.seat ? 1.15 : 1.55), f.z]; if (this.stage === 8 && WHO[who]) return [1.4, 2, 77.6]; if (who === 'AXIOM') return this.L.speakers[this.mouth]; if (who === 'STREETCAR') return this.stage === 0 ? this.L.speakers.car : this.L.speakers.stop; if (who === 'ASSISTANT') return this.aside; if (this.one) return [this.one.x, 1.5, this.one.z]; }
  line(k, at) { if (this.oldNews(k)) return; const [who, text, dur] = LINES[k]; this.talking = this.G.time.t + dur; this.G.events.emit('mission:radio', { who, text, dur, line: k, at: at || this.place(who) }); }
  get busy() { return this.G.time.t < (this.until || 0); }
  once(k, wait = 0) { if (this.told[k]) return false; this.told[k] = 1; wait ? this.later(wait, () => this.line(k)) : this.line(k); return true; }
  // one after another. Numbers are silences. Returns when it will be over
  talk(...ks) { let t = .1; for (const k of ks) { if (!k) continue; if (typeof k === 'number') { t += k; continue; } this.told[k] = 1; this.later(t, () => this.line(k)); t += LINES[k][2] + .45; } this.until = Math.max(this.until || 0, this.G.time.t + t); return t; }
  emit(n, o = {}) { this.G.events.emit('garden:' + n, o); }
  put([x, y, z], yaw) { const P = this.G.player; P.pos.set(x, this.L.land.at(x, z) + .03, z); P.vel.set(0, 0, 0); P.yaw = yaw * T; P.pitch = 0; P.crouchToggle = false; P.update(0); }
  cut(f, wait = .8, dark = .5) { const G = this.G; if (this.cutting) return; this.cutting = true; G.player.frozen = true; G.hud.fadeTo = 1; G.hud.fadeK = 2; this.later(wait, () => { G.hud.fadeV = 1; this.cutting = false; f(); G.hud.fadeV = 1; G.hud.fadeTo = 0; G.hud.fadeK = 1 / (1 + dark); if (!this.seat && !this.stuck) G.player.frozen = false; }); }
  to(n) { this.cut(() => { this.carry(n); this.put(...this.CP[n]); this.G.snow.snap = true; }, 1, 1); }
  // doors that take their time, and anything else that glides
  swing(id, v, rate = 1.1) { this.moves = this.moves.filter(m => m.id !== id); this.moves.push({ id, v, rate }); this.emit('door', { id, open: v > .5, pos: [this.L.doors[id].x, 1.1, this.L.doors[id].z] }); }
  sit(s, now) { const P = this.G.player; this.seat = { ...s, k: now ? 1 : 0, x0: P.pos.x, z0: P.pos.z, y: this.L.land.at(...s.up) }; if (now) { P.pos.set(s.x, this.seat.y, s.z); P.yaw = s.yaw * T; } else this.emit('sit', {}); }
  stand() { const P = this.G.player, s = this.seat; if (!s) return; this.seat = null; P.sit = 0; P.rail = P.frozen = false; P.pos.set(s.up[0], s.y + .02, s.up[1]); }
  keep() { return { told: { ...this.told }, asked: [...this.asked], saw: { ...this.saw }, tell: this.tell, pts: [...this.pts] }; }
  take(k) { this.told = k.told || {}; this.asked = k.asked || []; this.saw = k.saw || {}; this.tell = k.tell ?? null; this.pts = k.pts || [0, 0]; }

  begin(i, G) {
    const P = G.player, A = this.art(), D = this.L.doors, was = this.seat, q = !!(this.jump || this.respawning || this.tries || i === 0 || !this.ran); this.ran = true; P.frozen = P.rail = P.noSprint = false; P.sit = 0; P.moveScale = 1; this.seat = null; this.cutting = this.stuck = false; this.marks = []; this.moves = []; this.cam = null; this.until = 0; this.one = this.aside = null; this.ask.close(true); this.target = null; this.mouth = i < 5 ? 'room' : i < 8 ? 'stand' : i === 8 ? 'gal' : 'post';
    if (i === 0) { this.told = {}; this.asked = []; this.saw = {}; this.tell = null; this.pts = [0, 0]; } if (i === 8 && this.tries) for (const k in this.told) if (k[0] === 'x' && k !== 'x_paint') delete this.told[k];
    this.CP[8] = this.pts[1] && this.pts[0] ? [[2.2, 0, 135.4], 190] : this.pts[0] || this.pts[1] ? [[.4, 0, 128], 180] : [[5, 0, 83.4], 200]; if (i > 0 && (this.tries || G.TEST && this.jump)) this.put(...this.CP[i]);
    const s = AIR[i]; G.snow = Object.assign(G.snow || {}, { white: 0, ride: 0, rate: .05, snap: q || [1, 2, 6, 8].includes(i) }, s); const armed = i === 0 || i >= 8; G.weapons.give?.('shotgun', true); G.weapons.setArmed?.(armed); G.emp.have = armed; G.hack.have = false; if (i === 8 && G.emp.count < 2) G.emp.count = 2;
    G.power.set('eve', i > 1 && i < 6, q || i !== 2); G.power.set('fire', i > 2 && i < 6, true); if (i === 3) G.power.to.fire = 1 - .45 * this.asked.length / NQ; if (i === 4) G.power.to.fire = .5; if (i === 5) G.power.to.fire = .3; G.power.set('train', i > 7, true); this.emit('music', { on: i === 2, quiet: q });
    for (const k in D) this.setDoor(k, k === 'car' ? 0 : k === 'squeak' ? i > 2 && i < 6 ? 1 : 0 : k === 'back' ? 0 : 0);
    const R = G.level.ride; R.speed = 0; R.set('night', 0); A.sandwich.visible = A.ticket.visible = false; A.hook.visible = !this.told.x_key; A.carsnow.visible = A.frost.visible = i === 0; A.levers.forEach((l, n) => { l.rotation.z = this.pts[n] ? -.62 : .5; }); A.coat.visible = i < 6; this.train(0); for (const b of this.L.boxes) if (b.kind === 'traincar' && !G.physics.boxes.includes(b)) G.physics.add(b); G.physics.build();
    G.folk.scene(['none', 'welcome', 'six', 'night', 'night', 'yard', 'morning', 'gate', 'aboard', 'coat'][i]);
    [this.service, this.welcome, this.six, this.fire, this.offer, this.ward, this.stand8, this.cloak, this.pass, this.coat][i].call(this, G, was);
  }
  train(z) { const A = this.art(); this.gone = z; const c = A.cars; c.forEach((o, n) => { o.position.z = [68, 80.6][n] + z; o.visible = z < 260; }); A.engine.position.z = 92.6 + z; A.engine.visible = z < 260; }

  look(t, a, b = a) { this.cam = { t: 0, d: t, a, b }; this.camera(0); this.G.story.shot('live'); }
  camera(dt) { const c = this.cam, P = this.G.player, C = this.G.camera; c.t += dt; const e = ss(c.t / c.d), m = i => c.a[i] + (c.b[i] - c.a[i]) * e; P.vel.set(0, 0, 0); P.yaw = m(3) * T; P.pitch = m(4) * T; C.position.set(m(0), m(1), m(2)); P.eyePos.copy(C.position); C.rotation.set(P.pitch, P.yaw, 0, 'YXZ'); C.updateMatrixWorld(); }
  update(dt) {
    if (this.cam) { if (this.G.story.busy) this.camera(dt); else this.cam = null; } super.update(dt); if (this.stage < 0) return; const G = this.G, P = G.player; if (this.talking && G.time.t > this.talking) this.talking = 0; this.ask.update(dt);
    for (const m of [...this.moves]) { const o = this.L.doors[m.id].open || 0, n = o + Math.sign(m.v - o) * Math.min(Math.abs(m.v - o), dt * m.rate); this.setDoor(m.id, n); if (n === m.v) this.moves.splice(this.moves.indexOf(m), 1); }
    if (this.guide && this.guide !== this.target) this.guide = null; if (this.guide) { const v = G.folk.cast.vane; if (v?.here && v.lead) this.guide.p = [v.x, 0, v.z]; }
    if (this.seat) { const s = this.seat; s.k = Math.min(1, s.k + dt / 1.4); const k = ss(s.k); P.rail = true; P.vel.set(0, 0, 0); if (s.k < 1) { P.pos.x = s.x0 + (s.x - s.x0) * k; P.pos.z = s.z0 + (s.z - s.z0) * k; P.yaw += wrap(s.yaw * T - P.yaw) * Math.min(1, dt * 3.2); P.pitch += -P.pitch * dt * 3; } else P.pos.set(s.x, s.y, s.z); P.sit = k; P.frozen = s.k < 1 || this.cutting; }
  }
  // ---- 0: the service
  service(G) {
    this.mouth = 'car'; const go = () => { this.obj('Get on the streetcar', [110.1, 0, 0], 1); this.swing('car', 1); this.emit('bell', { pos: this.L.speakers.car }); this.talk(.8, 't_serv', 't_nobody'); }; this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true; if (!this.intro) return go(); const S = G.story; G.events.emit('story:open8', {});
    S.run('opening eight', [[.8, () => S.show('<b>TWO WEEKS LATER</b><span>The north road, November 3, 2066</span>')], [4.8, () => { S.show(''); S.say('o_1'); this.look(5.4, [116.8, 3.4, 11.4, 38, -4], [116.4, 2.6, 9.6, 41, -3]); }], [9.6, () => { S.say('o_2'); this.look(5.6, [114.9, .95, 7.6, 34, 3], [114.7, 1.05, 6.8, 36, 3]); }], [14.9, () => { S.say('o_3'); this.look(5.4, [113.8, 1.5, 3.6, 52, 1], [113.6, 1.94, 2.6, 60, 0]); }]], 20.2, () => { this.cam = null; G.player.spawn([113.6, .3, 2.6], 60 * T); go(); });
  }
  serviceTick(dt, z, x) {
    const F = this.flags, G = this.G, A = this.art(), P = G.player, inside = x < 111 && x > 108.8, R = G.level.ride;
    if (!F.in) { if (inside) { F.in = 1; F.inT = 0; this.swing('car', 0, .9); const t = this.told.t_heat ? .6 : 0; this.obj('', null); this.later(t + .8, () => { this.talk('t_gun', 't_back', 't_leave', 't_leave2', 't_leave3'); this.later(5.6, () => { F.desk = 1; this.obj('Give up the gun', [110, 0, -4.9], 1.7); }); }); } else if (this.st > 15 && x < 113.6) this.once('t_heat'); return; }
    if (F.desk === 1 && this.use(dt, [110, 0, -5.2], 1.6, 'Hold E to hand over the gun', 1.1)) { F.desk = 2; G.weapons.setArmed(false); G.emp.have = false; this.emit('give', { pos: [110, 1.3, -5.7] }); A.ticket.visible = A.sandwich.visible = true; this.later(1.2, () => this.obj('Sit down', this.L.objectives.seat.p, 1.1)); }
    if (F.desk === 2 && !this.seat && !this.busy && this.use(dt, [110, 0, -3.2], 1.2, 'Hold E to sit', .4)) { F.desk = 3; this.obj('', null); this.sit(CARSEAT); F.rT = 0; this.emit('bell', { pos: this.L.speakers.car }); this.emit('ride', { on: true }); this.later(9, () => this.talk('t_mouse', 1.2, 't_cheese')); }
    if (F.rT !== undefined) { F.rT += dt; const v = F.way ? F.rT < 37 ? 12 : Math.max(0, 12 - (F.rT - 37) * 1.5) : Math.min(13, F.rT * 1.1); R.speed = v; if (!F.way) P.addTrauma?.(dt * .02);
      if (F.rT > 26 && !F.way && !this.cutting) this.cut(() => { F.way = 1; F.rT = 0; R.set('valley', 0); R.speed = 12; this.air({ tod: 1, fall: 0, snap: true }); this.later(.1, () => this.air({ tod: 2, rate: .034 })); A.carsnow.visible = A.frost.visible = A.sandwich.visible = false; this.later(7, () => this.once('t_hedge')); this.later(22, () => this.once('t_people')); this.later(38, () => this.once('t_all')); }, 1.6, 2.4);
      if (F.way && F.rT > 43.5 && !F.out) { F.out = 1; this.emit('ride', { on: false }); this.to(1); } }
  }
  air(o) { Object.assign(this.G.snow, o); }
  // ---- 1: welcome
  welcome(G) {
    this.obj('', null); const K = G.folk; this.later(.8, () => { const t = this.talk('v_hello', 'k_day', 'v_walk'); K.pose('vane', 'host'); this.later(t - 3, () => { this.follow('Walk with Mr. Vane', [-18.9, 0, -47.8]); K.lead('vane', WALK, { wait: 3.8, yaw: 60, on: n => this.step(n), end: () => this.cake() }); this.flags.walk = 1; }); });
  }
  step(n) { const F = this.flags; if (n === 1) this.say3('v_hotel', 'v_only', 'v_forty'); if (n === 4) this.say3('v_war', 'v_keep', 'v_keep2'); if (n === 6) this.say3('k_for', 1.5, 'k_roof'); }
  say3(...k) { const w = Math.max(0, (this.until || 0) - this.G.time.t); this.later(w, () => this.talk(...k)); }
  cake() { const w = Math.max(.1, (this.until || 0) - this.G.time.t); this.later(w, () => { this.flags.cake = 1; this.G.folk.pose('vane', 'host'); this.talk('v_cake'); this.obj('Look at the cake', this.L.objectives.cake.p, 1.9); }); }
  // four things that are not right. Nobody asks you to find them
  odd(dt) {
    const O = this.L.objectives, G = this.G, P = G.player, F = this.flags, see = (p, h, r, c) => { const x = p[0] - P.pos.x, z = p[2] - P.pos.z, d = hyp(x, z); return d < r && -Math.sin(P.yaw) * x - Math.cos(P.yaw) * z > d * c && Math.abs(P.pitch - Math.atan2(h - 1.64, d)) < .5; }; if (this.busy || this.talking) return;
    for (const [k, p, h, r, c] of [['clock', [0, 0, -69], 9.5, 21, .93], ['pegs', [27.6, 0, -33.6], 1.3, 5, .6], ['crib', [-27, 0, -40], 1.1, 5, .75], ['gate', [-3.05, 0, 23], 1.15, 3.2, .8]]) if (!this.saw[k] && see(p, h, r, c)) { F[k] = (F[k] || 0) + dt; if (F[k] > (k === 'clock' ? .9 : .5)) { this.saw[k] = 1; this.talk('w_' + k); if (Object.keys(this.saw).length === 4) this.later(8.5, () => this.once('w_all')); return; } }
    if (this.saw.gate && !this.told.w_out && this.stage < 3) { const v = G.folk.cast.vane; if (v?.here && !v.lead && hyp(v.x - P.pos.x, v.z - P.pos.z) < 3) return void this.talk('w_out', 'w_out2', 'w_out3', 'w_out4'); }
    if (!this.told.w_bird && F.free > 8 && G.alive?.small?.birds.some(b => b.f.tame && b.st === 'sit' && hyp(b.x - P.pos.x, b.z - P.pos.z) < 1.1)) { F.bird = (F.bird || 0) + dt; if (F.bird > .7) return void this.talk('w_bird'); }
    // they speak if you come close
    for (const [k, who] of [['p_1', 'WOMAN'], ['p_3', 'MAN'], ['p_4', 'CHILD']]) if (!this.told[k] && F.free > 6) { const a = G.folk.voiceNear(who, 2.2); if (a && a.sp < 1.6) { this.one = a; this.talk(k); return; } } const g = G.folk.cast.gordon; if (!this.told.p_2 && g?.here && hyp(g.x - P.pos.x, g.z - P.pos.z) < 2.8) return void this.talk('p_2');
    if (!this.told.m_1 || !this.told.m_2) for (const a of PLAIN) if (hyp(a.x - P.pos.x, a.z - P.pos.z) < 2.6 && F.plain !== a) { F.plain = a; this.aside = [a.x, 1.6, a.z]; return void this.talk(this.told.m_1 ? 'm_2' : 'm_1'); }
  }
  welcomeTick(dt, z, x) {
    const F = this.flags, G = this.G; if (F.cake === 1 && this.near(this.L.objectives.cake.p, 2.3) && !this.busy) { F.cake = 2; F.free = 0; this.obj('', null); this.later(2.2, () => { const t = this.talk('v_look'); this.later(t, () => { this.obj('Look around', null); G.folk.walk('vane', [[-13.6, -43.4], [-5.4, -39.6], [3.4, -40.2, 20]], 1.1, 'ease'); }); }); }
    if (F.cake !== 2) return; F.free += dt; if (F.free > 5) this.odd(dt); if (F.free > 50 && !F.rest) { F.rest = 1; this.obj('Look around. Sit on a bench when you are ready', null); } this.air({ tod: 3 + Math.min(.9, F.free / 200), rate: .02 });
    if (F.free > 20) for (const [bx, bz, y] of BENCHES) { if (hyp(bx - x, bz - z) > 1.7 || (G.folk.crowd || []).some(a => a.on && hyp(a.x - bx, a.z - bz) < .8)) continue; if (this.use(dt, [bx, 0, bz], 1.7, 'Hold E to sit until evening', .7)) { F.cake = 3; const s = Math.sin(y), c = Math.cos(y), k = ((x - bx) * s + (z - bz) * c) > 0 ? 1 : -1; this.sit({ x: bx, z: bz, yaw: y / T + (k > 0 ? 180 : 0), up: [bx + s * k * .9, bz + c * k * .9] }); this.obj('', null); this.air({ tod: 4.2, rate: .3 }); this.later(4.6, () => this.to(2)); } }
  }
  // ---- 2: six o'clock
  six(G) { this.obj('', null); this.later(1, () => { const t = this.talk('s_band'); this.obj('Listen to the band', this.L.objectives.band.p, 4); this.later(t + 7, () => this.talk('s_dance', 1.4, 's_catch')); this.later(t + 34, () => { this.follow('Go up the hill with Mr. Vane', [30, 0, -63]); G.folk.light(true); this.talk('s_way'); this.flags.up = 1; this.later(3, () => G.folk.lead('vane', [[7.6, -40.6], [13.2, -42.4], [21.8, -43.8], [23.2, -52], [23.6, -61], [27, -63], [36.4, -63]], { wait: 4.2 })); }); }); }
  sixTick(dt, z, x) {
    const F = this.flags, G = this.G, m = G.folk.cast.maren, P = G.player.pos; if (x < 50) { if (m?.here && hyp(m.x - P.x, m.z - P.z) < 5 && !this.busy) this.once('s_shawl'); if (F.up && x > 29.5 && z < -61 && !F.over) { F.over = 1; this.cut(() => { G.folk.scene('lane'); this.put([61.2, 0, .8], 0); this.emit('music', { on: true, far: true }); this.air({ tod: 5, rate: .02 }); this.flags.lane = 1; this.follow('Follow the lantern', [62.4, 0, -26]); this.later(1.4, () => G.folk.lead('vane', [[61, -12], [60.8, -21], [62.7, -26.2]], { wait: 4.6, yaw: -90, end: () => { G.folk.pose('vane', 'ease'); this.obj('Open the gate', [64.6, 0, -27.5], 1.5); this.flags.gt = 1; } })); }, 1, 1); } return; }
    if (F.gt === 1 && this.use(dt, [64.6, 0, -27.5], 1.7, 'Hold E to open the gate', .5)) { F.gt = 2; this.swing('squeak', 1, .8); this.emit('squeak', { pos: [64.6, .9, -27.5] }); const t = this.talk(1.6, 's_squeak', 1, 's_this', 1.2, 's_lunch'); this.later(t, () => { this.obj('Go inside', this.L.objectives.front.p, 1.2); F.gt = 3; }); }
    if (F.gt >= 3 && F.gt < 4 && this.use(dt, this.L.objectives.front.p, 1.5, 'Hold E to open the door', .4)) { F.gt = 4; this.swing('front', 1, 1.3); this.obj('Go inside', [70, 0, -27.4], 1); } if (F.gt === 4 && x > 69) this.carry(3);
  }
  // ---- 3: ask me anything
  fire(G) { this.swing('front', 0, .9); if (this.asked.length) { this.sit(CHAIR, true); return void this.later(1, () => this.list()); } this.later(1, () => this.obj('Go in to the fire', [72.6, 0, -30.9], 1.6)); }
  fireTick(dt, z, x) {
    const F = this.flags; if (this.seat || F.done) return; if (!F.ck && z < -29.1 && x < 74.3) { F.ck = 1; const t = this.talk(1.2, 'f_clock', 1.4, 'f_even', .8, 'f_quiet'); this.obj('', null); this.later(t, () => { F.ck = 2; this.obj('Sit by the fire', this.L.objectives.chair.p, 1.3); }); }
    if (F.ck === 2 && this.use(dt, this.L.objectives.chair.p, 1.5, 'Hold E to sit', .5)) { F.ck = 3; this.obj('', null); this.sit(CHAIR); const t = this.talk(1.6, 'f_want', 'f_ask', .8, 'f_time'); this.later(t + .4, () => this.list()); }
  }
  // three at a time, and when you have had four answers you may stop
  list() {
    const L = []; for (const r of ROOT) { let k = r; while (k && this.asked.includes(k)) k = Q[k][2]; if (k) L.push(k); } const last = this.asked.at(-1), deep = L.findIndex(k => !ROOT.includes(k) && Q[last]?.[2] === k); if (deep > 0) L.unshift(...L.splice(deep, 1)); if (!L.length) return this.enough(); this.obj('Ask anything', null);
    const show = L.slice(0, 3).map(k => ({ k, text: LINES[Q[k][0]][1] })); if (last) show.unshift({ k: last, text: LINES[Q[last][0]][1], used: true }); if (this.asked.length > 3) show.push({ k: 'end', text: 'Say nothing', soft: true });
    this.ask.open(show, k => { if (k === 'end') return this.enough(); this.asked.push(k); const n = this.asked.length; this.air({ tod: 5 + n / NQ, rate: .03 }); this.G.power.to.fire = 1 - .45 * n / NQ; const [q, a] = Q[k], t = this.talk(q, .7, ...a); this.later(t + .5, () => this.list()); });
  }
  enough() { this.flags.done = 1; this.obj('', null); this.later(1.6, () => this.carry(4)); }
  // ---- 4: its turn
  offer(G) {
    this.sit(CHAIR, true); let t = this.talk(.6, 'u_turn', 'u_fair', 1, 'u_fault', .6, 'u_foun', .8, 'u_good', .5, 'u_boy', 1.4, 'u_count', 1.2, 'u_yours');
    this.later(t + 1, () => this.ask.open([{ k: 'u_think', text: LINES.u_think[1] }], () => { t = this.talk('u_think', 1.2, 'u_house', .8, 'u_send', 2, 'u_eleven'); this.later(t + 1.5, () => this.ask.open([{ k: 'u_leave', text: 'What are you leaving out?' }], () => { t = this.talk('u_leave', 1.4, 'u_three', .6, 'u_child', .8, 'u_alone', .8, 'u_told', 1.2, 'u_know', 1.2, 'u_third'); this.later(t - 1.0, () => this.emit('knock', { pos: [80, 1.3, -26.9] })); this.later(t + .6, () => { this.talk('u_later', 'u_course'); this.later(2, () => { this.stand(); this.flags.up = 1; this.obj('See who is at the back door', this.L.objectives.back?.p || [79.3, 0, -26.9], 1.2); this.emit('knock', { pos: [80, 1.3, -26.9] }); }); }); })); }));
  }
  offerTick(dt) { if (this.flags.up && this.use(dt, [79.4, 0, -26.9], 1.4, 'Hold E to open the door', .4)) { this.flags.up = 0; this.carry(5); this.swing('back', 1, 1.2); } }
  // ---- 5: Ward Two
  ward(G) { if (this.jump || this.tries) this.setDoor('back', 1); this.obj('Go out to the yard', this.L.objectives.yard.p, 1.8); }
  wardTick(dt, z, x) {
    const F = this.flags; if (!F.a && x > 85) { F.a = 1; this.talk('g_boy'); } if (F.a === 1 && this.use(dt, [89.7, 0, -28.2], 1.6, 'Hold E to sit with her', .4)) { F.a = 2; this.obj('', null); this.sit(BENCH); const t = this.talk(1.4, 'g_chin', 'g_nine', 'g_good', 1.6, 'g_told', 1.2, 'g_ought', .8, 'g_ward', .8, 'g_brown', 1, 'g_knew', .5, 'g_knew2', 1.4, 'g_wrong', .8, 'g_cost', 2, 'g_rest', 1.4, 'g_girl'); this.later(t + 2.5, () => this.to(6)); }
  }
  // ---- 6: the bandstand
  stand8(G) { this.later(1.4, () => this.obj('Go up to the microphone', this.L.objectives.mic.p, 1.4)); }
  standTick(dt, z, x) {
    const F = this.flags, G = this.G, P = G.player; if (!F.m && hyp(x, z + 44.7) < 6) { F.m = 1; this.once('b_mic'); } if (F.m === 1 && this.use(dt, this.L.objectives.mic.p, 1.4, 'Hold E to step up to it', .5)) { F.m = 2; this.obj('', null); this.stuck = P.frozen = true; P.yaw = Math.PI; P.pitch = 0; P.pos.set(0, .83, -45.75); this.emit('mic', { on: true, pos: [0, 2.2, -45.3] }); this.later(1.4, () => this.ask.open([{ k: 'tell', text: 'Tell them' }, { k: 'leave', text: 'Leave them their Thursday' }], k => this.choose(k === 'tell'))); }
    if (F.go && z > -19 && !F.to) { F.to = 1; this.to(7); }
  }
  choose(tell) {
    this.tell = tell; const G = this.G; let t; const free = () => { this.stuck = false; this.G.player.frozen = false; this.emit('mic', { on: false }); }, on = w => this.later(w, () => { this.flags.go = 1; this.obj('Go back to the streetcar', [0, 0, -17], 3); });
    if (tell) { t = this.talk('b_name', .6, 'b_tell', .8, 'b_go'); this.later(t, () => { G.folk.scene('told'); G.alive?.small?.shake({ x: 0, z: -32 }, 30); free(); const u = this.talk(3, 'b_bread', .4, 'b_yes', 2.4, 'b_one', 1.4, 'b_right', 1.6, 'b_hon'); on(u); }); }
    else { t = this.talk('b_not'); this.later(t, () => { G.folk.scene('left'); free(); const u = this.talk(1.4, 'b_not2', 1.6, 'b_other', .8, 'b_no', 1.4, 'b_not3', 1.6, 'b_kept'); on(u); }); }
  }
  // ---- 7: the cloakroom
  cloak(G) { this.mouth = 'stop'; this.later(1, () => this.obj('Hand in your ticket', this.L.objectives.ticket.p, 1.6)); }
  cloakTick(dt, z, x) {
    const F = this.flags, G = this.G; if (!F.t && this.use(dt, this.L.objectives.ticket.p, 1.9, 'Hold E to hand in the ticket', .6)) { F.t = 1; this.obj('', null); this.aside = [8.6, 1.5, 32.4]; this.emit('ticket', { pos: [8.6, 1.2, 32.2] }); const t = this.talk(.5, 'c_tick', 1, 'c_coat', 1, 'c_scarf'); this.later(3, () => { G.weapons.setArmed(true); G.emp.have = true; G.emp.count = Math.max(2, G.emp.count); }); this.later(t + .5, () => { this.obj('The people at the stop', [0, 0, 30], 3); F.t = 2; }); }
    if (F.t === 2 && this.near([0, 0, 30], 3.6)) { F.t = 3; this.obj('', null); const t = this.talk('c_joss', .5, 'c_maren', .8, 'c_slow', .4, 'c_over', 1.2, 'c_vane'); this.later(t, () => { F.t = 4; this.obj('Get on', [0, 0, 32.6], 1.6); }); }
    if (F.t === 4 && this.use(dt, [0, 0, 33], 2, 'Hold E to get on', .6)) { F.t = 5; this.emit('bell', { pos: [0, 2, 34] }); this.to(8); }
  }
  // ---- 8: the pass
  pass(G) {
    const n = this.pts[0] + this.pts[1]; this.shape = o => ({ ...o, asleep: (o.squad === 's0' || o.squad === 's2') && !this.pts[0] }); if (n < 2) { this.spawn('s2'); if (!n) this.spawn('s0'); if (!n) { this.obj('', null); const t = this.talk(1, 'x_brake', 'x_point'); this.later(t - 1, () => this.obj('Clear the points', [0, 0, 137], 3)); } else this.goal(); } else { if (this.told.x_key) this.spawn('s6'); this.goal(); }
    this.emit('train', { stop: true, pos: [0, 1.5, 92] });
  }
  goal() { const O = this.L.objectives, i = this.pts[0] ? 1 : 0; if (!(this.pts[0] && this.pts[1])) return this.obj(this.pts[0] || this.pts[1] ? 'Clear the other side' : 'Clear the points', O.points[i].p, 1.7); this.obj(this.told.x_key ? 'Turn the key' : 'Get to the signal box', this.told.x_key ? O.lock.p : O.box.p, 1.4); }
  passTick(dt, z, x) {
    const F = this.flags, G = this.G, A = this.art(), O = this.L.objectives, n = this.pts[0] + this.pts[1], old = G.enemies.old; if (F.off) { if (F.back && z < 101) { this.carry(9); } return; }
    if (!n) { if (z > 96.5 && !F.a) { F.a = 1; this.talk('x_paint'); G.events.emit('still', { t: 4.5, step: false }); } if (z > 102 && !F.b) { F.b = 1; old.wake('s0'); this.later(1.6, () => this.once('x_who')); this.later(4, () => { this.spawn('s1'); this.later(5, () => !this.told.x_line && this.say3('x_line')); }); } if (F.b && !F.c && (z > 120 || this.count('s0', 's1') + this.queue.length === 0 && this.st > 12)) { F.c = 1; this.spawn('s3'); this.goal(); this.later(2, () => this.say3(!this.told.x_line && 'x_line', 'x_ask', 'x_told')); } if (z > 126 && !F.d) { F.d = 1; old.wake('s2'); } }
    for (let i = 0; i < 2; i++) if (!this.pts[i]) { const l = A.levers[i]; if (this.use(dt, O.points[i].p, 1.6, 'Hold E to free the points', 2.4)) { this.pts[i] = 1; F.pull = [i, 0]; this.emit('lever', { n: i, pos: [POINTS[i].x, .9, POINTS[i].z] }); if (n === 0) { this.once('x_free', .6); this.spawn('s4'); old.wake('s2'); this.later(5, () => this.say3('x_nine')); } else { this.spawn('s5'); this.later(1, () => this.say3('x_box', 'x_same')); } this.goal(); G.events.emit('mission:checkpoint', {}); } else if (this.near(O.points[i].p, 1.6) && this.useT > 0) l.rotation.z = .5 + Math.sin(this.useT * 34) * .035; }
    if (F.pull) { const p = F.pull; p[1] = Math.min(1, p[1] + dt * 2.6); A.levers[p[0]].rotation.z = .5 - 1.12 * ss(p[1]); if (p[1] === 1) F.pull = null; }
    if (n === 2) {
      if (!F.door && (this.near([5.2, 0, 150.9], 1.9))) { F.door = 1; this.swing('box', 1, 1.8); } if (F.door && !this.told.x_key && this.use(dt, [8.8, 0, 150.1], 1.5, 'Hold E to take the key', .4)) { A.hook.visible = false; this.emit('key', { pos: [9.4, 1.6, 150] }); this.once('x_key'); this.goal(); this.spawn('s6'); }
      if (this.told.x_key && this.use(dt, O.lock.p, 1.4, 'Hold E to turn the key', 1.6)) { F.off = 1; this.queue.length = 0; this.obj('', null); this.emit('lock', { pos: [9.1, 1.2, 149.4] }); old.stop(); const t = this.talk(1.8, 'x_turn', 2.4, 'x_quiet', 1.4, 'x_built'); this.later(t - 3, () => { F.back = 1; this.obj('Go back to the train', [3.4, 0, 88], 3); }); }
    }
  }
  // ---- 9: the coat
  coat(G) { this.pts = [1, 1]; this.told.x_key = 1; this.art().hook.visible = false; this.art().levers.forEach(l => { l.rotation.z = -.62; }); G.weapons.setArmed(true); this.obj('Say goodbye', [3.9, 0, 75.4], 2); }
  coatTick(dt, z, x) {
    const F = this.flags, G = this.G; if (!F.a && this.near([3.9, 0, 75.4], 3.2)) { F.a = 1; this.obj('', null); const t = this.talk('z_look', .4, 'z_kade', .5, 'z_mom'); this.later(t + 1.4, () => this.cut(() => { G.folk.scene('aboard'); for (const e of G.enemies.list) if (e.alive && Math.abs(e.pos.x) < 2.3) e.pos.x = e.pos.x < 0 ? -3.1 : 3.1; this.put([4.6, .32, 74.2], 150); F.go = 1; F.v = 0; for (const b of this.L.boxes) if (b.kind === 'traincar') G.physics.remove(b); G.physics.build(); this.emit('train', { go: true, pos: [0, 1.5, 92] }); }, 1.2, 1.2)); }
    if (F.go) { F.v = Math.min(11, F.v + dt * .9); this.train(this.gone + F.v * dt); if (this.gone > 36 && G.power.to.train) G.power.set('train', false); if (this.gone > 60 && !F.n) { F.n = 1; this.obj('Go north', [-1.4, 0, 64], 2); } }
    if (F.n && z < 73 && !F.z) { F.z = 1; const t = this.talk('z_post', .8, 'z_stop', .8, 'z_see'); this.later(t + 1.4, () => { F.end = 1; }); } if (F.end === 1) { F.end = 2; this.end(G); }
  }
  end(G) {
    G.axiom.save(); this.done = true; const seen = Object.keys(this.saw).length; try { const s = JSON.parse(localStorage[KEY] || '{}'); s.garden = { asked: this.asked, noticed: seen, told: !!this.tell, key: true }; localStorage[KEY] = JSON.stringify(s); } catch { } const S = G.story;
    S.run('closing eight', [[.2, () => S.shot('black')], [2, () => S.say(this.tell ? 'z_told' : 'z_left')], [9.6, () => S.say('z_both')], [13, () => { S.shot('title'); S.show('<h1>MERCER</h1><span>Chapter 8: The Garden</span>', 'title'); }]], 20, () => { G.enemies.clear(); this.done = false; this.finish(); });
  }
  tick(dt, z, s, x) { [this.serviceTick, this.welcomeTick, this.sixTick, this.fireTick, this.offerTick, this.wardTick, this.standTick, this.cloakTick, this.passTick, this.coatTick][s].call(this, dt, z, x, this.G); }
}
