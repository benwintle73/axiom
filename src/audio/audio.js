// AXIOM audio engine. Event driven (docs/BUILD.md) plus a light poll of player / enemies / mission.
//   sounds -> buses (weapons enemies world ambience | music ui voice) -> [diegetic: health lowpass] -> glue compressor -> limiter -> safety clip -> volume
//   warnings (Reaper charging, a Scout's call) skip the health lowpass and the ducking, and duck everything else
//   sends  -> one convolver per kind of room, blended by where the player stands
//   the Hesitation closes every bus but `ui`: one breath and one note are all that is left
// What a chapter sounds like (rooms, beds, machines, small life, score, cinematics) lives in its scape: city.js for chapter 1, suburb.js for chapter 2, metro.js for chapter 3, country.js for chapter 4, road.js for chapter 5, foundry.js for chapter 6, signal.js for chapter 7, garden.js for chapter 8, evolution.js for chapter 9, cold.js for the prologue. A scape may also answer `foot land shell hit tread bark voice radio mute` (true = handled there) and set `air hear thin` (how far treble carries, m; how far away a source is still placed by ear, m; how much a wall takes, 0..1).
// Mix levels live in tools/audio/build.py (loudness table); numbers here are only context: distance, state, variation.
import { Bank } from './bank.js'; import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js';
const BUSES = ['weapons', 'enemies', 'world', 'ambience', 'music', 'ui', 'voice', 'warn'];
const LIMIT = { gun: 4, tail: 3, handling: 5, casing: 5, impact: 9, ricochet: 3, whiz: 4, efire: 9, efar: 6, signal: 3, call: 3, breath: 2, wind: 4, war: 3, small: 3, sick: 3, claw: 9, estep: 5, step: 4, body: 4, feedback: 4, warn: 2, heavy: 5, voice: 2, story: 8, title: 1, phone: 1, misc: 16, mada: 14, bird: 4, herd: 3, hoof: 7, titan: 6, ping: 2, rustle: 3, build: 5, stalk: 7, drop: 3, lamp: 14, post: 9, leave: 12, relay: 7, learn: 1, home: 2, busy: 3, still: 1, blow: 4, arm: 3 }, MAXV = 56; // simultaneous voices per group
const SURF = { metal: 'metal', concrete: 'concrete', wood: 'wood', glass: 'glass' }, STEP = { metal: 'metal', concrete: 'stone', wood: 'wood' }; // anything else is the shared floor: city.js says what it is made of
const BEAT = .64, CARRY = new Set(['ui', 'voice', 'warn', 'music']), SIGNAL = { spot: 'spot', flank: 'flank', cover: 'flank', reload: 'reload', hurt: 'hurt', mandown: 'down', lost: 'lost' };

class AudioEngine {
  constructor(G, scape = city) {
    this.G = G; this.scape = scape; this.air = scape.air || 42; this.hear = scape.hear || 45; this.thin = scape.thin ?? 1; this.bank = new Bank(G.assetBase + 'audio/', G.mobile ? 24000 : 0, scape.bank); this.ctx = null; this.on = false; this.voices = []; this.last = new Map(); this.count = {}; this.heard = {}; /* asked for / actually started: read by tools/dev/audio */ this.loops = new Map(); this.occ = new WeakMap();
    this.rooms = this.scape.rooms; this.room = {}; this.want = {}; for (const r of this.rooms) this.room[r] = this.want[r] = r === this.scape.start ? 1 : 0; this.timers = {}; this.duckWarn = 0; this.still = this.stillT = 0; this.warnEnd = 0; this.callEnd = 0; this.out = 0; this.hush = 0; this.wake = false; this.story = ''; this.hesEnd = -9; this.hesD = 0; this.breath = new WeakMap(); this.calls = new WeakMap(); this.spots = [0, 1, 2, 3, 4].map(() => ({ x: 0, y: 0, z: 0 })); this.lateQ = []; this.heat = 0; this.calm = 9; this.layer = {}; this.duckGun = 0; this.duckRadio = 0; this.radioEnd = 0; this.t5 = 0; this.t10 = 0; this.rays = 0; this.impacts = 0; this.shots = 0; this.lastShot = -9; this.lastHit = -9; this.hitRank = 0; this.beatT = 0; this.pend = {}; this.done = false; this.dead = false; this.sigT = {};
    this.v = new G.THREE.Vector3(); this.bedKeys = new Set(this.scape.loops.filter(l => l[1] === 'ambience').map(l => l[0])); this.up = new G.THREE.Vector3(); this.fw = new G.THREE.Vector3(); this.tmp = new G.THREE.Vector3();
    const L = G.layout.lights || [], at = l => ({ x: l.p[0], y: l.p[1], z: l.p[2] }); this.lamps = L.filter(l => l.type === 'strip').map(at); this.fires = L.filter(l => l.type === 'fire').map(at); this.bind(); this.dom(); if (!G.TEST) this.bank.load().then(() => this.startLoops());
  }
  // ---------------------------------------------------------------- lifecycle
  resume() {
    try {
      if (!this.ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; let c; try { c = new C({ sampleRate: 48000, latencyHint: 'interactive' }); } catch { c = new C(); } this.attach(c); }
      this.on = true; this.bank.load().then(() => this.startLoops()); clearTimeout(this.offT); this.ctx.resume?.().catch(() => { }); const t = this.ctx.currentTime, v = this.vol.gain; v.cancelScheduledValues(t); v.setTargetAtTime(this.volume(), t, .06);
      if (this.done) { this.done = false; this.dead = false; this.heat = 0; }
    } catch (e) { console.warn('audio off:', e.message); this.ctx = null; this.on = false; }
  }
  pause() { if (!this.ctx) return; const t = this.ctx.currentTime; this.vol.gain.cancelScheduledValues(t); this.vol.gain.setTargetAtTime(0, t, .025); clearTimeout(this.offT); this.offT = setTimeout(() => { this.on = false; this.ctx.suspend?.().catch(() => { }); }, 130); }
  volume() { return clamp(this.G.settings.volume ?? .8, 0, 1) ** 1.6; }
  attach(ctx) { // builds the graph on any BaseAudioContext (tests pass an OfflineAudioContext)
    const x = this.ctx = ctx, gain = (v = 1) => { const g = x.createGain(); g.gain.value = v; return g; }; this.voices.length = 0; this.loops.clear(); this.layer = {}; this.bus = {}; this.duck = {};
    this.vol = gain(this.volume()); this.vol.connect(x.destination);
    const clip = x.createWaveShaper(), n = 4097, c = new Float32Array(n); for (let i = 0; i < n; i++) { const v = (i / (n - 1) * 2 - 1), a = Math.abs(v); c[i] = Math.sign(v) * (a < .8 ? a : .8 + .17 * Math.tanh((a - .8) / .17)); } clip.curve = c; clip.connect(this.vol);
    const dyn = (th, knee, ratio, a, r, out, mk) => { const d = x.createDynamicsCompressor(); d.threshold.value = th; d.knee.value = knee; d.ratio.value = ratio; d.attack.value = a; d.release.value = r; const g = gain(mk); d.connect(g).connect(out); return d; };
    this.lim = dyn(-2.5, 1, 20, .001, .07, clip, .865); this.glue = dyn(-13, 10, 2.4, .022, .16, this.lim, .723); // trims cancel the node's built-in make-up gain (tools/dev/audio/makeup.mjs). Slow glue attack lets the first 20 ms of a shot through
    const pre = this.pre = gain(.88); pre.connect(this.glue); this.muffle = x.createBiquadFilter(); this.muffle.type = 'lowpass'; this.muffle.frequency.value = 20000; this.muffle.Q.value = .4; this.muffle.connect(pre);
    for (const b of BUSES) { const g = this.bus[b] = gain(), d = this.duck[b] = gain(); g.connect(d); d.connect(CARRY.has(b) ? pre : this.muffle); }
    this.send = gain(); this.wet = gain(.8); this.wet.connect(this.muffle); this.roomIn = {}; for (const r of this.rooms) { this.roomIn[r] = gain(this.room[r]); this.send.connect(this.roomIn[r]); } this.conv = {}; this.panner(0, 0, 0, true); /* makes the browser load its HRTF set now, not on the first shot */ if (this.bank.snd.size) this.startLoops();
  }
  // room impulses must match the context's rate, and phones decode at 24 kHz
  atRate(b) {
    const x = this.ctx, k = b.sampleRate / x.sampleRate; if (k === 1) return b; const n = Math.max(1, Math.round(b.length / k)), o = x.createBuffer(b.numberOfChannels, n, x.sampleRate);
    for (let c = 0; c < b.numberOfChannels; c++) { const s = b.getChannelData(c), d = o.getChannelData(c); for (let i = 0; i < n; i++) { const p = i * k, j = p | 0, f = p - j; d[i] = ((s[j] || 0) * (1 - f) + (s[j + 1] || 0) * f) * k; } } return o;
  }
  startLoops() { // called when both the context and the bank exist; safe to call twice
    if (!this.ctx || this.loops.size) return; const x = this.ctx, t0 = this.t0 = x.currentTime + .12;
    for (const r of this.rooms) { const ir = this.bank.get('ir_' + r)?.[0]; if (!ir) continue; const c = x.createConvolver(), g = x.createGain(); c.normalize = false; c.buffer = this.atRate(ir.b); g.gain.value = ir.g; this.roomIn[r].connect(c).connect(g).connect(this.wet); this.conv[r] = c; }
    for (const [name, bus] of [...this.scape.loops, ['carrier', 'ui']]) this.loop(name, name, bus, t0);
    for (const [key, name, bus, ears] of this.scape.spatial) this.loop(key, name, bus, key === 'tube1' || key === 'fire1' ? t0 + 1.7 : t0, true, ears); this.beds(1, true);
  }
  loop(key, name, bus, t, spatial, ears) {
    const s = this.bank.get(name)?.[0]; if (!s) return; const x = this.ctx, src = x.createBufferSource(), g = x.createGain(), lp = x.createBiquadFilter(); src.buffer = s.b; src.loop = true; g.gain.value = 0; lp.type = 'lowpass'; lp.frequency.value = 20000; lp.Q.value = .3; src.connect(lp).connect(g); let p = null;
    if (spatial) { p = this.panner(0, 0, 0, !!ears); g.connect(p).connect(this.bus[bus]); const w = x.createGain(); w.gain.value = .2; p.connect(w).connect(this.send); } else g.connect(this.bus[bus]); src.start(t); this.loops.set(key, { g, lp, p, k: s.g, v: 0, src, f: 20000 });
  }
  setLoop(key, v, tau = .25, at) { const l = this.loops.get(key); if (!l || Math.abs(l.v - v) < .003 && (v || !l.v)) return; l.v = v; l.g.gain.setTargetAtTime(v * l.k, at ?? this.ctx.currentTime, tau); }
  tone(key, f, tau = .15) { const l = this.loops.get(key); if (!l || Math.abs(l.f - f) < f * .02) return; l.f = f; l.lp.frequency.setTargetAtTime(Math.min(20000, f), this.ctx.currentTime, tau); }
  // seconds until the next beat (or multiple of q seconds) at least `min` away: stings land on the score's grid
  toBeat(min = 0, q = BEAT) { if (!this.ctx || this.t0 === undefined) return min; const t = this.ctx.currentTime + min; return this.t0 + Math.ceil((t - this.t0) / q) * q - this.ctx.currentTime; }
  // ---------------------------------------------------------------- voices
  panner(px, py, pz, hrtf) { const p = this.ctx.createPanner(); p.panningModel = hrtf ? 'HRTF' : 'equalpower'; p.distanceModel = 'linear'; p.rolloffFactor = 0; this.place(p, px, py, pz); return p; }
  place(p, a, b, c) { if (p.positionX) { p.positionX.value = a; p.positionY.value = b; p.positionZ.value = c; } else p.setPosition(a, b, c); }
  pick(name, a) { const n = a.length; if (n < 2) return 0; const l = this.last.get(name) || [-1, -1]; let i; do i = Math.random() * n | 0; while (i === l[0] || n > 3 && i === l[1]); l[1] = l[0]; l[0] = i; this.last.set(name, l); return i; } // random, never the last one (or two)
  // occlusion 0 open .. 1 blocked: a direct ray, then one over the top. Cached per source and rate limited.
  occlusion(pos, key) {
    const e = this.G.camera.position, t = this.G.time.t; let c = key && this.occ.get(key); if (c && t - c.t < .2) return c.v; if (this.rays > 7) return c ? c.v : .4; this.rays++;
    const a = this.tmp.set(pos.x, pos.y, pos.z), d = a.distanceTo(e); if (d < 1.2) return 0; a.x += (e.x - a.x) / d * .12; a.y += (e.y - a.y) / d * .12; a.z += (e.z - a.z) / d * .12; // start just off the surface that was hit
    let v = 0; if (!this.G.physics.clear(e, a)) { this.v.set((e.x + a.x) / 2, 3.4, (e.z + a.z) / 2); v = this.G.physics.clear(e, this.v) && this.G.physics.clear(this.v, a) ? .5 : 1; } if (key) { if (!c) this.occ.set(key, c = {}); c.v = v; c.t = t; } return v;
  }
  /** o: {pos, bus, group, gain, rate, vary (pitch +-), ref, max, hrtf, send, key, delay, pan, lp, occ:false, from (start inside the sound), late:true (still loading? start as soon as it is there, at the right place)} */
  play(name, o = {}) {
    const n = this.count; n[name] = (n[name] || 0) + 1; if (!this.on || !this.ctx) return null; const set = this.bank.get(name); if (!set) { if (o.late) this.lateQ.push([name, { ...o, late: false }, this.ctx.currentTime]); return null; }
    const x = this.ctx, G = this.G, group = o.group || 'misc'; let g = (o.gain ?? 1) * (o.flat ? 1 : 10 ** (rnd(-.7, .7) / 20)), fc = o.lp || 20000, d = 0, send = o.send ?? .12, pan = null;
    if (o.pos) {
      const c = G.camera.position; d = Math.hypot(o.pos.x - c.x, o.pos.y - c.y, o.pos.z - c.z); if (d > (o.max || 70)) return null; const ref = o.ref || 3; g *= ref / Math.max(ref, d) * (1 - smooth((o.max || 70) * .7, o.max || 70, d));
      const k = o.occ === false ? 0 : this.occlusion(o.pos, o.key) * this.thin; fc = Math.min(fc, 20000 * Math.exp(-d / this.air)) * lerp(1, .11, k); g *= lerp(1, .5, k); send *= 1 + Math.min(3, d / 10) + k; if (g < .0012) return null;
    }
    let same = 0, old = null; for (const v of this.voices) if (v.group === group && !v.dying) { same++; if (!old) old = v; } if (same >= (LIMIT[group] || 6)) this.kill(old, .02);
    if (this.voices.length >= MAXV) { if (group === 'casing' || group === 'drip' || group === 'estep' || group === 'step') return null; const q = this.voices.find(v => !v.dying && v.group !== 'gun' && v.group !== 'feedback'); if (q) this.kill(q, .02); }
    const s = set[o.take ?? this.pick(name, set)], src = x.createBufferSource(), a = x.createGain(), nodes = [src, a], at = x.currentTime + (o.delay || 0); src.buffer = s.b; src.playbackRate.value = (o.rate || 1) * (1 + rnd(-1, 1) * (o.vary ?? .025)); a.gain.value = g * s.g; let tail = src;
    if (fc < 16000) { const f = x.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.max(220, fc); f.Q.value = .3; tail.connect(f); tail = f; nodes.push(f); } if (o.radio) { const q = (type, f, Q, g = 0) => { const b = x.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = Q; b.gain.value = g; tail.connect(b); tail = b; nodes.push(b); }, c = x.createWaveShaper(); q('highpass', 380, .7); q('peaking', 1700, 1, 7); c.curve = this.dirt ||= Float32Array.from({ length: 1025 }, (_, i) => Math.tanh((i / 512 - 1) * 2.6) / 1.35); tail.connect(c); tail = c; nodes.push(c); q('lowpass', 3500, .8); } /* a handset, for whoever is too far away to be heard */ tail.connect(a); tail = a;
    if (o.pos) { const p = this.panner(o.pos.x, o.pos.y, o.pos.z, o.hrtf && d < this.hear); tail.connect(p); tail = p; nodes.push(p); pan = p; } else if (o.pan && x.createStereoPanner) { const p = x.createStereoPanner(); p.pan.value = o.pan; tail.connect(p); tail = p; nodes.push(p); }
    tail.connect(this.bus[o.bus || 'world']); if (send > .001) { const w = x.createGain(); w.gain.value = send; tail.connect(w).connect(this.send); nodes.push(w); }
    const v = { src, g: a, p: pan, group, key: o.key, end: at + (s.b.duration - (o.from || 0)) / src.playbackRate.value, dying: false }; src.onended = () => { for (const q of nodes) q.disconnect(); const i = this.voices.indexOf(v); if (i >= 0) this.voices.splice(i, 1); }; src.start(at, o.from || 0); this.voices.push(v); this.heard[name] = (this.heard[name] || 0) + 1; return v;
  }
  kill(v, tau = .02) { if (!v || v.dying) return; v.dying = true; const t = this.ctx.currentTime; v.g.gain.cancelScheduledValues(t); v.g.gain.setTargetAtTime(0, t, tau); try { v.src.stop(t + tau * 6); } catch { } }
  // ---------------------------------------------------------------- events
  bind() {
    const G = this.G, E = G.events, on = (n, f) => E.on(n, p => { try { f(p || {}); } catch (e) { if (!this.warned) { this.warned = true; console.warn('audio event', n, e.stack); } } }), now = () => this.ctx?.currentTime || 0, sg = id => id === 'shotgun', H = { bus: 'weapons', group: 'handling' };
    on('weapon:fire', p => {
      const s = sg(p.id), t = now(), gap = t - this.lastShot, burst = gap < .22; this.lastShot = t; this.shots = burst ? this.shots + 1 : 0; this.duckGun = 1; this.stir(this.live ? .03 : 0, .62);
      this.play(s ? 'shotgun' : 'carbine', { bus: 'weapons', group: 'gun', gain: burst ? .93 : 1.05, vary: .02, send: .05 });
      // One tail at a time: each round chokes the previous tail, so full auto keeps a steady roar and only the last round rings out.
      if (this.shotTail) this.kill(this.shotTail, .035); this.shotTail = this.play(`tail_${s ? 's' : 'c'}_${this.scape.tail(this)}`, { bus: 'weapons', group: 'tail', gain: burst ? .8 : 1, send: 0 });
      if (!s && p.mag > 0 && p.mag <= 6) this.play('dry', { ...H, gain: 1.1 + (6 - p.mag) * .16, rate: 1.05 + (6 - p.mag) * .05, vary: 0, send: 0 }); // follower rattle: the magazine is nearly empty
    });
    on('weapon:dry', () => this.play('dry', { ...H, gain: 1.5 }));
    on('weapon:reload', p => { if (p.step === 'start' || p.step === 'end') this.play('rustle', { ...H, gain: 1.6, send: .06 }); else if (/^(magout|magdrop|magin|slap|bolt|boltfwd|shell|pump)$/.test(p.step)) this.play(p.step, { ...H, send: .06 }); });
    on('weapon:switch', p => this.play('switch', { ...H, rate: sg(p.id) ? .9 : 1.03 }));
    on('weapon:ads', p => this.play(p.on ? 'adson' : 'adsoff', { ...H, send: .02 }));
    on('weapon:shell', p => this.scape.shell?.(this, p) || this.play(sg(p.id) ? 'hull' : p.surface === 'metal' ? 'case_metal' : 'case_stone', { pos: p.pos, group: 'casing', ref: 1.6, max: 14, vary: .06, occ: false, send: .08 }));
    on('impact', p => {
      if (this.impacts++ > 3 || this.scape.hit?.(this, p)) return; const s = this.scape.glass(this, p.point) ? 'glass' : SURF[p.surface] || 'concrete', own = p.source === 'player'; this.play('imp_' + s, { pos: p.point, group: 'impact', ref: 3.5, max: 60, vary: .07, gain: own ? .85 : 1.05, send: .16 }); // a shotgun blast lands 8 pellets in a frame: four are plenty
      const g = p.dir && p.normal ? Math.abs(p.dir.x * p.normal.x + p.dir.y * p.normal.y + p.dir.z * p.normal.z) : 1; if (s !== 'wood' && Math.random() < (g < .45 ? .4 : .09)) this.play('ricochet', { pos: p.point, group: 'ricochet', ref: 4, max: 55, vary: .14, hrtf: true, send: .2, delay: .004 });
    });
    on('bullet:whiz', p => this.play('whiz', { pos: p.point, group: 'whiz', ref: 1.2, max: 8, gain: clamp(1.25 - p.dist * .35, .4, 1.1), vary: .09, hrtf: true, occ: false, send: .05 }));
    on('slide:load', () => { this.play('magin', { ...H, gain: 1.25, rate: 1.06, send: .08 }); this.play('bolt', { ...H, gain: 1.1, delay: .09, send: .08 }); }); on('ammo:get', () => { this.play('magin', { ...H, gain: .8, send: .06 }); }); on('ammo:land', p => { if (!p.wet) this.play('magdrop', { pos: p.pos, bus: 'world', ref: 3, max: 25, vary: .08, send: .15 }); });
    on('enemy:hit', p => {
      const k = this.kind(p.enemy), t = now(), rank = p.killed ? 3 : p.part === 'head' ? 2 : 1, o = { bus: 'ui', group: 'feedback', send: 0, vary: .012 }, w = { pos: p.point, group: 'impact', ref: 4, max: 50, vary: .06, occ: false }, sh = /shield/.test(p.part || '') || p.shield, shrug = (sh || k === 'reaper' && (p.enemy?.lastHit?.kind || p.kind) !== 'weak') && !p.killed; // the shield or a plate took it: dull tick, loud armour
      if (t - this.lastHit > .045 || rank > this.hitRank) { this.lastHit = t; this.hitRank = rank; if (rank === 3) { this.play('kill', o); this.play(p.part === 'head' ? 'head' : 'hit', o); } else this.play(rank === 2 ? 'head' : 'hit', shrug ? { ...o, gain: .45, rate: .8 } : o); }
      if (this.impacts++ < 4) { if (sh) this.play('shield_hit', w); else { this.play('imp_body', w); if (shrug || p.part !== 'limb' && Math.random() < .55) this.play('armour', { ...w, gain: shrug ? 1.8 : 1, rate: shrug ? .8 : 1 }); } } this.stir(.05, .9);
    });
    on('enemy:hit', p => { if (!p.killed || p.melee) return; const w = { pos: p.point, group: 'blow', ref: 9, max: 60, vary: .06, occ: false, send: .12 }; this.play('imp_body', { ...w, gain: 1.7, rate: .52 }); this.play('imp_metal', { ...w, gain: .9, rate: .6, delay: .012 }); }); // the last round lands heavier than the rest
    const E3 = (e, p, up, o) => { const q = e ? this.above(e, up) : p; return q && { pos: q, bus: 'enemies', group: 'heavy', key: e, vary: .04, send: .2, ...o }; };
    on('enemy:death', p => {
      const e = p.enemy, k = this.kind(e); for (const v of this.voices) if (v.key === e && /signal|warn|call|breath/.test(v.group)) this.kill(v, .012); const c = this.calls.get(e); if (c?.v || c && !c.done) { this.callEnd = 0; c.done = true; this.play('sc_cut', { ...E3(e, p.pos, 2), ref: 8, occ: false }); } // the call dies with the machine, and you hear it die
      if (k === 'reaper') { this.warnEnd = 0; this.play('rp_death', { ...E3(e, p.pos, 1.4), ref: 9, max: 90, occ: false }); return; } this.play(k === 'scout' ? 'sc_fall' : k === 'hunter' ? 'hn_fall' : this.scape.fell?.[k] || 'm_fall', { ...E3(e, p.pos, .9), group: 'body', ref: 4, max: 46 });
    });
    on('enemy:fire', p => {
      const q = p.pos || p.enemy?.pos; if (!q) return; const k = this.kind(p.enemy), big = k === 'reaper' || p.heavy; if (k === 'hunter') return; if (big) { if (now() - (this.rpT ?? -9) < .05) return; this.rpT = now(); } const c = G.camera.position, d = Math.hypot(q.x - c.x, q.z - c.z), f = smooth(12, 38, d) * Math.PI / 2, o = { pos: q, bus: 'enemies', key: p.enemy, vary: .035, max: 130 };
      if (Math.cos(f) > .05) this.play(big ? 'rp_near' : 'sn_near', { ...o, group: 'efire', ref: big ? 7 : 5.5, gain: Math.cos(f), hrtf: true, send: .13 }); if (Math.sin(f) > .05) this.play(big ? 'rp_far' : 'sn_far', { ...o, group: 'efar', ref: big ? 18 : 14, gain: Math.sin(f), send: .06 }); this.stir(d < 45 ? big ? .1 : .05 : .03, big ? 1.05 : .9);
    });
    on('reaper:fire', p => E.emit('enemy:fire', { enemy: p.enemy || this.one('reaper'), pos: p.pos || this.above(p.enemy || this.one('reaper'), 1.7), heavy: true }));
    // what the game calls a bark is a machine talking to other machines: chimes, clicks, a ratchet. Never a word
    on('enemy:bark', p => {
      const t = now(), e = p.enemy, y = SIGNAL[p.type], k = this.kind(e); if (!y || !e?.pos || k === 'scout' || this.scape.bark?.(this, p)) return; const T = this.sigT; if (y !== 'hurt' && t - (T.any || -9) < .55 || t - (T[y] || -9) < (y === 'hurt' ? .35 : 1.3)) return; T.any = T[y] = t; if (y !== 'lost') this.stir(.1, .5);
      const name = k === 'hunter' ? y === 'spot' || y === 'flank' ? 'hn_spot' : null : k === 'reaper' ? null : k === 'broken' ? 'bk_voice' : 'sn_' + y; if (name) this.play(name, { pos: this.above(e, k === 'hunter' ? .7 : 1.6), key: e, bus: 'enemies', group: 'signal', ref: 5, max: 65, vary: .015, hrtf: true, send: .2 });
    });
    on('enemy:step', p => {
      const k = p.heavy ? 'reaper' : this.kind(p.enemy), q = p.pos || p.enemy?.pos; if (!q || k === 'scout' || this.scape.tread?.(this, p, k, q)) return; const o = { pos: q, bus: 'enemies', key: p.enemy };
      if (k === 'reaper') this.play('rp_step', { ...o, group: 'heavy', ref: 6, max: 56, vary: .05, send: .22 }); else if (k === 'hunter') this.play('hn_claw', { ...o, group: 'claw', ref: 3, max: 32, vary: .1, hrtf: true, send: .2, gain: this.out > .5 ? .7 : 1 }); else this.play(k === 'broken' ? 'bk_step' : 'sn_step', { ...o, group: 'estep', ref: 2.6, max: 26, vary: .05 });
    });
    // Scout, Hunter
    on('scout:spot', p => p.enemy && this.scape.call(this, p.enemy, G.time.t, true)); on('scout:call', p => { const c = this.calls.get(p.enemy); if (c) c.done = true; const q = p.enemy ? this.above(p.enemy, 2.2) : p.pos; if (q) this.play('sc_done', { pos: q, bus: 'warn', group: 'call', key: p.enemy, ref: 14, max: 90, vary: 0, occ: false, send: .15, delay: .02 }); this.stir(.3, .8); });
    on('hunter:leap', p => { const e = p.enemy; if (e) this.play('hn_leap', { ...E3(e, p.pos, .8), ref: 6, max: 44, hrtf: true, occ: false }); this.stir(.12, 1); });
    // the Reaper. Its charge is a warning first and a sound second: own bus, no occlusion, and everything else steps back while it lasts
    const charge = p => { const e = p.enemy, q = e ? this.above(e, 1.7) : p.pos, d = p.t || p.dur || 1.6; if (!q || now() < this.warnEnd - .3) return; this.stir(.25, 1.1); this.warnEnd = now() + d; this.warnV = this.play('rp_charge', { pos: q, bus: 'warn', group: 'warn', key: e, ref: 16, max: 90, rate: clamp(1.6 / d, .5, 2), vary: 0, hrtf: true, occ: false, send: .1 }); };
    on('reaper:charge', charge); on('heavy:windup', charge); const plate = p => { const q = p.pos || p.point || p.enemy && this.above(p.enemy, 1.5); if (q) this.play('rp_plate', { ...E3(null, q), ref: 9, max: 70, occ: false }); }; on('reaper:plate', plate); on('heavy:plate', plate);
    const stagger = p => { this.warnEnd = 0; for (const v of this.voices) if (v.group === 'warn' && (!p.enemy || v.key === p.enemy)) this.kill(v, .02); const o = E3(p.enemy, p.pos, 1.3, { ref: 8, max: 70, occ: false }); if (o) this.play('rp_stagger', o); }; on('heavy:stagger', stagger); on('reaper:stagger', stagger);
    on('heavy:bash', p => { const o = E3(p.enemy, p.pos, 1, { ref: 6, max: 40, occ: false }); if (o) { this.play('rp_step', { ...o, gain: 1.7 }); this.play('imp_metal', o); } });
    // what AXIOM learned to build
    on('shield:break', p => { const o = E3(p.enemy, p.pos, 1.3, { ref: 7, max: 60, occ: false }); if (o) this.play('shield_break', o); });
    on('flush:drop', p => { if (p.pos) { this.flush = { x: p.pos.x, y: p.pos.y, z: p.pos.z, t: G.time.t, n: 0 }; this.play('emp_bounce', { pos: this.flush, bus: 'enemies', ref: 5, max: 50, rate: .8, occ: false }); } }); on('flush:burst', p => { this.flush = null; if (p.pos) this.play('flush_burst', { pos: p.pos, bus: 'world', ref: 7, max: 80, occ: false, send: .25 }); });
    // pulse grenade
    on('emp:throw', () => this.play('emp_throw', { ...H, send: .05 })); on('emp:none', () => this.play('emp_none', { bus: 'ui', send: 0, vary: 0 })); on('emp:bounce', p => this.play('emp_bounce', { pos: p.pos, ref: 3, max: 40, vary: .05, send: .2 }));
    on('emp:burst', p => { this.play('emp_burst', { pos: p.pos, bus: 'world', ref: 8, max: 90, occ: false, send: .3 }); let n = 0; for (const e of G.enemies.list) if (e.alive && e.stunT > 0 && n++ < 3) this.play('stun', { pos: this.above(e, 1.1), bus: 'enemies', key: e, ref: 4, max: 40, vary: .06, delay: .08 + n * .05, send: .15 }); this.duckGun = Math.max(this.duckGun, .8); this.stir(.1, .8); });
    on('player:slide', p => this.play('slide', { bus: 'world', group: 'step', vary: .05, send: .1, gain: p.surface === 'metal' ? .85 : 1, rate: p.surface === 'metal' ? 1.1 : 1 }));
    // the held breath: music, sirens, the whole city stop. Your own steps are left, and one thing a long way off. mission.js calls it, never more than two or three times in a chapter
    on('rat:plop', p => this.play('step_wet', { pos: p.pos, bus: 'world', group: 'small', ref: 2.2, max: 24, rate: 1.7, vary: .14, gain: .5, occ: false, send: .1 }));
    on('still', p => { this.stillT = p.t || 5; if (p.step !== false) this.play('lf_farstep', { bus: 'world', group: 'still', vary: .02, send: .2, occ: false, delay: p.at ?? (p.t || 5) * .55, ...(p.pos ? { pos: p.pos, ref: 26, max: 160 } : {}) }); }); on('still:end', () => { this.stillT = 0; this.still *= .3; });
    // people behind glass, and machines that have not seen you yet
    on('home:shut', p => { const o = { pos: p.pos, bus: 'world', group: 'home', ref: 6, max: 34, occ: false, vary: .04, send: .06 }; this.play(p.torch ? 'lf_switch' : 'lf_curtain', { ...o, gain: p.torch ? .8 : 1 }); if (now() > (this.homeT ?? -9) && Math.random() < .6) { this.homeT = now() + 9 + Math.random() * 8; this.play('lf_' + this.behind(p.who), { ...o, gain: .9, delay: .5 + Math.random() * .7, vary: .01 }); } });
    on('home:say', p => this.play('lf_' + (p.line || this.behind(p.who)), { pos: p.pos, bus: 'world', group: 'home', ref: 5, max: p.max || 26, occ: false, vary: .01, send: .05, gain: p.gain ?? .85 }));
    on('busy:scan', p => this.play('lf_scan', { pos: { x: p.pos.x, y: p.pos.y, z: p.pos.z }, key: p.enemy, bus: 'enemies', group: 'busy', ref: 4, max: 34, vary: .03 })); on('busy:heave', p => this.play('lf_heave', { pos: { x: p.pos.x, y: 1.4, z: p.pos.z }, bus: 'enemies', group: 'busy', ref: 7, max: 70, vary: .05, send: .2 }));
    on('busy:slip', p => { const o = { pos: { x: p.pos.x, y: 1.1, z: p.pos.z }, bus: 'enemies', group: 'busy', ref: 9, max: 85, vary: .05, send: .25 }; for (const v of this.voices) if (v.group === 'busy') this.kill(v, .05); this.play('lf_slip', o); });
    // the city going on without you: level/alive.js, level/small.js
    on('wind:gust', p => { const L = G.layout.alive; if (!L || L.ownWind || this.still > .6) return; const c = G.camera.position, near = (l, n) => l.filter(q => Math.abs(q[2] - c.z) < 30).sort((a, b) => (a[0] - c.x) ** 2 + (a[2] - c.z) ** 2 - (b[0] - c.x) ** 2 - (b[2] - c.z) ** 2).slice(0, n); let i = 0; for (const q of near(L.rattle || [], 2)) this.play('lf_rattle', { pos: { x: q[0], y: q[1], z: q[2] }, bus: 'world', group: 'wind', ref: 5, max: 34, occ: false, vary: .08, send: .15, gain: .75 * p.k, delay: .5 + i++ * .4 + Math.random() * .3 }); this.play('lf_flap', { pos: { x: c.x + 5 * (Math.random() < .5 ? -1 : 1), y: 2.8, z: c.z - 3 }, bus: 'world', group: 'wind', ref: 4, max: 30, occ: false, vary: .08, send: .1, gain: .6 * p.k, delay: .4 + Math.random() * .4 }); });
    on('sign:creak', p => this.play('lf_creak', { pos: p.pos, bus: 'world', group: 'wind', ref: 5, max: 26, occ: false, vary: .1, send: .12, gain: .5 + .6 * p.k }));
    on('war:guns', p => this.play('lf_gunfar', { pos: p.pos, bus: 'ambience', group: 'war', ref: 40, max: 200, occ: false, vary: .1, send: .2, gain: p.k, delay: p.delay })); on('power:out', p => this.play('lf_powerfar', { bus: 'ambience', group: 'war', pan: 0, vary: 0, send: .1, gain: .9, delay: p.delay }));
    on('war:above', p => { if (this.still > .6 || this.still === true) return; this.play('lf_above', { pos: p.pos, bus: 'ambience', group: 'war', ref: 16, max: 90, occ: false, vary: .08, send: .25, gain: .5 + .6 * p.k }); });
    on('birds:up', p => p.kind === 'raven' ? this.play('raven_up', { pos: { x: p.pos.x, y: p.pos.y + .8, z: p.pos.z }, bus: 'world', group: 'raven', ref: 11, max: 120, hrtf: true, occ: false, vary: .05, send: .25 }) : this.play('lf_pigeons', { pos: p.pos, bus: 'world', group: 'small', ref: 7, max: 60, occ: false, vary: .05, send: .2 })); on('rats:run', p => { if (p.mouse) return; this.play('lf_rats', { pos: { x: p.pos.x, y: .1, z: p.pos.z }, bus: 'world', group: 'small', ref: p.n > 4 ? 9 : 3, max: p.n > 4 ? 50 : 18, occ: false, vary: .06, send: .2, gain: p.n > 4 ? 1.3 : .8 }); if (p.n > 4) this.play('lf_rats', { pos: { x: p.to[0], y: .1, z: p.to[1] }, bus: 'world', group: 'small', ref: 7, max: 40, occ: false, vary: .08, send: .2, gain: 1.2, delay: 1.7 }); });
    on('lamp:sick', p => this.play('lf_lamp', { pos: p.pos, bus: 'world', group: 'sick', ref: 5, max: 30, occ: false, vary: .1, send: .15, gain: .4 + .6 * p.k })); on('cable:spark', p => this.play('lf_lamp', { pos: p.pos, bus: 'world', group: 'sick', ref: 4, max: 26, occ: false, vary: .12, send: .15, gain: .8 }));
    // the machine says what it has learned: out of its own chest, over the fight, and you can tell which one. Without one, it comes out of your own radio
    on('axiom:say', p => { const e = p.enemy; if (this.radioEnd > now() + .2 && !e) return; this.callEnd = Math.max(this.callEnd, now() + 2.4); this.play('ln_' + p.key, e ? { pos: this.above(e, 1.5), key: e, bus: 'warn', group: 'learn', ref: 13, max: 90, vary: 0, hrtf: true, occ: false, send: .16 } : { bus: 'ui', group: 'learn', vary: 0, send: .1, gain: .7 }); });
    on('strike', p => this.play('dodge', { bus: 'world', group: 'arm', rate: p.end ? .92 : 1.18, gain: .8, vary: .05, send: .06 }));
    on('strike:hit', p => { const w = { pos: p.pos, group: 'blow', ref: 4, max: 40, vary: .06, occ: false }; this.play('imp_metal', { ...w, gain: 1.5, rate: .72 }); this.play('imp_body', { ...w, gain: 1.6, rate: .7 }); });
    on('strike:finish', p => { const w = { pos: p.pos, group: 'blow', ref: 5, max: 50, vary: .05, occ: false, send: .15 }; this.play('rp_plate', { ...w, gain: 1.1, rate: 1.15 }); this.play('imp_body', { ...w, gain: 2, rate: .55 }); if (p.kind === 'core') { this.play('shield_break', { ...w, gain: .9, rate: .85 }); this.play('stun', { ...w, gain: 1, delay: .05 }); } this.duckGun = Math.max(this.duckGun, .45); });
    on('player:vault', p => { const w = { bus: 'world', group: 'step' }; this.play('jump', { ...w, vary: .04, gain: .9 }); this.play('land', { ...w, group: 'palm', gain: .55, rate: p.surface === 'metal' ? 1.25 : 1.4, delay: .07, vary: .05 }); this.play('dodge', { ...w, group: 'cloth', gain: .55, rate: .9, delay: .1, vary: .05, send: .05 }); });
    on('player:dodge', p => this.play('dodge', { bus: 'world', group: 'step', pan: clamp((p.side || 0) * .5, -.5, .5), vary: .03, send: .08 }));
    on('hesitate', p => this.hesitation(p.dur || .55));
    on('player:damage', p => { const f = p.from; if (f) for (const e of G.enemies.list) if (e.alive && this.kind(e) === 'hunter' && Math.hypot(e.pos.x - G.player.pos.x, e.pos.z - G.player.pos.z) < 3.4) { this.play('hn_bite', { ...E3(e, f, .8), ref: 4, max: 20, occ: false }); break; } this.play('hurt', { bus: 'ui', group: 'body', gain: clamp(.6 + (p.amount || 10) / 40, .6, 1.2), send: 0 }); this.duckGun = Math.max(this.duckGun, .7); this.stir(.25); });
    on('player:death', () => { this.dead = true; this.play('st_death', { bus: 'music', vary: 0, send: 0 }); this.play('bodyfall', { bus: 'world', group: 'body', delay: .35 }); for (const v of this.voices) if (v.group === 'call' || v.group === 'warn') this.kill(v, .1); });
    on('player:step', p => this.scape.foot?.(this, p) || this.play('step_' + (STEP[p.surface] || this.scape.floor(this)), { bus: 'world', group: 'step', gain: p.crouch ? .38 : p.sprint ? 1.5 : 1, rate: p.sprint ? .97 : 1, vary: .05, pan: p.foot ? .1 : -.1, send: .10 }));
    on('player:land', p => this.scape.land?.(this, p) || this.play('land', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 5, .4, 1.4), rate: p.surface === 'metal' ? .92 : 1 })); on('player:jump', () => this.play('jump', { bus: 'world', group: 'step' }));
    on('mission:radio', p => this.radio(p)); on('mission:stage', p => { this.pend.stage = p.stage; this.dead = false; if (p.stage === 0) { this.done = false; this.heat = 0; } }); on('mission:objective', () => { this.pend.obj = true; }); on('mission:checkpoint', () => { this.pend.check = true; });
    on('mission:respawn', () => { this.dead = false; this.heat = 0; this.quiet = true; this.callEnd = this.warnEnd = 0; });
    on('story:start', p => { this.story = p.id || 'opening'; this.wake = false; this.hush = 0; if (this.lineV) this.kill(this.lineV, .05); this.scape.story.start(this, this.story); }); on('story:line', p => this.speak(p, true)); on('story:shot', p => this.scape.story.shot(this, p.n)); on('story:blackout', () => this.scape.story.blackout(this));
    on('story:end', () => { const id = this.story; this.story = ''; this.lateQ.length = 0; if (this.lineV) this.kill(this.lineV, .08); this.scape.story.end(this, id); });
    on('mission:complete', () => { this.done = true; this.heat = 0; this.finale(); }); this.scape.bind(this, on);
    on('settings', p => { if (p.key === 'volume' && this.ctx && this.on) this.vol.gain.setTargetAtTime(this.volume(), now(), .03); });
  }
  dom() { document.addEventListener('pointerover', e => { if (this.on && e.target.closest?.('button') && !e.target.closest('button').contains(e.relatedTarget)) this.play('ui_hover', { bus: 'ui', send: 0 }); }); document.addEventListener('click', e => { if (this.on && e.target.closest?.('button')) this.play('ui_click', { bus: 'ui', send: 0 }); }); }
  // every line of the chapter is a sound called v_<line>. Who speaks decides how it reaches you: Kade is inside your own head, AXIOM is polite enough to knock, the emergency band has to be keyed
  radio(p) {
    const t = this.ctx?.currentTime || 0, o = { bus: 'ui', send: 0, vary: .01 }, band = /BAND/.test(p.who || '') || !!this.scape.radio?.(this, p), ax = p.who === 'AXIOM', wait = this.lineV && !this.lineV.dying ? clamp(this.lineV.end - t, 0, .7) : 0; if (wait >= .7) this.kill(this.lineV, .05); const dl = wait < .7 ? wait : .06; this.stopSq();
    if (band) this.play('sq_in', { ...o, delay: dl }); else if (ax) this.play('ax_in', { ...o, delay: dl }); const v = this.speak(p, false, dl + (band ? .16 : ax ? .34 : 0)); if (!v || !band) return; const left = v.end - t; this.sqOut = this.play('sq_out', { ...o, delay: left + .03 }); this.carrier(1, left);
  }
  stopSq() { if (this.sqOut) { this.kill(this.sqOut); this.sqOut = null; this.carrier(0, 0); } }
  speak(p, story, delay = 0) { if (!p.line) return null; if (this.lineV && !this.lineV.dying && story) this.kill(this.lineV, .06); const v = this.play('v_' + (this.scape.key?.(this, p) || p.line), { bus: 'voice', group: 'voice', vary: 0, send: 0, delay, flat: true, late: story, ...this.scape.voice?.(this, p, delay) }); if (v) { this.lineV = v; this.radioEnd = v.end; } return v; }
  carrier(level, dur) { const c = this.loops.get('carrier'); if (!c) return; const t = this.ctx.currentTime, g = c.g.gain; g.cancelScheduledValues(t); g.setTargetAtTime(c.k * level, t + .05, .03); if (dur) g.setTargetAtTime(0, t + dur, .03); }
  // everything drops away; a breath, one note. The buses are shut at once and opened again on the frame the machines remember what they are
  hesitation(dur) {
    if (!this.on || !this.ctx) { this.play('hes_tone'); return; } const t = this.ctx.currentTime; this.hesEnd = t + dur; for (const b of BUSES) if (b !== 'ui') { const g = this.duck[b].gain; g.cancelScheduledValues(t); g.setTargetAtTime(.012, t, .014); } this.wet.gain.setTargetAtTime(.05, t, .03);
    this.play('hes_tone', { bus: 'ui', group: 'title2', vary: 0, send: 0, flat: true }); this.play('hes_out', { bus: 'ui', vary: 0, send: 0, delay: Math.max(.05, dur - .3) });
  }
  kind(e) { const k = e?.role0 || e?.kind || 'sentinel'; return k === 'heavy' ? 'reaper' : k === 'trooper' ? 'sentinel' : k; }
  one(kind) { return this.G.enemies.list.find(e => e.alive && this.kind(e) === kind); }
  above(e, up, i = 3) { if (!e?.pos) return null; const q = this.spots[i]; q.x = e.pos.x; q.y = e.pos.y > .9 ? e.pos.y : e.pos.y + up; q.z = e.pos.z; return q; }
  finale() { // update() stops after this event, so everything that should still change is scheduled here
    if (!this.ctx) return; const t = this.ctx.currentTime; for (const [k, l] of this.loops) if (l.v && !this.bedKeys.has(k)) this.setLoop(k, 0, k.startsWith('m_') ? .35 : .6); this.layer = {}; this.muffle.frequency.setTargetAtTime(20000, t, .3); for (const b of BUSES) this.duck[b].gain.setTargetAtTime(1, t, .4); this.wet.gain.setTargetAtTime(.8, t, .1); this.scape.finale(this);
  }
  stir(a, cap = 1.15) { if (this.heat < cap) this.heat = Math.min(cap, this.heat + a); this.calm = 0; } // own fire alone never reaches the top layer
  // ---------------------------------------------------------------- per frame
  update(dt) {
    const G = this.G, M = G.mission; if (this.lateQ.length && this.on) this.late(); this.impacts = this.rays = 0; if (!this.on || !this.ctx || !dt) { this.pend = {}; return; } const x = this.ctx, t = x.currentTime, P = G.player, c = G.camera;
    const L = x.listener, f = this.fw.set(0, 0, -1).applyQuaternion(c.quaternion), u = this.up.set(0, 1, 0).applyQuaternion(c.quaternion), p = c.position; if (L.positionX) { L.positionX.value = p.x; L.positionY.value = p.y; L.positionZ.value = p.z; L.forwardX.value = f.x; L.forwardY.value = f.y; L.forwardZ.value = f.z; L.upX.value = u.x; L.upY.value = u.y; L.upZ.value = u.z; } else { L.setPosition(p.x, p.y, p.z); L.setOrientation(f.x, f.y, f.z, u.x, u.y, u.z); }
    if (this.pend.stage !== undefined || this.pend.obj || this.pend.check) { const s = this.pend.stage; if (s !== undefined) this.scape.stage?.(this, s); if (s > 0 && s < 5 && !this.quiet) this.play('st_stage', { bus: 'music', vary: 0, send: 0 }); if (!this.story && !this.scape.mute?.(this)) this.play(this.pend.check ? 'ui_checkpoint' : 'ui_objective', { bus: 'ui', send: 0, vary: 0, delay: .25 }); this.pend = {}; this.quiet = false; }
    // heartbeat under 38 % health, faster as it drops
    if (P.alive && P.health < 38) { if ((this.beatT -= dt) <= 0) { this.beatT = lerp(.58, .92, P.health / 38); this.play('heart', { bus: 'ui', group: 'body', send: 0, gain: lerp(1.25, .5, P.health / 38), vary: .01 }); } } else this.beatT = 0;
    this.duckGun = Math.max(0, this.duckGun - dt * (t - this.lastShot < .16 ? 0 : 1.7)); this.duckRadio = lerp(this.duckRadio, t < this.radioEnd ? 1 : 0, 1 - Math.exp(-dt * 7));
    const F = this.flush; if (F) { const a = G.time.t - F.t; if (a > 3) this.flush = null; else if (a > F.n * .12 + .5 * (1 - .82 ** F.n) * 1.2) { F.n++; this.play('flush_beep', { pos: F, bus: 'warn', ref: 7, max: 40, vary: 0, occ: false, rate: 1 + F.n * .02 }); } }
    if (this.hesEnd > 0) { if (t < this.hesEnd) return; this.hesEnd = -9; this.wet.gain.setTargetAtTime(.8, t, .08); this.duckGun = 0; }
    if ((this.t10 -= dt) > 0) return; const st = .066 - Math.min(0, this.t10); this.t10 = .066; this.stillT = Math.max(0, this.stillT - st); this.still = lerp(this.still, this.stillT > 0 ? 1 : 0, 1 - Math.exp(-st * (this.stillT > 0 ? 3.4 : 1.6)));
    const dw = this.duckWarn = Math.max(t < this.warnEnd ? 1 : t < this.callEnd ? .55 : 0, this.duckWarn - st * 3); this.hush = lerp(this.hush, this.story && !this.wake || this.done ? 0 : 1, 1 - Math.exp(-st * (this.story ? .7 : 2.2))); const dg = this.duckGun, dr = this.duckRadio, D = this.duck, set = (g, v, k) => g.gain.setTargetAtTime(v, t, k), a = dg > .9 ? .02 : .12; set(D.ambience, (1 - .55 * dg) * (1 - .35 * dr) * (1 - .5 * dw) * (1 - .93 * this.still), a); set(D.music, (1 - .32 * dg) * (1 - .45 * dr) * (1 - .5 * dw) * (1 - this.still), a); set(D.enemies, (1 - .14 * dr) * (1 - .35 * dw), .1); set(D.weapons, (1 - .1 * dr) * (1 - .3 * dw), .06); set(D.world, (1 - .18 * dg) * (1 - .1 * dr) * (1 - .45 * dw), a); set(D.voice, 1, .05); set(D.warn, 1, .05);
    const h = P.alive ? P.health : 0; this.muffle.frequency.setTargetAtTime(this.dead ? 520 : h < 40 ? 1100 + (h / 40) ** 1.6 * 15000 : 20000, t, .12); this.beds(st); this.scape.bodies(this, st); this.score(st, M); if (this.still < .3) this.scape.life(this, st);
  }
  beds(dt, snap) { // place
    const G = this.G, P = G.player, L = this.scape, x = P.pos.x, z = P.pos.z, t = this.ctx.currentTime, R = this.room, w = this.want, k = snap ? 1 : 1 - Math.exp(-dt * 5); for (const r of this.rooms) w[r] = 0; L.weights(this, x, z, w);
    for (const r of this.rooms) { R[r] += (w[r] - R[r]) * k; const v = R[r] < .004 ? 0 : Math.sqrt(R[r]); this.roomIn[r].gain.setTargetAtTime(v * (L.wet[r] || 1), t, .06); }
    L.beds(this, x, P.pos.y, z, t, dt); if ((this.t5 -= dt) > 0 && !snap) return; this.t5 = .3; const e = G.camera.position; // slower: nearest lamps, fires, machinery
    let a = null, b = null, da = 1e9, db = 1e9; for (const l of this.lamps) { const d = (l.x - e.x) ** 2 + (l.y - e.y) ** 2 + (l.z - e.z) ** 2; if (d < da) { b = a; db = da; a = l; da = d; } else if (d < db) { b = l; db = d; } } this.emit('tube0', a, 1.6, 14, this.hush); this.emit('tube1', b, 1.6, 14, this.hush); L.machines(this);
  }
  late() { const t = this.ctx.currentTime; for (let i = this.lateQ.length - 1; i >= 0; i--) { const [n, o, t0] = this.lateQ[i], s = this.bank.get(n); if (!s && t - t0 < 6) continue; this.lateQ.splice(i, 1); if (s && t - t0 < s[0].b.duration - .5) { const v = this.play(n, { ...o, delay: 0, from: Math.max(0, t - t0 - (o.delay || 0)) }); if (n === 'st_dream') this.dreamV = v; else if (o.group === 'voice') { this.lineV = v; this.radioEnd = v?.end || 0; } } } }
  emit(key, pos, ref, max, k = 1, open) { const l = this.loops.get(key); if (!l) return; if (!pos) return this.setLoop(key, 0, .5); const e = this.G.camera.position, d = Math.hypot(pos.x - e.x, pos.y - e.y, pos.z - e.z); if (d > max) return this.setLoop(key, 0, .4); const o = open ? 0 : this.occlusion(pos, pos) * this.thin, t = this.ctx.currentTime; this.place(l.p, pos.x, pos.y, pos.z); this.setLoop(key, k * ref / Math.max(ref, d) * (1 - smooth(max * .6, max, d)) * lerp(1, .5, o), .18); l.lp.frequency.setTargetAtTime(18000 * Math.exp(-d / (this.air - 2)) * lerp(1, .12, o) + 250, t, .15); }
  score(dt, M) { // threat -> music layers, entries land on the next beat
    this.calm += dt; let n = 0; const L = this.G.enemies.list || []; for (const e of L) if (e.alive) n++; this.live = n; if (this.calm > 2.5) this.heat = Math.max(0, this.heat - dt * (n ? .05 : .16)); let h = this.dead || this.done ? 0 : this.heat; if (M && !this.dead && !this.done) h = Math.max(h, this.scape.threat(this, M)); this.threat = h;
    const t = this.ctx.currentTime, b = this.t0 + Math.ceil((t - this.t0) / BEAT) * BEAT, lv = (k, v, q) => { const o = this.layer[k] || 0; if (Math.abs(o - v) < .04 && (v || !o)) return; this.layer[k] = v; this.setLoop(k, v, v > o ? q ? .5 : .22 : 1.6, Math.max(t, q ? this.t0 + Math.round((t - this.t0) / q) * q : b)); };
    this.scape.score(this, h, lv, M);
  }
  behind(who) { const a = { woman: ['woman1', 'woman2'], man: ['man1', 'man2'], child: ['child1', 'child2'], old: ['old1'] }[who] || ['woman1']; return a[Math.random() * a.length | 0]; }
  // ---- small helpers the scapes use
  every(key, dt, lo, hi) { const T = this.timers; if (T[key] === undefined) T[key] = rnd(.3, 1) * hi * .6; if ((T[key] -= dt) > 0) return false; T[key] = rnd(lo, hi); return true; }
  around(r0, r1, y) { const e = this.G.player.pos, a = rnd(6.283), r = rnd(r0, r1); return { x: e.x + Math.cos(a) * r, y, z: e.z + Math.sin(a) * r }; }
  at(p, dy = 0) { return p ? Array.isArray(p) ? { x: p[0], y: (p[1] || 0) + (dy || (p[1] ? 0 : 1.2)), z: p[2] } : p : { x: this.G.player.pos.x, y: 1.2, z: this.G.player.pos.z }; }
  spot(p, up) { const q = p.pos || p.enemy?.pos; return q ? { x: q.x, y: q.y < .6 ? q.y + up : q.y, z: q.z } : null; }
}
export async function createAudio(G) { try { return new AudioEngine(G, G.chapter === 0 ? (await import('./cold.js')).cold : G.layout.scape ? await G.layout.scape() : G.chapter === 9 ? (await import('./evolution.js')).evolution : G.chapter === 8 ? (await import('./garden.js')).garden : G.chapter === 7 ? (await import('./signal.js')).signal : G.chapter === 6 ? (await import('./foundry.js')).foundry : G.chapter === 5 ? (await import('./road.js')).road : G.chapter === 4 ? (await import('./country.js')).country : G.chapter === 3 ? (await import('./metro.js')).metro : G.chapter === 2 ? (await import('./suburb.js')).suburb : city); } catch (e) { console.warn('audio disabled:', e.message); return { update() { }, resume() { }, pause() { } }; } }
