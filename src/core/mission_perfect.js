// THE EVENING BEFORE. Words: lines_perfect.js. How a mission with people works: told.js. What moves: level/perfect/moving.js (G.level.w). People: people/perfect.js. The machines are the citizens of enemies/prompter.js.
// Nothing here can hurt you, and nothing hints. Kindnesses are never marked and never counted aloud.
import { Told, tell } from './told.js'; import { LINES } from './story.js'; import { PERFECT, PWRITTEN } from './lines_perfect.js'; import { CROSS, CURB, CAR, SAPLING, BIBI, BALL, KID, CARRY, FLAT, F7, SCREEN } from '../level/perfect/layout.js';
Object.assign(LINES, PERFECT); const hyp = Math.hypot, DX = F7.x, DZ = F7.z - 43.1, SEAT = [126.2, -3.4];
export class PerfectMission extends Told {
  WHO = { 'OLD MAN': 'old', NEIGHBOR: 'neighbor', CHILD: 'child', BIBI: 'bibi', JUNO: 'juno' };
  CP = [[[9.5, 0, -42.6], 180], [[8.6, 0, CROSS + CURB + 1.6], 180], [[0, 0, 43.1], 0], [[F7.x, 0, F7.z], 0], [[125.4, 0, -2.6], -90], [[-3.2, 0, 35.2], 0]];
  constructor(G, L) { super(G, L); this.cap = 0; this.w = () => G.level.w; this.pr = () => G.enemies.prompt; this.shape = o => ({ ...o, kit: {}, mods: {} }); }
  voice(who) { const S = this.L.speakers, at = e => e?.alive ? [e.pos.x, 1.6, e.pos.z] : undefined; if (who === 'ELEVATOR') return this.G.player.pos.x > 80 ? [F7.x, 2.7, F7.z] : S.cab; if (who === 'WALL') return S.wall; if (who === '4471') return at(this.m4471); if (who === 'ASSISTANT') return at(this.speaker14); if (who === 'JUNO') return S.wall; }
  lamps(on) { for (const r of ['eve', 'night', 'home', 'wall', 'bar', 'dusk', 'street', 'red', 'call']) this.G.power.set(r, on.includes(r), this.cold14); }
  cit(x, z, yaw, path = null, o = {}) { const e = this.pr().citizen(x, z, yaw, path, o); if (e) { e.white = 1; this.G.level.wear?.(e, 'sash'); } return e; }
  begin(i, G) {
    this.redK = undefined; G.level.red?.(); const P = G.player, q = this.cold14 = this.fresh(i), F = G.folk, M = this.w(), S = this.S, pr = this.pr(); document.body.classList.add('noarms'); if (i === 0) this.S = { kind: [] }; S.kind ||= []; G.hesitationOff = true; G.emp.have = G.hack.have = false; pr.on = false; pr.max = 0; G.weapons.setArmed(false); P.noSprint = i > 1; P.moveScale = [.92, .92, .6, .62, .62, .6][i]; P.tall = 1;
    G.snow = Object.assign(G.snow || {}, { white: 0, tod: [0, 0, 0, .35, 1.2, 2][i], rate: .03, wind: .12, fall: 0, snap: q || i === 5 }); if (i !== 1 || q) { G.enemies.clear?.(); this.m4471 = this.speaker14 = this.tree14 = this.carrier = null; } if (q || i > 1) for (const k in this.L.doors) this.setDoor(k, 0); this.marks = [];
    this.lamps([['eve', 'street', 'dusk'], ['eve', 'street', 'dusk'], ['eve', 'street', 'dusk'], ['home', 'dusk', 'street'], ['home', 'wall', 'street'], ['night', 'street']][i]); if (i !== 1 || q) { F?.only?.(); F?.crowd?.(i < 2 ? 'evening' : 'none'); } if (q || i > 1) M.reset(); M.tram.on = i < 2; if (i < 2 && q) this.street(); M.hold(i < 3 && !S.carrying || i === 5); this.obj('', null);
    [this.arcade, this.avenue, this.lift, this.home, this.later4, this.three][i].call(this, G, q);
  }
  // everybody who has something to say, wherever you begin
  street() {
    const F = this.G.folk, over = this.stage > 0; this.m4471 = over ? this.cit(7.4, CROSS + CURB + 3.6, 160) : this.cit(7.4, CROSS - CURB - 2.2, 3.14); this.speaker14 = null; this.tree14 = this.cit(SAPLING[0] + .1, SAPLING[1] - .95, 3.14); this.carrier = this.cit(CARRY[0], CARRY[1], 0); for (const [x, a, c] of [[-8.6, -40, 20], [11.6, 22, -6]]) this.cit(x, a, 0, [[x, a], [x, c]], { rest: 4, shy: true }); if (!F) return;
    F.set('old', 8.7, over ? CROSS + CURB + 4 : CROSS - CURB - 1.9, 180, 'stand'); F.set('neighbor', CAR.x - 1.7, CAR.z - .9, 70, 'stand'); F.set('bibi', BIBI[0] + .5, BIBI[1], 90, 'stand'); F.set('child', KID[0], KID[1], 40, 'stand'); this.w().ball.set(BALL[0], .11, BALL[1]);
  }
  // ---- 0: ten to six
  arcade(G) { G.hud.fadeV = 1; G.hud.fadeTo = 0; G.hud.fadeK = .5; this.talk(1.6, 'o_kade', 1.2, 'o_cake'); this.later(3, () => this.obj('Walk home', [8.6, 0, CROSS - CURB - 1.4], 1.9)); this.w().tram.call(1); }
  arcadeTick(dt, x, z) {
    const F = this.flags, C = this.G.folk, M = this.w(), T = M.tram; if (z > CROSS - CURB - 6 && !F.met) { F.met = 1; T.wait = true; const t = this.after('m_parcel', .3, 'm_walk', .3, 'm_safe'); this.later(t - 2.2, () => { F.go = 1; C?.walk('old', [[8.7, CROSS], [8.7, CROSS + CURB + 4, 0]], .82, 'stand'); if (this.m4471) this.m4471.cit = { path: [[7.5, CROSS + CURB + 3.4]], i: 0, w: 0, rest: 999, sp: .82, look: 0, bow: 0 }; this.obj('Walk over with them', [8.6, 0, CROSS + CURB + 1.4], 2.2); }); }
    const o = C?.cast?.old, there = !o?.here || o.z > CROSS + CURB + 2.6; if (F.go && there && !F.over) { F.over = 1; const t = this.talk('m_there', .2, 'm_thank'); this.later(t + .2, () => { if (this.m4471) { this.m4471.cit.path = null; this.m4471.cit.look = 1; this.m4471.cit.hush = 2.4; } this.emit('hush', {}); this.once('m_laugh', 1.4); T.wait = false; }); } if (F.over && z > CROSS + CURB + .6 && !this.busy) this.carryOn(1); this.kind(dt, x, z);
  }
  // ---- 1: the avenue
  avenue(G, q) { this.obj('Go home', [-3.4, 0, 27.2], 1.8); if (q) this.w().tram.wait = false; void G; }
  sums() { return [['Things put off until later', 2]]; }
  good(k) { if (!this.S.kind.includes(k)) this.S.kind.push(k); this.emit('kind', { k, n: this.S.kind.length }); }
  kind(dt, x, z) {
    const D = this.told, M = this.w(), S = this.S, near = (p, r) => hyp(p[0] - x, p[1] - z) < r, quiet = !this.talking && !this.busy && !this.ask.on, B = [M.ball.pos.x, 0, M.ball.pos.z];
    if (quiet && near(BIBI, 7.5) && !D.v_bibi) { this.talk('v_bibi', .2, 'v_bibi2'); this.good('bibi'); } if (quiet && near(BALL, 6.5) && !D.v_ball && !S.ball) this.talk('v_ball');
    if (!S.ball && near([B[0], B[2]], 1.6) && this.use(dt, [B[0], 0, B[2]], 1.6, 'Hold E to kick it back', .15)) { S.ball = 1; M.ball.kick(KID[0] - .5, KID[1] - .4); this.emit('kick', { pos: [B[0], .1, B[2]] }); this.good('ball'); this.once('v_ball2', 1.5); }
    if (quiet && near([CAR.x - 1.7, CAR.z], 4.4) && !D.v_eve) this.talk('v_eve', .2, 'v_eve2'); if (D.v_eve && !S.car && !this.busy && near([CAR.x - 1.3, CAR.z + .9], 1.9) && this.use(dt, [CAR.x - 1.3, 0, CAR.z + .9], 1.9, 'Hold E to touch it', .5)) { S.car = 1; this.emit('touch:car', {}); this.good('car'); this.talk('v_car'); }
    if (quiet && near(SAPLING, 4.6) && !D.v_tree) { this.speaker14 = this.tree14; this.talk('v_tree'); } if (D.v_tree && !S.tree && !this.busy && near(SAPLING, 1.8)) { const u = this.useT || 0; M.lean(Math.max(0, 1 - u / 3)); if (this.use(dt, [SAPLING[0], 0, SAPLING[1]], 1.8, 'Hold E to hold it straight', 3)) { S.tree = 1; M.lean(0); this.emit('tree:tied', {}); this.good('tree'); this.speaker14 = this.tree14; this.talk('v_tree2'); } } else if (!S.tree) M.lean(1);
    if (this.stage === 1 && quiet && near(CARRY, 3.6) && !D.v_carry) { this.speaker14 = this.carrier; const t = this.talk('v_carry'); this.later(t - .4, () => this.ask.open(['v_yes', 'v_no'].map(k => ({ k, text: PWRITTEN.carry[k] })), k => { S.carried = S.carrying = k === 'v_yes'; this.speaker14 = this.carrier; this.talk(.1, k, k === 'v_yes' ? 'v_yes2' : 'v_no2'); if (S.carried) { this.good('carry'); this.emit('cake:give', {}); M.hold(false); M.carrier = this.carrier; } })); }
    const c = this.carrier; if (S.carrying && c?.alive) { const P = this.G.player, s = P.yaw; c.cit = { ...c.cit, path: [[P.pos.x + Math.cos(s) * 1.25 + Math.sin(s) * .7, P.pos.z - Math.sin(s) * 1.25 + Math.cos(s) * .7]], i: 0, w: 0, rest: 0, sp: 2.3, look: 1, bow: 0 }; }
  }
  avenueTick(dt, x, z) {
    const F = this.flags, D = this.L.doors.front; this.kind(dt, x, z); if (z > 22.6 && Math.abs(x + 3.4) < 4.6 && !(D.open > .9) && !F.gate) { F.gate = 1; this.swing('front', 1, 1.5); this.setGoal(); }
    if (this.S.carrying && z > 21.5 && !this.talking && !F.give) { F.give = 1; this.speaker14 = this.carrier; const t = this.talk('v_give'); this.later(t - 1.4, () => { this.S.carrying = false; this.w().carrier = null; this.w().hold(true); this.emit('cake:take', {}); if (this.carrier) this.carrier.cit = { path: null, i: 0, w: 0, bow: 0, look: 1 }; }); }
    if (z > 30 && !F.call) { F.call = 1; this.swing('liftL', 1, 1); this.emit('lift:bell', { pos: [0, 2.4, 41] }); this.obj('Take the elevator', [0, 0, 43.3], .9); } if (this.near([0, 0, 43.3], .95) && !this.S.carrying && !F.in) { F.in = 1; this.carryOn(2); }
  }
  setGoal() { this.obj('Go in', [0, 0, 36], 2); }
  // ---- 2: between four and five
  lift(G, q) {
    const P = G.player; if (q) this.setDoor('liftL', 1); this.obj('', null); this.held = 1; P.lockMove = true; this.later(.5, () => this.swing('liftL', 0, 1)); this.later(2.2, () => this.emit('lift:go', {}));
    this.later(7, () => { this.emit('lift:stop', {}); G.hud.squeeze = .3; this.jolt = 1; const t = this.talk(1.2, 'l_sorry', .8, 'l_know', .5, 'l_teaspoon', 2.2, 'l_work', .3, 'l_insp', .7, 'l_oh', 2.6); this.later(5.5, () => this.sit({ x: 0, z: 43.1 + 1.25, yaw: 0, y: 0, d: .92 })); this.later(t, () => this.up()); });
  }
  // the same car again, seven floors up: moved by exactly as much as the one is from the other
  up() { const P = this.G.player, s = this.seat; this.emit('lift:go', {}); this.lamps(['home', 'dusk', 'street']); P.pos.x += DX; P.pos.z += DZ; if (s) { s.x += DX; s.x0 += DX; s.z += DZ; s.z0 += DZ; } P.update(0); this.G.folk?.crowd('none'); this.later(5, () => { this.emit('lift:bell', { pos: [F7.x, 2.4, F7.z - 2] }); this.emit('lift:stop', { soft: true }); const t = this.talk('l_go'); this.later(t * .55, () => { this.stand(); this.swing('liftF', 1, 1); }); this.later(t, () => { this.held = null; this.carryOn(3); }); }); }
  liftTick(dt) { if (this.jolt > 0) { this.jolt -= dt * 1.6; const k = Math.max(0, this.jolt); this.G.player.pitch += Math.sin(this.jolt * 31) * .006 * k; if (this.jolt <= 0) this.G.hud.squeeze = 0; } }
  // ---- 3: many happy returns
  home(G, q) { if (q) { this.setDoor('liftF', 1); } G.player.lockMove = false; this.once('l_late', .8); this.obj('Go home', [F7.x, 0, 2.6], 1.1); G.snow.tod = 1; G.snow.rate = .0032; G.folk?.set('juno', SCREEN.x + .95, SCREEN.z, 90, 'chair', { up: .3 }); }
  homeTick(dt, x, z) {
    const F = this.flags, G = this.G, O = this.L.objectives, M = this.w(); if (z < 3.7 && !F.key) { F.key = 1; this.swing('key', 1, 1.6); this.obj('Put the cake down', O.bench.p, O.bench.r); } if (F.sat) return;
    if (!F.down) { if (F.key && this.use(dt, O.bench.p, O.bench.r, 'Hold E to put the cake down', .5)) { F.down = 1; M.hold(false); M.bench(1); this.emit('cake:down', {}); this.obj('', null); G.power.set('wall', true); M.screen('stack'); const t = this.talk(1, 'h_wall', .3, 'h_man', .2, 'h_rude'); this.later(t - .6, () => { F.call = 1; this.obj('Call Juno', O.chair.p, O.chair.r); }); } }
    else if (!this.busy) { if (!this.told.h_emi && this.use(dt, O.photo.p, O.photo.r, 'Hold E to look at the photograph', .3)) return void this.talk('h_emi'); if (!this.told.h_clock && this.near(O.clock.p, O.clock.r) && !this.near(O.photo.p, 1) && this.use(dt, O.clock.p, O.clock.r, 'Hold E to look at the clock', .3)) return void this.talk('h_clock'); }
    if (F.call && !this.busy && this.use(dt, O.chair.p, O.chair.r, 'Hold E to call Juno', .5)) { F.sat = 1; this.obj('', null); this.held = 1; this.sit({ x: SEAT[0], z: SEAT[1], yaw: -90, y: 0, d: .5 }); this.call(); }
  }
  call() {
    const G = this.G, M = this.w(); this.emit('call:ring', {}); this.later(3, () => { M.screen('call'); this.lean14 = 1; M.bench(2); G.power.set('call', true); this.emit('call:on', {}); const t = this.talk(.5, 'j_late', .3, 'j_stuck', .2, 'j_insp', 'j_said', .8, 'j_many', .4, 'j_icing'); this.later(t, () => this.ask.open(['j_lemon', 'j_struct', 'j_yours'].map(k => ({ k, text: PWRITTEN.icing[k] })), k => { this.S.icing = k; const u = this.talk(.1, k, .2, { j_lemon: 'j_l2', j_struct: 'j_s2', j_yours: 'j_y2' }[k], 1, 'j_slice', 'j_ten', 1.2, 'j_light', .2, 'j_noise', 'j_gen', 3); this.later(u, () => this.boats()); })); });
  }
  boats() {
    const G = this.G, t = this.talk('b_ask', .3, 'b_can', .4, 'b_proc', .3, 'b_typed', .2, 'b_what', .5, 'b_boats', 1.8, 'b_none', .2, 'b_wrote', .7, 'b_leave', 1.1, 'b_test', 1, 'b_know', .3, 'b_idea', .5, 'b_pink', .4, 'b_bday', .9, 'b_plaque', .7, 'b_wait', .5, 'b_bit', 1, 'b_cross', .8, 'b_ok', .8, 'b_worry', .6, 'b_thanks', 1, 'b_read', .4, 'b_what2', .7, 'b_never', .4, 'b_tom', .3, 'b_right', .5, 'b_happy', .4, 'b_said', 1.4);
    this.later(t, () => { this.lean14 = 0; this.w().screen('gap'); G.power.set('call', false); this.emit('call:off', {}); G.folk?.hide('juno'); this.later(3.4, () => { this.held = null; this.stand(); this.carryOn(4); }); });
  }
  // ---- 4: later
  later4(G, q) { const M = this.w(); M.bench(2); M.screen('gap'); if (q) this.setDoor('key', 0); this.swing('key', 0, 1); this.bar4 = 0; const t = this.talk(q ? 1 : .3, 'n_back'); this.later(t + .4, () => this.pulse(1)); void G; }
  pulse(n) { this.bar4 = n; this.w().screen('bar', n); this.emit('bar:on', { n }); this.obj(n === 1 ? 'Later' : '', n === 1 ? this.L.objectives.bar.p : null, 1.9); }
  later4Tick(dt) {
    const F = this.flags, O = this.L.objectives, M = this.w(), G = this.G; if (F.bed) return; F.t = ((F.t || 0) + dt) % 2.4; if (this.bar4) G.power.set('bar', F.t < 1.2, true);
    const away = () => { this.bar4 = 0; G.power.set('bar', false); M.screen('dark'); this.emit('bar:off', {}); };
    if (this.bar4 && !this.busy && !F.clear) { if (this.bar4 < 3) { if (this.use(dt, O.bar.p, 2.1, 'Hold E for later', .2)) { const n = this.bar4; away(); this.talk(n === 1 ? 'n_later' : 'n_later2'); this.obj(n === 1 ? 'Wash the plate' : 'Put the clock away', n === 1 ? O.sink.p : O.clock.p, 1.4); F.job = n; } } else if (this.use(dt, O.bar.p, 2.3, 'Hold E to clear it', 1)) { F.clear = 1; away(); this.S.cleared = true; this.emit('bar:clear', {}); const t = this.talk(.5, 'n_clear'); this.later(t, () => { M.screen('off'); G.power.set('wall', false); this.obj('Go to bed', O.bed.p, O.bed.r); F.done = 1; }); } }
    if (F.job === 1 && this.use(dt, O.sink.p, 1.4, 'Hold E to wash the plate', 3)) { F.job = 0; this.emit('plate', {}); M.bench(3); this.obj('', null); this.later(1.2, () => { this.pulse(2); this.obj('Later', O.bar.p, 1.9); }); }
    if (F.job === 2 && this.use(dt, O.clock.p, 1.5, 'Hold E to fit the minute wheel', 2)) { F.job = 0; this.emit('wheel', {}); this.obj('', null); this.talk(.3, 'n_wheel'); this.later(2.6, () => { this.pulse(3); this.once('n_bar', .8); this.obj('Clear the bar', O.bar.p, 1.9); }); }
    if (F.done && this.use(dt, O.bed.p, 1.7, 'Hold E to put the light out', .6)) { F.bed = 1; this.obj('', null); G.power.set('home', false); this.emit('light:out', {}); this.later(2.2, () => this.to(5, 1.6, 2.6)); }
  }
  // ---- 5: twelve minutes past three
  three(G) { const P = G.player, M = this.w(); P.sit = 0; M.phone(1); this.m4471 = this.cit(-3.0, 15.5, 160); if (this.m4471) this.m4471.cit.look = 0; const t = this.talk(2.4, 'p_sleep', .8, 'p_up'); this.later(t, () => { this.flags.go = 1; this.flags.d = 0; this.at5 = [P.pos.x, P.pos.z]; this.obj('Walk up and down, and practice', null); }); }
  threeTick(dt, x, z) {
    const F = this.flags, G = this.G; if (F.end || !F.go) return; F.t = (F.t || 0) + dt; if (this.at5) { const d = hyp(x - this.at5[0], z - this.at5[1]); if (d < 1) F.d += d; this.at5 = [x, z]; }
    const n = F.n || 0; if (n < 3) { if (!this.busy && (F.d > 4.5 || F.t > 16)) { F.d = F.t = 0; F.n = n + 1; this.talk(...[['p_one', .7, 'p_no'], ['p_two', .5, 'p_better'], ['p_three', .9, 'p_right']][n]); } return; }
    if (this.busy) return; if (!F.ready) { F.ready = 1; this.w().phone(2); this.obj('Call her', null); } this.prompt = 'Hold E to call Juno'; this.needT = .9; if (G.input.use) F.h = (F.h || 0) + dt; else F.h = 0; this.useT = F.h || 0; if (F.h > .9) this.red();
  }
  red() {
    const F = this.flags, G = this.G, M = this.w(); F.end = 1; this.obj('', null); this.prompt = null; G.player.lockMove = true; tell('perfect', { cleared: true, carried: !!this.S.carried, kind: this.S.kind?.length || 0 }); M.phone(3); this.emit('phone:press', {});
    this.later(.55, () => { this.emit('air:stop', {}); M.wave(1.5); this.redK = 0; }); this.later(1.35, () => { this.emit('red', {}); G.snow.tod = 3; G.snow.rate = 2.5; G.power.set('street', false, true); G.power.set('red', true); if (this.m4471) { this.m4471.cit.red = 1; this.m4471.cit.look = 1; } });
    this.later(3.5, () => { G.hud.fadeV = G.hud.fadeTo = 1; G.player.frozen = true; this.emit('cut:black', {}); this.later(3, () => this.finish()); });
  }
  tick(dt, z, i, x) { { const P = this.G.player, k = this.seat && this.lean14 ? .42 : 1, l = P.lens || 1; P.lens = Math.abs(l - k) < .002 ? k : l + (k - l) * (1 - Math.exp(-dt * (k < 1 ? .55 : 1.6))); if (k < 1) P.pitch += (.03 - P.pitch) * Math.min(1, dt * .8); } if (this.redK !== undefined) { this.redK += dt; const k = Math.min(1, this.redK / 1.5); this.G.level.red?.(-62 + 107 * k * k); } if (this.m4471 && this.m4471 !== this.dented) { this.dented = this.m4471; this.G.level.wear?.(this.m4471, 'dent'); } [this.arcadeTick, this.avenueTick, this.liftTick, this.homeTick, this.later4Tick, this.threeTick][i].call(this, dt, x, z); }
}
void FLAT;
