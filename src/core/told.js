// A mission with people in it: words, doors, cuts, cameras, somewhere to sit, a list of things to do one after another. Chapters 11 to 13 stand on it.
// A chapter gives: CP, WHO { speaker: cast key }, voice(who) for whoever has no body, dress(stage)
import { Mission } from './mission.js'; import { LINES } from './story.js'; import { Ask } from './ask.js';
export const KEY = 'axiom.story', T = Math.PI / 180, hyp = Math.hypot, ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
export const story = () => { try { return JSON.parse(localStorage[KEY] || '{}') || {}; } catch { return {}; } }, tell = (k, v) => { try { const s = story(); s[k] = v; localStorage[KEY] = JSON.stringify(s); } catch { } };
export class Told extends Mission {
  constructor(G, L) { super(G, L); this.marks = []; this.told = {}; this.S = {}; this.moves = []; this.ask = new Ask(G); this.look0 = story(); G.events.on('player:death', () => this.ask.close(true)); }
  land(x, z) { return this.L.land ? this.L.land.at(x, z) : 0; }
  place(who) { const f = this.G.folk?.cast?.[this.WHO?.[who]]; if (f?.here) return [f.x, f.y + (f.pose && /sit|chair|kneel|huddle|low/.test(f.pose) ? .95 : 1.45), f.z]; return this.voice?.(who); }
  line(k, at) { if (this.oldNews(k)) return; const L = LINES[k]; if (!L || !L[1]) return; const [who, text, dur] = L; this.talking = this.G.time.t + dur; this.G.events.emit('mission:radio', { who, text, dur, line: k, at: at || this.place(who) }); }
  get busy() { return this.G.time.t < (this.until || 0); }
  once(k, wait = 0) { if (!k || this.told[k]) return false; this.told[k] = 1; const go = () => { if (this.talking > this.G.time.t) return this.later(this.talking - this.G.time.t + .3, go); this.line(k); }; wait ? this.later(wait, go) : go(); return true; }
  // numbers are pauses; a missing line is left out
  talk(...ks) { let t = .1; for (const k of ks) { if (!k) continue; if (typeof k === 'number') { t += k; continue; } if (!LINES[k]) continue; this.told[k] = 1; this.later(t, () => this.line(k)); t += LINES[k][2] + .45; } this.until = Math.max(this.until || 0, this.G.time.t + t); return t; }
  after(...ks) { const w = Math.max(0, (this.until || 0) - this.G.time.t); return this.talk(w, ...ks); }
  obj(text, p, r) { super.obj(text, p && [p[0], p[1], p[2], p[3] ?? this.land(p[0], p[2]) + 1.6], r); this.goal = p; }
  put([x, y, z], yaw) { const P = this.G.player; P.pos.set(x, this.land(x, z) + (y || 0) + .03, z); P.vel.set(0, 0, 0); P.yaw = yaw * T; P.pitch = 0; P.crouchToggle = false; P.update(0); }
  cut(f, wait = .8, dark = .5) { const G = this.G; if (this.cutting) return; this.cutting = true; G.player.frozen = true; G.hud.fadeTo = 1; G.hud.fadeK = 2; this.later(wait, () => { G.hud.fadeV = 1; this.cutting = false; f(); G.hud.fadeV = 1; G.hud.fadeTo = 0; G.hud.fadeK = 1 / (1 + dark); if (!this.held) G.player.frozen = false; }); }
  to(n, wait = 1, dark = 1) { this.cut(() => { this.carry(n); this.put(...this.CP[n]); if (this.G.snow) this.G.snow.snap = true; }, wait, dark); }
  carryOn(n) { const D = {}; for (const k in this.L.doors) D[k] = this.L.doors[k].open || 0; const mv = this.moves; this.carry(n); for (const k in D) this.setDoor(k, D[k]); this.moves = mv; }
  swing(id, v, rate = 1.1) { this.moves = this.moves.filter(m => m.id !== id); this.moves.push({ id, v, rate }); const D = this.L.doors[id]; if (D) this.G.events.emit('told:door', { id, kind: D.kind, open: v > .5, pos: [D.x, D.y, D.z] }); }
  emit(n, o = {}) { this.G.events.emit(n, o); }
  look(t, a, b = a) { this.cam = { t: 0, d: t, a, b }; this.camera(0); this.G.story.shot('live'); }
  camera(dt) { const c = this.cam, P = this.G.player, C = this.G.camera; c.t += dt; const e = ss(c.t / c.d), m = i => c.a[i] + (c.b[i] - c.a[i]) * e; P.vel.set(0, 0, 0); P.yaw = m(3) * T; P.pitch = m(4) * T; C.position.set(m(0), m(1), m(2)); P.eyePos.copy(C.position); C.rotation.set(P.pitch, P.yaw, 0, 'YXZ'); C.updateMatrixWorld(); }
  // turn the eyes to something without taking them away
  glance(x, y, z, dt, k = 1.6) { const P = this.G.player, dx = x - P.pos.x, dz = z - P.pos.z, a = Math.min(1, dt * k); P.yaw += wrap(Math.atan2(-dx, -dz) - P.yaw) * a; P.pitch += (Math.atan2(y - P.eyePos.y, hyp(dx, dz)) - P.pitch) * a; }
  keep() { return { told: { ...this.told }, S: JSON.parse(JSON.stringify(this.S)) }; }
  take(k) { this.told = k.told || {}; this.S = k.S || {}; }
  // what every part begins with. Returns true when it is begun cold (a jump, a death, the first one)
  fresh(i) { const G = this.G, P = G.player, q = !!(this.jump || this.respawning || this.tries || i === 0 || !this.ran); this.ran = true; P.frozen = P.rail = P.noSprint = false; P.sit = 0; P.moveScale = 1; P.lockMove = false; this.cutting = false; this.held = this.seat = this.cam = null; this.marks = []; this.moves = []; this.until = 0; this.talking = 0; this.ask.close(true); this.target = null; this.todo = null; G.hud.squeeze = 0; if (i > 0 && (this.tries || G.TEST && this.jump)) this.put(...this.CP[i]); return q; }
  update(dt) {
    if (this.cam) { if (this.G.story.busy) this.camera(dt); else this.cam = null; } super.update(dt); if (this.stage < 0) return; const G = this.G, P = G.player; if (this.talking && G.time.t > this.talking) this.talking = 0; this.ask.update(dt);
    for (const m of [...this.moves]) { const D = this.L.doors[m.id]; if (!D) continue; const o = D.open || 0, n = o + Math.sign(m.v - o) * Math.min(Math.abs(m.v - o), dt * m.rate); this.setDoor(m.id, n); if (n === m.v) this.moves.splice(this.moves.indexOf(m), 1); }
    if (this.seat) { const s = this.seat; s.k = Math.min(1, s.k + dt / 1.3); const k = ss(s.k); P.rail = true; P.vel.set(0, 0, 0); if (s.k < 1) { P.pos.x = s.x0 + (s.x - s.x0) * k; P.pos.z = s.z0 + (s.z - s.z0) * k; P.pos.y = this.land(P.pos.x, P.pos.z) + (s.y || 0) * k + .02; P.yaw += wrap(s.yaw * T - P.yaw) * Math.min(1, dt * 3.2); P.pitch += -P.pitch * dt * 3; } P.sit = k * (s.d ?? 1); P.frozen = s.k < 1 || this.cutting; }
  }
  sit(s) { const P = this.G.player; this.seat = { ...s, k: 0, x0: P.pos.x, z0: P.pos.z }; }
  stand() { const P = this.G.player, s = this.seat; if (!s) return; this.seat = null; P.sit = 0; P.rail = P.frozen = false; if (s.up) P.pos.set(s.up[0], this.land(...s.up) + .02, s.up[1]); }
  steps(list, done) { this.todo = list.slice(); this.nextF = done; this.nextStep(); }
  nextStep() { const s = this.todo?.[0]; if (!s) { this.obj('', null); const f = this.nextF; this.todo = null; f?.(); return; } this.obj(s.goal || '', s.p, s.r); }
  doSteps(dt) { if (!this.todo?.length || this.cutting || this.seat) return; const s = this.todo[0]; if (s.text ? this.use(dt, s.p, s.r, s.text, s.t || 1) : this.near(s.p, s.r)) { this.todo.shift(); s.f?.(); this.nextStep(); } }
}
