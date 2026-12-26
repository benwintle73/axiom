// The soundscape of chapter 11. Warm rain, and under it one low note that a whole city holds: fifty in a second. You take the note away, a district at a time, and find out what was behind it.
// What hums, turns and falls is read from the simulation (G.power, G.sag, G.level.tk, G.enemies.tok), never from a cue: when a street sounds dark, it is.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js'; import { UPRISING } from '../core/lines_uprising.js'; import { NEON, VENDING, POLES, SHOP, BATH, LEVERS, FISH, STARS, BRAKE, RAIL, TRAIN8, PORCH } from '../level/tokyo/layout.js';
const BEDS = ['b_sack11', 'b_lane11', 'b_house11', 'b_under11', 'b_street11', 'b_dark11', 'b_bridge11', 'b_car11', 'b_square11', 'b_mast11', 'b_last11', 'b_road11', 'b_dawn11', 'feet11', 'thou11', 'hum11'], LAYERS = ['m_lane11', 'm_drumA', 'm_drumB', 'm_drumC', 'm_board11', 'm_climb11', 'm_lord11', 'm_walk11'], hyp = Math.hypot;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .14 }, pt = p => Array.isArray(p) ? p.length === 2 ? { x: p[0], y: 1, z: p[1] } : { x: p[0], y: p[1], z: p[2] } : { x: p.x, y: p.y || 0, z: p.z };
const WALL = { x: 68.4, y: 1.9, z: 131.4 }, BOIL = { x: -35.7, y: 1, z: 178.6 }, PACHI = { x: -19, y: 1.8, z: 62 }, FANS = [{ x: FISH[0], y: 1, z: FISH[1] }, { x: STARS[0], y: 1, z: STARS[1] }], DRUM = { x: 129, y: 122, z: -240 }, LEVER = { x: LEVERS.x, y: -5.6, z: LEVERS.z }, BEAM = { x: 0, y: 16, z: -190 }, SHOPIN = { x: (SHOP.x0 + SHOP.x1) / 2, y: 2.6, z: (SHOP.z0 + SHOP.z1) / 2 };
const EAVES = POLES.map(([x, z]) => ({ x: x + .8, y: 2.8, z: z + 1 })), TINS = [{ x: -36.8, y: 3, z: 176.5 }, { x: PORCH.x, y: 2.6, z: PORCH.z }, { x: BATH.x1, y: 3, z: 172 }, ...VENDING.map(([x, z]) => ({ x, y: 1.9, z }))], VEND = VENDING.map(([x, z]) => ({ x, y: 1, z })), SIGNS = NEON.map(([x, y, z]) => ({ x, y, z }));
const nearest = (e, L, not) => { let a = null, d = 1e9; for (const q of L) { if (q === not) continue; const k = (q.x - e.x) ** 2 + (q.z - e.z) ** 2; if (k < d) { d = k; a = q; } } return a; };
export const tokyo = {
  bank: 'c11/', air: 60, hear: 55, thin: .9, rooms: ['lane', 'paper', 'under', 'street', 'car', 'deck', 'square', 'mast'], start: 'lane', wet: { lane: .6, paper: .5, under: .85, street: .7, car: .5, deck: .5, square: .8, mast: .5 },
  loops: [...BEDS.map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['neon0', 'neon11', 'world'], ['neon1', 'neon11', 'world'], ['vend0', 'vend11', 'world'], ['shop0', 'shop11', 'world'], ['clock0', 'clock11', 'world'], ['cart0', 'cart11', 'world'], ['bell0', 'bell11', 'world'], ['boil0', 'boiler11', 'world'], ['pachi0', 'pachi11', 'world'], ['fan0', 'fish11', 'world'], ['fan1', 'stars11', 'world'], ['wheels0', 'wheels11', 'world'], ['weight0', 'weight11', 'world'], ['brake0', 'brake11', 'world'], ['lord0', 'lord11', 'enemies'], ['beam0', 'beam11', 'world'], ['umbr0', 'umbr11', 'world'], ['tin0', 'tin11', 'world'], ['gut0', 'gut11', 'world'], ['scout0', 'sc_fly', 'enemies', true]],
  tail(A) { const R = A.room; if (R.mast > .5) return 'mast'; if (R.square > .5) return 'square'; if (R.deck + R.car > .5) return 'deck'; return R.street > .5 ? 'street' : 'lane'; }, floor(A) { return A.room.paper > .5 ? 'wood' : 'stone'; }, glass: (A, p) => p && p.z > 187.3 && p.z < 187.7 && p.x > -60 && p.x < -47,
  wetOut: A => A.G.mission?.stage !== 5 && A.room.under + A.room.paper + A.room.car < .5 && !tokyo.inside(A.G.player.pos),
  inside: e => e.x < 50 && (e.z > 187.5 && e.z < 199 && e.x > -60 && e.x < -47 || e.z < -226),
  // ---------------------------------------------------------------- the ground
  foot(A, p) {
    const s = p.surface, k = A.room.paper > .5 ? 'step_mat' : s === 'metal' ? 'step_iron' : s === 'grass' ? 'step_grass' : tokyo.wetOut(A) && s !== 'wood' ? 'step_rain' : '', g = p.crouch ? .42 : p.sprint ? 1.45 : 1; if (!k) return false;
    A.play(k, { bus: 'world', group: 'step', rate: p.sprint ? 1.03 : p.crouch ? .95 : 1, vary: .06, pan: p.foot ? .1 : -.1, send: .08, gain: g }); if (k === 'step_rain' && Math.random() < (p.sprint ? .3 : .08)) A.play('splash11', { bus: 'world', group: 'step', gain: .6 * g, vary: .08, send: .08 }); return true;
  },
  land(A, p) { if (!tokyo.wetOut(A) || p.surface === 'grass' || p.surface === 'metal') return false; A.play('land', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 5, .4, 1.4) }); A.play('splash11', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 6, .3, 1.1) }); return true; },
  hit(A, p) { if (p.surface === 'water') { A.play('imp_water', { pos: p.point, group: 'impact', ref: 4, max: 40, vary: .1 }); return true; } return false; },
  tread(A, p, k, q) { if (k !== 'sentinel' || A.G.mission?.stage !== 5) return false; A.play('step_grass', { pos: q, bus: 'enemies', group: 'estep', key: p.enemy, ref: 3, max: 30, vary: .06, rate: .85, send: .04 }); return true; },
  // the street speaks when it has a hand on somebody; and while its line is a sentence, it does not also chirp
  bark: (A, p) => !!p.enemy?.army || !!p.enemy?.rank || !!p.enemy?.assistant,
  // ---------------------------------------------------------------- voices
  // the same line in another mouth is another file
  key(A, p) { const L = UPRISING[p.line]; return L && p.text && p.text !== L[1] && A.bank.get(`v_${p.line}_x`) ? p.line + '_x' : p.line; },
  radio: () => false,
  voice: (A, p, delay = 0) => A.story ? null : tokyo.mouth(A, p, delay),
  mouth(A, p, delay) {
    const k = p.line || '', w = p.who || '', e = A.G.player.pos, S = A.G.layout.speakers || {}, far = v => hyp(v.x - e.x, v.y - e.y, v.z - e.z); if (w === 'KADE' || w === 'OKORO') return w === 'KADE' ? null : { send: .02 }; let q = p.at && (Array.isArray(p.at) || p.at.x !== undefined) ? pt(p.at) : null;
    if (/AXIOM/.test(w)) { if (!q) for (const s of Object.values(S)) { const v = pt(s); if (!q || far(v) < far(q)) q = v; } A.play('ax11', { pos: q, bus: 'world', ref: 11, max: 260, vary: 0, occ: false, send: .1, delay: Math.max(0, delay - .34) }); return { pos: q, ref: 15, max: 300, occ: false, send: .08 }; }
    if (w === 'STATION') return { pos: q || LEVER, ref: 12, max: 90, occ: false, send: .2 }; if (w === 'OVERLORD') return { pos: q || { x: 129, y: 134, z: -218 }, ref: 24, max: 300, occ: false, send: .3 };
    if (k === 't_mada' || k === 't_mada2') return { pos: q, ref: 40, max: 420, occ: false, send: .3 }; if (w === 'ECHO') return q ? { pos: q, ref: 3, max: 40, hrtf: true, occ: false, send: .05 } : { send: .04 };
    if (w === 'ASSISTANT' || w === 'SENTINEL') return q ? { pos: q, ref: 5, max: 60, hrtf: true, occ: false, send: .08 } : { send: .05 }; if (!q || far(q) > 34) return { radio: true, gain: .9 };
    return { pos: q, ref: w === 'TIN MAN' ? 5 : 4.4, max: 60, hrtf: true, occ: false, send: A.room.under > .5 ? .2 : .05 };
  },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) {
    const p = A.G.player.pos, one = k => { w[k] += 1; }; if (x > 50) return one(z > 125 ? 'paper' : z > 80 ? 'under' : z > -120 ? 'square' : 'mast'); if (z > 187.5 || z < -226) return one('paper'); if (z > 110) return one('lane'); if (z > 26) return one('street');
    if (z > -150) return one(Math.abs(x - TRAIN8.x) < 1.6 && p.y > 9 ? 'car' : p.y > 5 ? 'deck' : 'street'); one('square');
  },
  zone(e) { return e.x > 50 ? e.z > 125 ? 'oba' : e.z > 80 ? 'under' : e.z > -120 ? 'green' : 'mast' : e.z > 187.5 ? 'konbini' : e.z > 110 ? 'lanes' : e.z > 26 ? 'kappa' : e.z > -150 ? 'bridge' : e.z > -226 ? 'square' : 'lobby'; },
  power(A, e) { const v = k => A.G.power?.v?.[k] ?? 0, z = tokyo.zone(e); return z === 'kappa' ? v('nishi') : z === 'bridge' ? e.z < TRAIN8.dark ? v('west') : .35 * v('west') : z === 'square' || z === 'lobby' ? v('oshi') : z === 'under' ? v('sig') * .5 : z === 'oba' ? v('night') * .3 : z === 'mast' ? .16 * v('neg') : z === 'green' ? 0 : v('neg'); },
  // every district that is still lit can be heard from the others, a little
  glow(A) { const v = A.G.power?.v || {}; return .25 * ((v.neg || 0) + (v.nishi || 0) + (v.west || 0) + (v.oshi || 0)); },
  beds(A, x, y, z) {
    const G = A.G, st = G.mission?.stage ?? 0, h = A.hush * (A.sil ?? 1), R = A.room, set = (k, v, f) => { A.setLoop(k, clamp(v, 0, 1.4) * h, .5); if (f) A.tone(k, f, .3); }, fall = clamp((G.snow?.fall ?? .5) / .6, 0, 1.5), pw = A.pw = lerp(A.pw ?? 0, tokyo.power(A, G.player.pos), .2), glow = A.glow11 = lerp(A.glow11 ?? 0, tokyo.glow(A), .1), road = st === 5 && x > 50 && z < 80, e = G.player.pos, wait = st === 9 && (A.child || 0);
    set('b_sack11', st === 0 && A.sacked ? 1.1 : 0); const shop = tokyo.inside(e) ? smooth(12, 1, e.z - 187.5) : 0, out = st === 0 && A.sacked ? 0 : 1; set('b_lane11', out * (R.lane * fall + (z > 187.5 ? .25 + .5 * shop : 0)), z > 187.5 ? 900 + 5000 * shop : 20000); set('b_house11', x > 50 ? R.paper : 0); set('b_under11', R.under);
    const dk = 1 - smooth(.1, .5, pw); set('b_street11', R.street * fall * (1 - dk)); set('b_dark11', (R.street + R.lane * .8) * fall * dk * (st > 5 ? 1 : 0)); set('b_bridge11', R.deck * (.6 + .4 * fall)); set('b_car11', R.car); set('b_square11', z < -150 && x < 50 ? R.square + (z < -226 ? .35 : 0) : 0, z < -226 ? 1200 : 20000);
    const high = x > 50 ? R.mast : 0; set('b_mast11', high * (1 - .82 * wait) * (A.dawn ? .35 : 1)); set('b_last11', high * wait * (A.dawn ? .5 : 1)); set('b_dawn11', A.dawn && high ? 1 : 0); set('b_road11', road ? 1 : 0);
    // the people. Behind you is one road's worth; behind that it is more like weather
    A.walk11 = lerp(A.walk11 || 0, road && A.crowd ? smooth(.15, .9, A.crowd === 2 ? 1 : (G.player.speed || 0)) : 0, .06); set('feet11', A.walk11 * (A.crowd === 2 ? 1.2 : .8)); set('thou11', road && A.crowd ? A.crowd === 2 ? 1 : .35 + .3 * A.walk11 : 0);
    // the note
    const l = A.loops.get('hum11'), sag = G.sag ? Math.min(1, G.sag.t / 4) : 0; set('hum11', road ? 0 : Math.max(pw, .28 * glow) * (R.paper ? 1 - .45 * R.paper : 1) * (1 - .25 * sag)); if (l) { const r = 1 - .2 * sag * sag; if (Math.abs((l.r ?? 1) - r) > .001) { l.r = r; l.src.playbackRate.setTargetAtTime(r, A.ctx.currentTime, .12); } }
  },
  machines() { },
  call: (A, m, T, start) => city.call(A, m, T, start),
  bodies(A, dt) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, F = m?.flags || {}, e = G.player.pos, quiet = !!A.story, T = G.time.t, k = v => 1 - Math.exp(-dt * v), K = G.level?.tk, S = m?.S || {}, pow = q => G.power?.v?.[q] ?? 0, sag = G.sag ? 1 - .2 * Math.min(1, G.sag.t / 4) ** 2 : 1, out = !tokyo.inside(e) && e.x < 50;
    const rate = (key, r) => { const l = A.loops.get(key); if (!l || Math.abs((l.r ?? 1) - r) < .002) return; l.r = r; l.src.playbackRate.setTargetAtTime(r, A.ctx.currentTime, .15); }, emit = (key, q, ref, max, v, open = true) => A.emit(key, !quiet && v > .01 && q ? q : null, ref, max, v, open);
    // what is plugged in
    if ((A.look11 = (A.look11 || 0) - dt) < 0) { A.look11 = .4; A.sg0 = nearest(e, SIGNS); A.sg1 = nearest(e, SIGNS, A.sg0); A.vd = nearest(e, VEND); A.ev = nearest(e, EAVES); A.tn = nearest(e, TINS); } const neg = pow('neg'), lanes = e.x < 50 && e.z > 100; emit('neon0', lanes ? A.sg0 : null, 2.2, 18, neg); emit('neon1', lanes ? A.sg1 : null, 2.2, 18, neg * .8); emit('vend0', lanes ? A.vd : null, 1.8, 16, neg); emit('shop0', st < 2 ? SHOPIN : null, 4, 26, neg, false); emit('clock0', st === 2 && e.x > 50 ? WALL : null, 2.4, 20, 1); for (const q of ['neon0', 'neon1', 'vend0', 'pachi0']) rate(q, sag);
    const fall = clamp((G.snow?.fall ?? .5) / .6, 0, 1.4), rain = lanes && out && st !== 5 ? fall : 0; emit('gut0', rain ? A.ev : null, 1.8, 14, rain * .9); emit('tin0', rain ? A.tn : null, 2, 14, rain * .8);
    // what moves by itself
    emit('cart0', K && K.cartX < 900 && st === 1 ? { x: K.cartX, y: .8, z: 166 } : null, 4, 44, .9); emit('bell0', st === 1 && (K?.bell || K?.train) ? { x: -19, y: 2.8, z: RAIL.z } : null, 6, 70, 1); emit('boil0', F.b && st === 6 ? BOIL : null, 4, 50, neg > .1 ? 1 : .35, false); A.pc = lerp(A.pc || 0, st > 5 && F.p && pow('nishi') > .12 ? 1 : 0, k(3)); emit('pachi0', PACHI, 7, 95, A.pc, true);
    for (const i of [0, 1]) emit('fan' + i, st === 8 && S[i ? 'stars' : 'fish'] && pow('oshi') > .12 ? FANS[i] : null, 6, 80, 1); emit('beam0', st === 8 ? BEAM : null, 16, 120, pow('beam') * .8);
    // eight cars, let go
    const sl = K?.slid?.() || 0, v8 = clamp((sl - (A.sl || 0)) / Math.max(dt, .001) / 6.4, 0, 1.1); A.sl = sl; A.v8 = lerp(A.v8 || 0, st === 7 ? v8 : 0, k(5)); emit('wheels0', { x: TRAIN8.x, y: 8.4, z: clamp(e.z, -130 + sl, -26 + sl) }, 6, 70, A.v8 > .02 ? .35 + .75 * A.v8 : 0); rate('wheels0', .3 + .7 * A.v8);
    if (A.v8 > .25 && A.every('squeal', dt, .9, 2.4)) A.play('squeal11', { ...W, pos: { x: TRAIN8.x, y: 8.4, z: e.z + rnd(-18, 18) }, ref: 6, max: 60, occ: false, gain: .5 + .5 * A.v8 });
    // eleven tons, and your weight against it
    const g9 = m?.g9, on9 = st === 9 && F.arm && !F.w && g9; A.wt = lerp(A.wt || 0, on9 ? clamp(g9.v, 0, 1) : 0, k(4)); emit('weight0', DRUM, 7, 50, A.wt > .02 ? .3 + .8 * A.wt : 0); rate('weight0', .4 + .8 * A.wt); emit('brake0', { x: BRAKE[0], y: e.y, z: BRAKE[1] }, 3, 30, on9 && G.input?.use ? .3 + .7 * A.wt : 0); rate('brake0', .7 + .5 * A.wt);
    const L = G.enemies?.tok?.lord; A.lk = lerp(A.lk || 0, L && st === 9 && (L.on || L.asked && !A.child) ? 1 - .7 * (L.calm || 0) : 0, k(1.6)); emit('lord0', { x: 129, y: 131, z: -218 }, 12, 90, A.lk);
    let hot = 0, sc = null, um = null, ud = 1e9; for (const o of G.enemies.list || []) { if (!o.alive || o.army || o.rank) continue; const d = hyp(o.pos.x - e.x, o.pos.z - e.z), q = A.kind(o); if (o.assistant && d < ud) { ud = d; um = o; } if (o.turned) continue; if (q === 'scout') { sc = o; city.call(A, o, T); if (o.alerted) hot += .3 * smooth(60, 12, d); continue; } if (o.alerted || (o.seen11 || 0) > .5) hot += .36 * smooth(64, 12, d); if (q !== 'hunter' || d > 46 || quiet || o.stunT > 0) continue; const b = A.breath.get(o); if (b === undefined) A.breath.set(o, T + rnd(.2, 1.2)); else if (T > b) { A.breath.set(o, T + rnd(1.2, 2.4)); A.play('hn_breath', { pos: A.above(o, .7), bus: 'enemies', group: 'breath', key: o, ref: 6, max: 46, vary: .05, hrtf: true, occ: false, send: .06 }); } }
    A.hot = clamp(hot, 0, 1); A.emit('scout0', sc && !quiet ? A.above(sc, 2.2) : null, 9, 72, sc?.stunT > 0 ? .2 : 1); emit('umbr0', um && out ? { x: um.pos.x, y: um.pos.y + 2.1, z: um.pos.z } : null, 2.6, 22, fall);
  },
  // ---------------------------------------------------------------- small life
  life(A, dt) {
    if (A.story || A.hush < .5) return; const G = A.G, st = G.mission?.stage ?? 0, e = G.player.pos, R = A.room, amb = { bus: 'ambience', vary: .05, occ: false, hrtf: true, send: .12 };
    if (R.under > .5 && A.every('drip', dt, 1.6, 5)) A.play('drip', { ...amb, group: 'drip', pos: A.around(4, 13, -4.4), ref: 4, max: 30, send: .4 }); if (st === 5 && A.gone5 !== 1 && A.every('lark', dt, 5, 12)) A.play('lark11', { ...amb, pos: { x: e.x + rnd(-50, 50), y: 34, z: e.z + rnd(-50, 30) }, ref: 26, max: 170, send: .04 });
    if ((A.dawn || st === 6 && A.pw < .2) && A.every('crow', dt, 9, 26)) A.play('crow11', { ...amb, pos: { x: e.x + rnd(-40, 40), y: e.y + (A.dawn ? -8 : 14), z: e.z - rnd(20, 50) }, ref: 20, max: 140, send: .3 });
  },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => m.stage === 3 || m.stage > 5 && m.stage < 9 ? clamp(A.hot || 0, 0, 1) * .85 : m.stage === 1 ? clamp(m.seen || 0, 0, 1) : 0,
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, F = m?.flags || {}, S = m?.S || {}, G = A.G, p = G.power?.v || {}, q = (A.story || A.done || A.dead ? 0 : 1) * ((A.stillT || 0) > G.time.t ? 0 : 1), L = G.enemies?.tok?.lord, fight = smooth(.12, .45, Math.max(h, (A.hot || 0) * .8)), on = k => (p[k] || 0) > .5 ? 1 : 0;
    lv('m_lane11', q * (s === 3 && !F.ship ? .75 + .25 * fight : 0));
    // three players: each goes home when his own street does. In the dark nobody plays
    const beat = s === 6 && F.b || s === 7 ? 1 : 0; lv('m_drumC', q * beat * on('neg') + q * (s === 7 ? fight * .7 * on('west') : 0)); lv('m_drumB', q * beat * on('nishi')); lv('m_drumA', q * beat * on('west') * (s === 7 ? 1 : .55 + .45 * fight));
    lv('m_board11', q * (s === 8 && !F.in && !S.dark ? 1 : 0)); lv('m_climb11', q * (s === 9 && (F.arm && !F.w || F.w && L?.on && e9(G) && !L.arm) ? 1 : 0)); lv('m_lord11', q * (s === 9 && F.w && L?.on && !L.asked && !(e9(G) && !L.arm) ? 1 : 0)); lv('m_walk11', q * (s === 5 && F.hand && !F.st ? 1 : 0));
  },
  stage(A, s) { A.stillT = 0; A.child = 0; A.dawn = 0; A.sil = 1; A.crowd = 0; A.gone5 = 0; A.sl = 0; if (s !== 0) A.sacked = 0; for (const v of A.voices) if (v.group === 'sting' || v.group === 'song') A.kill(v, .8); if (s === 9) A.play('st_notten', { ...M, group: 'sting', delay: .6 }); },
  mute: A => { const s = A.G.mission?.stage ?? 0; return !s || s === 2 || s === 4 || s === 5 || s === 9; },
  bind(A, on) {
    const G = A.G, near = (p, o) => ({ ...W, pos: pt(p), occ: false, ...o }), hand = (k, o) => A.play(k, { bus: 'world', vary: .03, send: .08, ...o }), sting = (k, d = 0, g = 1) => A.play(k, { ...M, delay: d, gain: g, group: 'sting' }), hush = s => { A.stillT = Math.max(A.stillT || 0, G.time.t + s); }, put = (k, p, o) => p.pos ? A.play(k, near(p.pos, o)) : hand(k, { vary: o?.vary, take: o?.take }), ui = (k, o) => A.play(k, { bus: 'ui', send: 0, vary: 0, ...o }), foe = (k, p, o) => { const q = p.pos || p.enemy?.pos; return q ? A.play(k, near(q, { bus: 'enemies', ref: 6, max: 70, hrtf: true, send: .08, key: p.enemy, ...o })) : hand(k, { bus: 'enemies' }); }, fresh = (k, s) => { const t = G.time.t; A.t11 ||= {}; if (t - (A.t11[k] ?? -99) < s) return false; A.t11[k] = t; return true; };
    // a sack, a shop
    on('sack:dark', () => { A.sacked = 1; hand('dark_in', { vary: 0, send: 0 }); }); on('sack:open', p => { A.sacked = 0; put('sack11', p, { ref: 5, vary: 0 }); }); on('told:door', p => { const k = { store: 'd_store', auto: 'd_auto', gate11: 'd_gate', gate11b: 'd_gate', in11b: 'd_paper', lift11: 'd_lift', lift11b: 'd_lift' }[p.id] || { slide: 'd_paper', steel: 'd_steel' }[p.kind] || 'd_steel'; put(k, p, { ref: 5, max: 50, vary: .01 }); }); on('shop:chime', p => put('shopbell', p, { ref: 6, max: 70, vary: 0 }));
    // five o'clock
    on('chime5', () => { hush(20); A.play('chime5', { ...W, bus: 'ambience', group: 'song', vary: 0, send: .1, flat: true }); }); on('train:pass', () => A.play('pass11', { ...W, vary: 0, send: .12, gain: clamp(1.25 - Math.abs(G.player.pos.z - RAIL.z) / 60, .25, 1.15) })); on('caught', () => { sting('st_turn', .2, .7); }); on('shoes', () => hand('shoes11', { vary: 0 }));
    // her house
    on('eat', () => hand('eat11', { vary: .02 })); on('photo', () => { hand('photo11', { vary: 0 }); sting('st_photo', .8, .8); });
    // what you take
    on('tok:tell', p => foe('see11', p, { ref: 5, bus: 'warn', group: 'warn' })); on('tok:take', p => foe('take11', p, { ref: 4, vary: 0 })); on('tok:where', p => fresh('where', 1.2) && foe('where11', p)); on('tok:blind', p => foe('blind11', p)); on('foil', p => put('foil11', p, { ref: 4, max: 24, vary: .03 }));
    on('order:join', () => { ui('join11', { delay: .5 }); }); on('order:send', () => ui('send11')); on('order:back', () => ui('back11')); on('order:none', () => ui('none11')); on('order:lost', () => ui('lost11')); on('tin:down', p => foe('tindown', p, { ref: 7, vary: 0 }));
    on('tok:light', p => { A.stir(p.lit ? .06 : 0, .4); }); on('tok:flash', () => A.stir(.12, .7)); on('hunter:growl', p => foe('hn_breath', p, { ref: 7, rate: .72, gain: 1.3 }));
    // a hundred and forty handles
    on('lever', p => { hush(30); A.play('lever11', near(LEVER, { ref: 7, max: 60, vary: 0, send: .3 })); void p; }); on('hush', () => A.play('hush11', near({ x: LEVERS.x + 8, y: -4.4, z: LEVERS.z - 12 }, { ref: 16, max: 90, vary: 0, send: .35 }))); on('memory', p => { hand(p.on ? 'mem_on' : 'mem_off', { bus: 'ui', vary: 0, send: 0 }); });
    // that morning
    on('boots', () => { A.play('march11', { ...W, vary: 0, send: .05 }); }); on('whistle', p => { A.crowd = 1; put('whistle11', p, { ref: 16, max: 90, vary: 0, send: .04, bus: 'world' }); }); on('hand11', () => { hand('handtake', { vary: 0 }); }); on('rifles', () => { hush(400); hand('rifles_up', { vary: 0, send: .05 }); }); on('rifles:down', () => { hand('rifles_dn', { vary: 0, send: .05 }); A.gone5 = 0; sting('st_down', 1.6); });
    on('oneshot', p => { hush(400); A.crowd = 0; A.gone5 = 1; put('shot11', p, { ref: 22, max: 200, vary: 0, send: .02 }); }); on('lark', () => { A.gone5 = 0; A.play('lark11', { ...W, bus: 'ambience', pos: { x: G.player.pos.x + 14, y: 30, z: G.player.pos.z + 20 }, ref: 26, max: 170, occ: false, send: .03 }); A.crowd = 1; }); on('feet', () => { A.crowd = 2; });
    // too heavy. Four seconds, and then you hear what was behind it
    const SAG = { neg: ['st_dark', .9], nishi: ['st_dark', .8], west: ['st_west', 1], oshi: ['st_oshi', 1] }; on('district:heavy', p => { hush(9); A.play('heavy11', { ...W, vary: 0, flat: true, take: p.id === 'oshi' || p.id === 'west' ? 1 : 0 }); }); on('district:dark', p => { hush(6); A.play('dark11', { ...W, vary: 0, flat: true, send: .2, take: p.id === 'oshi' || p.id === 'west' ? 1 : 0 }); const s = SAG[p.id]; if (s) sting(s[0], 2.2, s[1]); });
    on('boilers', p => put('boilon11', p, { ref: 6, vary: 0 })); on('pachi', p => put('pachion11', p, { ref: 9, max: 90, vary: 0, send: .2 })); on('motor11', p => put('motor' + (p.i || 0), p, { ref: 7, max: 90, vary: 0 }));
    // the eight
    on('eight:creak', p => A.play('creak8', near([TRAIN8.x, 9, G.player.pos.z - 4], { ref: 9, max: 90, vary: 0, send: .2 }))); on('eight:roll', () => { }); on('eight:stop', () => A.play('stop8', near([TRAIN8.x, 9, G.player.pos.z + 14], { ref: 16, max: 160, vary: 0, send: .3 })));
    // a board
    on('board:see', () => ui('bl_see', { gain: .9 })); on('board:move', () => { ui('bl_his'); }); on('board:idle', () => ui('bl_his', { gain: .6, rate: .9 }));
    on('lift:call', p => put('ding11', p, { ref: 5, vary: 0 })); on('ride:start', () => { hush(14); hand('ride11', { vary: 0, send: .06, flat: true }); }); on('ride:move', () => { }); on('ride:stop', () => hand('ding11', { vary: 0 }));
    // a hundred and twenty meters
    on('runaway', () => { hand('run11', { vary: 0, send: .14 }); A.stir(.1, .5); }); on('lord:raise', p => A.play('raise11', near(p.pos || [129, 130, -218], { bus: 'warn', group: 'warn', ref: 13, max: 90, take: (p.hand || 0) % 4, vary: .02, hrtf: true }))); on('lord:slam', p => { A.play('slam11', near(p.pos, { bus: 'enemies', group: 'heavy', ref: 9, max: 90, vary: .03, send: .2 })); A.duckGun = 1; });
    on('lord:hand', p => A.play('hand11', near(p.pos, { bus: 'enemies', group: 'heavy', ref: 12, max: 110, vary: .03, send: .2 }))); on('lord:fall', () => { hush(24); A.play('fall11', near([129, 128, -218], { bus: 'enemies', group: 'heavy', ref: 22, max: 200, vary: 0, send: .3 })); sting('st_fell', 7.4); }); on('lord:calm', () => { hush(60); A.play('calm11', near([129, 130, -218], { bus: 'enemies', ref: 16, max: 120, vary: 0, send: .3 })); sting('st_calm', 1.4); }); on('gun:down', p => put('gundown', p, { ref: 4, vary: 0 }));
    on('wire', p => { put('wire11', p, { ref: 4, take: p.n || 0, vary: 0 }); if (p.n === 2) hush(90); });
    // a game that children play
    on('allclear', () => { hush(200); hand('city11', { vary: 0, send: 0, flat: true }); A.child = 1; for (const v of A.voices) if (v.group === 'sting') A.kill(v, 1.2); }); on('question', () => { hush(200); A.sil = .8; }); on('mada', p => { const q = pt(p.pos || [129, 4, -260]), d = hyp(q.x - G.player.pos.x, q.z - G.player.pos.z); A.play('mada', { bus: 'voice', group: 'mada', pos: q, ref: 90, max: 1400, occ: false, hrtf: false, vary: 0, flat: true, take: (p.i || 0) % 64, send: Math.min(.5, .1 + d / 1600), delay: Math.min(1.8, d / 343) }); });
    on('sent:step', p => { foe('step_iron', p, { ref: 5, gain: 1.1 }); sting('st_dawn', .6, .8); A.dawn = 1; A.sil = 1; }); on('green:out', () => { sting('st_green', 1, .6); A.play('green11', { ...W, vary: 0, send: .1, flat: true }); });
    on('ask:open', () => ui('askup', { group: 'ask' })); on('ask:move', () => ui('askmove', { group: 'ask', vary: .02 })); on('ask:pick', () => ui('askpick', { group: 'ask' }));
    const CUES = { s_flat: ['st_stage', .2], f_lights: ['st_lights', .4], c_ada: ['st_turn', .4], n_last: ['st_last', .6], d_told: ['st_dark', .2], d_not: ['st_dark', .2], b_please: ['st_safe', .4], m_mate: ['st_safe', .2], t_doko: ['st_empty', .4], t_third: ['st_three', .3], t_dad: ['st_dad', .4] };
    on('mission:radio', p => { const c = CUES[p.line]; if (c) sting(...c); if (p.line === 'f_beat') A.play('fork11', { bus: 'world', vary: 0, send: .1, delay: 5.2 }); if (p.line === 'f_box') hand('bronze11', { vary: 0, delay: .4, send: .12 }); if (p.line === 'n_drop') hush(60); if (/^m_(mate|taken)$/.test(p.line)) ui('bl_mate', { delay: .1 }); });
    on('axiom:adapt', () => sting('st_adapt')); on('axiom:forget', () => sting('st_forget'));
  },
  story: {
    start(A, id) { A.titled = false; for (const v of A.voices) if (v.group === 'sting') A.kill(v, 1.2); if (/^opening/.test(id)) A.play('open11', { ...M, group: 'story', late: true }); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'black') { A.wake = false; for (const v of A.voices) if (v.group === 'story' || v.group === 'title2') A.kill(v, .9); if (/^closing/.test(A.story)) A.play('st_end', { ...M, group: 'story', delay: .4, gain: .8 }); } if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .6); if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { for (const k of BEDS) A.setLoop(k, 0, 1.2); for (const [k] of tokyo.spatial) A.setLoop(k, 0, .8); },
};
function e9(G) { const q = G.player.pos; return q.z < -210; }
