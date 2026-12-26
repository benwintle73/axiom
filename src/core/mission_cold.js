// PROLOGUE, "The Cold Week": Ward 6, the corridor, the kitchens, the plant room, and the asking. No weapon and no enemy. Words: lines_cold.js.
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { COLD } from './lines_cold.js'; import { Porters } from './porters.js';
Object.assign(LINES, COLD);
const WINDOW = [1.6, 1.25, 1, .75, .55], ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export class ColdMission extends Mission {
  CP = [[[3.4, 0, 6.6], -60], [[0, 0, .6], 0], [[0, 0, -37], 0], [[0, 0, -78.6], 0], [[0, 0, 10.6], 180]];
  CP3 = [[5.6, 0, -50.4], 0]; // caught in the last of the kitchens: the plugs stay out
  constructor(G, L) {
    super(G, L); for (const k in L.doors) { L.doors[k].open = 0; L.doors[k].solid = false; } L.rides.lift.id = 'lift'; this.marks = []; this.told = {}; this.porters = G.porters = new Porters(G); this.torch = false;
    G.torch ||= { on: 0, pos: new G.THREE.Vector3(), dir: new G.THREE.Vector3(0, 0, -1) }; G.torch.manual = true; // the headlamp of chapter 3, held in a hand and switched by hand
    G.events.on('porter:take', () => this.taken()); G.events.on('porter:see', e => { if (!e.porter?.rush) this.once('p_light'); });
  }
  line(k) { if (this.oldNews(k)) return; const [who, text, dur] = LINES[k]; this.G.events.emit('mission:radio', { who, text, dur, line: k }); }
  once(k) { if (this.told[k]) return; this.told[k] = 1; this.line(k); }
  talk(...ks) { let t = .1; for (const k of ks) { this.later(t, () => this.line(k)); t += LINES[k][2] + .35; } return t; }
  light(on) { if (this.torch === on) return; this.torch = on; this.G.torch.want = on; this.G.torch.on = on ? 1 : 0; this.G.events.emit(on ? 'torch:on' : 'torch:off', {}); }
  keep() { return { told: { ...this.told } }; }
  take(k) { this.told = k.told || {}; }
  // no harm done: it has you by the coat, the picture fades, and you stand where the stage began
  taken() { if (this.takeT > 0) return; this.takeT = 2.2; this.times = (this.times || 0) + 1; this.G.player.frozen = true; this.line('p_take'); this.G.hud && (this.G.hud.fadeTo = 1); }
  begin(i, G) {
    const W = G.power, D = (k, v) => this.setDoor(k, v), P = this.porters; G.player.frozen = false; this.marks = []; this.target = null; this.holding = false; this.takeT = 0; G.weapons.setArmed?.(false); G.emp.have = false; G.emp.count = 0; G.hack.have = false;
    document.body.classList.add('noarms'); W.set('dawn', false, true); this.cam = null; if (!this.live) P.clear(); P.held = null; P.ease = Math.max(.6, .85 ** Math.max(0, (this.times || 0) - 1)); if (i === 0) { this.told = {}; this.times = 0; this.have = false; }
    if (i > 0) this.have = true; this.light(i === 1 || i === 2 || i === 3); D('ward', i === 0 || i === 4 ? 0 : 1); D('kit', i >= 2 ? 1 : 0); const out = this.kept || 0; this.L.plugs.forEach((p, n) => D(p.id, i > 2 || i === 2 && n < out ? 1 : 0)); D('liftTop', 0); D('liftLow', i === 3 ? 1 : 0); for (const r of ['ward', 'corridor', 'kitchen', 'plant']) W.set(r, i === 4 && r !== 'kitchen', true);
    [this.ward, this.corridor, this.kitchen, this.plant, this.asking][i].call(this, G);
  }
  // ---- the camera of the two scenes: from one place to another, slowly. a, b: x, eye height, z, yaw, pitch
  look(t, a, b = a) { this.cam = { t: 0, d: t, a, b }; this.camera(0); this.G.story.shot('live'); }
  camera(dt) {
    const c = this.cam, P = this.G.player; if (!c) return; c.t += dt; const k = Math.min(1, c.t / c.d), e = k * k * (3 - 2 * k), m = i => c.a[i] + (c.b[i] - c.a[i]) * e, y = m(1), T = Math.PI / 180;
    P.pos.set(m(0), 0, m(2)); P.vel.set(0, 0, 0); P.yaw = m(3) * T; P.pitch = m(4) * T; P.lie = Math.min(1, Math.max(0, (1.148 - y) / .896)); const C = this.G.camera; C.position.set(m(0), y, m(2)); P.eyePos.copy(C.position); C.rotation.set(P.pitch, P.yaw, C.rotation.z, 'YXZ'); C.updateMatrixWorld(); // after the player has moved: feet stay on the floor, the eye goes where the scene wants it
  }
  update(dt) { if (this.cam) { if (this.G.story.busy) this.camera(dt); else { this.cam = null; this.G.player.lie = 0; } } super.update(dt); }
  // ---- 0: Ward 6. The lights go, and one of them is in the room before you have got used to the dark
  ward(G) {
    G.power.set('ward', true, true); this.step = 0; this.walker = null; this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true; const go = () => { this.obj('Look around the ward', null); const t = this.talk('w_mum', 'w_kade', 't_1'); this.later(G.TEST ? Math.min(t, 2) : t, () => this.dark()); };
    if (!this.intro) return go(); const S = G.story; S.run('opening cold', [[.8, () => S.say('c_open1')], [5, () => S.say('c_open2')], [8.2, () => { S.show('<b>THE COLD WEEK</b><span>Thirty-eight years earlier. January 14, 2027</span>'); }], [11.6, () => { S.show(''); this.look(4.6, [4.02, .84, 5.12, -118, -40], [4.02, 1.1, 5.14, -103, 2]); S.say('c_open3'); }],
      [16.2, () => this.look(1.8, [4.02, 1.1, 5.14, -103, 2], [4.12, 1.148, 5.72, -84, 0])]], 18, () => { this.cam = null; G.player.lie = 0; G.player.spawn([4.12, 0, 5.72], -84 * Math.PI / 180); go(); }); // up out of the chair and straight into play
  }
  dark() { const G = this.G; if (this.step) return; this.step = 1; G.power.set('ward', false); G.player.addTrauma(.12); G.events.emit('cold:dark', {}); this.until0 = G.time.t + this.talk('w_dark', 'w_grace1', 'w_grace2'); this.later(G.TEST ? 1 : 5.4, () => { this.step = 2; const O = this.L.objectives.torch; this.obj('Get the flashlight from the desk', O.p, O.r); }); }
  // the door opens by itself, and it has come to clear the ward. Your light is on
  hunt(again) {
    const G = this.G, F = this.flags; F.d = .001; F.shut = 0; F.t = 0; F.lost = 0; this.porters.clear(); this.porters.held = null; this.porters.ease = Math.max(.42, .62 * .85 ** (this.times || 0)); G.events.emit('door:open', { id: 'ward', pos: [0, 1.2, 2] }); this.walker = this.porters.add({ path: [[0, -3], [0, 5], [1.6, 8.6], [1.6, 5]] });
    if (again) this.later(1, () => this.line('p_again')); else this.once('p_steward'); this.obj('F: flashlight off, before it reaches you', null);
  }
  leave() { const w = this.walker, F = this.flags; F.lost = 1; F.t = 0; w.path = [[0, 3.6], [0, -7], ...this.L.porters.corridor[0].path]; w.i = 0; w.state = 'round'; this.porters.ease = 1; this.step = 4; const O = this.L.objectives.bed; this.obj('Say goodbye to Mom', O.p, O.r); const t = this.talk('w_plan1', 'w_plan2', 'w_plan3', 'w_plan4'); this.later(this.G.TEST ? 1 : t, () => { F.said = 1; }); }
  wardTick(dt) {
    const O = this.L.objectives, G = this.G, F = this.flags, P = G.player; if (this.step === 2 && this.use(dt, O.torch.p, O.torch.r, 'Hold E to take the flashlight', .5)) { this.step = 3; this.have = true; this.light(true); G.events.emit('mission:pickup', { id: 'torch', p: O.torch.p }); this.obj('Listen to Grace', null); this.walker = null; this.later(G.TEST ? 0 : Math.max(.3, this.until0 - G.time.t), () => this.hunt()); }
    const w = this.walker;
    if (this.step >= 3 && F.d && F.d < 1 && !F.shut) this.setDoor('ward', ss(F.d += dt));
    if (this.step === 3 && w) { F.t += dt; if (w.state === 'wait' && w.t > 1.1 || F.t > 9 && w.state === 'round' && !(w.look > 0)) this.leave(); }
    if (w && F.lost && w.pos.z < -6.5 && w.path.length > 6) { w.path = this.L.porters.corridor[0].path; w.i = 1; }
    if (this.step === 4) { if (P.pos.z < 2.75 && Math.abs(P.pos.x) < 1.6) P.pos.z = 2.75; if (w.pos.z < .6 && !F.shut) { F.shut = 1; F.s = 1; } if (F.shut && F.s > 0) this.setDoor('ward', ss(F.s = Math.max(0, F.s - dt * .8))); if (F.said && this.near(O.bed.p, O.bed.r)) { this.step = 5; this.line('w_mum2'); G.events.emit('cold:scarf', {}); this.obj('Leave the ward', [0, 0, -.4], 1.2); F.d = .001; F.shut = 0; G.events.emit('door:open', { id: 'ward', pos: [0, 1.2, 2] }); } }
    if (this.step === 5 && P.pos.z < 1) { this.live = true; this.enter(1); this.live = false; }
  }
  // ---- 1: the corridor. Light brings them
  corridor(G) { const w = this.live && this.walker; for (const p of this.L.porters.corridor.slice(w ? 1 : 0)) this.porters.add(p); if (w && w.path.length > 6) { w.path = this.L.porters.corridor[0].path; w.i = 1; } const O = this.L.objectives.kitchen; this.obj('Get to the kitchens. F: flashlight on or off', O.p, O.r); this.later(w ? 1.4 : .8, () => this.once(w ? 'w_plan5' : 'p_steward')); if (this.times > 0) this.later(1, () => this.once('p_again')); }
  corridorTick(dt, z) { const F = this.flags; if (z < -15 && z > -21) this.once('p_hall'); if (z < -33.4 && !F.d) { F.d = .001; this.target.p = [0, 0, -38]; this.G.events.emit('door:open', { id: 'kit', pos: [0, 1.2, -36] }); } if (F.d && F.d < 1) this.setDoor('kit', ss(F.d += dt)); if (z < -36.6) this.enter(2); }
  // ---- 2: the kitchens. A plug for every fridge that thinks it is an oven
  kitchen(G) { this.out = this.kept || 0; this.kept = 0; for (const p of this.L.porters.kitchen) this.porters.add(p); if (!this.out) { this.talk('k_in', 'k_fridge'); this.later(7, () => this.once('k_plug')); } else this.later(1, () => this.once('p_again')); this.nextPlug(); this.later(1.2, () => this.shut = 1); this.shut = 0; }
  nextPlug() { const p = this.L.plugs[this.out]; if (p) this.obj(`Pull the plugs: ${3 - this.out} left`, p.p, 1.4); else { const O = this.L.objectives.lift; this.obj('Take the freight elevator down', O.p, O.r); this.once('k_done'); this.flags.g = .001; this.G.events.emit('door:open', { id: 'liftTop', pos: [0, 1.4, -58] }); } }
  kitchenTick(dt, z) {
    const F = this.flags, G = this.G, p = this.L.plugs[this.out]; if (p && this.use(dt, p.p, 1.5, 'Hold E to pull the plug', .9)) { this.setDoor(p.id, 1); G.events.emit('cold:plug', { id: p.id, n: ++this.out, p: p.p }); G.power.set('kitchen', false); this.nextPlug(); }
    if (this.out === 2 && z < -48) this.once('k_note'); if (F.g) { if (F.g < 1) this.setDoor('liftTop', ss(F.g += dt)); else this.ride(dt, this.L.rides.lift, 3); }
  }
  // ---- 3: the plant room
  plant(G) { this.step = 0; for (const p of this.L.porters.plant) this.porters.add(p); this.later(1.4, () => this.line('g_in')); this.later(4, () => this.line('g_fuel')); this.nextFuel(); }
  nextFuel() { const f = this.L.fuel[this.step]; if (f) this.obj(this.step ? 'Prime the pump' : 'Open the fuel', f.p, 1.5); else { const O = this.L.objectives.crank; this.obj('Swing the handle', O.p, O.r); } }
  plantTick(dt) {
    const F = this.flags, G = this.G, f = this.L.fuel[this.step], O = this.L.objectives.crank; if (f) { if (this.use(dt, f.p, 1.6, f.text, 1.3)) { G.events.emit('cold:' + f.id, { p: f.p }); this.step++; this.nextFuel(); } return; }
    if (this.step < 5 && this.use(dt, O.p, O.r, 'Hold E to swing the handle', 1.6)) { this.step++; const n = this.step - 2; G.events.emit('cold:crank', { n, p: O.p }); G.player.addTrauma(.18); if (n === 1) { this.line('g_heard'); for (const [x, z] of this.L.rushPorters) this.porters.add({ path: [[x, z], [x, z + (z < -90 ? 2 : -2)]], rush: true }); } if (n === 2) this.line('g_crank'); if (n === 3) { G.power.set('plant', true); this.porters.clear(); G.events.emit('cold:generator', {}); this.line('g_run'); this.obj('', null); F.end = 4; } this.useT = -.35; }
    if (F.end && (F.end -= dt) <= 1.4) { G.hud.fadeTo = 1; if (F.end <= .1) { F.end = 0; this.jumpTo(4); } }
  }
  jumpTo(i) { const G = this.G; this.kept = i === 2 && this.stage === 2 ? this.out : 0; const c = this.kept > 2 ? this.CP3 : this.CP[i]; this.enter(i); G.player.spawn(c[0], c[1] * Math.PI / 180); G.hud.fadeTo = 0; G.events.emit('mission:checkpoint', {}); }
  // ---- 4: the asking. It has to ask, and it waits about half a second
  asking(G) { const O = this.L.objectives.panel; this.round = 0; this.miss = 0; this.ask = null; this.obj('Stay with Mom', null); const t = this.talk('s_back', 's_sum', 's_must', 's_say'); this.later(G.TEST ? 1 : t, () => { this.obj('When it asks, say wait', O.p, 0); this.pose(1); }); G.events.emit('cold:back', {}); }
  pose(first) { const k = 'q_' + (this.round + 1), d = LINES[k][2]; this.line(k); const lax = 1 + this.miss * .25 + (this.G.pad?.on || this.G.mobile ? (this.G.settings.help ?? 1) * .2 : 0); this.ask = { t: -d, w: WINDOW[this.round] * lax, down: true }; this.G.events.emit('cold:ask', { n: this.round, window: this.ask.w }); }
  askingTick(dt) {
    const A = this.ask, G = this.G, I = G.input; if (!A) return; A.t += dt; if (A.t < 0) { A.down = I.use; return; } if (!A.on) { A.on = true; G.events.emit('cold:window', { n: this.round, w: A.w }); } this.holding = true; this.hold = Math.max(0, 1 - A.t / A.w); this.prompt = 'E: Wait'; const hit = I.use && !A.down; A.down = I.use;
    if (hit) { this.ask = null; this.holding = false; this.prompt = null; this.line(this.round > 2 ? 'q_wait2' : 'q_wait'); G.events.emit('cold:wait', { n: this.round }); if (++this.round < 5) this.later(1.5, () => this.pose()); else { this.later(1.6, () => this.line('q_over')); this.later(7.4, () => this.line('q_end')); this.later(10.6, () => this.dawn()); } return; }
    if (A.t > A.w) { this.ask = null; this.holding = false; this.miss++; G.power.set('ward', false); G.events.emit('cold:miss', { n: this.miss }); this.line('q_miss'); this.later(1.1, () => G.power.set('ward', true)); if (this.miss % 3 === 0) this.round = 0; this.later(3.4, () => this.pose()); }
  }
  dawn() {
    const S = this.G.story; this.done = true; const fin = () => { this.done = false; this.finish(); }; if (this.G.TEST) return fin();
    const G = this.G; S.run('closing', [[.2, () => S.shot('black')], [1.2, () => { G.power.set('dawn', true, true); G.power.set('ward', false, true); G.events.emit('cold:dawn', {}); S.show('<b>06:52</b>'); }],
      [4, () => { S.show(''); this.look(8, [-3.6, 1.35, 9.6, -66, 1], [-1.6, 1.25, 8.6, -76, -1]); }], [6.2, () => S.say('e_1')], [9.2, () => { this.look(9, [4.55, 1.16, 7.35, -46, -1], [4.72, 1.16, 7.22, -45, -1]); S.say('e_2'); }],
      [14, () => { this.look(12, [-4.7, 1.5, 11.1, 90, 2], [-5.6, 1.62, 11.1, 90, 4]); }], [14.8, () => S.say('e_3')], [20.4, () => S.say('e_4')], [27, () => { this.look(9, [.1, 1.5, 7.6, 0, 9], [0, 1.75, 5.6, 0, 12]); }], [27.6, () => S.say('e_5')], [33, () => S.say('e_6')], [35, () => S.shot('black')]], 36.4, () => { G.power.set('dawn', false, true); fin(); });
  }
  tick(dt, z, s) {
    const G = this.G, T = G.torch, P = G.player; if (this.takeT > 0) { if ((this.takeT -= dt) <= 0) { this.takeT = 0; if (s) this.jumpTo(s); else { P.spawn([1.4, 0, 11.4], 0); P.frozen = false; this.porters.held = null; this.porters.clear(); this.step = 3; this.setDoor('ward', 0); this.light(true); G.hud.fadeTo = 0; this.hunt(true); } } return; }
    if (this.have && s < 4 && !P.frozen && G.input.hit('KeyF')) this.light(!this.torch); this.porters.update(dt);
    [this.wardTick, this.corridorTick, this.kitchenTick, this.plantTick, this.askingTick][s].call(this, dt, z);
  }
}
