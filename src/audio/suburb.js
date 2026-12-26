// The soundscape of chapter 2: a silence you listen to. Still water, a drip, one wind chime, and fog that swallows the top of every sound. You see 35 metres and hear 60, so every machine is somebody you have met by ear before you meet it.
// There are no birds in it. The last second of the chapter has one.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js';
// how much of each bed gets into each place, and through how much house (lowpass Hz)
const BED = {
  water: { tunnel: [.3, 1500], fog: [1, 20000], home: [.42, 520], school: [.2, 380], roof: [.16, 420], cab: [.05, 200] }, fogair: { tunnel: [.4, 700], fog: [1, 20000], home: [.22, 420], school: [.12, 300], roof: [.5, 20000], cab: [0, 300] },
  b_tunnel: { tunnel: [1, 20000], fog: [0, 700], home: [0, 700], school: [0, 700], roof: [0, 700], cab: [0, 700] }, b_home: { tunnel: [0, 700], fog: [0, 700], home: [1, 20000], school: [0, 700], roof: [0, 700], cab: [0, 700] },
  b_school: { tunnel: [0, 700], fog: [0, 900], home: [0, 700], school: [1, 20000], roof: [0, 700], cab: [.4, 700] }, b_roof: { tunnel: [0, 700], fog: [0, 700], home: [0, 700], school: [0, 700], roof: [1, 20000], cab: [.12, 400] },
};
const LAYERS = ['m_still', 'm_pulse', 'm_fight', 'm_circle', 'm_roof1', 'm_roof2', 'm_roof3'], BAR = 2.56, PASS = 40.96;
const CHIME = { x: 27.7, y: 2.4, z: 45.6 }, GATE = { x: -30.36, y: 1, z: 35.4 }, BOATS = [{ x: 6.2, y: .5, z: 34.6 }, { x: -24.8, y: .5, z: 40 }, { x: 25.6, y: .5, z: -34 }], PORCH = { x: 34, y: 2.2, z: -19.7 }, GUTTERS = [[-14.5, 50], [-14.5, 36], [-14.5, 22], [14.5, 50], [14.5, 36], [14.5, 22], [-14.5, -6], [-14.5, -21], [14.5, -6], [14.5, -21], [-34, 24], [34, 43], [34, -25]];
const SEA = [{ x: 60, y: -7.5, z: -70 }, { x: 22.5, y: -7.5, z: -85.3 }], TRIPS = [36, 84, 120]; // where the boat comes from; when the roof's music takes a step
const WHO = { PIP: 'pip', LENA: 'lena', TEO: 'teo', RANA: 'rana', IDRIS: 'idris', ILSE: 'ilse', 'MR. OYELARAN': 'oyelaran', OKORO: 'okoro' }, SET = new Set(['d_one', 'd_two']), CRY = { lena: 1.5, rana: 1.4, idris: 1.5, ilse: 1.5, oyelaran: 1.3, teo: 1.2 };
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .02, send: .25 }, H = { bus: 'weapons', group: 'clicker', vary: 0, send: .06 };
const inside = (q, x, z) => x > q.x0 && x < q.x1 && z > q.z0 && z < q.z1;
export const suburb = {
  bank: 'c2/', air: 32, hear: 80, thin: .5, // fog takes the treble much sooner than a street does
  rooms: ['tunnel', 'fog', 'home', 'school', 'roof', 'cab'], start: 'tunnel', wet: { tunnel: 1.2, fog: .7, home: .9, school: 1.1, roof: .55, cab: .8 },
  loops: [...Object.keys(BED).map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['tube0', 'tube', 'world'], ['tube1', 'tube', 'world'], ['scout0', 'sc_fly', 'enemies', true], ['scout1', 'sc_fly', 'enemies', true], ['button0', 'bt_fly', 'world', true], ['haul0', 'haul', 'enemies', true], ['house0', 'housework', 'world', true]],
  dry(A, x, z) { if (z > 60 || z < -65.2) return true; for (const q of A.G.layout.dry || []) if (inside(q, x, z)) return true; return false; },
  tail(A) { const R = A.room; return R.tunnel > .5 ? 'tunnel' : R.home > .5 ? 'home' : R.school + R.cab > .5 ? 'school' : 'fog'; },
  floor(A) { const R = A.room; return R.cab > .5 ? 'metal' : R.home > .5 ? 'wood' : R.school > .5 ? 'tile' : 'stone'; }, glass: () => false,
  // ---------------------------------------------------------------- what a boot, a bullet or a case meets. The flood is only outside and only at street height
  foot(A, p) {
    const q = A.G.player.pos, wet = !this.dry(A, q.x, q.z); if (p.surface !== 'wet' || !(wet || q.z < -70)) return false; const roof = !wet;
    A.play(roof ? 'step_roof' : p.sprint ? 'step_run' : 'step_wet', { bus: 'world', group: 'step', gain: p.crouch ? .34 : p.sprint ? 1.15 : 1, vary: .06, pan: p.foot ? .1 : -.1, send: .1 }); return true;
  },
  land(A, p) { const q = A.G.player.pos; if (p.surface !== 'wet' || this.dry(A, q.x, q.z)) return false; A.play('splash_land', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 5, .4, 1.3) }); return true; },
  shell(A, p) { if (!p.pos || p.pos.y > .15 || this.dry(A, p.pos.x, p.pos.z)) return false; A.play('case_water', { pos: p.pos, group: 'casing', ref: 1.6, max: 14, vary: .1, occ: false, send: .08, rate: p.id === 'shotgun' ? .8 : 1 }); return true; },
  hit(A, p) { if (p.surface !== 'wet' || p.point.y > .2 || this.dry(A, p.point.x, p.point.z)) return false; A.play('imp_water', { pos: p.point, group: 'impact', ref: 3.5, max: 55, vary: .08, gain: p.source === 'player' ? .8 : 1, occ: false, send: .16 }); return true; },
  // a machine that wades is the main thing you hear in this chapter. Sentinels are slow and motorised, Hunters are quick, thin and many
  tread(A, p, k, q) {
    if (k === 'reaper' || k === 'broken') return false; const wet = p.wet ?? !this.dry(A, q.x, q.z); if (!wet) return false; const h = k === 'hunter', e = p.enemy, v = p.speed || 2, soft = e?.turned ? .7 : 1;
    A.play(h ? 'hn_wade' : 'sn_wade', { pos: { x: q.x, y: .3, z: q.z }, bus: 'enemies', key: e, group: h ? 'claw' : 'estep', ref: h ? 9 : 10, max: h ? 58 : 66, vary: .07, hrtf: true, send: .07, gain: soft * clamp(.72 + v * .1, .75, 1.2) }); return true;
  },
  bark(A, p) { if (!p.enemy?.turned) return false; this.warm(A, p.enemy); return true; },
  warm(A, e) { const k = A.kind(e), n = 'tn_' + (k === 'hunter' || k === 'scout' ? k : 'sentinel'); A.play(n, { pos: A.above(e, k === 'hunter' ? .7 : 1.6), key: e, bus: 'enemies', group: 'warm', ref: 5, max: 45, vary: .01, hrtf: true, send: .25 }); },
  // people are where they stand. Never so far that a word is lost: past seven metres they only get no quieter
  voice(A, p, delay) {
    if (SET.has(p.line)) return null; const e = A.G.camera.position; let q = null, up = 1.5, ref = 4, far = 7; if (p.who === 'HOUSE') return { pos: this.near(e, PORCH, 8), ref: 5, max: 200, occ: false, send: .2, delay: delay + .85 };
    const b = A.G.people?.by[WHO[p.who]]; if (!b || b.state === 'gone' || b.state === 'carried') return b?.state === 'carried' ? { pan: .25, send: .06 } : null; if (b.kind === 'child') up = 1.2; if (b.low > .5) up *= .6; if (p.line === 'p_shout') { far = 14; ref = 12; }
    q = { x: b.pos.x, y: b.pos.y + up, z: b.pos.z }; if (Math.hypot(q.x - e.x, q.z - e.z) < .6) return { send: .1 }; return { pos: this.near(e, q, far), ref, max: 200, occ: false, send: .22 };
  },
  near(e, q, far) { const x = q.x - e.x, y = q.y - e.y, z = q.z - e.z, d = Math.hypot(x, y, z), k = d > far ? far / d : 1; return { x: e.x + x * k, y: e.y + y * k, z: e.z + z * k }; },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) {
    let left = 1; const D = A.G.layout.doors || {}; if (Math.abs(x) < 1.9) for (const [id, c] of [['stairLow', -62.2], ['stairTop', -68.2]]) { const k = smooth(2.3, 1.6, Math.abs(z - c)) * (1 - .45 * (D[id]?.open ?? 0)); w.cab += k; left -= k; }
    if (z < -65.2) { w.roof += left; return; } const t = smooth(57.5, 66, z); w.tunnel += left * t; left *= 1 - t; for (const q of A.G.layout.dry || []) { const i = Math.min(x - q.x0, q.x1 - x, z - q.z0, q.z1 - z); if (i > -.4) { const k = smooth(-.4, 1.1, i); w[q.id === 'school' ? 'school' : 'home'] += left * k; left *= 1 - k; } } w.fog += left;
  },
  beds(A, x, y, z, t, dt) {
    const R = A.room, hush = A.hush, m = A.G.mission; A.out = clamp(R.fog + R.roof, 0, 1); const home = m?.order?.length || 0; for (const k in BED) { let g = 0, f = 0; for (const r in R) { const b = BED[k][r]; g += R[r] * b[0]; f += R[r] * Math.log(b[1]); } if (k === 'b_school') g *= .4 + .2 * home; A.setLoop(k, g * hush * (k === 'water' ? 1 - .25 * (A.threat || 0) : 1), .4); A.tone(k, Math.exp(f), .2); } // the hall fills up
  },
  machines(A) {
    const G = A.G, m = G.mission, box = m?.flags?.box; A.emit('house0', box > 0 && box < 20 && !A.story ? PORCH : null, 8, 75, 1, true); const n = m?.order?.length ?? 0;
    if (A.saved === undefined || n < A.saved) A.saved = n; else if (n > A.saved) { A.saved = n; if (n < 3 && m.stage > 0) { A.play('st_safe', { ...M, delay: A.toBeat(.1) }); this.chirp(A, 'proud', 2.6); } }
    if (A.cabV && !m?.going) { A.kill(A.cabV, .05); A.cabV = null; A.play('cab_open', { bus: 'world', gain: .6, rate: 1.15 }); }
  },
  chirp(A, kind, delay = 0, o = {}) { const b = A.G.people?.by.button; if (!b || b.state === 'gone') return; A.play('bt_' + kind, { pos: { x: b.pos.x, y: b.alt || 2.2, z: b.pos.z }, bus: 'world', group: 'button', ref: 3.2, max: 60, vary: .02, hrtf: true, occ: false, send: .2, delay, ...o }); A.btT = A.G.time.t; },
  call: (A, m, T, start) => city.call(A, m, T, start), // a Scout's call is the same three seconds in every chapter
  // ---------------------------------------------------------------- everything that makes a noise by existing, 15 times a second
  bodies(A, dt) {
    const G = A.G, L = G.enemies.list || [], e = G.player.pos, T = G.time.t, P = G.people, quiet = !!A.story; let s0 = null, s1 = null, d0 = 1e9, d1 = 1e9, near = 1e9; A.hunters = 0;
    for (const m of L) {
      if (!m.alive) continue; const k = A.kind(m), d = Math.hypot(m.pos.x - e.x, m.pos.z - e.z), on = !(m.stunT > 0);
      if (m.turned) { if (m.turned < 3.1 && !m.cooked) { m.cooked = true; const v = A.play('hk_cook', { pos: A.above(m, k === 'hunter' ? .7 : 1.3), bus: 'enemies', group: 'cook', key: m, ref: 5, max: 45, vary: 0, hrtf: true, occ: false, send: .15 }); if (v) (A.riders ||= []).push([v, m, 1.2]); } else if (m.turned > 3.4) { m.cooked = false; const q = A.breath.get(m); if (q === undefined || T > q) { A.breath.set(m, T + rnd(2.6, 4.6)); if (q !== undefined) this.warm(A, m); } } if (k === 'scout') { if (d < d0) { s1 = s0; d1 = d0; s0 = m; d0 = d; } } continue; }
      near = Math.min(near, d); if (k === 'scout') { if (d < d0) { s1 = s0; d1 = d0; s0 = m; d0 = d; } else if (d < d1) { s1 = m; d1 = d; } city.call(A, m, T); continue; }
      const h = k === 'hunter'; if (h) A.hunters += smooth(40, 12, d); if (d > 62 || k === 'reaper' || k === 'broken') continue; const q = A.breath.get(m); if (q === undefined) { A.breath.set(m, T + (h ? rnd(.2, 1.6) : rnd(.8, 5))); continue; } if (T < q) continue;
      A.breath.set(m, T + (h ? rnd(1.6, 3.1) : rnd(5, 9.5))); if (!on || quiet) continue; // Hunters breathe. A Sentinel that has not seen you asks, every few seconds, whether anybody is there
      if (h) A.play('hn_breath', { pos: A.above(m, .7), bus: 'enemies', group: 'breath', key: m, ref: 9, max: 58, vary: .07, hrtf: true, send: .08 }); else if (!m.alerted) A.play('sn_hail', { pos: A.above(m, 1.6), bus: 'enemies', group: 'hail', key: m, ref: 11, max: 74, vary: .012, hrtf: true, send: .1 });
    }
    A.near = near; A.emit('scout0', s0 && A.above(s0, 2.2, 0), 10, 68, (s0?.stunT > 0 ? .2 : 1) * (s0?.turned ? .6 : 1)); A.emit('scout1', s1 && A.above(s1, 2.2, 1), 10, 68, s1?.stunT > 0 ? .2 : 1);
    if (A.riders) A.riders = A.riders.filter(([v, m, up]) => { if (v.dying || !m.alive || v.end < A.ctx.currentTime) { if (!m.alive) A.kill(v, .03); return false; } if (v.p) A.place(v.p, m.pos.x, m.pos.y + up, m.pos.z); return true; });
    this.boat(A, dt); this.taken(A, dt); if (P) this.folk(A, dt, P, e, T, quiet);
  },
  folk(A, dt, P, e, T, quiet) {
    const b = P.by.button; if (b && b.state !== 'gone') { const far = b.state === 'decoy' || A.lead; A.emit('button0', { x: b.pos.x, y: b.alt || 2.2, z: b.pos.z }, far ? 9 : 2.4, far ? 170 : 42, quiet && !far ? .3 : 1, true); const g = A.G.mission.target?.p, near = A.near < 17;
      if (!quiet && b.state === 'follow' && T - (A.btT ?? 0) > 7) { if (g !== A.btG) { A.btG = g; this.chirp(A, 'yes', .4); } else if ((near || A.threat > .45) && A.every('btscared', dt, 9, 20)) this.chirp(A, 'scared'); else if (!near && A.threat < .2 && A.every('btcurious', dt, 13, 30)) this.chirp(A, 'curious'); } } else A.emit('button0', null);
    let crying = null; for (const p of P.list) {
      if (p.kind === 'scout' || p.state === 'gone' || p.state === 'carried') continue; if (p.state === 'pinned') crying = p; if (!(p.speed > .5)) { p.stepN = .3; continue; } if ((p.stepN = (p.stepN ?? .4) + p.speed * dt) < (p.kind === 'child' ? .58 : p.kind === 'elder' ? .62 : .76)) continue; p.stepN = 0; const d = Math.hypot(p.pos.x - e.x, p.pos.z - e.z); if (d > 26) continue;
      const dry = this.dry(A, p.pos.x, p.pos.z), roof = p.pos.z < -65.2; A.play(!dry ? p.speed > 3.4 ? 'step_run' : 'step_wet' : roof ? 'step_roof' : p.pos.z < -44 ? 'step_tile' : 'step_wood', { pos: { x: p.pos.x, y: .2, z: p.pos.z }, bus: 'world', group: 'people', ref: 2.2, max: 26, gain: p.kind === 'child' ? .6 : .8, rate: p.kind === 'child' ? 1.2 : p.kind === 'elder' ? .9 : 1.04, vary: .07, send: .14, occ: false });
    }
    // somebody is held under a Hunter: twelve seconds, and you can hear how many are left
    if (crying) { const k = P.pinT || 0, p = crying, o = { pos: { x: p.pos.x, y: .7, z: p.pos.z }, bus: 'voice', group: 'cry', key: p, ref: 5, max: 80, vary: .02, hrtf: true, occ: false, send: .3 }; if (!A.pinned) { A.pinned = p; A.cryT = .9; A.pinT = 0; } if ((A.pinT -= dt) <= 0) { A.pinT = lerp(1.5, .95, k); A.play('pin', { ...o, bus: 'enemies', group: 'held', gain: lerp(.8, 1.2, k) }); } if ((A.cryT -= dt) <= 0) { A.cryT = lerp(3.4, 1.7, k); const v = A.ctx.currentTime < A.radioEnd && A.play('v_x_' + p.id, { ...o, gain: .5 }) || A.play('v_x_' + p.id, o); if (v) A.cryV = v; } A.stir(.03, .95); }
    else if (A.pinned) { A.pinned = null; if (A.cryV) A.kill(A.cryV, .06); A.cryV = null; }
  },
  // somebody is being carried away in the fog, under the thing that will lift them. The machines module walks the pair; without it the way is worked out here
  taken(A, dt) {
    const S = A.sweep, C = A.G.enemies.carrier; if (!S) return A.emit('haul0', null); S.t += dt; let q = null; const T = S.kind === 'drop' ? null : C;
    if (S.kind === 'drop') q = { x: S.p.x, y: 11 + Math.max(0, S.t - 3) * 9, z: S.p.z }; else { if (T) S.p = T.pos; else if (!S.up) { const k = Math.min(1, S.t / 14); S.p = { x: lerp(S.a[0], S.b[0], k), y: 1, z: lerp(S.a[2], S.b[2], k) }; if (k === 1) S.up = S.t; } q = { x: S.p.x, y: S.up ? 8 + (S.t - S.up) * 5 : 9, z: S.p.z }; if ((S.cry -= dt) <= 0 && (!S.up || S.t - S.up < 2.2)) { S.cry = rnd(2.8, 4.2); A.play('v_w_' + S.id, { pos: { x: S.p.x, y: (S.p.y || 0) + 1.2, z: S.p.z }, bus: 'voice', group: 'cry', ref: 6, max: 70, vary: .02, hrtf: true, occ: false, send: .4, gain: S.n++ ? .7 : 1 }); } }
    const end = S.kind === 'drop' ? 7 : S.up ? S.up + 7 : 60; if (S.t > end || A.story) { A.sweep = null; return A.emit('haul0', null); } const late = S.kind === 'drop' ? smooth(7, 3.5, S.t) : S.up ? smooth(7, 1.5, S.t - S.up) : 1; A.emit('haul0', q, 13, 110, late * smooth(0, 1.6, S.t), true);
  },
  boat(A, dt) {
    const B = A.boatS; if (!B) return; B.t += dt; const k = clamp(B.t / B.dur, 0, 1), f = B.go ? k * k : k * (2 - k), [a, b] = B.go ? [SEA[1], SEA[0]] : SEA, p = { x: lerp(a.x, b.x, f), y: a.y, z: lerp(a.z, b.z, f) }, o = { pos: p, bus: 'world', group: 'boat', ref: 13, max: 120, vary: .03, hrtf: true, occ: false, send: .3 };
    if (!B.go && B.bells.length && B.t >= B.bells[0]) { B.bells.shift(); A.play('bell', { ...o, ref: 20, vary: 0, group: 'bell' }); } if (B.t >= B.next && k < 1) { B.next = B.t + rnd(2, 2.7); A.play('pole', o); } if (B.wait && B.t > B.lap) { B.lap = B.t + rnd(1.4, 3); A.play('lap', { ...o, pos: SEA[1] }); } if (k === 1 && !B.wait) A.boatS = null;
  },
  // ---------------------------------------------------------------- small life. All of it is water, wood or wind
  life(A, dt) {
    if (A.story || A.hush < .5) return; const R = A.room, amb = { bus: 'ambience', vary: .1 }, calm = A.threat < .55, e = A.G.player.pos;
    if (R.tunnel > .5) { if (A.every('drip', dt, .9, 3)) A.play('drip', { ...amb, pos: A.around(2, 14, .4), ref: 3.5, max: 30, group: 'drip', send: .9, occ: false, gain: 1.2 }); return; }
    if (R.roof > .5) { if (A.every('creak', dt, 14, 30)) A.play('creak', { ...amb, pos: { x: 14.6, y: .8, z: -75 }, ref: 5, max: 30, send: .2, gain: .7 }); return; }
    if (R.home + R.school > .5) { if (A.every('creak', dt, 9, 24)) A.play('creak', { ...amb, pos: A.around(2, 6, 3.4), ref: 3, max: 20, send: .5, occ: false }); if (A.every('drip', dt, 2.4, 6)) A.play('drip', { ...amb, pos: A.around(5, 12, .5), ref: 3, max: 22, group: 'drip', lp: 1800, send: .4 }); return; }
    if (A.every('drip', dt, .8, 2.6)) { let g = null, gd = 900; for (const q of GUTTERS) { const d = (q[0] - e.x) ** 2 + (q[1] - e.z) ** 2 + rnd(0, 200); if (d < gd) { gd = d; g = q; } } A.play('drip', { ...amb, pos: g ? { x: g[0] + (e.x > g[0] ? 5.4 : -5.4), y: .4, z: g[1] + rnd(-4, 4) } : A.around(4, 13, .3), ref: 4.5, max: 34, group: 'drip', send: .5, occ: false }); }
    if (A.every('lap', dt, 3.5, 9)) A.play('lap', { ...amb, pos: A.around(3, 10, .2), ref: 3.5, max: 24, send: .2, occ: false }); if (A.every('chimes', dt, 6, 15)) A.play('chimes', { ...amb, vary: 0, pos: CHIME, ref: 7, max: 62, hrtf: true, send: .35, occ: false }); if (A.every('gate', dt, 8, 19)) A.play('gate', { ...amb, pos: GATE, ref: 6, max: 54, hrtf: true, send: .3 });
    if (calm && A.every('knock', dt, 7, 17)) A.play('knock', { ...amb, pos: BOATS.reduce((a, b) => (a.x - e.x) ** 2 + (a.z - e.z) ** 2 < (b.x - e.x) ** 2 + (b.z - e.z) ** 2 ? a : b), ref: 5, max: 44, hrtf: true, send: .3 }); if (calm && A.every('fish', dt, 24, 60)) A.play('fish', { ...amb, pos: A.around(9, 20, .2), ref: 5, max: 40, send: .3, occ: false }); // it is a fish. Probably
  },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => Math.max(A.pinned ? .85 : 0, m.stage === 4 && m.holding ? .5 : 0, m.stage < 4 && m.holding ? m.hold > .5 ? .76 : .55 : 0, clamp(A.hunters || 0, 0, 1) * .4),
  // Out here the music is mostly not there: every other pass is empty, and it leaves as soon as something unseen is close, so that you can hear it. The roof is one build, a step for every boat; Button takes the last step himself
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, rt = m?.flags?.rt || 0, d = A.dead, none = A.story || A.done, roof = s === 4 && !none, t = A.ctx.currentTime, pass = Math.floor(Math.max(0, t - (A.t0 || 0)) / PASS) % 2 === 0 ? 1 : 0, hide = smooth(46, 30, A.near ?? 99) * (1 - smooth(.35, .5, h)), H = none || d ? 0 : clamp(A.hunters || 0, 0, 1), up = roof && !d && rt > 0 && rt < TRIPS[2] && !A.flown;
    lv('m_still', none ? 0 : d ? .25 : roof ? A.flown && rt > 143 ? .7 : 0 : pass * (1 - smooth(.12, .34, h)) * (1 - .85 * hide) * (A.room.school > .5 ? 1.05 : 1)); const q = roof ? 0 : 1;
    lv('m_pulse', none || d ? 0 : q * Math.max(.5 * hide, smooth(.12, .3, h) * (1 - .3 * H))); lv('m_fight', none || d ? 0 : q * smooth(.38, .6, h) * (1 - .5 * H * smooth(.9, .6, h))); lv('m_circle', none || d ? 0 : q * H * smooth(.1, .4, h) + (roof && up ? .55 * H : 0));
    lv('m_roof1', up ? .75 + .25 * smooth(TRIPS[0], TRIPS[0] + 4, rt) : 0); lv('m_roof2', up && rt > TRIPS[0] - .4 ? 1 : 0, BAR); lv('m_roof3', up && rt > TRIPS[1] - .4 ? 1 : 0, BAR);
  },
  stage(A, s) { A.cabV = null; A.sweep = A.boatS = A.pinned = A.cryV = null; A.hunters = 0; A.near = 99; A.flown = A.lead = false; A.saved = undefined; A.btT = A.G.time.t; for (const v of A.voices) if (/^(cry|held|flight|boat|bell|cook)$/.test(v.group)) A.kill(v, .1); if (A.climbV) A.kill(A.climbV); A.climbV = null; if (s === 3) { const m = A.G.mission, h = m.home?.[m.lastHome] || m.home?.[Object.keys(m.home || {}).find(k => m.home[k].last)], p = h && { x: h.door[0], y: 1.8, z: h.door[2] }; A.play('lamp_out', { pos: p && this.near(A.G.camera.position, p, 16), bus: 'world', ref: 14, max: 200, vary: 0, occ: false, send: .5, delay: .5 }); A.play('st_lost', { ...M, delay: .95, gain: .8 }); } },
  bind(A, on) {
    const at = (p, up = 1.2) => p && { x: p.x, y: (p.y || 0) + up, z: p.z }, foe = (e, o) => ({ pos: A.above(e, A.kind(e) === 'hunter' ? .7 : 1.2), key: e, bus: 'enemies', vary: .02, hrtf: true, occ: false, send: .22, ...o }), stop = () => { if (A.climbV) A.kill(A.climbV, .012); A.climbV = null; };
    // the clicker
    on('hack:start', () => { stop(); A.play('hk_start', H); A.climbV = A.play('hk_climb', H); }); on('hack:stop', stop); on('hack:none', () => A.play('hk_none', H)); on('hack:ready', () => A.play('hk_ready', { ...H, bus: 'ui' }));
    on('hack:turn', p => { stop(); p.enemy.cooked = false; for (const v of A.voices) if (v.key === p.enemy) A.kill(v, .03); A.play('hk_turn', foe(p.enemy, { group: 'clicker', ref: 9, max: 60 })); this.chirp(A, 'proud', 1.1); A.breath.set(p.enemy, A.G.time.t + 2.4); }); on('hack:slip', p => { stop(); A.play('hk_slip', foe(p.enemy, { group: 'clicker', ref: 10, max: 60 })); });
    on('hack:end', p => { for (const v of A.voices) if (v.group === 'cook' && v.key === p.enemy) A.kill(v, .02); if (!p.killed) A.play('hk_end', foe(p.enemy, { ref: 7, max: 60 })); }); on('hack:kill', () => Math.random() < .5 && this.chirp(A, 'yes', .5)); on('harden:break', p => A.play('shield_break', { pos: p.pos, bus: 'enemies', ref: 6, max: 50, gain: .8, occ: false, send: .2 }));
    // machines arriving, going down, taking hold
    on('enemy:death', p => { const e = p.enemy, q = e?.pos || p.pos; if (q && !this.dry(A, q.x, q.z)) A.play('m_sink', { pos: at(q, .3), bus: 'enemies', group: 'sink', ref: 4.5, max: 48, vary: .06, rate: A.kind(e) === 'sentinel' ? 1 : 1.25, gain: A.kind(e) === 'scout' ? .6 : 1, send: .2 }); });
    on('enemy:enter', p => { const q = at(p.pos, 0); if (p.how === 'drop') { const d = p.dur || 1.6; A.play('winch', { pos: { ...q, y: 2.5 }, bus: 'enemies', group: 'enter', ref: 9, max: 90, vary: .03, hrtf: true, occ: false, send: .25, from: Math.max(0, 1.93 - d) }); if (!A.sweep || A.sweep.kind === 'drop' && A.sweep.t > 3) A.sweep = { kind: 'drop', t: 0, p: q }; } else if (p.how === 'climb') { const d = p.dur || 1.15; A.play('hn_climb', { pos: q, bus: 'enemies', group: 'enter', ref: 8, max: 70, vary: .04, hrtf: true, occ: false, send: .25, from: Math.max(0, 2.1 - d) }); } A.stir(.06, .8); });
    on('enemy:land', p => { if (p.wet && p.pos) A.play('splash_land', { pos: at(p.pos, .2), bus: 'enemies', ref: 6, max: 60, occ: false, send: .2 }); }); on('hunter:land', p => { const q = p.pos; if (q && !this.dry(A, q.x, q.z)) A.play('splash_land', { pos: at(q, .2), bus: 'enemies', group: 'claw', ref: 4, max: 40, rate: 1.2, gain: .7, occ: false }); }); on('hunter:take', p => p.enemy && A.play('hn_spot', foe(p.enemy, { group: 'signal', ref: 6, max: 60, vary: .03 }))); on('enemy:grab', p => { const q = p.pos || p.enemy?.pos; if (q) A.play('pin', { pos: at(q, .5), bus: 'enemies', group: 'held', ref: 5, max: 44, vary: .05, occ: false, send: .1 }); }); on('enemy:leave', p => p.enemy?.pos && !this.dry(A, p.enemy.pos.x, p.enemy.pos.z) && A.play('hn_wade', { pos: at(p.enemy.pos, .3), bus: 'enemies', group: 'claw', ref: 6, max: 50, hrtf: true, send: .07 })); on('hunter:catch', p => A.play('hn_bite', { pos: at(p.pos, .8), bus: 'enemies', ref: 5, max: 40, occ: false }));
    on('rat:plop', p => A.play('step_wet', { pos: p.pos, bus: 'world', group: 'small', ref: 2.2, max: 24, rate: 1.7, vary: .14, gain: .5, occ: false, send: .1 }));
    // people
    on('sweep:take', p => { A.sweep = { kind: 'carry', id: p.person, a: p.from, b: p.to, t: 0, cry: 1.1, n: 0, p: { x: p.from[0], y: 1, z: p.from[2] } }; }); on('sweep:lift', p => { if (A.sweep?.kind === 'carry') A.sweep.up = A.sweep.t || .01; if (p.enemy?.pos) A.play('winch', { pos: at(p.enemy.pos, 2), bus: 'enemies', ref: 7, max: 80, vary: .02, hrtf: true, occ: false, send: .25, gain: .8 }); }); on('sweep:gone', () => { if (A.sweep?.kind === 'carry') { A.sweep.p = { ...A.sweep.p }; A.sweep.up ||= A.sweep.t; } });
    on('person:lift', () => A.play('lift', W)); on('person:down', p => { A.play('lift', { ...W, rate: 1.12 }); const q = p.p?.pos; if (q && !this.dry(A, q.x, q.z)) A.play('step_run', { ...W, delay: .22, gain: 1.3 }); }); on('person:board', p => { for (let i = 0; i < 3; i++) A.play('rung', { pos: at(p.p?.pos || { x: 19, z: -85.3 }, .6 - i * .7), bus: 'world', group: 'rung', ref: 5, max: 40, vary: .05, delay: i * .5, occ: false, send: .15 }); }); on('person:lost', () => A.play('st_lost', M));
    // doors, the house, the way up
    on('mission:pickup', p => p.id === 'clicker' && A.play('pick_click', W)); on('door:start', p => p.id === 'brandt' && A.play('house_in', { pos: this.near(A.G.camera.position, PORCH, 8), bus: 'world', ref: 5, max: 200, vary: 0, occ: false, send: .3 }));
    on('door:open', p => { if (p.id === 'brandt') A.play('house_open', { pos: PORCH, bus: 'world', ref: 9, max: 90, vary: 0, occ: false, send: .3 }); if (p.id === 'stairLow') A.play('cab_open', { pos: A.at(p.pos), bus: 'world', ref: 9, max: 60, vary: 0, occ: false, send: .4 }); }); const w = { bus: 'world', vary: 0, send: .15 }; on('ride:start', () => { A.cabV = A.play('cab_shut', w); }); on('ride:move', () => { A.cabV = null; A.play('stairs', w); }); on('ride:stop', () => A.play('cab_open', w));
    // the roof
    on('boat:come', p => { const l = p.t || 14; A.boatS = { t: 0, dur: l, next: 1.4, bells: [.2, l * .52] }; }); on('boat:here', p => { A.boatS = { t: 0, dur: 1e9, next: 1e9, bells: [], wait: true, lap: 1.5 }; A.play('bump', { pos: SEA[1], bus: 'world', ref: 14, max: 90, vary: 0, occ: false, send: .25 }); if (p.trip < 2) A.play('st_boat' + p.trip, { ...M, delay: A.toBeat(.05) }); }); on('boat:go', () => { A.boatS = { t: 0, dur: 13, next: .6, go: true, bells: [] }; });
    on('button:go', () => { A.flown = true; for (const k of LAYERS) { A.layer[k] = 0; A.setLoop(k, 0, .12); } A.play('flight', { ...M, group: 'flight', late: true }); this.chirp(A, 'brave', .35, { ref: 9, max: 200, vary: 0, gain: 1.15 }); }); on('button:back', () => { A.lead = true; this.chirp(A, 'home', .5, { ref: 24, max: 300, vary: 0, send: .4 }); });
    on('player:death', () => { const q = A.G.player.pos; if (!this.dry(A, q.x, q.z)) A.play('splash_land', { bus: 'world', delay: .3 }); }); on('axiom:adapt', () => A.play('st_adapt', M)); on('axiom:forget', () => A.play('st_forget', M));
  },
  story: {
    start(A, id) { A.titled = false; for (const v of A.voices) if (v.group === 'flight') A.kill(v, .5); if (/^opening/.test(id)) A.play('months', { ...M, group: 'story', late: true }); }, blackout() { },
    shot(A, n) { const o = { ...M, group: 'story' }; if (n === 'hand') { A.play('getup', { ...o, bus: 'world', gain: .9 }); A.wake = true; } if (n === 'live') { A.wake = true; A.play('last', o); } if (n === 'title') { A.titled = true; A.play('st_title', { ...o, group: 'title' }); this.bird(A, 4.35); } },
    bird(A, delay) { A.play('bird', { bus: 'music', group: 'dawn', vary: 0, send: 0, pan: -.35, delay }); },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .12); A.lead = false; if (/^closing/.test(id) && !A.titled) { A.play('st_title', { ...M, group: 'title' }); this.bird(A, 4.35); } },
  },
  finale(A) { for (const k of Object.keys(BED)) A.setLoop(k, 0, 1.2); A.setLoop('button0', 0, .8); }, // even the water stops, so that you hear what comes next
};
