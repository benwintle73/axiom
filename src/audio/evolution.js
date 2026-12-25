// The soundscape of chapter 9. Going down through one machine's years: each floor is the one above it with something left out, first the people, then the pauses, then the noise, then everything.
// One tune, and it is a radio: 62 beats, 54 for somebody sitting down, 96, 180, one note, nothing. No music at all while the machine with your habits is on its feet: your boots, its limp, a cord.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js';
const BEDS = ['b_ridge9', 'b_tun9', 'b_shop9', 'b_cor9', 'b_week9', 'b_shaft9', 'b_names9', 'b_lib9', 'b_home9'], LAYERS = ['m_ridge9', 'm_hold9', 'm_coat9', 'm_tap9', 'm_candle9', 'm_done9'], hyp = Math.hypot;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .16 }, pt = p => Array.isArray(p) ? { x: p[0], y: p[1], z: p[2] } : { x: p.x, y: p.y || 0, z: p.z };
const TUNES = [['tune62', 62, 3.4, 40], ['tune54', 54, 3.4, 40], ['tune96', 96, 15, 90], ['tune180', 180, 17, 100], ['onenote9', -1, 18, 90]], FALL = { x: 58, y: 1, z: 64 }, RADIO = { x: 0, y: 1.5, z: 6.6 }, HUM = { x: 122.2, y: 4.9, z: -77 }, LAST = { x: 120, y: 1.8, z: -25 }, WHEELS = { x: 120, y: 3.4, z: -2 }, STAIRS = { x: 120, y: 3.4, z: -63 };
export const evolution = {
  bank: 'c9/', air: 58, hear: 55, thin: .9, rooms: ['ridge', 'shop', 'tunnel', 'cor', 'week', 'shaft', 'names', 'lib', 'home'], start: 'ridge', wet: { ridge: .5, shop: .75, tunnel: .9, cor: .85, week: .75, shaft: .85, names: .6, lib: 1.05, home: .7 },
  loops: [...BEDS.map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['spring0', 'spring9', 'world'], ['hum0', 'hum9', 'world', true], ['tap0', 'tap9', 'world', true], ['flame0', 'flame9', 'world', true], ['blur0', 'blur9', 'world'], ['blank0', 'blank9', 'world'], ['slide0', 'slide9', 'world'], ['slide1', 'slide9', 'world'], ['hoist0', 'hoist9', 'world'], ['cord0', 'cord9', 'enemies', true], ['merc0', 'merc9', 'enemies', true], ['grate0', 'grate9', 'world'], ['river0', 'river9', 'enemies'], ['scout0', 'sc_fly', 'enemies', true], ...TUNES.map(([k]) => [k, k, 'world'])],
  tail(A) { const R = A.room; for (const k of ['ridge', 'week', 'shaft', 'names', 'lib', 'cor']) if (R[k] > .5) return k; return R.tunnel > .5 ? 'cor' : 'shop'; }, floor(A) { const R = A.room; return R.shop > .5 || R.home > .5 ? 'wood' : R.week > .5 ? 'tile' : 'stone'; }, glass: () => false,
  // ---------------------------------------------------------------- the ground
  foot(A, p) {
    const q = { bus: 'world', group: 'step', gain: p.crouch ? .5 : p.sprint ? 1.35 : 1, rate: p.sprint ? 1.04 : p.crouch ? .95 : 1, vary: .06, pan: p.foot ? .1 : -.1, send: .04 };
    if (p.surface === 'snow') return !!A.play('step_snow', q) || true; if (p.surface === 'water') { if (A.room.tunnel < .5) A.play('step_wet', q); return true; } // to the knee, a stride is one long sound: see wade
    if (A.room.lib > .5 && p.surface !== 'wood') { A.play('step_lib', { ...q, send: .3 }); return true; } return false;
  },
  land(A, p) { if (p.surface === 'snow') { A.play('land_snow', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 5, .4, 1.4), vary: .05 }); return true; } return A.room.shaft > .5 && (p.speed || 0) > 6; },
  shell(A) { return A.room.ridge > .5 || A.room.tunnel > .5; },
  hit(A, p) { if (p.surface === 'snow') { A.play('step_snow', { pos: p.point, group: 'impact', ref: 3, max: 40, rate: 1.7, vary: .12, gain: .9, occ: false, send: .03 }); return true; } if (p.surface === 'water') { A.play('imp_water', { pos: p.point, group: 'impact', ref: 4, max: 40, vary: .1 }); return true; } return false; },
  tread(A, p, k, q) { if ((A.G.mission?.stage ?? 0) === 6) return true; if (A.G.mission?.stage !== 1) return false; evolution.rubber(A, q); return true; },
  rubber(A, q) { const t = A.G.time.t, p = pt(q); if (A.rub && t - A.rub.t < .13 && hyp(A.rub.x - p.x, A.rub.z - p.z) < 1.5) return; A.rub = { t, x: p.x, z: p.z }; A.play('u_step', { pos: p, bus: 'enemies', group: 'snowstep', ref: 4.5, max: 40, vary: .06, hrtf: true, occ: false, send: .1 }); },
  bark: A => { const s = A.G.mission?.stage ?? 0; return s < 3 || s === 6; }, // the polite ones say it in words, and the last one does not say it
  // ---------------------------------------------------------------- voices
  radio: () => false,
  voice(A, p, delay = 0) {
    const k = p.line || '', w = p.who || '', q = Array.isArray(p.at) ? pt(p.at) : p.at?.x !== undefined ? pt(p.at) : null; if (k === 'x_call' && !A.story) return { send: .5 }; if (A.story || w === 'KADE' || /^v_/.test(k)) return null; if (w === 'AXIOM, LATER' || !q) return { send: .06 };
    if (w === 'AXIOM' && k[0] === 'z') return { pos: { x: 116, y: 5, z: -76 }, ref: 3.4, max: 30, hrtf: true, occ: false, send: .1 }; // not a loudspeaker: the thing in the chair
    if (w === 'AXIOM') { A.play('ax9', { pos: q, bus: 'world', ref: 11, max: 130, vary: 0, occ: false, send: .2, delay: Math.max(0, delay - .34) }); return { pos: q, ref: 14, max: 140, occ: false, send: .24 }; }
    if (/^AXIOM/.test(w)) return { pos: q, ref: w === 'AXIOM, 2038' ? 5 : 16, max: 140, occ: false, send: w === 'AXIOM, 2038' ? .1 : .22 };
    if (w === 'JUNO') return { pos: q, ref: A.room.lib > .5 ? 7 : 4, max: 90, hrtf: true, occ: false, send: .1 }; if (w === 'MERCER') return { pos: q, ref: 4, max: 60, hrtf: true, occ: false, send: .16 }; if (w === 'ECHO') return { pos: q, ref: 3.4, max: 40, hrtf: true, occ: false, send: .08 }; return { pos: q, ref: 7, max: 70, hrtf: true, occ: false, send: .22 };
  },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) {
    if (x < 80) { if (z > 58) { w.ridge += 1; return; } if (x > 24.4) { w.tunnel += 1; return; } if (z > 52) { w.shop += 1; return; } if (z > 22) { w.cor += .6; w.shop += .4; return; } w[z > -14 ? 'shop' : 'cor'] += 1; return; }
    if (z > 136) w.cor += 1; else if (z > 86) w.week += 1; else if (z > 40) w.shaft += 1; else if (z > -5) w.names += 1; else if (z > -16) { w.names += .4; w.lib += .6; } else if (z > -60) w.lib += 1; else if (z > -68) { w.lib += .4; w.home += .6; } else w.home += 1;
  },
  beds(A, x, y, z) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, h = A.hush, R = A.room, D = G.layout?.doors || {}, V = G.power?.v || {}, set = (k, v, f) => { A.setLoop(k, v * h, .5); if (f) A.tone(k, f, .3); }, wind = clamp(G.air9?.wind ?? .35, 0, 1), up = x < 80, front = D.front?.open || 0, porch = up && z > 52 && z <= 58 ? 1 : 0;
    set('b_ridge9', R.ridge * (.65 + .6 * wind) + porch * (.14 + .5 * front), porch ? 500 + 9000 * front : 20000); set('b_tun9', R.tunnel); set('b_shop9', R.shop * (up ? 1 : 0) + (up && z > 22 && z < 52 ? .4 : 0)); set('b_cor9', R.cor * (up && z > 22 ? .4 : 1));
    set('b_week9', R.week * (V.week ?? 1)); set('b_shaft9', R.shaft); set('b_names9', st > 5 ? 0 : R.names, z < -5 ? 900 : 20000); set('b_lib9', R.lib * (.45 + .55 * (V.lib ?? 1)) * (A.choke ? .4 : 1)); set('b_home9', R.home * (A.fuse ? .7 : 1));
  },
  machines() { },
  call: (A, m, T, start) => city.call(A, m, T, start),
  bodies(A, dt) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, e = G.player.pos, quiet = !!A.story, T = G.time.t, up = e.x < 80, k = v => 1 - Math.exp(-dt * v), R = A.room, tone = (n, f) => { const l = A.loops.get(n); if (l?.lp) l.lp.frequency.setTargetAtTime(f, A.ctx.currentTime, .3); };
    A.emit('spring0', up && !quiet && e.z > 50 ? FALL : null, 3.4, 60, 1, true);
    // the radio, and what became of it. Before the first room it is a rumor of one, along a wooden passage
    const n = A.tn || {}, pre = st === 0 && up && !n.bpm && e.z < 50 && (e.x < 24 || e.z < 30); for (const [key, bpm, ref, max] of TUNES) { const on = !quiet && (n.bpm === bpm || pre && bpm === 62) ? pre ? .8 : n.vol ?? 1 : 0, g = (A.tg ||= {}); g[key] = lerp(g[key] || 0, on, k(bpm === 62 || bpm === 54 ? 1.6 : 1.1)); const p = n.bpm === bpm && n.pos ? n.pos : g[key] > .02 ? (A.tl ||= {})[key] || RADIO : null; if (n.bpm === bpm && n.pos) (A.tl ||= {})[key] = n.pos; A.emit(key, g[key] > .02 ? p : null, st === 2 ? 7 : ref, max, g[key], true); if (pre && bpm === 62) tone(key, 900); }
    // the counter over the bench
    const C = A.ct; A.emit('blur0', C && C.rate >= 5 && !quiet ? C.pos : null, 8, 60, 1, true); A.emit('blank0', st === 5 && !quiet ? C?.st === 5 ? C.pos : WHEELS : null, 5, 40, 1, true); if (C && C.rate > 0 && C.rate < 5 && !quiet && (C.t -= dt) <= 0) { C.t = 1 / C.rate; A.play('clack9', { ...W, pos: C.pos, ref: 9, max: 80, occ: false, send: .3 }); }
    // things that run
    const L = [...(A.sl ||= new Map()).values()].filter(s => T - s.t < .5 && s.v > .03).map(s => ({ s, d: hyp(s.p.x - e.x, s.p.y - e.y, s.p.z - e.z) })).sort((a, b) => a.d - b.d); for (let i = 0; i < 2; i++) { const o = L[i]?.s; A.emit('slide' + i, o && !quiet ? o.p : null, 5, 46, o ? .35 + .65 * o.v : 0, true); }
    A.emit('hoist0', A.hs > T && !quiet ? { x: e.x, y: e.y + 2.4, z: e.z } : null, 4, 40, 1, true); A.emit('grate0', st === 3 && !quiet && (G.power?.v?.week ?? 1) > .5 && !(G.level?.evo?.armsLeft?.() === 0) ? { x: 119, y: 2, z: 108 } : null, 10, 60, .9, true); A.riv = lerp(A.riv || 0, st === 5 && R.names > .5 ? 1 : 0, k(2.4)); A.emit('river0', A.riv > .02 && !quiet ? { x: 120, y: .8, z: clamp(e.z - 3, -1, 35) } : null, 9, 60, A.riv, true);
    // him
    const b = G.enemies?.evo?.boss, H = A.mp, bp = H && !A.mdead ? b?.pos ? { x: b.pos.x, y: b.pos.y + 1.3, z: b.pos.z } : { x: H.x, y: H.y + 1.3, z: H.z } : null; A.emit('merc0', st === 6 && !quiet ? bp : null, 2.6, 22, 1); A.cv = lerp(A.cv || 0, A.cT > T ? A.cw : 0, k(6)); A.emit('cord0', A.cv > .02 && A.cp && !quiet ? A.cp : null, 5, 46, A.cv, true);
    if (A.choke && A.every('choke', dt, .72, .78)) A.play('heart', { bus: 'ui', group: 'body', send: 0, gain: 1.1, vary: .01 });
    // upstairs: a tap and a hum, and then neither
    A.emit('hum0', st >= 8 && !A.fuse && !quiet && e.z < -60 ? HUM : null, 2.2, 26, st === 9 ? 1 : .5); A.tv = lerp(A.tv || 0, A.tap ? T - A.tap.t > 12 ? .5 : 1 : 0, k(A.tap ? .8 : 5)); A.emit('tap0', A.tv > .02 && A.tl9 && !quiet ? A.tl9 : null, 2.4, 24, A.tv, true); A.emit('flame0', A.fl && !quiet ? A.fl : null, 1.1, 9, 1, true);
    let hot = 0, sc = null; if (st > 0 && st < 6) for (const o of G.enemies.list || []) { if (!o.alive || o.asleep || o.still) continue; const d = hyp(o.pos.x - e.x, o.pos.z - e.z), K = A.kind(o); if (K === 'scout') { sc = o; city.call(A, o, T); if (o.alerted) hot += .3 * smooth(60, 12, d); continue; } if (o.alerted) hot += .34 * smooth(60, 12, d); if (K !== 'hunter' || d > 46 || quiet || o.stunT > 0) continue; const q = A.breath.get(o); if (q === undefined) A.breath.set(o, T + rnd(.2, 1.2)); else if (T > q) { A.breath.set(o, T + rnd(.8, 1.8)); A.play('hn_breath', { pos: A.above(o, .7), bus: 'enemies', group: 'breath', key: o, ref: 6, max: 46, vary: .05, rate: 1.14, hrtf: true, occ: false, send: .14 }); } } // no head, so no throat: only the fan
    A.hot = clamp(hot, 0, 1); A.emit('scout0', sc ? A.above(sc, 2.2) : null, 9, 72, sc?.stunT > 0 ? .2 : 1);
  },
  // ---------------------------------------------------------------- small life
  life(A, dt) {
    if (A.story || A.hush < .5) return; const st = A.G.mission?.stage ?? 0, e = A.G.player.pos, R = A.room, amb = { bus: 'ambience', vary: .06, occ: false, hrtf: true, send: .3 };
    if (R.tunnel > .5 && A.every('drip', dt, 1.6, 5)) A.play('drip', { ...amb, group: 'drip', pos: A.around(3, 12, 2.4), ref: 4, max: 30 }); if (R.ridge > .6 && A.every('shed', dt, 20, 46)) A.play('shed7', { ...amb, pos: { x: e.x + (rnd(0, 1) > .5 ? 26 : -26), y: 8, z: e.z + rnd(-14, 20) }, ref: 12, max: 90, gain: .6 });
    if (st === 5 && R.names > .5 && A.every('near', dt, 1.1, 3.4)) A.play('rv_near', { ...amb, bus: 'enemies', pos: A.around(1.4, 4, 1), ref: 2.6, max: 20, gain: .7 }); if (R.lib > .5 && st === 6 && !A.mp && !A.choke && A.every('stuck', dt, 13, 26)) A.play('stuck9', { ...amb, bus: 'world', pos: LAST, ref: 7, max: 60 });
  },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => m.stage > 0 && m.stage < 5 ? clamp(A.hot || 0, 0, 1) * .8 : 0,
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, F = m?.flags || {}, q = (A.story || A.done || A.dead ? 0 : 1) * ((A.stillT || 0) > A.G.time.t ? 0 : 1), up = A.G.player.pos.x < 80, fight = s > 1 && s < 5 ? smooth(.2, .5, Math.max(h, (A.hot || 0) * .8)) : 0;
    lv('m_ridge9', q * (s === 0 && up && A.room.ridge > .5 && F.way === undefined ? 1 : 0)); lv('m_hold9', q * fight * (s === 2 ? .6 : 1)); lv('m_coat9', q * (s === 7 && A.cue === 'coat' ? 1 : 0)); lv('m_tap9', q * (s === 8 && A.cue === 'tap' ? 1 : 0)); lv('m_candle9', q * (s === 9 && A.cue === 'candle' ? 1 : 0)); lv('m_done9', q * (s === 9 && A.cue === 'done' ? 1 : 0));
  },
  stage(A, s) { A.stillT = 0; A.cue = null; A.mp = null; A.mdead = false; A.choke = false; A.cT = 0; A.hs = 0; A.fuse = false; A.fl = null; A.lit = 0; A.sl?.clear(); if (s !== 8) A.tap = null; if (A.ct && A.ct.st !== s) A.ct = null; for (const v of A.voices) if (v.group === 'sting') A.kill(v, .6); },
  mute: A => { const s = A.G.mission?.stage ?? 0; return !s || s > 5; },
  bind(A, on) {
    const G = A.G, near = (p, o) => ({ ...W, pos: pt(p), occ: false, ...o }), hand = (k, o) => A.play(k, { bus: 'world', vary: .03, send: .14, ...o }), sting = (k, d = 0, g = 1) => A.play(k, { ...M, delay: d, gain: g, group: 'sting' }), hush = s => { A.stillT = Math.max(A.stillT || 0, G.time.t + s); }, put = (k, p, o) => p.pos ? A.play(k, near(p.pos, o)) : hand(k, { vary: o?.vary, take: o?.take }), foe = (k, p, o) => p.pos ? A.play(k, near(p.pos, { bus: 'enemies', ref: 6, max: 70, hrtf: true, send: .2, ...o })) : hand(k, { bus: 'enemies', take: o?.take });
    // the ridge and the way in
    on('bell', p => { hush(6); put('bell9', p, { ref: 7, max: 120, vary: 0, send: .2 }); });
    on('e9:door', p => { const i = p.id, o = p.open ? 0 : 1; if (i === 'front') put('fdoor9', p, { ref: 5, take: o, vary: 0 }); else if (i === 'late' || i === 'lateB') { if (i !== 'late' || !p.open) put('late9', p, { ref: 7, max: 90, vary: 0, gain: .7, rate: p.open ? 1 : 1.12, send: .25 }); } else if (i === 'slot') put('slot9', p, { ref: 9, max: 90, vary: 0, send: .25 }); else put('leaf9', p, { ref: i === 'knob' ? 7 : 4, max: 70, take: p.open ? rnd(0, 1) > .5 ? 1 : 0 : 2 }); });
    on('battery', p => hand({ die: 'bat_die', swap: 'bat_swap', on: 'bat_on' }[p.k] || 'bat_on', { vary: 0, send: .06 })); on('wade', p => { const v = clamp((p.v ?? 1.4) / 2.4, .5, 1.2); A.play('wade9', { bus: 'world', group: 'step', gain: v, rate: .94 + .08 * v, vary: .06, send: .1 }); });
    // the tune, and the counter
    on('tune', p => { A.tn = p.bpm ? { bpm: p.bpm < 0 ? -1 : p.bpm <= 57 ? 54 : p.bpm < 80 ? 62 : p.bpm < 140 ? 96 : p.bpm < 400 ? 180 : -1, pos: p.pos ? pt(p.pos) : null, vol: p.vol ?? 1 } : {}; if (A.tn.bpm && !A.tn.pos) A.tn.pos = RADIO; });
    on('counter', p => { const s = G.mission?.stage ?? 0; A.ct = { pos: pt(p.pos || LAST), rate: p.rate || 0, t: 8, st: s }; if (!p.rate && s < 5) A.play('clack9', near(p.pos || LAST, { ref: 6, max: 70, delay: 3.2, send: .25 })); }); on('counter:drop', p => { hush(2); A.play('drop9', { ...near(p.pos || LAST, { ref: 9, max: 160, vary: 0, send: .4 }) }); });
    on('may', p => { if (p.k === 'ask') return; put(p.k === 'yes' ? 'may_yes' : 'may_wait', p, { ref: 4, vary: 0 }); });
    // machines with manners
    for (const [e, k, r] of [['wake', 'u_wake', 5], ['hold', 'u_hold', 4], ['taut', 'u_taut', 5], ['plug', 'u_plug', 5], ['lie', 'u_lie', 5]]) on('unit:' + e, p => foe(k, p, { ref: r })); on('unit:step', p => p.pos && evolution.rubber(A, p.pos)); on('old:ask', p => foe('o_ask', p, { vary: 0 })); on('old:aside', p => foe('o_aside', p, { vary: 0 }));
    on('late:lamp', p => put('lamp9', p, { ref: 6, max: 90, send: .35 })); on('late:open', p => put('late9', p, { ref: 8, max: 110, vary: 0, send: .35 })); on('stool:sit', () => hand('stool9'));
    on('arm:move', p => put('arm_move', p, { ref: 6, max: 60 })); on('arm:weld', p => put('arm_weld', p, { ref: 6, max: 60, group: 'weld' })); on('arm:break', p => { put('arm_break', p, { ref: 10, max: 140, send: .3 }); A.stir(.2, .6); }); on('breaker', p => { put('breaker9', p, { ref: 14, max: 160, vary: 0, send: .4 }); hush(2); });
    on('hoist:start', () => { hand('h_start', { vary: 0 }); A.hs = G.time.t + 7; }); on('hoist:stop', () => { hand('h_stop', { vary: 0 }); A.hs = 0; }); on('drop', p => hand('land9', { gain: clamp((p.h || 3) / 3, .5, 1.3), group: 'step' }));
    on('slide', p => { const S = A.sl ||= new Map(), o = S.get(p.i) || { v: 0, go: false }; o.p = pt(p.pos); o.v = clamp(p.v || 0, 0, 1); o.t = G.time.t; S.set(p.i, o); if (!o.go && o.v > .10) { o.go = true; A.play('slide_go', near(o.p, { ref: 6, max: 46, group: 'slide' })); } else if (o.go && o.v < .05) { o.go = false; A.play('slide_stop', near(o.p, { ref: 7, max: 60, group: 'slide', send: .25 })); } });
    on('river', p => { if (p.k === 'in') put('rv_in', p, { ref: 8, vary: 0 }); else if (p.k === 'near') foe('rv_near', p, { ref: 2.6, max: 24, group: 'river' }); else if (p.k === 'bump') foe('rv_bump', p, { ref: 3, group: 'river' }); else if (/^(take|give|mend)$/.test(p.k)) hand('rv_' + p.k, { bus: 'enemies', vary: 0 }); });
    // him, and the two of you
    on('mercer:step', p => { const q = pt(p.pos); A.mp = q; foe(p.foot === 'L' ? 'mc_L' : 'mc_R', p, { ref: 7, max: 80, vary: .04, group: 'estep', send: .3 }); }); on('mercer:cord', p => { A.cp = pt(p.pos); A.cw = clamp(p.v ?? 1, 0, 1); A.cT = G.time.t + .35; });
    on('mercer:tell', p => { for (const v of A.voices) if (v.group === 'sting') A.kill(v, .8); foe('mc_tell', p, { ref: 11, max: 90, vary: 0, bus: 'warn', send: .1 }); }); on('mercer:guess', p => foe('mc_guess', p, { ref: 8, vary: .01 })); on('mercer:wrong', p => foe('mc_wrong', p, { ref: 11, vary: .02 })); on('mercer:lookup', p => foe('mc_look', p, { ref: 7 })); on('mercer:break', p => { foe('mc_break', p, { ref: 12, max: 140, take: clamp((p.part || 1) - 1, 0, 2), vary: 0, send: .4 }); A.stir(.2, .8); }); on('mercer:still', p => foe('mc_still', p, { vary: 0 }));
    on('hands', () => { hush(60); hand('hands9', { vary: 0, send: .3 }); }); on('throat', p => { A.choke = !!p.on; hand('throat9', { take: p.on ? 0 : 1, vary: 0, bus: 'enemies' }); }); on('mercer:kick', () => hand('kick9', { bus: 'enemies' })); on('call', () => { hand('call9', { bus: 'voice', vary: 0, send: 0 }); A.play('socks9', near(STAIRS, { ref: 14, max: 120, vary: 0, delay: 8.2, send: .5 })); });
    on('mercer:stop', p => { A.mdead = true; foe('mc_stop', p, { vary: 0, ref: 5 }); }); on('plug:pull', p => { A.mdead = true; A.choke = false; hush(7); put('pull9', p, { ref: 12, max: 160, vary: 0, send: .4 }); });
    // hers, and the dark kitchen
    on('coat', p => { A.cue = 'coat'; hand({ wrong: 'coat_wrong', undo: 'coat_undo', right: 'coat_right' }[p.k] || 'coat_right', { vary: 0, send: .06 }); }); on('tap', p => { const q = pt(p.pos || [109.4, 5, -77.6]); if (p.on) { A.tap = { t: G.time.t }; A.tl9 = q; A.cue = 'tap'; } else A.tap = null; A.play(p.on ? 'tapon9' : 'tapoff9', near(q, { ref: 3, hrtf: true })); });
    on('kill:lamp', p => put('k_lamp', p, { ref: 3, vary: 0 })); on('kill:speaker', p => put('k_speaker', p, { ref: 3, vary: 0 })); on('kill:toaster', p => put('k_toaster', p, { ref: 3, vary: 0 })); on('kill:fuse', p => { hush(4); put('k_fuse', p, { ref: 3, vary: 0 }); G.mission?.later ? G.mission.later(.9, () => { A.fuse = true; }) : A.fuse = true; });
    on('candle', p => { put(p.on ? 'candle9' : 'puff9', p, { ref: 3, vary: 0 }); A.fl = p.on ? pt(p.pos) : null; A.cue = p.on ? 'candle' : null; }); on('click9', p => { A.cue = null; hush(5); put('click9', p, { ref: 5, vary: 0, bus: 'warn', hrtf: true, send: .2 }); });
    on('lib:light', p => { if (!A.lit) { A.lit = 1; A.play('st_lights', { ...M, group: 'story' }); } A.play('light9', near(p.pos, { ref: 16, max: 160, send: .4 })); });
    on('ask:open', () => A.play('askup', { bus: 'ui', send: 0, vary: 0, group: 'ask' })); on('ask:move', () => A.play('askmove', { bus: 'ui', send: 0, group: 'ask' })); on('ask:pick', () => A.play('askpick', { bus: 'ui', send: 0, vary: 0, group: 'ask' }));
    on('mission:radio', p => {
      const k = p.line, d = p.dur || 4; if (k === 'w_room') sting('st_room', .6); if (k === 'a_early') sting('st_early', .4); if (k === 'l_card') sting('st_who', 1.2); if (k === 'f_who') sting('st_him', .2); if (k === 'j_know') sting('st_noth', 1.4); if (k === 't_read') { hush(9); sting('st_glad', 1.6); } if (k === 't_hole') A.cue = 'coat';
      if (k === 'd_lie') { hush(12); sting('st_lie', 1.8); } if (k === 'q_met') { A.cue = null; } if (k === 'q_never') sting('st_wires', d - 2.6); if (k === 'h_9') { hush(14); sting('st_same', 1.6); } if (k === 'z_batt') A.cue = 'done'; if (k === 'z_begun') { hush(14); sting('st_begun', d - 2.4); }
    });
    on('axiom:adapt', () => sting('st_adapt')); on('axiom:forget', () => sting('st_forget'));
  },
  story: {
    start(A, id) { A.titled = false; A.lit = 0; for (const v of A.voices) if (v.group === 'sting') A.kill(v, 1.2); if (/^opening/.test(id)) A.play('open9', { ...M, group: 'story', late: true }); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'city') A.play('dream9', { ...M, group: 'story' }); if (n === 'black') { A.wake = false; for (const v of A.voices) if (v.group === 'story') A.kill(v, .5); if (/^closing/.test(A.story)) A.play('st_end', { ...M, group: 'story', delay: 1.2, gain: .7 }); } if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .3); if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { A.tn = {}; for (const k of BEDS) A.setLoop(k, 0, 1.2); for (const [k] of evolution.spatial) A.setLoop(k, 0, .8); },
};
