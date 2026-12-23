// The soundscape of chapter 1: a clean city one hour into its murder. Seven kinds of place, sirens that fail one by one, machines you can tell apart with your eyes shut, and how danger plays the score.
import { clamp, lerp, smooth, rnd } from './util.js';
const Z = [['lobby', 28], ['avenue', -46.2], ['cab', -56], ['arcade', -98], ['plaza', -146.2], ['cab', -156], ['metro', -186], ['cab', -196], ['platform', -999]]; // from the south, each with its northern end
const CABS = [['ave', -48.2, 1.9], ['arc', -54.2, -1.9], ['pla', -148.2, 1.9], ['hall', -154.2, -1.9], ['liftTop', -188.2, 1.9], ['liftLow', -194.2, -1.9]];
// how much of each bed gets into each place, and through how much building (lowpass Hz)
const BED = {
  city_low: { lobby: [.8, 750], avenue: [1.1, 20000], arcade: [.4, 230], plaza: [1, 20000], metro: [.16, 150], platform: [0, 120], cab: [.22, 200] },
  embers: { lobby: [.3, 1000], avenue: [1, 20000], arcade: [0, 600], plaza: [.8, 20000], metro: [0, 600], platform: [0, 600], cab: [0, 600] },
  b_lobby: { lobby: [1, 20000], avenue: [0, 900], arcade: [0, 900], plaza: [0, 900], metro: [0, 900], platform: [0, 900], cab: [0, 900] },
  b_arcade: { lobby: [0, 900], avenue: [0, 900], arcade: [1, 20000], plaza: [0, 900], metro: [0, 900], platform: [0, 900], cab: [.2, 700] },
  b_metro: { lobby: [0, 900], avenue: [0, 900], arcade: [0, 900], plaza: [0, 900], metro: [1, 20000], platform: [0, 300], cab: [.3, 500] },
  b_platform: { lobby: [0, 900], avenue: [0, 900], arcade: [0, 900], plaza: [0, 900], metro: [0, 200], platform: [1, 20000], cab: [.1, 300] },
};
// far emergency vehicles: where they are, how loud, and the second of the night on which each gives up. Only the air-raid siren lasts into the plaza
const SIRENS = [{ k: 'sir_hilo', p: { x: 90, y: 6, z: 60 }, g: .85, end: 52 }, { k: 'sir_wail', p: { x: -110, y: 10, z: -60 }, g: 1, end: 128 }, { k: 'sir_raid', p: { x: 40, y: 40, z: -330 }, g: .9, end: 265 }], FAIL = 7;
const ALARM = { p: { x: 9.8, y: 1, z: 15.4 }, end: 84 }, PHONE = { x: -13.4, y: .5, z: 21.8 }, SHOP = { x: 9.4, y: 2.4, z: -91.7 }, SHUTTER = { x: 0, y: 2.6, z: -97.6 }, SHAFT = { x: 0, y: 4, z: -188 }, HEAD = [0, 40, 190, 230, 300, 420]; // HEAD: how old the night is when a stage is entered directly
const LAYERS = ['m_grief', 'm_pulse', 'm_drive', 'm_high', 'm_hunt', 'm_reap'];
export const city = {
  rooms: ['lobby', 'avenue', 'arcade', 'plaza', 'metro', 'platform', 'cab'], start: 'lobby', wet: { lobby: .9, avenue: .75, arcade: 1, plaza: .75, metro: 1.1, platform: 1.4, cab: .8 },
  loops: [...Object.keys(BED).map(k => [k, 'ambience']), ['march', 'ambience'], ...LAYERS.map(k => [k, 'music'])],
  spatial: [...SIRENS.map(s => [s.k, s.k, 'ambience']), ['fire0', 'fire', 'world'], ['fire1', 'fire', 'world'], ['caralarm', 'caralarm', 'world'], ['tube0', 'tube', 'world'], ['tube1', 'tube', 'world'], ['shutter_work', 'shutter_work', 'world'], ['lift_work', 'lift_work', 'world'], ['scout0', 'sc_fly', 'enemies'], ['scout1', 'sc_fly', 'enemies'], ['reaper0', 'rp_idle', 'enemies']],
  tail(A) { const R = A.room; return R.metro + R.platform > .5 ? 'hall' : R.arcade + R.lobby + R.cab > .5 ? 'int' : 'street'; },
  // what a boot or a bullet meets: the shared floor is stone outside, tile inside, loose rubble in the lobby
  floor(A) { const R = A.room; return R.cab > .5 ? 'metal' : R.lobby > .5 ? 'rubble' : R.arcade + R.metro + R.platform > .5 ? 'tile' : 'stone'; },
  glass: (A, p) => A.room.arcade > .5 && Math.abs(Math.abs(p.x) - 9) < .35 && p.y > .2 && p.y < 3,
  weights(A, x, z, w) {
    let left = 1; const D = A.G.layout.doors || {}; if (Math.abs(x) < 1.9) for (const [id, c] of CABS) { const k = smooth(2.3, 1.6, Math.abs(z - c)) * (1 - .45 * (D[id]?.open ?? 0)); if (k > 0) { w.cab += k; left -= k; } }
    let i = 0; while (i < 8 && z < Z[i][1]) i++; const [a, n] = Z[i], f = 2.4, open = i === 3 || i === 4 ? D.shutter?.open ?? 0 : 1; if (a === 'cab') { w[z > -52 ? 'avenue' : z > -60 ? 'arcade' : z > -152 ? 'plaza' : z > -190 ? 'metro' : 'platform'] += left; return; }
    if (i === 0 || i === 3) { const k = .5 * smooth(f, 0, z - n) * open; w[Z[i + 1][0]] += left * k; left -= left * k; } if (i === 1 || i === 4) { const k = .5 * smooth(f, 0, Z[i - 1][1] - z) * open; w[Z[i - 1][0]] += left * k; left -= left * k; } w[a] += left;
  },
  beds(A, x, y, z, t, dt) {
    const R = A.room, M = A.G.mission, hush = A.hush, sh = A.G.layout.doors?.shutter?.open ?? 0; A.out = clamp(R.avenue + R.plaza, 0, 1); A.night ??= HEAD[Math.max(0, M?.stage || 0)] || 0; if (!A.story) A.night += dt;
    for (const k in BED) { let g = 0, f = 0; for (const r in R) { const b = BED[k][r]; g += R[r] * b[0]; f += R[r] * Math.log(b[1]); } if (k === 'city_low' && R.arcade > .02) { const q = R.arcade * sh * smooth(-70, -98, z); g += .5 * q; f = lerp(f, Math.log(2600), q); } A.setLoop(k, g * hush, .4); A.tone(k, Math.exp(f), .2); }
    // the column: far up the avenue, always north, always in step with the score
    A.setLoop('march', hush * (R.avenue * lerp(.55, 1, smooth(26, -44, z)) + R.lobby * .3 + R.arcade * .14 + R.plaza * lerp(.85, .4, smooth(-100, -144, z)) + R.cab * .06), .6); A.tone('march', Math.exp(R.avenue * 8.6 + R.plaza * 8.2 + R.lobby * 6.2 + (R.arcade + R.cab + R.metro + R.platform) * 5.4), .3);
    for (const s of SIRENS) this.fail(A, s.k, A.night - s.end, s.g * hush * (A.out + R.lobby * .4 + R.arcade * .14 + R.cab * .05), lerp(520, 5200, A.out), s.p, t);
  },
  // a siren, or an alarm, with `late` seconds since its battery went: pitch and strength slide away together over FAIL seconds, unevenly
  fail(A, key, late, g, f, p, t) {
    const l = A.loops.get(key); if (!l) return; const q = clamp(late / FAIL, 0, 1), live = 1 - q; if (q > 0 && q < 1 || (l.dead ?? 0) !== q) { l.dead = q; l.src.playbackRate.setTargetAtTime(Math.max(.12, live ** .7 * (1 - .12 * Math.sin(q * 21) * q)), t, .08); }
    A.place(l.p, p.x, p.y, p.z); A.setLoop(key, g * live ** .8, .3); A.tone(key, f, .25);
  },
  machines(A) {
    const G = A.G, M = G.mission, e = G.camera.position, R = A.room, h = A.hush, F = A.fires; let a = null, b = null, da = 1e9, db = 1e9;
    for (const l of F) { const d = (l.x - e.x) ** 2 + (l.y - e.y) ** 2 + (l.z - e.z) ** 2; if (d < da) { b = a; db = da; a = l; da = d; } else if (d < db) { b = l; db = d; } } A.emit('fire0', a, 4.5, 44, h * 1.1); A.emit('fire1', b, 4.5, 44, h);
    const l = A.loops.get('caralarm'); if (l) { const late = A.night - ALARM.end; if (late < FAIL && (R.avenue + R.lobby > .3)) { const d = Math.hypot(ALARM.p.x - e.x, ALARM.p.z - e.z); this.fail(A, 'caralarm', late, h * 7 / Math.max(7, d) * (1 - smooth(50, 80, d)) * (R.lobby > .5 ? .5 : 1), R.lobby > .5 ? 1300 : 12000 * Math.exp(-d / 40) + 600, ALARM.p, A.ctx.currentTime); } else A.setLoop('caralarm', 0); }
    A.emit('shutter_work', M?.stage === 2 && M.flags?.w > 0 && M.flags.w < 18 ? SHUTTER : null, 6, 60, 1); A.emit('lift_work', M?.stage === 4 && M.liftT > 0 && M.liftT < 55 ? SHAFT : null, 9, 60, .25 + .75 * (M.hold || 0));
    if (A.cabV && !M?.going) { A.kill(A.cabV, .05); A.cabV = null; A.play('cab_open', { bus: 'world', gain: .6, rate: 1.15 }); } // stepped back out in time
  },
  // machines that make a noise by existing. Runs with the beds (15 times a second)
  bodies(A, dt) {
    const L = A.G.enemies.list || [], e = A.G.player.pos, T = A.G.time.t; let s0 = null, s1 = null, d0 = 1e9, d1 = 1e9, rp = null; A.hunters = 0; A.reaper = 0;
    for (const m of L) {
      if (!m.alive) continue; const k = A.kind(m), d = (m.pos.x - e.x) ** 2 + (m.pos.z - e.z) ** 2;
      if (k === 'scout') { if (d < d0) { s1 = s0; d1 = d0; s0 = m; d0 = d; } else if (d < d1) { s1 = m; d1 = d; } this.call(A, m, T); }
      else if (k === 'hunter') { A.hunters += smooth(34, 14, Math.sqrt(d)); if (d < 420) { const q = A.breath.get(m); if (q === undefined) A.breath.set(m, T + rnd(.2, 1.4)); else if (T > q) { A.breath.set(m, T + rnd(1.5, 3)); if (!(m.stunT > 0)) A.play('hn_breath', { pos: A.above(m, .7), bus: 'enemies', group: 'breath', key: m, ref: 2.6, max: 21, vary: .06, hrtf: true, send: .25 }); } } }
      else if (k === 'reaper') { A.reaper = 1; rp = m; } else if (k === 'broken' && d < 500 && A.every('broken', dt, 1.6, 4.4)) A.play(Math.random() < .4 ? 'bk_voice' : 'spark', { pos: A.above(m, 1.5), bus: 'enemies', group: 'signal', key: m, ref: 3, max: 30, gain: .8, send: .2 });
    }
    A.emit('scout0', s0 && A.above(s0, 2.2, 0), 4, 42, s0?.stunT > 0 ? .2 : 1); A.emit('scout1', s1 && A.above(s1, 2.2, 1), 4, 42, s1?.stunT > 0 ? .2 : 1); A.emit('reaper0', rp && A.above(rp, 1.6, 2), 5, 50, rp?.stunT > 0 ? .3 : 1);
  },
  // the Scout's call: three seconds, always the same climb. Follows callT where the machine keeps one, so sound and danger end together; lost sight or a pulse breaks it off
  call(A, m, T, start) {
    if (!A.ctx) return;
    let c = A.calls.get(m); const n = m.callT; if (start && !(c?.v)) { A.calls.set(m, c = { v: null, last: -1, t: T }); } if (!c) { if (!(n > 0) || m.called) return; A.calls.set(m, c = { v: null, last: -1, t: T }); }
    if (c.done) return; const moved = n === undefined ? T - c.t < 3 : n > c.last + 1e-4 || T - c.t < .3; if (n !== undefined && n > c.last) c.moveT = T; c.last = n ?? 0; const stop = m.stunT > 0 || !(moved || T - (c.moveT ?? T) < .35);
    if (m.called || n === undefined && T - c.t >= 3) { c.done = true; if (!m.called && c.v) A.kill(c.v, .03); return; } if (stop) { if (c.v) { A.kill(c.v, .03); A.play('sc_cut', { pos: A.above(m, 2.2), bus: 'enemies', group: 'signal', ref: 6, max: 60, gain: .5, occ: false }); c.v = null; } if (n === undefined) A.calls.delete(m); return; }
    if (!c.v) { const at = clamp(n || 0, 0, 2.8); c.v = A.play('sc_call', { pos: A.above(m, 2.2), bus: 'warn', group: 'call', key: m, ref: 20, max: 95, vary: 0, hrtf: true, occ: false, send: .12, from: at }); A.callEnd = A.ctx.currentTime + 3 - at; A.stir(.18, .8); }
  },
  life(A, dt) {
    if (A.story || A.hush < .5) return; const R = A.room, sky = A.out > .5, e = A.G.player.pos, far = R.platform > .5 ? 0 : sky ? 1 : R.lobby > .5 ? .8 : R.arcade > .5 ? .6 : .45, lp = sky ? 0 : R.lobby > .5 ? 900 : 260, amb = { bus: 'ambience', send: 0, lp };
    if (far && A.every('boom', dt, 8, 24)) { A.play('boom_far', { ...amb, gain: far * rnd(.5, 1.1), pan: rnd(-.8, .8), vary: .12 }); if (!sky && Math.random() < .7) A.play('debris', { bus: 'ambience', pos: A.around(2, 9, 3), ref: 3, max: 24, vary: .12, delay: .5, gain: .7, occ: false, send: .3 }); }
    if (far && A.every('collapse', dt, 65, 130)) A.play('collapse', { ...amb, gain: far * rnd(.8, 1.1), pan: rnd(-.5, .5), vary: .08 }); if (sky && A.every('fly', dt, 34, 75) && A.threat < .8) A.play('flyover', { ...amb, vary: .1, gain: rnd(.6, 1) });
    if (sky && A.every('glass', dt, 12, 30)) A.play('glass_fall', { bus: 'ambience', pos: { x: (Math.random() < .5 ? -1 : 1) * 17, y: 6, z: e.z + rnd(-26, 26) }, ref: 11, max: 70, vary: .1, send: .1, occ: false });
    if (sky && A.every('debris', dt, 7, 19)) A.play('debris', { bus: 'ambience', pos: A.around(9, 24, 2), ref: 6, max: 44, vary: .14, send: .15, occ: false });
    if ((R.lobby + R.metro > .5 || R.arcade > .5) && A.every('spark', dt, 6, 17)) A.play('spark', { bus: 'ambience', pos: A.around(4, 11, 3.6), ref: 4, max: 30, vary: .12, send: .3, occ: false });
    if (A.night < 105 && R.avenue + R.lobby > .5 && A.every('phone', dt, 4.2, 4.21)) A.play('phone', { bus: 'world', group: 'phone', pos: PHONE, ref: 3.4, max: 34, vary: 0, send: .15 }); // nobody is going to answer
    if (R.arcade > .5 && A.every('shop', dt, 13, 24)) A.play('door_chime', { bus: 'ambience', pos: SHOP, ref: 5, max: 46, vary: .012, send: .4 });
    if (R.platform > .4 && A.every('moan', dt, 15, 34) || R.metro > .5 && A.every('moan2', dt, 26, 60) && A.threat < .4) A.play('tunnel_moan', { bus: 'ambience', vary: .1, send: 0, pan: rnd(-.6, .6), gain: R.platform > .4 ? 1 : .5 });
  },
  threat: (A, M) => Math.max(M.holding && M.st > 1 ? M.hold > .5 ? .74 : .5 : 0, clamp(A.hunters || 0, 0, 1) * .42, A.reaper ? .5 : 0),
  // danger -> layers. Grief is what is left when nothing is trying to kill you. The platform gets nothing at all
  score(A, h, lv, M) {
    const s = M?.stage ?? 0, d = A.dead, none = A.story || s === 5 || A.done, ride = M?.going ? .35 : 1, H = none || d ? 0 : clamp(A.hunters || 0, 0, 1) * smooth(.1, .4, h), R = none || d ? 0 : A.reaper;
    lv('m_grief', none ? 0 : d ? .3 : [.9, 1, .5, .9, .4, 0][s] * (1 - .6 * smooth(.3, .75, h)) * (1 - .5 * Math.max(H, R)) * ride); lv('m_pulse', none ? 0 : smooth(.12, .3, h) * ride * (1 - .35 * H) * (1 - .6 * R));
    lv('m_drive', none ? 0 : smooth(.38, .6, h) * ride * (1 - .55 * H) * (1 - .55 * R)); lv('m_high', none ? 0 : smooth(.72, .96, h) * ride * (1 - .4 * R)); lv('m_hunt', H * ride); lv('m_reap', R * ride * smooth(.15, .45, h));
  },
  stage(A, s) { if (s === 0) A.night = 0; if (A.G.TEST) A.night = Math.max(A.night ?? 0, HEAD[s] || 0); A.cabV = null; A.hunters = A.reaper = 0; for (const s of SIRENS) { const l = A.loops.get(s.k); if (l && A.night < s.end) l.src.playbackRate.value = 1; } const c = A.loops.get('caralarm'); if (c && A.night < ALARM.end) c.src.playbackRate.value = 1; },
  bind(A, on) {
    const w = { bus: 'world', vary: 0, send: .15 }, m = { bus: 'music', vary: 0, send: 0 };
    on('mission:pickup', p => A.play(p.id === 'carbine' ? 'pick_gun' : 'locker', w)); on('mission:pack', () => A.play('st_pack', { ...m, delay: A.toBeat() })); on('mission:reaper', () => { A.play('st_reaper', m); A.stir(.4, .6); }); on('mission:call', p => A.play('lift_call', { ...w, pos: A.at(p.p, 1.2), ref: 4, max: 40, occ: false }));
    on('ride:start', p => { A.cabV = A.play('cab_shut', w); A.lift = p.lift; }); on('ride:move', () => { A.cabV = null; A.play(A.lift ? 'lift_run' : 'cab_run', w); }); on('ride:stop', () => A.play('cab_open', w));
    on('door:start', p => p.id === 'shutter' && A.play('shutter_start', { pos: A.at(p.pos), ref: 8, max: 70, vary: 0, occ: false, send: .3 }));
    on('door:open', p => { const s = p.id === 'shutter'; A.play(s ? 'shutter_up' : 'cab_open', { pos: A.at(p.pos), ref: s ? 10 : 9, max: 80, vary: 0, occ: false, send: .3 }); if (p.id === 'ave' || p.id === 'pla') A.play('st_clear', { ...m, delay: A.toBeat(.2) }); });
    on('sky:blast', ({ delay = 2, intensity: k = .7 }) => { if (A.out > .5 && !A.story && A.hush > .5) A.play('boom_far', { bus: 'ambience', send: 0, gain: .5 + k * .7, pan: rnd(-.5, .5), vary: .12, delay }); }); // light first, then the sound
    on('axiom:adapt', () => A.play('st_adapt', { ...m, gain: 1 })); on('axiom:forget', () => A.play('st_forget', m)); // it is always polite about it
  },
  // the two cinematics. The world is silent under them; what is heard is placed by hand
  story: {
    start(A, id) { const o = { bus: 'music', group: 'story', vary: 0, send: 0, late: true }; A.titled = false; if (id === 'opening') A.dreamV = A.play('st_dream', o); },
    blackout(A) { if (A.dreamV) A.kill(A.dreamV, .015); A.play('blackout', { bus: 'music', group: 'story', vary: 0, send: 0 }); },
    shot(A, n) { const o = { bus: 'music', group: 'story', vary: 0, send: 0 }; if (n === 'zero') A.zeroV = A.play('st_zero', o); if (n === 'black' && A.zeroV) { A.kill(A.zeroV, .05); A.zeroV = null; } if (n === 'hand') { A.play('rubble_hand', { ...o, bus: 'world' }); A.wake = true; } if (n === 'radio') A.carrier(.7, 13); if (n === 'title') { A.titled = true; A.carrier(0, 0); A.play('st_title', { ...o, group: 'title' }); } },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .12); A.carrier(0, 0); if (id === 'closing' && !A.titled) A.play('st_title', { bus: 'music', group: 'title', vary: 0, send: 0 }); },
  },
  finale(A) { for (const k of [...Object.keys(BED), 'march', ...SIRENS.map(s => s.k)]) A.setLoop(k, 0, 1.5); }, // the title keeps the last word
};
