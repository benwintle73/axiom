// CHAPTER 1, "Blackout": lobby, avenue, arcade, plaza, metro hall, platform. Text of every line lives in story.js.
import { Mission } from './mission.js'; import { LINES } from './story.js';
const ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export class BlackoutMission extends Mission {
  CP = [[[4.6, 0, 39.6], 60], [[-3.4, 0, 26.6], 0], [[0, 0, -54.2], 0], [[0, 0, -99.6], 0], [[0, 0, -154.2], 0], [[0, 0, -194.2], 0]];
  constructor(G, L) {
    super(G, L); for (const k in L.doors) L.doors[k].open = 0; for (const k in L.rides) L.rides[k].id = k;
    G.events.on('scout:call', e => this.help(e.pos)); // a Scout finished its call
    G.events.on('hesitate', () => { if (!this.told) { this.told = true; this.later(1.4, () => this.line('hesitate')); } });
  }
  line(k) { const [who, text, dur] = LINES[k]; this.G.events.emit('mission:radio', { who, text, dur, line: k }); }
  // everything AXIOM has learned goes into the machines it sends: see axiom.js
  shape(o) { return this.G.axiom.shape(o); }
  help(pos) { if (this.stage < 1 || this.stage > 3 || (this.helpN = (this.helpN || 0) + 1) > 3) return; const P = this.G.player.pos; if (this.stage === 1) this.spawn(P.z > -20 ? 'help1' : 'help2'); else if (this.stage === 2) this.spawn('arc2'); else this.spawn('pla3'); this.line('called'); }
  begin(i, G) {
    const O = this.L.objectives, D = v => this.setDoor(...v); [['ave', 0], ['arc', 1], ['shutter', i > 2 ? 1 : 0], ['pla', 0], ['hall', 1], ['liftTop', 0], ['liftLow', 1]].forEach(D); this.holding = false; this.helpN = 0; this.liftT = 0;
    if (i === 0) { this.intro = !G.TEST && !this.seenIntro; this.seenIntro = true; G.weapons.setArmed?.(false); this.armed = false; if (this.intro) G.story.open(() => this.wake()); else this.wake(); } else { G.weapons.setArmed?.(true); this.armed = true; }
    if (i > 2) G.weapons.give?.('shotgun'); G.emp.have = i > 2; if (i > 2) G.emp.count = Math.max(G.emp.count, 2); else if (i < 2) G.emp.count = 0;
    if (i === 1) { this.obj('Get down the avenue to the arcade', O.security.p, 1.3); this.spawn('ave1'); this.later(1, () => this.line('street')); this.later(9, () => this.line('scouts')); }
    if (i === 2) { this.obj('Search the security post', O.locker.p, O.locker.r); this.later(2.4, () => this.line('arcade')); if (G.emp.have = G.weapons.has?.('shotgun') || false) this.toShutter(); }
    if (i === 3) { this.obj('Cross the plaza to the metro', O.flood.p, 1.3); this.spawn('pla1'); this.later(1.5, () => this.line('plaza')); }
    if (i === 4) { this.obj('Call the service elevator', O.call.p, O.call.r); this.later(1.6, () => this.line('metro')); this.later(4, () => { this.spawn('reaper'); this.line('reaper'); G.events.emit('mission:reaper', {}); }); }
    if (i === 5) { this.obj('Find a radio', O.radio.p, O.radio.r); this.later(3, () => this.line('quiet')); }
  }
  wake() { const O = this.L.objectives; this.obj('Find something to fight with', O.carbine.p, O.carbine.r); this.later(1.2, () => this.line('wake')); }
  toShutter() { const O = this.L.objectives; this.obj('Raise the plaza shutter', O.shutter.p, O.shutter.r); }
  // the way out stays shut until the fight is won (or has dragged on), so nobody can sit it out in the cab
  gate(dt, id, R, next, clear, text) {
    const F = this.flags; if (!F.g) { if (clear) { F.g = .001; this.line('way'); this.G.events.emit('door:open', { id, pos: [R.x, 1.4, R.z + 1.9] }); } else if (this.near([R.x, 0, R.z + 2], 3)) this.prompt = text; return; }
    if (F.g < 1) this.setDoor(id, ss(F.g += dt)); if (F.g >= 1) this.ride(dt, R, next);
  }
  tick(dt, z, s, x) {
    const G = this.G, O = this.L.objectives, F = this.flags, R = this.L.rides;
    if (s === 0) {
      if (!this.armed) { if (!G.story.busy && this.use(dt, O.carbine.p, O.carbine.r, 'Hold E to take the carbine', .5)) { this.armed = true; G.weapons.setArmed?.(true, true); G.events.emit('mission:pickup', { id: 'carbine', p: O.carbine.p }); this.obj('Get out to the street', [-3.4, 0, 27], 1.6); this.spawn('first'); this.line('first'); } }
      else if (z < 27.4) this.carry(1);
    } else if (s === 1) {
      if (z < 8 && !F.a) { F.a = 1; this.spawn('ave2'); } if (z < -16 && !F.b) { F.b = 1; this.spawn('ave3'); this.line('column'); }
      this.gate(dt, 'ave', R.security, 2, F.b && this.left() < 2 || this.st > 150 * this.ease, 'Clear the street first');
    } else if (s === 2) {
      if (!G.emp.have && this.use(dt, O.locker.p, O.locker.r, 'Hold E to open the locker', .7)) { G.emp.have = true; G.emp.count = 3; G.weapons.give?.('shotgun'); G.events.emit('mission:pickup', { id: 'emp', p: O.locker.p }); this.line('emp'); this.toShutter(); }
      if ((z < -64 || G.emp.have && this.st > 8) && !F.a) { F.a = 1; this.spawn('pack1'); this.line('hunters'); G.events.emit('mission:pack', {}); } if (z < -82 && !F.b) { F.b = 1; this.spawn('arc1'); }
      if (!F.w && G.emp.have && this.use(dt, O.shutter.p, O.shutter.r, 'Hold E to raise the shutter', 1.2)) { F.w = .001; G.events.emit('door:start', { id: 'shutter', pos: [0, 1.4, -98] }); this.spawn('pack2'); this.later(9, () => this.spawn('arc2')); this.obj('Hold on while the shutter opens', O.shutter.p, 0); this.line('shutter'); }
      if (F.w) { F.w += dt; this.holding = F.w < 18; this.hold = Math.min(1, F.w / 18); if (F.w > 18) { this.setDoor('shutter', ss((F.w - 18) / 3)); if (!F.o) { F.o = 1; this.obj('Get out to the plaza', [0, 0, -100], 1.5); G.events.emit('door:open', { id: 'shutter', pos: [0, 1.4, -98] }); } } if (z < -98.5) this.carry(3); }
    } else if (s === 3) {
      if (z < -108 && !F.h && G.enemies.list.some(e => e.alive && e.pos.distanceTo(G.player.pos) < 16)) { F.h = 1; G.hesitate(1.1, true); } // the first Hesitation: nobody earned it
      if ((z < -117 || this.st > 45) && !F.a) { F.a = 1; this.spawn('pla2'); } if ((z < -132 || F.a && this.left() < 2) && !F.b) { F.b = 1; this.spawn('pla3'); this.line('plaza2'); }
      this.gate(dt, 'pla', R.flood, 4, F.b && this.left() < 2 || this.st > 160 * this.ease, 'Clear the plaza first');
    } else if (s === 4) { // beat the Reaper or outlast it
      const dead = F.r && !this.count('reaper'); if (this.count('reaper')) F.r = 1; if (dead && !F.d) { F.d = 1; this.line('reaperDown'); if (this.liftT) this.liftT = Math.max(this.liftT, 50); }
      if (!this.liftT && this.use(dt, O.call.p, O.call.r, 'Hold E to call the elevator', 1)) { this.liftT = .001; this.obj('Stay alive until the elevator comes', O.lift.p, 0); this.line('lift'); G.events.emit('mission:call', { p: O.call.p }); }
      if (this.liftT) { this.liftT += dt; this.holding = this.liftT < 55; this.hold = Math.min(1, this.liftT / 55); if (this.liftT > 24 && !F.m) { F.m = 1; this.spawn('met1'); } if (this.liftT > 55) { if (!F.o) { F.o = 1; this.obj('Get in the elevator', O.lift.p, 1.3); this.line('liftHere'); G.events.emit('door:open', { id: 'liftTop', pos: [0, 1.4, -186] }); } if (!this.going) this.setDoor('liftTop', ss(this.liftT - 55)); this.ride(dt, R.lift, 5); } }
    } else if (s === 5) { if (this.use(dt, O.radio.p, O.radio.r, 'Hold E to try the radio', 1.2)) { G.axiom.save(); this.done = true; G.story.close(() => { this.done = false; this.finish(); }); } }
  }
}
