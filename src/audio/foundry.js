// The soundscape of chapter 6. The works beats time and the score lets it: the presses are the drums until somebody stops them, and from then on the drums are what is missing.
// Outside: gas, crickets, a truck. Below: steam and warm water. The street has a ceiling speaker. And one voice that has not learned a word.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js';
const BEDS = ['b_hill', 'b_yard6', 'b_drain6', 'b_ret', 'b_line', 'b_cast', 'b_gal', 'b_set', 'b_dead', 'b_ridge'], LAYERS = ['m_hill6', 'm_yard6', 'm_creep6', 'm_line6', 'm_fight6', 'm_muzak6', 'm_walk6', 'm_gol1', 'm_gol2', 'm_gol3', 'm_run6', 'm_ridge6a', 'm_ridge6b'], hyp = Math.hypot;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .16 }, H = { bus: 'weapons', group: 'clicker', vary: 0, send: .06 }, at = (p, up = 0) => ({ x: p.x, y: (p.y || 0) + up, z: p.z }), pt = p => ({ x: p[0], y: p[1], z: p[2] });
const NAMES = { OKORO: 'okoro', LENA: 'lena', IDRIS: 'idris', TEO: 'teo', PIP: 'pip', WEN: 'wen', 'MR. OYELARAN': 'oyelaran' }, GRILLE = { GATE: [105.8, 2.6, 56.4], DOOR: [130.6, 1.7, 24.6] };
export const foundry = {
  bank: 'c6/', air: 64, hear: 64, thin: .9, rooms: ['wood', 'yard', 'pipe', 'works', 'bay', 'gal', 'set', 'top'], start: 'wood', wet: { wood: .5, yard: .8, pipe: 1.2, works: 1.15, bay: 1, gal: .8, set: .7, top: .9 },
  loops: [...BEDS.map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['jet0', 'jet', 'world'], ['jet1', 'jet', 'world'], ['crane0', 'crane6', 'world'], ['loco0', 'loco', 'world'], ['truck0', 'truckd', 'world'], ['goliath0', 'gol_hum', 'enemies'], ['field0', 'field6', 'enemies'], ['coilL', 'coil6', 'world'], ['coilR', 'coil6', 'world'], ['feet0', 'shuffle', 'world'], ['scout0', 'sc_fly', 'enemies', true], ['scout1', 'sc_fly', 'enemies', true], ['reaper0', 'rp_idle', 'enemies']],
  tail(A) { const R = A.room; for (const k of ['wood', 'yard', 'pipe', 'works', 'bay', 'set']) if (R[k] > .5) return k; return 'bay'; }, floor(A) { const R = A.room; return R.wood > .5 ? 'rubble' : R.gal > .5 ? 'metal' : 'stone'; }, glass: () => false,
  foot(A, p) { if (A.room.pipe < .5) return false; A.play('step_stone', { bus: 'world', group: 'step', gain: p.crouch ? .3 : .8, vary: .08, send: .2 }); A.play('sn_wade', { bus: 'world', group: 'step', gain: p.crouch ? .10 : p.sprint ? .55 : .3, rate: 1.3, vary: .12, send: .2 }); return true; },
  // ---------------------------------------------------------------- voices: a person is where they stand. Okoro is a small radio when she is not beside you
  body(A, w) { const F = A.G.folk, id = NAMES[w]; if (!F?.cast || !id) return null; const q = F.lost?.here && id === A.G.mission?.taken ? F.lost : F.cast[id]; return q?.here ? { x: q.x, y: (q.y || 0) + 1.5, z: q.z } : null; },
  radio(A, p) { if (A.story || GRILLE[p.who] || p.who === 'TIN MAN' || p.who === 'SCREEN') return false; if (!NAMES[p.who]) return false; const b = this.body(A, p.who), e = A.G.player.pos; return !b || hyp(b.x - e.x, b.z - e.z) > 14; },
  voice(A, p) {
    if (p.who === 'ECHO') return { send: .5, pan: -.2 }; if (A.story) return p.who === 'OKORO' ? { pan: .28, send: .1 } : null; const g = GRILLE[p.who]; if (g) return { pos: pt(g), ref: 5, max: 40, occ: false, send: .3 };
    if (p.who === 'TIN MAN') { const t = (A.G.enemies.list || []).find(e => e.squad === 'tin'), e = A.G.player.pos; return { pos: t ? A.above(t, 1.6) : { x: e.x - .3, y: 1.7, z: e.z + 1.6 }, ref: 5, max: 50, occ: false, send: .2 }; }
    if (this.radio(A, p)) return null; const b = this.body(A, p.who); return b ? { pos: b, ref: 5, max: 40, occ: false, send: .14 } : null;
  },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) {
    if (x > 60) { if (z < -48) w.top += 1; else if (z < -31) w.gal += 1; else if (z < 24) w.set += 1; else if (z < 65) w.bay += 1; else w.pipe += 1; return; }
    if (z > 116) { const k = smooth(121, 116, z) * .5; w.yard += k; w.wood += 1 - k; } else if (z > 60) { const k = smooth(63, 59.5, z) * .5; w.works += k; w.yard += 1 - k; } else { const k = smooth(57, 60.5, z) * .5 * (A.G.layout?.doors?.main?.open ?? 0); w.yard += k; w.works += 1 - k; }
  },
  beds(A, x, y, z) {
    const G = A.G, R = A.room, F = G.foundry || {}, h = A.hush, run = F.belt || 0, dawn = F.dawn || 0, st = G.mission?.stage ?? 0, set = (k, v, f) => { A.setLoop(k, v * h, .4); if (f) A.tone(k, f); }, off = st >= 5 && run < .1 ? 1 : 0;
    set('b_hill', R.wood + R.yard * .16); set('b_yard6', R.yard + R.wood * .30, lerp(20000, 900, R.wood)); set('b_drain6', R.pipe); set('b_ret', R.bay); set('b_gal', R.gal); set('b_set', R.set); set('b_ridge', R.top * lerp(.4, 1, dawn));
    // the line is heard everywhere, through whatever is in the way
    set('b_line', run * (R.works * lerp(1, .62, smooth(-34, -60, z)) + R.yard * .34 + R.pipe * .30 + R.bay * .34 + R.gal * .42 + R.set * .16), Math.exp(R.works * 9.9 + R.yard * 6.2 + R.pipe * 5.0 + R.bay * 6.0 + R.gal * 5.6 + R.set * 4.9 + (R.wood + R.top) * 5));
    set('b_cast', R.works * smooth(-10, -45, z) * lerp(1, .55, off)); set('b_dead', R.works * off);
  },
  machines() { },
  call: (A, m, T, start) => city.call(A, m, T, start),
  // ---------------------------------------------------------------- everything that makes a noise by existing
  bodies(A, dt) {
    const G = A.G, L = G.enemies.list || [], e = G.player.pos, T = G.time.t, quiet = !!A.story, F = G.foundry || {}, m0 = G.mission, sc = []; let near = 1e9, big = null, hot = 0;
    for (const m of L) {
      if (!m.alive || m.turned) continue; const k = A.kind(m), d = hyp(m.pos.x - e.x, m.pos.z - e.z); if (k === 'scout') { sc.push([d, m]); city.call(A, m, T); if (m.alerted) hot = Math.max(hot, .5 * smooth(50, 10, d)); continue; } if (k === 'reaper') { big = m; hot = Math.max(hot, .9 * smooth(60, 20, d)); continue; } if (m.alerted && !m.watch && !m.busy) hot += .22 * smooth(55, 14, d); near = Math.min(near, d); if (d > 60 || k !== 'hunter' && !m.alerted) continue;
      const q = A.breath.get(m), h = k === 'hunter'; if (q === undefined) { A.breath.set(m, T + (h ? rnd(.2, 1.2) : rnd(1, 5))); continue; } if (T < q || m.stunT > 0 || quiet) continue; A.breath.set(m, T + (h ? rnd(1.1, 2.4) : rnd(6, 11))); if (h) A.play('hn_breath', { pos: A.above(m, .7), bus: 'enemies', group: 'breath', key: m, ref: 6, max: 46, vary: .07, hrtf: true, occ: false, send: .1 });
    }
    A.near = near; A.hot = clamp(hot, 0, 1); sc.sort((a, b) => a[0] - b[0]); for (const i of [0, 1]) { const s = sc[i]?.[1]; A.emit('scout' + i, s && A.above(s, 2.2, i), 9, 72, s?.stunT > 0 ? .2 : 1); } A.emit('reaper0', big ? A.above(big, 1.4, 2) : null, 7, 60);
    // steam: the nearest two jets that are still blowing
    let a = null, b = null, da = 1e9, db = 1e9; if (A.room.pipe > .2) for (const [x, z, id] of A.steam ||= m0?.L?.steam || []) if (F.steam?.[id]) { const d = hyp(x - e.x, z - e.z); if (d < da) { b = a; db = da; a = { x, y: 1.2, z }; da = d; } else if (d < db) { b = { x, y: 1.2, z }; db = d; } } A.emit('jet0', quiet ? null : a, 4.5, 40, 1, true); A.emit('jet1', quiet ? null : b, 4.5, 40, .8, true);
    // what moves by itself: the crane, the engine, the truck
    const la = F.ladle || 0, tr = F.train || 0, mv = clamp((Math.abs(la - (A.la ?? la)) / Math.max(dt, .001)) * 8, 0, 1), tv = clamp(Math.abs(tr - (A.tr ?? tr)) / Math.max(dt, .001) / 4, 0, 1); A.la = la; A.tr = tr; A.cr = lerp(A.cr || 0, mv, 1 - Math.exp(-dt * 4)); A.emit('crane0', A.cr > .02 ? { x: -2, y: 18, z: -85 } : null, 18, 110, A.cr, true);
    const st = m0?.stage ?? 0; A.emit('loco0', st >= 5 && st < 8 && !quiet && z0(e) ? { x: 28.6, y: 1.6, z: -93 - tr } : null, 8, 90, (st === 5 ? .5 : .7) + .5 * tv, true); const rd = m0?.flags?.ride; A.emit('truck0', st === 0 && rd !== undefined ? { x: F.truck.x, y: 1, z: F.truck.z - 2.6 } : st === 1 && m0.way === 'gate' ? { x: F.truck.x, y: 1, z: F.truck.z } : null, 7, 70, rd !== undefined ? .7 + .6 * clamp(rd / 3, 0, 1) : .3, true);
    // hundreds of feet
    const C = G.folk?.crowd; if (C && (st === 5 || st === 4) && !quiet) { let n = 0, x = 0, z = 0, q = 0; for (const p of C) if (p.on && p.sp > .3) { const d = hyp(p.x - e.x, p.z - e.z), k = 1 / (1 + d * d * .02); n++; q += k; x += p.x * k; z += p.z * k; } A.emit('feet0', n ? { x: x / q, y: .2, z: z / q } : null, 7, 60, clamp(n / 60, .15, 1.1), true); } else A.emit('feet0', null);
    // it
    const g = G.goliath, on = g && g.mode !== 'off' && !quiet; A.emit('goliath0', on ? at(g.eye) : null, 11, 100, g?.mode === 'dead' ? 0 : g?.mode === 'kneel' ? .28 : g?.mode === 'caught' ? .4 : .5, true); A.emit('field0', on && g.field > .1 ? at(g.eye) : null, 9, 60, g?.field || 0, true); for (const [k, x, z] of [['L', -24.4, -58], ['R', 13.4, -73.4]]) A.emit('coil' + k, st === 6 && F.coil?.[k] && !quiet ? { x, y: 2.4, z } : null, 7, 50, .8 + (g?.phase === 'field' ? .4 : 0));
  },
  // ---------------------------------------------------------------- small life
  life(A, dt) {
    if (A.story || A.hush < .5) return; const R = A.room, F = A.G.foundry || {}, amb = { bus: 'ambience', vary: .06, occ: false, hrtf: true, send: .2 }, loud = 1 - .5 * (A.threat || 0);
    if (R.works > .6 && F.belt < .1 && A.every('tick', dt, 2, 7)) A.play('gl_ping', { ...amb, pos: A.around(12, 40, rnd(4, 16)), group: 'cool', ref: 9, max: 70, gain: .16 * loud, rate: rnd(.7, 1.3) }); if (R.pipe > .5 && A.every('drip', dt, 1.5, 5)) A.play('chain5', { ...amb, pos: A.around(6, 18, 2.4), group: 'chain', ref: 3, max: 30, gain: .25 }); if (R.yard > .5 && A.every('yc', dt, 4, 11)) A.play('timber', { ...amb, pos: A.around(14, 34, 6), group: 'timber', ref: 9, max: 60, gain: .5 * loud });
  },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => { const s = m.stage, f = m.flags || {}; return Math.max(s === 1 && m.way === 'gate' ? .55 : 0, s === 2 && m.loud ? .55 : 0, s === 4 && f.go === 1 && !f.cl ? .5 : 0, s === 6 && A.G.goliath?.up ? .8 : 0, s === 7 && f.left > 0 ? .5 : 0, A.hot || 0); },
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, F = m?.flags || {}, q = A.story || A.done || A.dead ? 0 : 1, hot = smooth(.26, .5, h), g = A.G.goliath, up = g?.up && g.mode !== 'rise' && s === 6 && !(A.quietT > A.G.time.t) ? 1 : 0, gp = m?.gp || 0, clock = s === 7 && F.left > 0 ? 1 : 0;
    lv('m_hill6', q * (s === 0 && F.ride === undefined ? 1 : 0)); lv('m_yard6', q * (s === 0 && F.ride !== undefined || s === 1 && m.way === 'gate' ? 1 : 0) + q * (s === 1 && m.way !== 'gate' ? hot : 0)); lv('m_creep6', q * (s === 1 && m.way !== 'gate' && !(F.belt >= 0) ? 1 - .8 * hot : s === 3 ? .7 : 0));
    lv('m_line6', q * (s === 2 ? 1 - hot : 0)); lv('m_fight6', q * (s === 2 || s === 4 ? hot : 0)); lv('m_muzak6', q * A.room.set * (s === 4 ? 1 - .85 * hot : 0)); lv('m_walk6', q * (s === 5 && !F.st ? 1 : 0));
    lv('m_gol1', q * up * (gp === 0 ? 1 : 0)); lv('m_gol2', q * up * (gp === 1 ? 1 : 0)); lv('m_gol3', q * up * (gp === 2 ? 1 : 0)); lv('m_run6', q * clock); lv('m_ridge6a', q * (s === 8 && m.freed ? .9 : 0)); lv('m_ridge6b', q * (s === 8 && !m.freed ? .9 : 0));
  },
  stage(A, s) { A.near = 99; A.hot = 0; A.quietT = 0; A.cr = 0; A.la = A.tr = undefined; for (const v of A.voices) if (/^(goliath|crane|warn6)$/.test(v.group)) A.kill(v, .1); if (A.climbV) A.kill(A.climbV); A.climbV = null; },
  bind(A, on) {
    const foe = (e, o) => ({ pos: A.above(e, 1.2), key: e, bus: 'enemies', vary: .02, hrtf: true, occ: false, send: .16, ...o }), stop = () => { if (A.climbV) A.kill(A.climbV, .012); A.climbV = null; }, near = (p, o) => ({ ...W, pos: Array.isArray(p) ? pt(p) : at(p), occ: false, ...o }), big = (p, o) => ({ pos: at(p), bus: 'enemies', group: 'goliath', ref: 15, max: 160, vary: .04, occ: false, send: .24, ...o }), sting = (k, d = 0) => A.play(k, { ...M, delay: d }), eye = () => A.G.goliath.eye, hush = s => { A.quietT = A.G.time.t + s; };
    on('hack:start', () => { stop(); A.play('hk_start', H); A.climbV = A.play('hk_climb', H); }); on('hack:stop', stop); on('hack:none', () => A.play('hk_none', H)); on('hack:ready', () => A.play('hk_ready', { ...H, bus: 'ui' })); on('hack:slip', p => { stop(); A.play('hk_slip', foe(p.enemy, { group: 'clicker', ref: 10, max: 60 })); });
    on('hack:turn', p => { stop(); for (const v of A.voices) if (v.key === p.enemy) A.kill(v, .03); A.play('hk_turn', foe(p.enemy, { group: 'clicker', ref: 9, max: 60 })); }); on('hack:end', p => { if (!p.killed) A.play('hk_end', foe(p.enemy, { ref: 7, max: 60 })); });
    // the ways in
    on('street:rail', p => A.play('lf_slip', { ...W, pos: at(p.pos), group: 'rail', ref: 7, max: 40, gain: .4, vary: 0, occ: true })); on('foundry:ram', p => { A.duckGun = 1; A.stir(.4, 2); A.play('ram6', near(p.p, { ref: 13, max: 160 })); }); on('foundry:charge', p => A.play('charge6', near(p.p, { group: 'charge', ref: 4 }))); on('foundry:valve', p => { A.play('valve6', near(p.p, { group: 'valve', ref: 5 })); if (p.n === 3) sting('st_safe', A.toBeat(.4)); }); on('foundry:scald', p => A.play('scald6', near(p.p, { group: 'scald', ref: 5 }))); on('foundry:scan', p => A.play('scan6', near(p.p, { ref: 4 })));
    on('foundry:blast', p => { A.duckGun = 1; if (p.id === 'main') { A.play('blast6', near(p.p, { ref: 18, max: 260, vary: 0 })); sting('st_crit', .1); return; } A.play('blast_far', { bus: 'world', group: 'blast', send: .1, vary: .03 }); if (!A.bigged) { A.bigged = 1; sting('st_off', 1.2); setTimeout(() => { A.bigged = 0; }, 8000); } });
    // the line
    on('foundry:press', p => { const e = A.G.player.pos, d = hyp(p.p[0] - e.x, p.p[2] - e.z); if (d < 34 && A.room.works > .4) A.play('press6', near(p.p, { group: 'press', ref: 6, max: 34, gain: .8 })); }); on('foundry:alarm', () => { A.play('alarm6', { bus: 'world', group: 'alarm', send: .1, vary: 0 }); A.stir(.4, 3); }); on('foundry:rise', () => A.play('getup6', { bus: 'world', group: 'getup', send: .1 }));
    on('mission:radio', p => { if (p.line === 'l_in') sting('st_awe', .1); if (p.line === 'c_door') A.play('knock6', near([129.3, 1.3, 25.4], { ref: 4, delay: 0 })); if (p.line === 's_or') sting('st_left', .4); if (p.line === 'z_got') sting('st_safe', A.toBeat(.3)); if (p.line === 'm_us') sting('st_sun', .2); });
    // the street
    on('foundry:open', () => { A.play('slide6', near([104, 1.4, 0], { ref: 5, delay: .45 })); sting('st_door', .6); }); on('foundry:lock', p => A.play('unlock6', near(p.p, { ref: 6 })));
    // everything stops
    on('foundry:stop', () => { A.play('halt6', { bus: 'world', send: 0, vary: 0 }); A.play('heads6', { bus: 'enemies', send: 0, vary: 0, delay: 2.4 }); sting('st_stop', 2.8); A.heat = 0; });
    // it comes up
    on('goliath:rise', () => { A.play('lid_open', near([0, 0, -55], { group: 'crane', ref: 22, max: 200, vary: 0, gain: .65 })); A.play('gl_rise', near([-1, 2, -55], { group: 'crane', ref: 22, max: 200, vary: 0, delay: 3.6 })); A.play('lid_shut', near([0, 0, -55], { group: 'crane', ref: 20, max: 200, vary: 0, gain: .7, delay: 12.8 })); sting('st_rise', 3.2); hush(14.4); });
    on('goliath:step', p => { A.play('gl_step', big(p.pos, { gain: .68 })); const e = A.G.player.pos; A.stir(.02, .15); if (hyp(p.pos.x - e.x, p.pos.z - e.z) < 9) A.play('timber', near(p.pos, { group: 'timber', ref: 6, gain: .35, delay: .05 })); }); on('goliath:lift', p => A.play('gl_lift', big(p.pos, { ref: 9, max: 60 }))); on('goliath:slip', p => A.play('gl_slip', big(p.pos))); on('goliath:stomp', p => { stopWarn(); A.duckGun = 1; A.play('gl_stomp', big(p.pos, { bus: 'warn', ref: 18 })); });
    const stopWarn = () => { A.warnEnd = 0; for (const v of A.voices) if (v.group === 'warn6') A.kill(v, .03); }; on('goliath:warn', p => { const d = p.dur || 1.2; stopWarn(); A.warnEnd = (A.ctx?.currentTime || 0) + d; A.stir(.25, 1); A.play(p.kind === 'stomp' ? 'gl_leg' : p.kind === 'rake' ? 'gl_spin' : 'gl_cannon', { pos: p.kind === 'stomp' ? at(p.pos, 2) : at(eye()), bus: 'warn', group: 'warn6', ref: 20, max: 160, vary: 0, hrtf: true, occ: false, send: .12 }); });
    on('goliath:fire', p => { stopWarn(); A.duckGun = 1; A.play('gl_fire', big(p.from, { bus: 'warn', ref: 20, max: 220 })); if (p.to) A.play('land6', near(p.to, { group: 'impact', ref: 8, max: 80, gain: .7, delay: .04 })); }); on('goliath:rake', p => { A.warnEnd = 0; A.play('gl_rake', big(p.from, { group: 'rake', ref: 15 })); });
    on('goliath:ping', p => A.play('gl_ping', big(p.point, { group: 'impact', ref: 9 }))); on('goliath:field', p => A.play('gl_field', big(p.point, { group: 'impact', ref: 9 }))); on('goliath:hurt', p => A.play('gl_hurt', big(p.pos || eye(), { group: 'impact', ref: 11 })));
    on('goliath:stab', p => { stopWarn(); A.play('gl_stab', big(p.pos, { ref: 20 })); sting('st_crit', .05); A.stir(.3, 2); }); on('goliath:kneel', p => A.play(p.on ? 'gl_kneel' : 'gl_up', big(eye(), { ref: 18 }))); on('goliath:arc', p => { stopWarn(); A.duckGun = 1; A.play('gl_arc', big(p.to || eye(), { ref: 20, max: 200 })); if (p.n >= 1) sting('st_crit', .1); }); on('goliath:heave', p => A.play('gl_heave', big(p.pos, { ref: 14 })));
    on('works:breaker', p => A.play('coil_go', near(p.p, { ref: 10, max: 120 }))); on('foundry:lockdown', () => A.play('lockdown6', { bus: 'world', send: .2, vary: 0 })); on('works:start', () => { A.play('gl_call', big(eye(), { ref: 22 })); });
    on('foundry:pour', p => { hush(6); A.play('pour6', { bus: 'world', send: 0, vary: 0 }); }); on('foundry:quench', () => { hush(60); A.duckGun = 1; A.play('quench6', { bus: 'warn', send: 0, vary: 0 }); });
    // what it says, and that it stops
    on('goliath:hello', p => A.play('gl_call', big(eye(), { group: 'call6', ref: 12, max: 90, rate: 1, gain: .5, take: Math.min(2, p.i) }))); on('goliath:pin', () => { for (const v of A.voices) if (v.group === 'call6') A.kill(v, .2); A.play('charge6', near(eye(), { ref: 4 })); sting('st_end', 1.4); }); on('goliath:die', () => A.play('gl_die', { bus: 'enemies', send: 0, vary: 0 }));
    // ninety seconds
    on('foundry:fall', p => A.play('fall6', near([p.p[0], 9, p.p[2]], { group: 'fall', ref: 10, max: 80 }))); on('foundry:land', p => A.play('land6', near(p.p, { group: 'fall', ref: 9, max: 100 }))); on('foundry:rail', p => A.play('rail6', { bus: 'world', send: .1, vary: 0 })); on('foundry:brake', p => { A.play('brake5', near(p.p, { ref: 6 })); A.play('pull6', { bus: 'world', send: .1, vary: 0, delay: .9 }); A.play('horn6', { bus: 'world', send: 0, vary: 0, delay: 1.6 }); }); on('foundry:aboard', () => A.play('grab', { bus: 'world', send: .1, vary: 0 }));
    on('mission:stage', p => { if (p.stage === 8) sting('st_sun', .4); }); on('axiom:adapt', () => sting('st_adapt')); on('axiom:forget', () => sting('st_forget'));
  },
  story: {
    start(A, id) { A.titled = false; if (/^opening/.test(id)) A.play('open6', { ...M, group: 'story', late: true }); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .3); if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { for (const k of BEDS) A.setLoop(k, 0, 1.2); for (const [k] of foundry.spatial) A.setLoop(k, 0, .8); },
};
const z0 = e => e.x < 60;
