// The soundscape of chapter 13. A very quiet room with a floor that moves, and under it one note that nobody mentions. What is loud in here is what the player brought. Then a street, four ways.
// What moves, lights up and lies down is read from the simulation (G.level.pegs, G.level.w, the mission's own flags), never from a cue.
import { clamp, lerp, smooth } from './util.js'; import { city } from './city.js'; import { SX, FLAP, HALL, ARCH } from '../level/white/layout.js';
const STREET = { destroy: 'd', control: 'c', rewrite: 'r', partners: 'p' }, BEDS = ['b_way13', 'b_white13', 'hum13', 'b_crag13', 'b_dawn13', 'b_street_d', 'b_street_c', 'b_street_r', 'b_street_p', 'b_hall13', 'b_works13', 'b_deep13'], LAYERS = ['m_fightA13', 'm_fightB13', 'm_fightC13', 'm_shown13', 'm_tale13', 'm_dust13', 'm_gold13', 'm_asks13', 'm_sun13'], hyp = Math.hypot;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .14 }, pt = p => Array.isArray(p) ? p.length === 2 ? { x: p[0], y: 1, z: p[1] } : { x: p[0], y: p[1], z: p[2] } : { x: p.x, y: p.y || 0, z: p.z };
const TAP = { x: 1.6, y: 1.1, z: -11.2 }, SLOT = { x: FLAP[0] + .5, y: .5, z: FLAP[1] }, PUMP = { x: SX - 5.2, y: .9, z: -98 }, WALL = { x: SX + 6.8, y: 1.8, z: -56 };
export const white = {
  bank: 'c13/', air: 60, hear: 46, thin: .95, rooms: ['way', 'white', 'crag', 'street', 'hall', 'works', 'deep'], start: 'way', wet: { way: .8, white: .8, crag: .4, street: .5, hall: .7, works: .6, deep: .5 },
  loops: [...BEDS.map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['pegs0', 'pegs13', 'world'], ['paper0', 'paper13', 'world'], ['tap0', 'tap13', 'world'], ['pump0', 'pump13', 'world'], ['build0', 'build13', 'world']],
  tail(A) { const R = A.room; return R.white > .5 ? 'white' : R.way > .5 ? 'way' : 'open'; }, floor: () => 'stone', glass: () => false,
  // ---------------------------------------------------------------- the ground
  foot(A, p) { const g = p.crouch ? .42 : p.sprint ? 1.4 : 1, k = A.room.white > .5 ? 'step_white' : A.room.street > .5 ? 'step_street' : ''; if (!k) return false; A.play(k, { bus: 'world', group: 'step', rate: p.sprint ? 1.03 : p.crouch ? .95 : 1, vary: .05, pan: p.foot ? .1 : -.1, send: k === 'step_white' ? .16 : .08, gain: g }); return true; },
  land(A, p) { if (A.room.white < .5) return false; A.play('land13', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 6, .4, 1.1) }); return true; },
  hit(A, p) { if (A.room.white < .5 || p.surface === 'metal' || p.surface === 'flesh') return false; A.play('chip13', { pos: p.point, group: 'impact', ref: 3.5, max: 60, vary: .07, gain: p.source === 'player' ? .85 : 1.05, send: .2 }); if (Math.random() < .25) A.play('dust13', { pos: p.point, group: 'dust', ref: 2.4, max: 20, vary: .08, delay: .3 }); return true; },
  bark: () => true, // nobody in here calls out
  // ---------------------------------------------------------------- voices
  radio: () => false,
  voice: (A, p, delay = 0) => A.story ? null : white.mouth(A, p, delay),
  mouth(A, p) {
    const w = p.who || '', st = A.G.mission?.stage ?? 0, k = p.line || '', late = /^[mvg]_/.test(k) && st < 9, q = p.at && (Array.isArray(p.at) || p.at.x !== undefined) ? pt(p.at) : null; if (w === 'KADE') return null; if (/^z_/.test(k)) return { send: .2 }; if (w === 'ECHO') return { send: late ? .02 : .05 };
    if (st < 9 && (w === 'AXIOM' || w === 'THE NEW ONE')) return { send: late ? .02 : .08 }; // from nowhere that you could point at; and in the end, simply near
    if (w === 'THE WEATHER') return { send: .12 }; if (st === 9 && (w === 'AXIOM' || w === 'THE NEW ONE')) return { pos: q || { x: SX, y: 3, z: -34 }, ref: 22, max: 200, occ: false, send: .1 };
    if (!q) return { send: .05 }; const e = A.G.player.pos; if (w !== 'FUMIKO' && hyp(q.x - e.x, q.z - e.z) > 60) return { send: .06 }; return { pos: q, ref: 4.8, max: 80, hrtf: true, occ: false, send: late ? .03 : A.room.white > .5 ? .1 : .05 };
  },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) { w[A.deep13 ? 'deep' : x < -100 ? 'crag' : x < 100 ? z > 29.8 ? 'way' : 'white' : x > HALL.x0 && z > HALL.z0 && z < HALL.z1 ? 'hall' : x < ARCH.x1 && z > ARCH.z0 && z < ARCH.z1 ? 'works' : 'street'] += 1; },
  beds(A, x, y, z) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, end = m?.S?.end, h = A.hush, R = A.room, F = m?.flags || {}, set = (k, v, f, t = .5) => { A.setLoop(k, clamp(v, 0, 1.4) * h, t); if (f) A.tone(k, f, .3); };
    // while somebody is reading, nothing else in the world makes a sound
    const read = A.read13 = lerp(A.read13 || 0, A.reading ? 1 : 0, .3), hum = A.humOn && st < 9 && !(st === 8 && end === 'destroy') ? 1 : 0, air = 1 - .85 * read, open = R.street + .28 * R.hall + .3 * R.works;
    A.hum13 = lerp(A.hum13 || 0, hum * (1 - read), hum && !A.reading ? .1 : .5); set('hum13', A.hum13 * (R.white + .6 * R.way) * (st > 6 ? 1.25 : st > 1 && st < 5 ? .7 : 1), 0, .25);
    set('b_way13', R.way + .2 * R.white * smooth(20, 30, z)); set('b_white13', R.white * air); const day = R.crag * clamp(G.snow?.tod ?? 0, 0, 1); set('b_crag13', R.crag * (1 - .7 * day)); set('b_dawn13', day); for (const e in STREET) set('b_street_' + STREET[e], st === 9 && end === e ? open : 0, R.street > .5 ? 20000 : 1500); set('b_hall13', R.hall); set('b_works13', R.works); set('b_deep13', R.deep);
  },
  machines() { },
  call: (A, m, T, start) => city.call(A, m, T, start),
  bodies(A, dt) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, F = m?.flags || {}, e = G.player.pos, L = G.level, quiet = !!A.story || A.deep13, k = v => 1 - Math.exp(-dt * v), end = m?.S?.end, emit = (key, q, ref, max, v, open = true) => A.emit(key, !quiet && v > .01 && q ? q : null, ref, max, v, open);
    // the floor is heard from wherever it is going up, which is mostly round you
    A.pegk = lerp(A.pegk || 0, L?.pegs?.moving && A.room.white > .4 ? 1 : 0, k(L?.pegs?.moving ? 4 : 2)); const f = A.pegAt || { x: 0, z: 0 }; emit('pegs0', { x: lerp(e.x, f.x, .4), y: .2, z: lerp(e.z, f.z, .4) - .8 }, 9, 80, A.pegk);
    emit('tap0', st === 6 ? TAP : null, 2.6, 26, F.clear ? .5 : 1); emit('paper0', st === 8 && end === 'partners' && A.reading && (m.page || 0) > 0 ? SLOT : null, 1.8, 24, m.talking ? .55 : 1);
    emit('pump0', st === 9 && end === 'destroy' ? PUMP : null, 4, 50, 1, false); emit('build0', st === 9 && end === 'partners' ? WALL : null, 4, 60, 1, false);
    if (A.deepT && G.time.t > A.deepT) A.deep13 = true; let hot = 0; for (const o of G.enemies.list || []) if (o.alive && o.prompt && !o.caught) hot += .3 * smooth(30, 6, hyp(o.pos.x - e.x, o.pos.z - e.z)); A.hot = clamp(hot, 0, 1);
  },
  life(A, dt) { if (A.story || A.hush < .5) return; const st = A.G.mission?.stage ?? 0; if (st === 8 && A.reading && A.every('bird', dt, 9, 17)) A.play('bird13', { bus: 'ambience', vary: .05, occ: false, hrtf: true, group: 'bird', pos: { x: FLAP[0] - 2, y: 3.4, z: 4 }, ref: 5, max: 40, send: .2 }); },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => m.stage > 1 && m.stage < 5 && !m.flags?.over && !m.flags?.done ? clamp(.25 + (A.hot || 0) * .6, 0, .85) : 0,
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, F = m?.flags || {}, end = m?.S?.end, T = A.G.time.t, q = (A.story || A.done || A.dead || A.deep13 ? 0 : 1) * ((A.stillT || 0) > T ? 0 : 1), fight = smooth(.12, .5, Math.max(h, (A.hot || 0) * .8)), on = !F.over && !F.done && !m?.lead, lost = (A.lostT || 0) > T ? 0 : 1;
    lv('m_fightA13', q * (s === 2 && on ? .6 + .4 * fight : 0)); lv('m_fightB13', q * (s === 3 && on ? .6 + .4 * fight : 0)); lv('m_fightC13', q * lost * (s === 4 && on ? .55 + .4 * fight : 0));
    lv('m_shown13', q * (s === 5 && F.go && !F.end ? .9 : 0)); lv('m_tale13', q * (s === 8 && end === 'rewrite' && F.tell ? clamp(F.tell / 13, .12, 1) : 0)); const walk = s === 9 && A.walkT < T && !F.sat && !F.end ? 1 - .45 * (A.room.hall + A.room.works) : 0; for (const [e, l] of [['destroy', 'm_dust13'], ['control', 'm_gold13'], ['rewrite', 'm_asks13'], ['partners', 'm_sun13']]) lv(l, q * (end === e ? walk : 0));
  },
  stage(A, s) { A.stillT = 0; A.humOn = s < 9; A.reading = false; A.deep13 = false; A.deepT = 0; A.lostT = 0; A.walkT = A.G.time.t + (s === 9 ? 14 : 0); for (const v of A.voices) if (v.group === 'sting') A.kill(v, 1.2); },
  mute: A => { const s = A.G.mission?.stage ?? 0; return s < 2 || s > 4; },
  bind(A, on) {
    const G = A.G, near = (p, o) => ({ ...W, pos: pt(p), occ: false, ...o }), hand = (k, o) => A.play(k, { bus: 'world', vary: .03, send: .1, ...o }), sting = (k, d = 0, g = 1, o) => A.play(k, { ...M, delay: d, gain: g, group: 'sting', ...o }), hush = s => { A.stillT = Math.max(A.stillT || 0, G.time.t + s); }, put = (k, p, o) => p?.pos ? A.play(k, near(p.pos, o)) : hand(k, { vary: o?.vary, take: o?.take }), foe = (k, p, o) => { const q = p.enemy?.pos; return q ? A.play(k, near({ x: q.x, y: (q.y || 0) + 1.2, z: q.z }, { bus: 'enemies', ref: 6, max: 60, hrtf: true, send: .14, key: p.enemy, ...o })) : hand(k, { bus: 'enemies' }); }, inside = () => A.room.white > .4;
    // the note, and the floor
    on('hum', p => { A.humOn = !!p.on; }); on('floor:go', p => { A.pegAt = pt(p.pos); if (inside()) put('go13', p, { ref: 10, max: 90, group: 'heavy', gain: clamp((p.time || 5) / 7, .45, 1) }); }); on('floor:still', () => inside() && hand('still13', { gain: .8, send: .2 })); on('floor:lift', p => put('lift13', p, { ref: 5, max: 60 })); on('floor:drop', p => put('drop13', p, { ref: 7, max: 60, vary: 0 }));
    // they are not looking at you
    on('prompt:aim', p => foe('aim13', p, { bus: 'warn', ref: 9, max: 60, vary: 0, send: .06 })); on('prompt:open', p => foe('open13', p, { delay: .16 })); on('prompt:shut', p => foe('shut13', p, { group: 'shut' })); on('prompt:struck', p => foe('shut13', p, { group: 'shut' })); on('prompt:cross', p => foe('cross13', p, { ref: 7 })); on('prompt:caught', p => foe('caught13', p, { ref: 6, vary: 0 })); on('prompt:free', p => foe('free13', p, { ref: 6, vary: 0 }));
    on('prints:fork', () => { hand('fork13', { vary: 0 }); }); on('prints:out', () => hand('pout13', { vary: 0, delay: .1 })); on('act', p => { A.lostT = G.time.t + 5.5; sting('st_act', .1, 1, { take: clamp((p.n || 1) - 1, 0, 2) }); });
    // hands
    on('gun:down', () => hand('gundown13', { vary: 0 })); on('gun:up', () => hand('gunup13', { vary: 0 })); on('hand:take', () => hand('take13', { vary: 0 })); on('hand:go', () => hand('tug13')); on('hand:on', () => hand('tug13', { gain: .5, rate: .92 })); on('hand:lost', () => hand('lose13', { vary: 0 }));
    // what it wants to know
    on('scene:lamp', p => put('out13', p, { ref: 8, max: 60, gain: .3, rate: 1.7 })); on('scene:read', p => sting(p.on ? 'st_err1' : 'st_err0', .3)); on('bar:clear', () => { hand('clear13', { vary: 0 }); sting('st_reply', 3); }); on('gun:lay', () => { hand('lay13', { vary: 0 }); }); on('choice:hold', p => hand('hold_' + p.k, { vary: 0, group: 'hold' })); on('choice:let', () => { for (const v of A.voices) if (v.group === 'hold') A.kill(v, .12); hand('letgo13', { vary: 0 }); });
    // what you chose
    on('handle', () => { hush(60); hand('handle13', { vary: 0, group: 'heavy' }); }); on('lights:out', () => hand('out13', { send: .3 })); on('match', p => put('match13', p, { ref: 3, vary: 0, send: .03 })); on('sit', () => { hand('sit13', { vary: 0 }); sting('st_chair', 2.4); }); on('order13', p => { hand('order13', { vary: 0, take: p.i || 0, send: .3 }); if (p.i === 2) sting('st_eyes', 2.6); }); on('cable', () => hand('cable13', { vary: 0 }));
    // paper
    on('flap', p => put('flap13', p, { ref: 5, max: 60, vary: 0 })); on('read', p => { A.reading = !!p.on; hand('page13', { send: .03, gain: p.on ? 1 : .7 }); });
    // a year on
    on('bells', p => { const k = { destroy: 'bells_d', rewrite: 'bells_r', partners: 'bells_p' }[p.k]; A.play(p.k === 'control' ? 'st_empty' : 'st_year', { ...M, group: 'sting', delay: .8 }); if (k) A.play(k, { bus: 'ambience', vary: 0, send: 0, flat: true, delay: p.k === 'partners' ? 5 : 2.4, group: 'bells' }); }); on('button:wakes', () => A.play('btnwake13', near([SX - 21.4, 1.1, -107.2], { ref: 3, max: 30, vary: 0 })));
    on('credits', p => { hush(900); for (const v of A.voices) if (v.group === 'sting' || v.group === 'bells') A.kill(v, 2.); A.play('fall13', { ...W, vary: 0, send: 0, flat: true, delay: 2.2 }); A.deepT = G.time.t + 2.4; }); on('red', () => { A.play('red13', { ...W, vary: 0, send: .1, flat: true }); });
    const CUES = { w_hi: ['st_white', .4], w_ex: ['st_exam', 4], h_feet: ['st_prints', .2], q_sure: ['st_asked', 3], q_first: ['st_first', .6], c_due: ['st_due', .3], x_river: ['st_river', 2.6], x_echo: ['st_dawn', .6], r_new: ['st_newone', .3], m_let: ['st_let', .8], v_stay: ['st_stay', 1], g_story: ['st_story', 1.4], a_ice: ['st_lemon', .6], d_ice: ['st_lemon', .6] };
    on('mission:radio', p => { const c = CUES[p.line]; if (c) sting(...c); }); on('axiom:adapt', () => sting('st_adapt')); on('axiom:forget', () => sting('st_forget'));
  },
  story: {
    start(A) { A.titled = false; for (const v of A.voices) if (v.group === 'sting') A.kill(v, 1.2); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'black') A.wake = false; if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { for (const k of BEDS) A.setLoop(k, 0, 1.2); for (const [k] of white.spatial) A.setLoop(k, 0, .8); },
};
