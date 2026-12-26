// The soundscape of chapter 8. A place with nothing wrong in it, a house that sounds the way it should, and a pass where the wind has never been told.
// In the valley no sound has an edge. The band is really there, on its stand; every other tune is only his. Up on the pass the old ones talk while they work, and one key puts them all out.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js'; import { inCar, inHouse, inBox } from '../level/garden/layout.js';
const BEDS = ['b_rail', 'b_tram', 'b_day', 'b_eve', 'b_house8', 'b_dawn8', 'b_pass', 'b_box8'], LAYERS = ['m_ride8', 'm_walk8', 'm_odd8', 'm_lane8', 'm_fire8', 'm_turn8', 'm_yard8', 'm_morn8', 'm_low8', 'm_pass8', 'm_coat8'], hyp = Math.hypot;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .16 }, at = (p, up = 0) => ({ x: p.x, y: (p.y || 0) + up, z: p.z }), pt = p => Array.isArray(p) ? { x: p[0], y: p[1], z: p[2] } : at(p);
const WATER = { x: 0, y: .9, z: -31 }, STAND = { x: 0, y: 2, z: -46.6 }, HILL = { x: 34, y: 1, z: -36 }, FIRE = { x: 71.4, y: .5, z: -33.4 }, CLOCK = { x: 74, y: 1.5, z: -32.6 }, RED = { x: 3.2, y: 5, z: 133.8 }, MIC = { x: 0, y: 2.2, z: -45.3 };
export const garden = {
  bank: 'c8/', air: 44, hear: 55, thin: .9, rooms: ['green', 'cabin', 'parlor', 'gorge'], start: 'green', wet: { green: .5, cabin: .7, parlor: .75, gorge: .8 },
  loops: [...BEDS.map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['water0', 'fountain', 'world'], ['band0', 'band8', 'world'], ['crowd0', 'crowd8', 'ambience'], ['dance0', 'swish', 'world'], ['fire0', 'hearth', 'world', true], ['clock0', 'myclock', 'world', true], ['engine0', 'engine8', 'world'], ['run0', 'run8', 'world'], ['red0', 'lampred', 'world', true], ['mic0', 'openmic', 'world', true], ['scout0', 'sc_fly', 'enemies', true]],
  tail(A) { const R = A.room; return R.gorge > .5 ? 'gorge' : R.cabin > .5 ? 'cabin' : R.parlor > .5 ? 'parlor' : 'green'; }, floor(A) { return A.room.parlor > .5 ? 'wood' : 'stone'; }, glass: () => false,
  // ---------------------------------------------------------------- the ground
  foot(A, p) { const k = { snow: 'step_snow', grass: 'step_grass', gravel: 'step_gravel' }[p.surface]; if (!k) return false; A.play(k, { bus: 'world', group: 'step', gain: p.crouch ? .5 : p.sprint ? 1.35 : 1, rate: p.sprint ? 1.05 : p.crouch ? .94 : 1, vary: .07, pan: p.foot ? .1 : -.1, send: .04 }); return true; },
  land(A, p) { if (p.surface !== 'snow') return false; A.play('land_snow', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 5, .4, 1.4), vary: .05 }); return true; },
  shell(A) { return A.room.gorge > .5; }, // into the snow
  hit(A, p) { if (p.surface !== 'snow') return false; A.play('step_snow', { pos: p.point, group: 'impact', ref: 3, max: 40, rate: 1.7, vary: .12, gain: .9, occ: false, send: .03 }); return true; },
  tread(A, p, k, q) { A.play('foot_snow', { pos: at(q, .1), bus: 'enemies', group: 'snowstep', ref: 5, max: 40, gain: k === 'hunter' ? .6 : 1, vary: .07, hrtf: true, occ: false, send: .06 }); return false; },
  bark: () => true, // what the old ones have to say they say in words
  // ---------------------------------------------------------------- voices
  radio: () => false,
  voice(A, p) { if (p.who === 'KADE' && !/^b_(name|tell|go|not)$/.test(p.line) || !p.who || A.story) return null; const q = Array.isArray(p.at) ? pt(p.at) : null; if (!q) return { send: .2 }; if (/^b_(name|tell|go|not)$/.test(p.line)) return { send: .3 }; const out = p.who === 'AXIOM' && A.room.parlor < .5, old = p.who === 'OLD UNIT'; return { pos: q, ref: out ? 12 : old ? 9 : 4, max: out ? 120 : old ? 80 : 30, hrtf: !out, occ: false, send: out || old ? .3 : .12 }; },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) {
    if (x > 100) { const k = inCar(x, z) ? 1 : inCar(x, z, .6) ? .4 : 0; w.cabin += k; w.green += 1 - k; return; } if (z > 50) { const b = inBox(x, z) ? 1 : 0; w.parlor += b; w.gorge += 1 - b; return; } if (x > 50) { const h = inHouse(x, z) ? 1 : 0; w.parlor += h; w.green += 1 - h; return; } w.green += 1;
  },
  beds(A, x, y, z) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, h = A.hush, R = A.room, D = G.layout?.doors || {}, set = (k, v, f) => { A.setLoop(k, v * h, .5); if (f) A.tone(k, f, .3); }, v = G.level?.ride?.speed || 0, coach = x > 100, up = z > 50, car = R.cabin, home = x > 50 && !coach && !up, ho = home ? R.parlor : 0, leak = lerp(1, .16 + .3 * Math.max(D.front?.open || 0, D.back?.open || 0), ho), cut = ho > .5 ? 900 : 20000;
    const night = st >= 2 && st < 5 ? 1 : 0, day = st === 1 ? 1 : 0, morn = st >= 5 && st < 8 ? 1 : 0, town = !coach && !up ? 1 : 0;
    set('b_rail', coach ? (1 - car * .72) * (1 - smooth(1, 8, v)) : 0, car > .5 ? 700 : 20000); set('b_tram', coach ? car * smooth(.3, 9, v) + car * .10 : 0); set('b_day', town * day * leak, cut); set('b_eve', town * night * leak * (st > 2 ? .7 : 1), cut); set('b_dawn8', town * morn * leak, cut); set('b_house8', ho);
    const bx = up ? R.parlor : 0, gal = z > 104 && z < 131 && Math.abs(x) < 4.6 ? .6 : 1; set('b_pass', up ? (1 - bx) * gal : 0, gal < 1 ? 2600 : 20000); set('b_box8', bx);
  },
  machines() { },
  call: (A, m, T, start) => city.call(A, m, T, start),
  bodies(A, dt) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, F = m?.flags || {}, e = G.player.pos, quiet = !!A.story, T = G.time.t, town = e.x < 50 && e.z < 50, lane = e.x > 50 && e.x < 100 && e.z < 50, up = e.z > 50 && e.x < 50, lp = (k, f) => { const l = A.loops.get(k); if (l?.lp) l.lp.frequency.setTargetAtTime(f, A.ctx.currentTime, .3); };
    // the square
    A.emit('water0', town && !quiet ? WATER : null, 4.5, 50, st === 2 ? .7 : 1, true); const pl = A.band && !quiet, far = A.bandFar || lane; A.bk = lerp(A.bk || 0, pl ? 1 : 0, 1 - Math.exp(-dt * 1.4)); A.emit('band0', A.bk > .02 && (town || lane) ? far ? HILL : STAND : null, far ? 15 : 8, far ? 90 : 110, A.bk * (far ? .55 : 1), true); lp('band0', lane ? A.room.parlor > .5 ? 480 : 1300 : 12000);
    A.emit('dance0', town && A.bk > .3 ? { x: 1.5, y: .1, z: -39.5 } : null, 5, 34, A.bk, true); const folk = st === 1 ? .85 : st === 2 ? 1 : st === 6 ? F.go ? m.tell ? 0 : .55 : F.m >= 2 ? .1 : .6 : 0; A.fk = lerp(A.fk || 0, folk, 1 - Math.exp(-dt * .9)); A.emit('crowd0', town && !quiet && A.fk > .02 ? { x: 0, y: 1.6, z: st === 1 ? -46 : -39 } : null, 9, 80, A.fk, true);
    A.emit('mic0', town && st === 6 && !F.go ? MIC : null, 1.8, 16, .8, true);
    // the house: a fire, and a clock he made
    const f = G.power?.v?.fire ?? 0; A.emit('fire0', lane && f > .05 && !quiet ? FIRE : null, 1.9, 16, .5 + .6 * f, true); A.emit('clock0', lane && st > 1 && !quiet ? CLOCK : null, 2, 15, .9, true); lp('fire0', A.room.parlor > .5 ? 16000 : 600); lp('clock0', A.room.parlor > .5 ? 16000 : 500);
    // the train
    const g = m?.gone || 0, v = F.go && st === 9 ? clamp((F.v || 0) / 11, 0, 1) : 0, eng = up && !quiet && g < 240 ? { x: 0, y: 1.8, z: 92.6 + g } : null; A.emit('engine0', eng, 6, 90, 1 - .5 * v, true); A.emit('run0', v > .02 && eng ? { x: 0, y: .6, z: 76 + g } : null, 11, 190, v, true); A.emit('red0', up && !quiet ? RED : null, 1.6, 14, .8, true);
    // the old ones
    let hot = 0, near = 1e9, sc = null; if (up) for (const o of G.enemies.list || []) { if (!o.alive || o.asleep || o.still) continue; const k = A.kind(o), d = hyp(o.pos.x - e.x, o.pos.z - e.z); if (k === 'scout') { sc = o; city.call(A, o, T); if (o.alerted) hot += .3 * smooth(60, 12, d); continue; } if (o.alerted) hot += .34 * smooth(70, 16, d); near = Math.min(near, d); if (k !== 'hunter' || d > 55 || quiet || o.stunT > 0) continue; const q = A.breath.get(o); if (q === undefined) A.breath.set(o, T + rnd(.2, 1.2)); else if (T > q) { A.breath.set(o, T + rnd(1.1, 2.4)); A.play('hn_breath', { pos: A.above(o, .7), bus: 'enemies', group: 'breath', key: o, ref: 6, max: 46, vary: .07, rate: .92, hrtf: true, occ: false, send: .12 }); } }
    A.near = near; A.hot = clamp(hot, 0, 1); A.emit('scout0', sc ? A.above(sc, 2.2) : null, 9, 72, sc?.stunT > 0 ? .2 : 1);
  },
  // ---------------------------------------------------------------- small life
  life(A, dt) {
    if (A.story || A.hush < .5) return; const st = A.G.mission?.stage ?? 0, e = A.G.player.pos, R = A.room, amb = { bus: 'ambience', vary: .06, occ: false, hrtf: true, send: .2 }; if (e.x < 50 && e.z < 50 && (st === 1 || st === 2) && A.every('cups', dt, 5, 13)) A.play('pan8', { ...amb, pos: { x: -25.6, y: 1.1, z: -50 + rnd(-3, 3) }, ref: 5, max: 40, gain: .9 });
    if (e.x > 50 && e.x < 100 && st === 2 && A.every('owl', dt, 22, 40)) A.play('owl8', { ...amb, pos: { x: 86, y: 7, z: -46 }, ref: 14, max: 120, gain: R.parlor > .5 ? .3 : 1, lp: R.parlor > .5 ? 700 : 3000 }); if (R.parlor > .6 && e.z < 50 && A.every('board', dt, 16, 40)) A.play('board8', { ...amb, pos: A.around(3, 7, 2.6), ref: 3, max: 20 });
    if (e.z > 50 && e.x < 50 && R.gorge > .6 && st >= 8 && A.every('shed', dt, 18, 44)) A.play('shed7', { ...amb, pos: { x: e.x + (rnd(0, 1) > .5 ? 24 : -24), y: 9, z: e.z + rnd(-16, 16) }, ref: 12, max: 90, gain: .7 });
  },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => m.stage === 8 && !m.flags?.off ? clamp(A.hot || 0, 0, 1) * .8 : 0,
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, F = m?.flags || {}, q = (A.story || A.done || A.dead ? 0 : 1) * ((A.stillT || 0) > A.G.time.t ? 0 : 1), odd = s === 1 ? Object.keys(m.saw || {}).length : 0, fight = s === 8 && !F.off ? smooth(.22, .5, Math.max(h, (A.hot || 0) * .8)) : 0;
    lv('m_ride8', q * (s === 0 && F.rT !== undefined ? .95 : 0)); lv('m_walk8', q * (s === 1 && !A.none ? odd > 1 ? 0 : F.cake === 2 ? .6 : 1 : 0)); lv('m_odd8', q * (s === 1 && odd > 1 && !A.none ? 1 : 0)); lv('m_lane8', q * (s === 2 && F.lane && !(F.gt >= 2) ? 1 : 0)); lv('m_fire8', q * (s === 3 && F.ck >= 3 || s === 3 && m.asked?.length ? 1 : 0));
    lv('m_turn8', q * (s === 4 && !F.up ? 1 : 0)); lv('m_yard8', q * (s === 5 && F.a ? 1 : 0)); lv('m_morn8', q * (s === 6 && (!(F.m >= 2) || F.go && !m.tell) ? 1 : s === 7 ? .8 : 0)); lv('m_low8', q * (s === 8 && !F.off ? 1 - fight : 0)); lv('m_pass8', q * fight); lv('m_coat8', q * (s === 9 ? 1 : 0));
  },
  stage(A, s) { A.stillT = 0; A.none = 0; if (s !== 2) A.band = A.bandFar = 0; for (const v of A.voices) if (v.group === 'olds') A.kill(v, .2); },
  mute: A => (A.G.mission?.stage ?? 0) < 8,
  bind(A, on) {
    const near = (p, o) => ({ ...W, pos: pt(p), occ: false, ...o }), hand = (k, o) => A.play(k, { bus: 'world', vary: .03, send: .14, ...o }), sting = (k, d = 0) => A.play(k, { ...M, delay: d }), hush = s => { A.stillT = Math.max(A.stillT || 0, A.G.time.t + s); };
    on('garden:door', p => { if (p.id === 'car') A.play('tdoor', near(p.pos, { ref: 4, take: p.open ? 0 : 1, vary: 0 })); else A.play('leaf8', near(p.pos, { ref: 3.4, rate: p.id === 'box' ? .9 : 1 })); }); on('garden:squeak', p => { hush(16); A.play('squeak8', near(p.pos, { ref: 4, vary: 0, hrtf: true })); });
    on('garden:bell', p => A.play('bell8', near(p.pos, { ref: 6, vary: 0 }))); on('garden:give', p => A.play('give8', near(p.pos, { ref: 3, vary: 0 }))); on('garden:sit', () => { hand('sit8'); if (A.G.mission?.stage === 0) hand('bread8', { delay: 2.4 }); }); on('garden:music', p => { A.band = p.on ? 1 : 0; A.bandFar = p.far ? 1 : 0; if (p.quiet) A.bk = p.on ? 1 : 0; });
    on('garden:knock', p => { hush(8); A.play('knock8', near(p.pos, { ref: 5, vary: 0, hrtf: true, bus: 'warn' })); }); on('garden:mic', p => { if (p.on) { hush(99); A.play('mic8', near(p.pos, { ref: 8, take: 0, vary: 0 })); A.play('mic8', near({ x: 0, y: 5, z: -66 }, { ref: 16, take: 1, vary: 0, gain: .4, delay: .16 })); } else { A.stillT = 0; A.play('mic8', near(p.pos || MIC, { ref: 8, take: 1, vary: 0, gain: .6 })); } });
    on('garden:ticket', p => A.play('tick8', near(p.pos, { ref: 3, vary: 0 }))); on('garden:lever', p => { A.play('lever8', near(p.pos, { ref: 6, max: 140, vary: 0, take: p.n ? 1 : 0, send: .3 })); A.stir(.05, .3); }); on('garden:key', p => A.play('key8', near(p.pos, { ref: 3, vary: 0 }))); on('garden:lock', p => { hush(99); A.play('lock8', near(p.pos, { ref: 5, vary: 0 })); });
    on('garden:train', p => { if (p.go) A.play('tgo', { bus: 'world', send: .1, vary: 0 }); else if (!A.G.mission?.tries) A.play('tstop', near(p.pos, { ref: 14, max: 160, vary: 0, send: .25 })); }); on('garden:up', () => hand('rise8'));
    // all of them, for good
    on('old:stop', () => { for (const v of A.voices) if (v.group === 'olds' || v.group === 'call') A.kill(v, .5); A.play('off8', { bus: 'enemies', send: .1, vary: 0, delay: 2. }); sting('st_off', 3.2); });
    on('ask:open', () => A.play('askup', { bus: 'ui', send: 0, vary: 0, group: 'ask' })); on('ask:move', () => A.play('askmove', { bus: 'ui', send: 0, group: 'ask' })); on('ask:pick', () => A.play('askpick', { bus: 'ui', send: 0, vary: 0, group: 'ask' }));
    on('mission:radio', p => {
      const k = p.line, st = A.G.mission?.stage; if (k === 'v_look') hush(3); if (k === 'w_all') { A.none = 1; hush(16); sting('st_none', .3); } if (k === 's_this') sting('st_same', .2); if (k === 'f_clock') sting('st_same', 3.6); if (k === 'a_file') { hush(11); sting('st_shoe', .5); } if (k === 'a_many') hush(15); if (k === 'u_three') hush(60); if (k === 'u_third') sting('st_third', .4); if (k === 'u_count') hush(14);
      if (k === 'b_tell') sting('st_told', (p.dur || 10) - 1); if (k === 'b_not2') sting('st_left', .4); if (k === 'v_hello') sting('st_in', .2); if (k === 'x_box') sting('st_safe', .3); if (k === 'z_stop') hush(4); if (k === 'g_ward') hush(9); if (k === 's_way' && st === 2) A.play('st_safe', { ...M, delay: .2, gain: .6 });
    });
    on('axiom:adapt', () => sting('st_adapt')); on('axiom:forget', () => sting('st_forget'));
  },
  story: {
    start(A, id) { A.titled = false; if (/^opening/.test(id)) A.play('open8', { ...M, group: 'story', late: true }); else if (/^closing/.test(id)) A.play('st_end', { ...M, group: 'story' }); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .3); if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { for (const k of BEDS) A.setLoop(k, 0, 1.2); for (const [k] of garden.spatial) A.setLoop(k, 0, .8); },
};
