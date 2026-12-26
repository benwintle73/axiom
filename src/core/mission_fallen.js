// CHAPTER 2, "The Fallen": tunnel, three homes in any order, the last one hurt, the school roof. Words: lines_fallen.js.
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { FALLEN } from './lines_fallen.js'; import { HACK } from './hack.js';
Object.assign(LINES, FALLEN);
const ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, IDS = ['marrin', 'haddad', 'brandt'], KEY = 'axiom.story';
const COTS = { teo: [-8.2, -48.9, 0], lena: [-7.2, -50.4, 60], rana: [7.6, -50.6, -40], idris: [6.6, -52, -90], ilse: [-7.6, -53.4, 90], oyelaran: [-8.4, -54.9, 40], pip: [2.6, -47.6, 180] };
const SPOTS = { teo: [16.6, -82.2], lena: [17.4, -80.8], rana: [16.4, -79.6], idris: [18.2, -79.2], ilse: [17.6, -83.2], oyelaran: [18.6, -81.8], pip: [16.2, -84.6] }; // behind the roof's sandbags, by the ladder
export const TRIPS = [36, 84, 134];
export class FallenMission extends Mission {
  CP = [[[1.4, 0, 83.4], 10], [[0, 0, 40], 0], [[0, 0, -42], 180], [[0, 0, -42], 180], [[0, 0, -68.2], 0]];
  constructor(G, L) {
    super(G, L); for (const k in L.doors) L.doors[k].open = 0; for (const k in L.rides) L.rides[k].id = k; this.home = {}; this.order = []; this.marks = [];
    const E = G.events; E.on('scout:call', e => this.help(e.pos)); E.on('hack:slip', () => this.once('hk_slip')); E.on('hack:turn', () => { this.turned = true; }); E.on('person:pin', () => { this.line('pin'); }); E.on('person:lost', () => this.lose()); E.on('person:board', ({ p }) => { this.aboard = (this.aboard || 0) + 1; });
  }
  line(k) { if (this.oldNews(k)) return; const [who, text, dur] = LINES[k]; this.G.events.emit('mission:radio', { who, text, dur, line: k }); }
  once(k) { if ((this.told ||= {})[k]) return; this.told[k] = 1; this.line(k); }
  // lines one after another: [key, key, ...]
  talk(...ks) { let t = .1; for (const k of ks) { this.later(t, () => this.line(k)); t += LINES[k][2] + .35; } return t; }
  shape(o) { return this.G.axiom.shape(o); }
  spawn(name) { const S = this.L.squads[name], mode = Object.keys(S)[0]; for (const [x, z, yaw, path, kind = 'sentinel', how, jobs] of S[mode]) this.queue.push({ pos: [x, 0, z], yaw: yaw * Math.PI / 180, squad: name, mode, path, kind, how, jobs }); this.flush(); }
  help(pos) { if (this.stage < 1 || this.stage > 3 || (this.helpN = (this.helpN || 0) + 1) > 2) return; this.spawn(this.G.player.pos.z > -18 ? 'h3' : 's1'); this.line('called'); }
  lose() { if (this.respawnT > 0) return; this.line('lost'); this.G.player.frozen = true; this.G.events.emit('mission:lost', {}); this.respawnT = 3.4; } // somebody was carried off because nobody came: try again from the last checkpoint
  keep() { return { order: [...this.order], told: { ...this.told }, turned: !!this.turned }; }
  take(k) { this.order = (k.order || []).filter(h => IDS.includes(h)); this.told = k.told || {}; this.turned = !!k.turned; }
  // which two are already safe, for stages entered by death or by a test
  begin(i, G) {
    G.player.frozen = false; const L = this.L, F = this.flags, P = G.people; for (const [k, v] of [['stairLow', 0], ['stairTop', 1], ['brandt', 0]]) this.setDoor(k, v); this.holding = false; this.helpN = 0; this.marks = []; this.target = null; P.lost = null;
    if (i === 0) { this.order = []; this.home = {}; } while (this.order.length < Math.min(3, i - 1)) this.order.push(IDS.find(k => !this.order.includes(k))); if (i < 4) this.order.length = Math.max(0, i - 1);
    P.clear(); this.home = {}; for (const id of IDS) { const done = this.order.includes(id); G.events.emit(done ? 'lamp:out' : 'lamp:on', { id }); const H = this.home[id] = { id, ...L.households[id], state: done ? 3 : 0, last: false }; const last = this.order.length === 2 ? !done : this.order[2] === id; H.last = last; H.who = last ? H.people.filter(p => p !== H.taken) : H.people; }
    this.lastHome = IDS.find(k => this.home[k].last) || null;
    G.weapons.give?.('shotgun', true); G.weapons.select?.(0); { const D = G.enemies.dir, up = this.stage === 4; if (D?.far1) { D.far0 = up ? 34 : 22; D.far1 = up ? 36 : 24; } } G.weapons.setArmed?.(true); G.player.load = 1; G.emp.have = true; G.emp.count = Math.max(G.emp.count, i ? 2 : 3); G.hack.have = i > 0; G.hack.charge = 1;
    if (i === 0) return this.dawn(G); const roof = i === 4;
    P.add('button', roof ? [2, -73, 0] : [1.6, i === 1 ? 38 : -40, 0], 'follow'); if (!roof) { P.add('pip', COTS.pip, 'safe'); for (const id of IDS) { const H = this.home[id]; if (H.state === 3) for (const p of H.who) P.add(p, COTS[p], 'safe'); else H.who.forEach((p) => P.add(p, H.at[H.people.indexOf(p)], 'wait')); } }
    if (i < 4) { this.pick(); if (i === 1) { this.spawn('lane'); this.later(4, () => this.line('a_know')); } else this.later(1.5, () => this.line(i === 2 ? 'd_one' : 'd_two')); if (i === 3) this.later(9, () => this.line('d_sweep')); return; }
    this.roof(G);
  }
  // ---- 0: the tunnel, Pip, and the first machine that changes its mind
  dawn(G) {
    const P = G.people; this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true; G.hack.have = false; P.add('pip', [-4.4, 46, 20], 'idle'); P.add('button', [-2.6, 47.4, 20], 'idle'); P.by.button.lampT = .2; const go = () => { this.obj('Follow the signal north', [0, 0, 52], 3); this.talk('f_tunnel', 'f_hush'); };
    if (this.intro) this.open(go); else go();
  }
  open(done) {
    const S = this.G.story, L = S; this.G.events.emit('story:open2', {}); S.run('opening two', [[1.2, () => S.say('f_radio')], [6.8, () => S.show('<b>SIX MONTHS LATER</b><span>Alder Reach, March 14, 2066</span>')], [8.4, () => { this.G.weapons.setArmed?.(false); S.shot('live'); S.say('f_open1'); }], [13, () => S.show('')], [14, () => S.say('f_open2')], [18.2, () => S.say('f_open3')]], 22, () => { this.G.weapons.setArmed?.(true); done?.(); });
  }
  // ---- 1..3: three homes, any order
  pick() { // what the screen points at: every home not yet done, or the job in hand
    const O = this.L.objectives, act = IDS.map(k => this.home[k]).find(h => h.state === 1 || h.state === 2), left = IDS.map(k => this.home[k]).filter(h => h.state < 3); this.active = act || null;
    if (act?.state === 2) { this.marks = []; this.obj('Bring them to the school', O.school.p, O.school.r); return; } if (act) { this.marks = []; return; }
    this.marks = left.map(h => ({ p: h.door, label: h.name })); this.target = null; this.G.events.emit('mission:objective', { text: left.length > 1 ? 'Reach a house with a lamp in the window' : 'Reach the last house', p: null, r: 0 });
  }
  homeTick(dt, H, G) {
    const P = G.people, F = this.flags, q = G.player.pos, D = H.door, near = Math.hypot(q.x - D[0], q.z - D[2]), k = H.id[0]; if (H.state === 0) {
      if (near < 21 && !this.active) { const again = F[k + 1]; F[k + 1] = 1; H.state = 1; this.active = H; this.marks = []; if (!again) this.spawn({ marrin: 'm1', haddad: 'h1', brandt: 'b1' }[H.id]); if (H.last && !again) { G.events.emit('sweep:take', { id: H.id, person: H.taken, from: D, to: H.off }); this.spawn({ marrin: 'm3', haddad: 'h2', brandt: 'b3' }[H.id]); }
        if (H.id === 'brandt') { this.obj('Unlock the house from the street cabinet', this.L.objectives.cabinet.p, 1.5); again || this.later(1, () => this.line('b_near')); } else { this.obj(H.id === 'marrin' ? 'Get inside the blue house' : 'Clear the garden, then get inside', D, 1.5); if (H.id === 'haddad' && !again) this.later(.5, () => this.line('h_near')); } }
      return;
    }
    if (H.state === 1 && near > 32 && !F.met && !F.box) { H.state = 0; F.in = F.hc = 0; this.active = null; return this.pick(); } // walked off to another house first
    const who = H.who.map(p => P.by[p]), first = who[0], teo = P.by.teo;
    if (H.state === 1) {
      if (H.id === 'brandt' && !F.open) { if (!F.box) { if (this.use(dt, this.L.objectives.cabinet.p, 1.6, 'Hold E to use the clicker on the lock', 1.2)) { F.box = .001; this.line('b_house'); this.obj('Hold on while the house unlocks', this.L.objectives.cabinet.p, 0); this.later(5, () => this.line('b_hold')); this.spawn('b2'); G.events.emit('door:start', { id: 'brandt', pos: [34, 1.2, -20] }); } } else { F.box += dt; this.holding = F.box < 20; this.hold = Math.min(1, F.box / 20); if (F.box > 20) { F.open = .001; this.holding = false; G.events.emit('door:open', { id: 'brandt', pos: [34, 1.2, -20] }); this.obj('Get inside', [first.pos.x, 0, first.pos.z], 1.4); } } return; }
      if (F.open && F.open < 1) this.setDoor('brandt', ss(F.open += dt)); let d = 99; for (const p of who) d = Math.min(d, Math.hypot(q.x - p.pos.x, q.z - p.pos.z)); if (H.id === 'marrin') { if (!F.in && near < 3) { F.in = 1; this.obj('Find them', [who[0].pos.x, 0, who[0].pos.z], 1.4); } }
      if (H.id === 'haddad' && this.left('h1') === 1) F.lone = (F.lone || 0) + dt; const hunted = H.id === 'haddad' && this.left('h1') > 0 && !(F.lone > 30); /* one that hides never holds up the story */ if (H.id === 'haddad' && !F.hc && !hunted) { F.hc = 1; this.obj('Get inside', [first.pos.x, 0, first.pos.z], 1.4); }
      if (d < 3.2 && !hunted && !F.met) { F.met = 1; for (const p of who) p.look = null; if (H.last) this.talk('t_' + H.taken, 't_kade'); else this.talk(...{ marrin: ['m_found', 'm_teo'], haddad: ['h_found', 'h_idris', 'h_rana'], brandt: ['b_found', 'b_oye'] }[H.id]); if (H.id !== 'marrin') this.leave(H, G); else this.obj('Pick Teo up', [teo.pos.x, 0, teo.pos.z], 1.4); }
      if (F.met && H.id === 'marrin' && this.use(dt, [teo.pos.x, 0, teo.pos.z], 1.9, 'Hold E to lift Teo', .6)) { P.lift(teo); this.later(7, () => this.line('m_lift')); this.leave(H, G); }
      return;
    }
    // on the way to the school
    if (H.id === 'marrin' && !P.carried && teo.state !== 'safe' && teo.state !== 'pinned') { this.obj2('Pick Teo up again', teo.pos); if (this.use(dt, [teo.pos.x, 0, teo.pos.z], 1.7, 'Hold E to lift Teo', .4)) { P.lift(teo); this.obj2('Bring them to the school', null); } } else if (P.carried) this.obj2('Bring them to the school. Fire puts Teo down', null);
    const s = 1 - Math.hypot(q.x, q.z + 44) / Math.hypot(D[0], D[2] + 44); if (s > .22 && !F.w1) { F.w1 = 1; const [w, at] = { marrin: ['m2', { x: -28, y: 0, z: 36 }], haddad: ['h2', { x: 25, y: 0, z: 12 }], brandt: ['s1', { x: 0, y: 0, z: -30 }] }[H.id]; this.still(3.6, () => { this.spawn(w); if (H.id === 'marrin') this.later(5, () => this.line('m_way')); }, { pos: at }); } /* the water goes flat, and the rats leave from where it is coming */ if (s > .55 && !F.w2) { F.w2 = 1; this.spawn({ marrin: 'm3', haddad: 'h3', brandt: 'b3' }[H.id]); }
    let all = true; for (const p of who) { if (p.state === 'safe' || p.state === 'walk') continue; if (p.pos.z < -45.2 && Math.abs(p.pos.x) < 13.6 || !p.held && p.id !== P.lame && !p.pin && q.z < -41 && p.pos.z < -36 && Math.abs(p.pos.x) < 10) { if (p.held) P.putDown(); const c = COTS[p.id]; P.walk(p, c[0], c[1], c[2]); p.then = r => P.set(r, 'safe'); if (p.id === P.lame) { p.pos.set(c[0], 0, c[1]); P.set(p, 'safe'); } } else all = false; }
    if (all && !F.in2) { F.in2 = 1; H.state = 3; this.order.push(H.id); G.events.emit('lamp:out', { id: H.id }); this.later(.2, () => { this.line({ marrin: H.last ? 'm_teo' : 'm_in', haddad: 'h_in', brandt: 'b_in' }[H.id]); }); this.later(3.4, () => this.next()); }
  }
  obj2(text, pos) { if (this.said2 === text) { if (pos && this.target) this.target.p = [pos.x, 0, pos.z]; return; } this.said2 = text; const O = this.L.objectives; pos ? this.obj(text, [pos.x, 0, pos.z], 1.4) : this.obj(text, O.school.p, O.school.r); }
  leave(H, G) { H.state = 2; this.said2 = ''; for (const p of H.who) if (p !== 'teo') G.people.set(G.people.by[p], 'follow'); this.obj('Bring them to the school', this.L.objectives.school.p, this.L.objectives.school.r); }
  next() {
    const n = this.order.length; if (n < 3) return this.carry(n + 1); // the stage after this one starts here
    const h = this.home[this.order[2]]; this.save(h); this.flags.up = .001; this.line('d_three'); this.obj('Get everyone to the roof', this.L.objectives.stair.p, 1.3); this.marks = []; this.G.events.emit('door:open', { id: 'stairLow', pos: [0, 1.4, -60] });
  }
  save(h) { try { const s = JSON.parse(localStorage[KEY] || '{}'); s.fallen = { last: h.id, taken: h.taken }; localStorage[KEY] = JSON.stringify(s); } catch { } }
  // ---- 4: the roof. Everybody else is already up when you step out
  roof(G) {
    const P = G.people, F = this.flags; P.add('pip', [...SPOTS.pip, 90], 'idle'); this.riders = []; for (const id of this.order) for (const p of this.home[id].who) { P.add(p, [...SPOTS[p], 90], 'idle'); this.riders.push(p); } this.riders.sort((a, b) => (b === 'teo') - (a === 'teo') || (b === 'oyelaran') - (a === 'oyelaran')); F.rt = 0; F.trip = 0; P.by.button.look = null;
    this.obj('Hold the roof until the boat comes', [16, 0, -83.4], 0); this.later(1.2, () => this.line('r_start')); this.later(5, () => { this.spawn('r1'); this.line('r_climb'); }); for (const p of P.list) p.brave = false; G.events.emit('roof:start', {});
  }
  roofTick(dt, G) {
    const F = this.flags, P = G.people, t = F.rt += dt, at = n => t >= n && t - dt < n; for (const p of P.list) if (p.kind !== 'scout' && p.state === 'idle') p.low += ((this.count() ? .85 : 0) - p.low) * Math.min(1, dt * 5);
    if (at(20)) { this.spawn('r2'); this.line('r_drop'); } if (at(38)) this.spawn('r1b'); if (at(54)) this.spawn('r3'); if (at(76)) this.spawn('r3b'); if (at(94)) { this.spawn('r4'); this.line('r_last'); } if (at(108)) this.spawn('r5');
    const next = TRIPS[F.trip], from = F.trip ? TRIPS[F.trip - 1] : 0; this.holding = F.trip < 3; if (this.holding) this.hold = Math.min(1, (t - from) / (next - from)); if (at(next - 14)) G.events.emit('boat:come', { trip: F.trip, t: 14 });
    // Button takes the whole fight away with it
    if (at(120)) { this.line('r_button'); const b = P.by.button; b.goal = [-19, -100]; b.altT = 4.6; b.lampT = 1; b.state = 'decoy'; G.events.emit('button:go', { p: b }); } if (at(125)) { this.line('r_follow'); P.by.button.goal = [-60, -190]; this.queue.length = 0; this.lured = true; for (const e of G.enemies.list) if (e.alive) e.lure ? e.lure(P.by.button) : e.stun?.(5, e.pos); G.events.emit('roof:lure', {}); }
    if (F.trip < 3 && t >= next) { F.trip++; this.line(['r_boat1', 'r_boat2', 'r_boat3'][F.trip - 1]); G.events.emit('boat:here', { trip: F.trip - 1 }); const who = F.trip < 3 ? this.riders.splice(0, F.trip === 1 ? 2 : 3) : []; who.forEach((id, i) => this.later(1 + i * 2.2, () => this.board(P.by[id]))); this.later(1 + who.length * 2.2 + 3, () => F.trip < 3 && G.events.emit('boat:go', { trip: F.trip - 1 })); if (F.trip === 3) { this.later(3, () => this.line('r_no')); this.later(5.8, () => { this.obj('Pick Pip up', [...SPOTS.pip.slice(0, 1), 0, SPOTS.pip[1]], 1.6); F.pip = 1; }); } }
    const pip = P.by.pip; if (F.pip === 1 && this.use(dt, [pip.pos.x, 0, pip.pos.z], 1.9, 'Hold E to pick Pip up', .5)) { F.pip = 2; this.line('r_carry'); P.lift(pip); this.obj('Get to the ladder', this.L.objectives.jetty.p, 1.8); }
    if (F.pip === 2 && !P.carried) { F.pip = 1; this.obj('Pick Pip up', [pip.pos.x, 0, pip.pos.z], 1.6); } if (F.pip === 2 && this.near(this.L.objectives.jetty.p, 1.9)) { F.pip = 3; this.end(G); }
  }
  board(p) { if (!p || p.state === 'gone') return; const j = this.L.objectives.jetty.p, G = this.G; G.people.walk(p, j[0] + .7, j[2]); p.then = q => { G.events.emit('person:board', { p: q }); G.people.set(q, 'gone'); }; }
  end(G) {
    G.axiom.save(); const S = G.story, P = G.people, pose = (x, z, yaw, pitch = 0) => { const q = G.player; q.pos.set(x, 0, z); q.vel.set(0, 0, 0); q.yaw = yaw * Math.PI / 180; q.pitch = pitch; q.crouchToggle = false; }; this.done = true; G.enemies.clear(); this.queue.length = 0; P.putDown(true); G.weapons.setArmed?.(false); this.target = null; G.events.emit('roof:okoro', {});
    S.run('closing two', [[.2, () => S.shot('black')], [1.6, () => { if (P.by.button) P.set(P.by.button, 'gone'); pose(19.3, -85.3, -82, -.55); S.shot('live'); }], [5.4, () => { P.add('okoro', [15.4, -86.2, -70], 'idle'); P.add('crew1', [16.6, -88.4, -60], 'idle'); P.add('crew2', [17.6, -84, -80], 'idle'); P.add('pip', [13, -84, -80], 'idle'); pose(11.8, -85.4, -82); S.shot('live'); S.say('o_1'); }], [9.4, () => S.say('o_2')], [14.6, () => S.say('o_3')], [18.2, () => S.say('o_4')], [21.8, () => { S.say('o_6'); P.add('button', [-9, -101, 200], 'idle'); const b = P.by.button; b.altT = 2.8; b.lampT = 1; b.goal = [2, -90]; pose(11.8, -85.4, 52); G.events.emit('button:back', { p: b }); }], [27.2, () => { S.shot('title'); S.show('<h1>MERCER</h1><span>Chapter 2: The Fallen</span>', 'title'); }]], 32.8, () => { this.done = false; this.finish(); });
  }
  gate(dt, id, R, next) { const F = this.flags; if (F.g === undefined) F.g = 0; if (F.g < 1) this.setDoor(id, ss(F.g += dt)); else this.ride(dt, R, next); }
  tick(dt, z, s, x) {
    const G = this.G, F = this.flags, P = G.people, O = this.L.objectives; if (P.pinned?.state === 'pinned' && P.pinT) { this.obj2('Get the Hunter off ' + P.pinned.name, P.pinned.pos); this.pinWas = true; } else if (this.pinWas) { this.pinWas = false; this.said2 = ''; this.pick(); if (this.active?.state === 1) this.obj2('Get inside', { x: this.active.door[0], z: this.active.door[2] }); }
    if (s === 0) {
      const pip = P.by.pip; if (z < 56 && !F.a) { F.a = 1; this.line('p_shout'); this.obj('Find the voice', [pip.pos.x, 0, pip.pos.z], 2.2); P.by.button.lampT = .8; P.by.button.look = G.player.pos; }
      if (F.a && !F.b && this.near([pip.pos.x, 0, pip.pos.z], 4.2)) { F.b = 1; this.obj('Listen to Pip', [pip.pos.x, 0, pip.pos.z], 0); const t = this.talk('p_meet1', 'p_meet2', 'p_meet3', 'p_try'); this.later(LINES.p_meet1[2] + LINES.p_meet2[2] + 3, () => { G.hack.have = true; G.events.emit('mission:pickup', { id: 'clicker', p: [pip.pos.x, 0, pip.pos.z] }); }); this.later(t - 2, () => { this.spawn('first'); this.obj('Aim at the machine and hold F', [2.4, 0, 28], 1); F.c = 1; }); }
      if (F.c && !F.d) { const e = G.enemies.list.find(e => e.squad === 'first'); if (e && !this.turned && e.alive && this.target) this.target.p = [e.pos.x, 0, e.pos.z]; if (this.turned || !this.left('first')) { F.d = 1; const t = this.talk(this.turned ? 'p_did' : 'p_shot', 'p_three', 'p_school'); this.later(t - 2.5, () => { P.walk(pip, 3.4, 20); P.set(P.by.button, 'follow'); P.by.button.look = null; }); this.later(t, () => this.carry(1)); } }
      return;
    }
    if (s < 4) {
      if (!F.up) { for (const k of IDS) if (this.home[k].state < 3 && (!this.active || this.active === this.home[k])) this.homeTick(dt, this.home[k], G); return; }
      this.gate(dt, 'stairLow', this.L.rides.stair, 4); return;
    }
    if (s === 4) this.roofTick(dt, G);
  }
}
export { HACK };
