// CHAPTER 4, "Machine Country": out of the tunnel, over the light fence, through the wood, a bridge that somebody else builds, the plain under the Titan, and the mast. Words: lines_country.js.
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { COUNTRY } from './lines_country.js'; import { Titan } from '../enemies/titan.js';
Object.assign(LINES, COUNTRY);
const KEY = 'axiom.story', T = Math.PI / 180, hyp = Math.hypot, COPY = 70, WHO = { lena: 'z_lena', idris: 'z_idris', oyelaran: 'z_oyelaran' };
export const CONVOY = { n: 5, gap: 15, speed: 8.5, from: 118, z: -197.4, cage: 2 }; // the third one has the window that matters
export class CountryMission extends Mission {
  CP = [[[0, 0, 45.6], 0], [[0, 0, -39.4], 0], [[8, 0, -91], 0], [[10, 0, -115.4], 0], [[0, 0, -170], 0]];
  constructor(G, L) {
    super(G, L); this.marks = []; this.titan = G.titan = new Titan(G); this.convoy = G.convoy = { on: false, x: 0, t: 0, v: 0 }; this.quiet = true; this.told = {}; this.edge = { kind: 'edge', x: 0, y: 1.5, z: -191.4, hx: 46, hy: 1.5, hz: .1, yaw: 0, see: true, surface: 'metal' }; let taken = 'lena'; try { taken = JSON.parse(localStorage[KEY] || '{}').fallen?.taken || taken; } catch { } this.taken = WHO[taken] ? taken : 'lena';
    const E = G.events; E.on('hack:turn', ({ enemy }) => { if (enemy.pool === 'architect') this.turned(enemy); }); E.on('hack:end', ({ enemy }) => { if (enemy.pool === 'architect' && this.stage === 2 && this.flags.work === enemy) this.lost(); });
    E.on('build:break', ({ b }) => { if (b.kind === 'pylon' && this.stage === 0) this.once('m_mend', 1.6); if (b.kind === 'panel' && this.stage === 4) this.once('s_wall', 1); }); E.on('build:done', ({ b }) => { if (b.id === 'bridge' && this.stage === 2) this.bridged(); });
    E.on('titan:listen', ({ on, first }) => { if (this.stage !== 3 || first) return; if (this.titan.near() < 30) { if (on) { this.once('t_rule') || (this.stillN = (this.stillN || 0) + 1) < 4 && this.line('t_still'); } else if ((this.moveN = (this.moveN || 0) + 1) < 4) this.line('t_move'); } }); E.on('titan:heard', () => this.line('t_heard'));
    E.on('alarm:raise', () => { if (this.stage === 3) this.quiet = false; if (this.stage === 1) this.once('w_seen', .8); }); E.on('scout:call', () => { if (this.stage === 1 && this.count() < 6 && !this.flags.call) { this.flags.call = 1; this.queue.push({ pos: [-34, 0, -74], yaw: -90 * T, squad: 'call', mode: 'alert', kind: 'hunter' }); } });
  }
  line(k) { if (this.oldNews(k)) return; const [who, text, dur] = LINES[k]; this.G.events.emit('mission:radio', { who, text, dur, line: k }); }
  once(k, wait = 0) { if ((this.told ||= {})[k]) return false; this.told[k] = 1; wait ? this.later(wait, () => this.line(k)) : this.line(k); return true; }
  talk(...ks) { let t = .1; for (const k of ks) { this.later(t, () => this.line(k)); t += LINES[k][2] + .4; } return t; }
  shape(o) { return this.G.axiom.shape(o); }
  count(...s) { return this.G.enemies.list.filter(e => e.alive && !e.turned && e.pool !== 'architect' && (!s.length || s.includes(e.squad))).length; }
  masons() { return this.G.enemies.list.filter(e => e.alive && e.pool === 'architect'); }
  keep() { return { told: { ...this.told }, quiet: this.quiet }; }
  take(k) { this.told = k.told || {}; this.quiet = k.quiet !== false; }
  begin(i, G) {
    G.player.frozen = false; this.holding = false; this.marks = []; this.target = null; this.noCalm = false; this.cap = 11; if (i === 0) { this.told = {}; this.quiet = true; } if (this.edge.on !== true) { this.edge.on = true; G.physics.add(this.edge); G.physics.build(); } this.convoy.on = false; G.enemies.country?.truce(null);
    G.weapons.give?.('shotgun', true); if (i === 0) G.weapons.select?.(0); G.weapons.setArmed?.(true); G.player.load = 1; G.emp.have = true; G.emp.count = Math.max(G.emp.count, 2); G.hack.have = true; G.hack.charge = 1; { const D = G.enemies.dir; if (D?.far1) { D.far0 = 36; D.far1 = 60; } }
    // the world as this section should find it
    const B = G.builds; if (this.tries || i === 0 || G.TEST && this.jump) { B.reset(); if (i > 2) B.set('bridge', true); if (i === 1) { B.set('pylonW', true); B.set('pylonE', true); } }
    if (i < 3) this.farTitan(); [this.meadow, this.wood, this.river, this.plain, this.mast][i].call(this, G);
  }
  // on to the next part: a machine that had not noticed you still has not, and what is far behind and out of sight stays behind
  carry(next) {
    const G = this.G, p = G.player, v = new G.THREE.Vector3(), quiet = []; for (const e of [...G.enemies.list]) { if (!e.alive) continue; v.set(e.pos.x, 1.3, e.pos.z); if (e.pos.z > p.pos.z + 14 && v.distanceTo(p.eyePos) > 24 && !G.physics.clear(p.eyePos, v)) { G.enemies.drop(e); continue; } if (!e.alerted) { e.alert = () => { }; quiet.push(e); } }
    super.carry(next); for (const e of quiet) delete e.alert;
  }
  farTitan() { if (this.titan.mode !== 'far') this.titan.go(this.L.titan.far, { far: true }); }
  // ---- 0: out of the tunnel
  meadow(G) { this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true; const go = () => { this.obj('Go through the tunnel', [0, 0, 32], 2); this.spawn('m0'); this.spawn('arch0'); this.spawn('arch1'); }; if (this.intro) this.open(go); else go(); }
  open(done) { const S = this.G.story; this.G.events.emit('story:open4', {}); S.run('opening four', [[.8, () => S.show('<b>APRIL 2, 2066</b><span>The northern line, eight days after the attack</span>')], [4.6, () => { S.show(''); S.say('co_open1'); }], [10.6, () => S.say('co_open2')], [15.8, () => { S.shot('live'); S.say('co_open3'); }]], 18.6, () => done?.()); }
  meadowTick(dt, z, x, G) {
    const F = this.flags, O = this.L.objectives; if (z < 33.5 && !F.out) { F.out = 1; G.events.emit('country:out', {}); this.talk('m_out', 'm_ask', 'm_look'); this.later(3.4, () => { this.obj('Cross the valley, north', O.fence.p, 4); }); this.later(12, () => this.once('m_grass')); }
    if (F.out && (F.oT = (F.oT || 0) + dt) > 24) { this.once('m_radio'); if (F.oT > 34) this.once('a_welcome'); }
    if (z < 14 && !F.sc) { F.sc = 1; this.spawn('m1'); } if (!F.deer && G.herds?.near?.(G.player.pos, 22)) { F.deer = 1; this.once('m_deer'); } if (!F.ar && z < 24) { const m = this.masons().find(e => hyp(e.pos.x - x, e.pos.z - z) < 20); if (m) { F.ar = 1; this.once('m_arch'); } }
    if (z < -17 && !F.f) { F.f = 1; this.once('m_fence'); this.marks = []; this.pylons(); if (G.alive) G.alive.called = true; this.later(7.5, () => { if (this.stage === 0 && !this.G.enemies.country?.alarm && this.L.builds.fence.k > .5) this.once('m_mirror'); }); } if (F.f && !F.dn) { if (this.L.builds.fence.k < .2) { F.dn = 1; this.obj('Get through before it is mended', O.fence.p, 3); this.later(.8, () => this.spawn('fenceUp')); this.later(9, () => { F.dn = 0; if (this.stage === 0 && this.L.builds.fence.k > .5) this.pylons(); }); } }
    if (z < -38.6) this.carry(1);
  }
  pylons() { const b = this.L.builds; this.target = null; this.marks = [b.pylonW, b.pylonE].map(p => ({ p: [p.x, 0, p.z], label: 'Pylon' })); this.G.events.emit('mission:objective', { text: 'Drop the light fence, or find a way round it', p: null, r: 0 }); }
  // ---- 1: the wood
  wood(G) { this.obj('Go north through the wood', this.L.objectives.river.p, 3); this.once('w_in', .8); this.spawn('w0'); this.spawn('w1'); this.later(9, () => this.once('w_hunt')); this.later(20, () => this.once('a_like')); }
  woodTick(dt, z, x) { const F = this.flags; if (z < -60 && !F.b && hyp(x - 3.4, z + 67) < 12) { F.b = 1; this.once('w_bus'); } if (z < -68 && !F.c) { F.c = 1; this.G.herds?.scare({ x: -20, z: -80 }, 18); this.still(4.4, () => { this.spawn('w2'); this.later(2.6, () => this.once('a_river')); }, { pos: { x: 2, y: 1, z: -96 } }); } if (z < -89.4) this.carry(2); }
  // ---- 2: the river
  river(G) { this.obj('Find a way over the river', this.L.objectives.river.p, 3); this.spawn('y0'); this.spawn('y1'); this.spawn('y2'); this.flags.arch = 0; this.flags.work = null; if (this.L.builds.bridge.k >= 1) this.bridged(true); }
  riverTick(dt, z, x, G) {
    const F = this.flags, b = this.L.builds.bridge; if (F.ok) { if (z < -113.4) this.carry(3); return; }
    if (!F.seen && (this.near(this.L.objectives.river.p, 7) || this.st > 16)) { F.seen = 1; const t = this.talk('y_out', 'y_idea'); this.later(t * .5, () => { F.ask = 1; }); }
    if (F.work) { this.holding = b.k > 0; this.hold = b.k; if (this.target) this.target.p = [F.work.pos.x, 0, F.work.pos.z]; if (b.k > .06 && !F.w1) { F.w1 = 1; this.once('y_heard', 1); this.spawn('y3'); } if (b.k > .5 && !F.w2) { F.w2 = 1; this.spawn('y4'); } }
    else if (F.ask) { const m = this.masons(), p = G.player.pos; let q = null, d = 1e9; for (const e of m) { const l = hyp(e.pos.x - p.x, e.pos.z - p.z); if (l < d) { d = l; q = e; } } if (q) { if (!this.target || F.goal !== 1) { F.goal = 1; this.obj('Turn an Architect: hold F', [q.pos.x, 0, q.pos.z], 0); } this.target.p = [q.pos.x, 0, q.pos.z]; } }
    if (!this.masons().length && !this.queue.some(o => o.kind === 'architect')) { if ((F.arch += dt) > 5) { F.arch = 0; this.spawn('y0'); if (F.ask) this.once('y_lost'); } }
  }
  turned(e) { if (this.stage !== 2 || this.flags.ok) return; const F = this.flags; F.work = e; F.ask = 1; F.goal = 2; this.line('y_go'); this.later(5, () => this.once('a_build')); this.obj('Keep the Architect alive', [e.pos.x, 0, e.pos.z], 0); }
  lost() { const F = this.flags; F.work = null; F.goal = 0; this.holding = false; if (F.ok) return; this.line('y_lost'); }
  bridged(quick) { const F = this.flags; if (F.ok) return; F.ok = 1; F.work = null; this.holding = false; if (!quick) this.line('y_done'); this.obj('Cross the river', this.L.objectives.over.p, 2.4); }
  // ---- 3: the plain, under the Titan
  plain(G) {
    const walk = () => this.titan.go([[66, -116], [38, -117], ...this.L.titan.path], { still: 3 }); if (this.told.t_see || this.tries) walk(); else { this.titan.off(); this.still(4.2, walk, { pos: { x: 52, y: 1, z: -116 }, at: 2.2 }); } this.spawn('p0'); this.spawn('p1'); this.stillN = this.moveN = 0; if (this.told.t_see) this.later(3, () => this.line('t_under')); else this.later(6.6, () => { this.told.t_see = 1; this.talk('t_see', 't_plain', 't_under'); }); this.obj('Wait for it. Then walk under it', null); this.target = null; this.flags.wait = 1;
    this.titan.onStop = () => { if (this.stage === 3) this.titan.go([[66, -116], [38, -117], ...this.L.titan.path], { still: 3 }); else this.titan.off(); };
  }
  plainTick(dt, z, x, G) {
    const F = this.flags, t = this.titan; if (F.wait && t.pi >= 3) { F.wait = 0; this.obj('Cross the plain beneath it', this.L.objectives.plain.p, 5); } if (F.wait && z < -128) { F.wait = 0; this.obj('Cross the plain', this.L.objectives.plain.p, 5); }
    if (!F.u && t.over(G.player.pos)) { F.u = 1; G.events.emit('titan:under', {}); } if (F.u && z < -140) { this.once('t_half'); if (!F.e) { F.e = 1; this.later(8, () => this.told.e_1 || (this.told.e_1 = 1, this.talk('e_1', 'e_2', 'e_3'))); } } if (this.near(this.L.objectives.plain.p, 6) || z < -170) { this.carry(4); }
  }
  // ---- 4: the mast
  mast(G) { this.titan.deaf = true; if (this.titan.mode === 'listen') this.titan.dur = Math.min(this.titan.dur, this.titan.t + .6); /* you are past it: it walks on, and does not stand over the fight */ const D = this.L.objectives.desk.p; if (this.titan.mode === 'off' || this.tries) this.farTitan(); this.obj('Reach the survey mast', D, 1.7); if (!this.tries && this.st < 1 && this.titan.mode !== 'far') this.once('t_over', 1); this.later(5, () => this.once('s_mast')); this.spawn('t0'); this.spawn('t1'); }
  mastTick(dt, z, x, G) {
    const F = this.flags, D = this.L.objectives.desk.p; if (F.stop) return this.convoyTick(dt, G, x, z);
    if (!F.go) { if (this.use(dt, D, 1.8, 'Hold E to copy the map', 1.3)) { F.go = .001; this.noCalm = true; this.line('s_go'); G.events.emit('map:start', { t: COPY }); this.obj('Stay by the mast until the map is copied', D, 0); } return; }
    const near = hyp(x - D[0], z - D[2]) < 24, o = F.go; if (near) F.go += dt; const at = s => o < s && F.go >= s; this.holding = true; this.hold = Math.min(1, F.go / COPY); if (!near && !F.nr) { F.nr = 1; this.obj('Go back to the mast: the copy has stopped', D, 0); } else if (near && F.nr) { F.nr = 0; this.obj('Stay by the mast until the map is copied', D, 0); }
    if (at(8)) this.spawn('t2'); if (at(25)) this.spawn('t3'); if (at(36)) this.once('s_half'); if (at(45)) this.spawn('t4'); if ((at(20) || at(50)) && this.masons().length < 2) this.spawn('t1');
    if (F.go >= COPY) this.stopAll(G);
  }
  stopAll(G) {
    const F = this.flags; F.stop = .001; this.queue.length = 0; this.holding = false; this.obj('', null); this.target = null; G.events.emit('map:done', {}); G.enemies.country?.truce({ x: 0, z: CONVOY.z }); this.titan.halt();
    const t = this.talk('s_got', 'a_map', 'a_stop'); this.later(t, () => { this.line('z_stop'); Object.assign(this.convoy, { on: true, x: CONVOY.from, t: 0, v: CONVOY.speed }); G.events.emit('convoy:start', {}); }); this.later(t + 2.4, () => this.obj('Go to the road', this.L.objectives.road.p, 2)); this.later(t + 4, () => this.line('z_road'));
  }
  convoyTick(dt, G) {
    const F = this.flags, C = this.convoy; F.stop += dt; if (!C.on) return; C.t += dt; const cage = C.x + CONVOY.cage * CONVOY.gap, near = G.player.pos.z < -184; // they wait for you to be there: until then the front of the line crawls outside the valley
    const want = !near && !F.win && cage < 34 && C.t < 60 ? .5 : F.win ? CONVOY.speed * .8 : CONVOY.speed * (cage < 22 && cage > -14 ? .45 : .85); C.v += (want - C.v) * (1 - Math.exp(-1.2 * dt)); C.x -= C.v * dt;
    if (cage < 17 && !F.w0) { F.w0 = 1; this.line('z_win'); } if (cage < 5 && !F.win) { F.win = 1; this.line(WHO[this.taken]); this.later(5, () => this.line('z_end')); this.later(11.5, () => this.end(G)); }
  }
  end(G) {
    G.axiom.save(); this.done = true; try { const s = JSON.parse(localStorage[KEY] || '{}'); s.country = { quiet: this.quiet, map: 1 }; localStorage[KEY] = JSON.stringify(s); } catch { } const S = G.story;
    S.run('closing four', [[.2, () => S.shot('black')], [2, () => { S.shot('title'); S.show('<h1>MERCER</h1><span>Chapter 4: Machine Country</span>', 'title'); }]], 8, () => { G.enemies.clear(); this.convoy.on = false; this.done = false; this.finish(); });
  }
  update(dt) { super.update(dt); if (this.stage >= 0) this.titan.update(dt); if (this.done && this.convoy.on) this.convoy.x -= this.convoy.v * dt; }
  tick(dt, z, s, x) { const G = this.G; [this.meadowTick, this.woodTick, this.riverTick, this.plainTick, this.mastTick][s].call(this, dt, z, x, G); }
}
