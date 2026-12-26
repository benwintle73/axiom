// The soundscape of chapter 12. Salt water, wet stone, and one very large thing whose step is the only drum it needs. Loud on a beach, and then less and less, until there is a door and no sound at all.
// What turns, burns and leans is read from the simulation (G.level.sk, G.power, the mission's own numbers), never from a cue.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js'; import { FIRES, DUCT, GATE } from '../level/skerrow/layout.js'; import { TOP } from '../level/skerrow/height.js';
const BEDS = ['b_boat12', 'b_hold12', 'b_sea12', 'b_under12', 'b_beach12', 'b_high12', 'b_ridge12', 'b_lee12', 'b_cut12', 'b_lobby12', 'w_near12', 'w_far12', 'w_gate12', 'hull12'], LAYERS = ['m_beach12', 'm_walk12', 'm_wall12', 'm_ridge12', 'm_ninety12', 'm_gate12'], hyp = Math.hypot;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .14 }, pt = p => Array.isArray(p) ? p.length === 2 ? { x: p[0], y: 1, z: p[1] } : { x: p[0], y: p[1], z: p[2] } : { x: p.x, y: p.y || 0, z: p.z };
const BURN = FIRES.map(([x, z]) => ({ x, y: .9, z })), WALLP = { x: GATE.x, y: 16, z: 11 }, PIPE = { x: DUCT.x, y: TOP + .4, z: DUCT.z };
const nearest = (e, L, not) => { let a = null, d = 1e9; for (const q of L) { if (q === not) continue; const k = (q.x - e.x) ** 2 + (q.z - e.z) ** 2; if (k < d) { d = k; a = q; } } return a; };
export const skerrow = {
  bank: 'c12/', air: 60, hear: 60, thin: .9, rooms: ['deck', 'hold', 'beach', 'high', 'ridge', 'cut', 'lobby'], start: 'deck', wet: { deck: .4, hold: .6, beach: .7, high: .5, ridge: .6, cut: .8, lobby: .9 },
  loops: [...BEDS.map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['fire0', 'fire12', 'world'], ['fire1', 'fire12', 'world'], ['lamp0', 'lamp12', 'world'], ['lamp1', 'lamp12', 'world'], ['lamp2', 'lamp12', 'world'], ['hull0', 'hull12', 'enemies'], ['terns0', 'terns12', 'world'], ['lean0', 'lean12', 'world'], ['motor0', 'motor12', 'world'], ['oars0', 'oars12', 'world']],
  tail(A) { const R = A.room; if (R.lobby > .5) return 'lobby'; if (R.cut > .5) return 'cut'; if (R.ridge > .5) return 'ridge'; return R.deck + R.hold + R.high > .5 ? 'deck' : 'beach'; }, floor(A) { return A.room.deck + A.room.hold > .5 ? 'wood' : 'stone'; }, glass: () => false,
  // ---------------------------------------------------------------- the ground
  foot(A, p) {
    const e = A.G.player.pos, sea = e.z > 50 && e.z < 110 && e.y < -.15, k = p.ladder ? '' : sea ? 'step_wade' : p.surface === 'gravel' ? 'step_shingle' : p.surface === 'stone' ? 'step_rock' : '', g = p.crouch ? .42 : p.sprint ? 1.4 : 1; if (!k) return false;
    A.play(k, { bus: 'world', group: 'step', rate: p.sprint ? 1.03 : p.crouch ? .95 : 1, vary: .06, pan: p.foot ? .1 : -.1, send: .08, gain: g }); return true;
  },
  land(A, p) { const e = A.G.player.pos; if (!(e.z > 50 && e.z < 110 && e.y < -.1)) return false; A.play('splash12', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 6, .4, 1.1) }); return true; },
  hit(A, p) { if (p.surface === 'water' || p.point && p.point.z > 60 && p.point.z < 110 && p.point.y < .1) { A.play('imp_water', { pos: p.point, group: 'impact', ref: 4, max: 40, vary: .1 }); return true; } return false; },
  bark: (A, p) => !!p.enemy?.tin12 || !!p.enemy?.sat || !!p.enemy?.army,
  // ---------------------------------------------------------------- voices
  radio: () => false,
  voice: (A, p, delay = 0) => A.story ? null : skerrow.mouth(A, p, delay),
  mouth(A, p, delay) {
    const w = p.who || '', e = A.G.player.pos, far = v => hyp(v.x - e.x, v.y - e.y, v.z - e.z), q = p.at && (Array.isArray(p.at) || p.at.x !== undefined) ? pt(p.at) : null; if (w === 'KADE') return null; if (w === 'ECHO') return { send: .04 };
    if (w === 'TITAN') return A.room.high > .5 || !q ? { send: .12 } : { pos: q, ref: 34, max: 320, occ: false, send: .16 };
    if (/AXIOM/.test(w)) { if (/^r_\d/.test(p.line || '')) return q ? { pos: q, ref: 16, max: 120, hrtf: true, occ: false, send: .16 } : { send: .16 }; A.play('ax12', { pos: q || undefined, bus: 'world', ref: 12, max: 260, vary: 0, occ: false, send: .1, delay: Math.max(0, delay - .34) }); return q ? { pos: q, ref: 18, max: 320, occ: false, send: .1 } : { send: .1 }; }
    if (w === 'MR. OYELARAN') return q ? { pos: q, ref: 11, max: 120, occ: false, send: .1 } : { send: .08 }; if (A.G.mission?.rideOn && w !== 'PIP' && w !== 'IDRIS') return { radio: true, gain: .95 };
    if (!q) return { send: .05 }; if (far(q) > 40) return { radio: true, gain: .9 }; return { pos: q, ref: w === 'TIN MAN' ? 5.4 : 4.8, max: 80, hrtf: true, occ: false, send: A.room.cut + A.room.lobby > .5 ? .16 : .05 };
  },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) { const y = A.G.player.pos.y; w[y > 24 ? 'high' : z > 162 ? 'hold' : z > 146 && x > 90 ? 'deck' : z > 2 ? 'beach' : z > -152 ? 'ridge' : z > -186.4 ? 'cut' : 'lobby'] += 1; },
  beds(A, x, y, z) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, S = A.sil12 = lerp(A.sil12 ?? 1, A.mute12 ? 0 : 1, A.mute12 ? .16 : .3), T = G.time.t, deaf = T < (A.deaf12 || 0) ? .3 : 1, h = A.hush * S * deaf, R = A.room, set = (k, v, f) => { A.setLoop(k, clamp(v, 0, 1.4) * h, deaf < 1 ? .08 : .5); if (f) A.tone(k, f, .3); }, under = m?.wetEye ? 1 : 0, air = 1 - .9 * under, e = G.player.pos;
    const boat = st === 3 && m?.flags?.boat > 1 && e.y < 24 ? 1 : 0; A.guns12 = lerp(A.guns12 || 0, A.guns ? 1 : 0, .1); A.gate12 = lerp(A.gate12 || 0, A.gateOn ? 1 : 0, A.gateOn ? .2 : A.gateK || .1); A.lull12 = lerp(A.lull12 || 0, A.lull ? 1 : 0, .12); const g = A.guns12;
    set('b_boat12', R.deck + boat * .8); set('b_hold12', R.hold); set('b_under12', under); set('b_sea12', air * R.beach * (boat ? .35 : smooth(52, 72, e.z)) * 1.1); set('b_beach12', air * R.beach * (boat ? .3 : 1 - .6 * smooth(56, 76, e.z)));
    set('b_high12', R.high); set('hull12', R.high * (st === 5 ? 1 : .55) + (st === 3 && e.y > 2 && e.y <= 24 ? .4 : 0)); set('b_ridge12', R.ridge * (1 - .85 * A.lull12) + .12 * R.cut * smooth(-172, -152, e.z)); set('b_lee12', R.ridge * A.lull12); set('b_cut12', R.cut + .25 * R.lobby * smooth(-196, -187, e.z)); set('b_lobby12', R.lobby);
    // the war: beside you, or a mile off, or through a gate six feet wide
    const near = st === 1 || st === 2 ? g * (st === 1 ? .85 : 1) : st === 6 ? .75 * (1 - A.lull12) : 0; set('w_near12', near * (1 - .75 * under), under ? 420 : 20000); set('w_far12', st === 5 ? g : st === 6 ? .5 + .4 * A.lull12 : st === 3 || st === 4 ? .18 : st === 7 ? .5 : 0, under ? 300 : st === 7 ? 900 : 9000);
    const deep = smooth(-186, -203, e.z); set('w_gate12', A.gate12 * (st > 7 ? 1 - .75 * deep : 0), 20000 * (1 - deep) ** 3 + 380);
  },
  machines() { },
  call: (A, m, T, start) => city.call(A, m, T, start),
  bodies(A, dt) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, F = m?.flags || {}, e = G.player.pos, quiet = !!A.story || A.mute12, T = G.time.t, k = v => 1 - Math.exp(-dt * v), K = G.level?.sk, tt = K?.titan, on = !!tt && tt.mode !== 'off', high = A.room.high > .5;
    const rate = (key, r) => { const l = A.loops.get(key); if (!l || Math.abs((l.r ?? 1) - r) < .002) return; l.r = r; l.src.playbackRate.setTargetAtTime(r, A.ctx.currentTime, .15); }, emit = (key, q, ref, max, v, open = true) => A.emit(key, !quiet && v > .01 && q ? q : null, ref, max, v, open);
    if ((A.look12 = (A.look12 || 0) - dt) < 0) { A.look12 = .5; A.f0 = nearest(e, BURN); A.f1 = nearest(e, BURN, A.f0); } const boats = G.power?.v?.boats ?? 0, shore = st > 0 && st < 5 && e.x < 70 && !high ? boats : 0; emit('fire0', A.f0, 4, 50, shore); emit('fire1', A.f1, 4, 50, shore * .9);
    (K?.search || []).forEach((s, i) => { if (i > 2) return; emit('lamp' + i, s.p, 9, 80, s.on && st > 0 && st < 3 ? .8 + (s.hunt ? .3 : 0) : 0); rate('lamp' + i, s.hunt ? 1.06 : 1); });
    emit('hull0', on && !high ? { x: tt.bx ?? tt.pos.x, y: 30, z: tt.bz ?? tt.pos.z } : null, 26, 220, .9); const pip = G.folk?.cast?.pip; emit('terns0', (st === 4 || st === 5) && K?.coat > 0 && pip?.here ? { x: pip.x, y: (pip.y ?? e.y) + 1.1, z: pip.z } : null, 2.4, 26, clamp((K?.coat || 0) / 14, .25, 1));
    A.push = lerp(A.push || 0, st === 5 ? m?.push12 || 0 : 0, k(4)); emit('lean0', WALLP, 16, 120, A.push > .02 ? .35 + .8 * A.push : 0); rate('lean0', .75 + .4 * A.push);
    const du = F.du, back = F.back, go = st === 7 && du !== undefined && !F.over; A.mt = lerp(A.mt || 0, go ? 1 : 0, k(5)); emit('motor0', PIPE, 1.6, 18, A.mt * (du > 20 && back === undefined ? .55 : .38)); rate('motor0', A.halfm ? .74 + .05 * Math.sin(T * 9) : du > 17 && back === undefined ? .86 : 1.05);
    emit('oars0', A.rowing && K?.skiff ? { x: K.skiff.position.x, y: .2, z: K.skiff.position.z } : null, 2.4, 20, .8);
    let hot = 0; for (const o of G.enemies.list || []) { if (!o.alive || o.army || o.tin12 || o.sat || o.turned) continue; const d = hyp(o.pos.x - e.x, o.pos.z - e.z); if (o.alerted) hot += .34 * smooth(64, 12, d); if (A.kind(o) !== 'hunter' || d > 46 || quiet || o.stunT > 0) continue; const b = A.breath.get(o); if (b === undefined) A.breath.set(o, T + rnd(.2, 1.2)); else if (T > b) { A.breath.set(o, T + rnd(1.2, 2.4)); A.play('hn_breath', { pos: A.above(o, .7), bus: 'enemies', group: 'breath', key: o, ref: 6, max: 46, vary: .05, hrtf: true, occ: false, send: .06 }); } } A.hot = clamp(hot, 0, 1);
  },
  life(A, dt) { if (A.story || A.hush < .5 || A.mute12) return; const R = A.room; if (R.cut + R.lobby * .4 > .3 && A.every('drip', dt, 2, 6)) A.play('drip', { bus: 'ambience', vary: .05, occ: false, hrtf: true, group: 'drip', pos: A.around(3, 11, 2.4), ref: 4, max: 30, send: .4 }); },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => m.stage === 2 || m.stage === 6 || m.stage === 8 ? clamp(A.hot || 0, 0, 1) * .85 : m.stage === 1 ? clamp(m.lit12 || 0, 0, 1) : 0,
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, F = m?.flags || {}, q = (A.story || A.done || A.dead || A.mute12 ? 0 : 1) * ((A.stillT || 0) > A.G.time.t ? 0 : 1), fight = smooth(.12, .45, Math.max(h, (A.hot || 0) * .8)), deep = smooth(-188, -200, A.G.player.pos.z);
    lv('m_beach12', q * (s === 2 && !F.done ? .7 + .3 * fight : s === 1 && F.go && !F.in ? .5 : 0)); lv('m_walk12', q * (s === 5 && F.phase === 'walk' ? 1 : 0)); lv('m_wall12', q * (s === 5 && F.phase === 'wall' ? .55 + .5 * (A.push || 0) : 0));
    lv('m_ridge12', q * (s === 6 && !A.lull && !F.out ? .6 + .4 * fight : 0)); lv('m_ninety12', q * (s === 7 && A.counting ? 1 : 0)); lv('m_gate12', q * (s > 7 && A.gateOn ? (s === 9 ? .5 : 1) * (1 - deep) : 0));
  },
  stage(A, s) { A.stillT = 0; A.mute12 = 0; A.lull = 0; A.rowing = 0; A.counting = 0; A.halfm = 0; A.gateOn = 0; A.gateK = .1; A.deaf12 = 0; if (s === 0 || s === 3 || s === 4 || s > 5) A.guns = 0; for (const v of A.voices) if (v.group === 'sting') A.kill(v, .9); },
  mute: A => { const s = A.G.mission?.stage ?? 0; return s !== 2 && s !== 6 && s !== 8; },
  bind(A, on) {
    const G = A.G, near = (p, o) => ({ ...W, pos: pt(p), occ: false, ...o }), hand = (k, o) => A.play(k, { bus: 'world', vary: .03, send: .08, ...o }), sting = (k, d = 0, g = 1) => A.play(k, { ...M, delay: d, gain: g, group: 'sting' }), hush = s => { A.stillT = Math.max(A.stillT || 0, G.time.t + s); }, put = (k, p, o) => p.pos ? A.play(k, near(p.pos, o)) : hand(k, { vary: o?.vary, take: o?.take }), foe = (k, p, o) => { const q = p.pos || p.enemy?.pos; return q ? A.play(k, near(q, { bus: 'enemies', ref: 6, max: 80, hrtf: true, send: .1, key: p.enemy, ...o })) : hand(k, { bus: 'enemies' }); }, riding = () => A.room.high > .5, deaf = s => { A.deaf12 = G.time.t + s; };
    // one match
    on('match', p => put('match12', p, { ref: 2, vary: 0, send: .04 })); on('candle', p => put('candle12', p, { ref: 2, vary: 0, send: .04 })); on('ladder', () => hand('ladder12', { vary: 0 })); on('battery', p => put('cell12', p, { ref: 2.4, vary: 0 })); on('thirdpromise', () => sting('st_cello', .4));
    // the beach
    on('beach:guns', p => { A.guns = p.on ? 1 : 0; }); on('boat:lost', p => { hush(5); put('lost12', p, { ref: 24, max: 260, vary: 0, send: .2, bus: 'enemies', group: 'heavy' }); sting('st_lost', 2.4); A.duckGun = 1; deaf(1.1); }); on('water:head', p => hand(p.under ? 'head_in' : 'head_out', { vary: .02, send: .02 }));
    on('wall:shot', p => A.play('wshot12', near(p.pos, { bus: 'enemies', group: 'heavy', ref: 7, max: 90, vary: .06, send: .25 }))); on('search:hit', p => put('lhit12', p, { ref: 16, max: 160, send: .2 })); on('search:out', p => { put('lout12', p, { ref: 18, max: 200, vary: .02, send: .25, gain: p.shot ? 1 : .6, delay: p.shot ? 0 : .9 }); if (p.shot || p.i === 2) sting('st_out', p.shot ? .7 : 2); }); on('cable:cut', p => put('cable12', p, { ref: 5, vary: 0 })); on('clean:cross', p => foe('crossed12', p));
    on('oars', p => { A.rowing = p.on ? 1 : 0; hand('boatin12', { vary: 0, delay: p.on ? .5 : 0 }); }); on('oar', p => put('oar12', p, { ref: 2.6, max: 26, vary: .04, send: .06 }));
    // nineteen of them
    on('terns:take', p => put('ttake12', p, { ref: 3, max: 30, vary: .03 })); on('tern:bite', p => put('tbite12', p, { ref: 3, vary: 0, delay: .1 })); on('terns:slide', () => hand('tslide12', { vary: .02 })); on('tern:fly', () => { hush(12); hand('tfly12', { vary: 0, delay: .1 }); sting('st_flew', .9); });
    // its step is the drum
    on('titan:lift', p => p.ride && put('lift12', p, riding() ? { ref: 40, max: 260, vary: .03, send: .1 } : { ref: 26, max: 260, vary: .03 })); on('titan:step', p => { if (!p.ride) return; A.play('stomp12', near(p.pos, { bus: 'enemies', group: 'heavy', ref: riding() ? 44 : 26, max: 300, vary: .02, send: .12 })); A.duckGun = 1; if (riding()) deaf(.8); });
    on('titan:somebody', () => { hand('some12', { vary: 0, flat: true }); sting('st_foot', .5); }); on('titan:clear', () => hand('clear12', { vary: 0, flat: true })); on('titan:side', p => hand('moss12', { vary: .01, flat: true, rate: p.on ? 1 : .92, gain: p.on ? 1 : .8 })); on('titan:lean', () => A.play('lean_go', near(WALLP, { ref: 22, max: 160, vary: .02, send: .2 })));
    on('wall:volley', p => { A.play('volley12', near({ x: 40, y: 38, z: 8 }, { bus: 'enemies', group: 'heavy', ref: 50, max: 320, vary: .03, send: .2 })); A.play('struck12', { bus: 'enemies', group: 'heavy', vary: .03, send: .1, gain: p.hit ? 1 : .45, rate: p.hit ? 1 : .82, delay: .24 }); }); on('wall:crack', p => { A.play('crack12', near(p.pos || WALLP, { ref: 30, max: 220, vary: 0, send: .25, take: (p.n || 1) - 1 })); sting('st_crack', .6); });
    on('wall:fall', p => { hush(26); A.play('wall12', near(p.pos || WALLP, { bus: 'enemies', group: 'heavy', ref: 46, max: 400, vary: 0, send: .3 })); A.duckGun = 1; sting('st_fall', 5.2); });
    // asking
    on('tin:ask', p => foe('tinask12', { pos: p.by?.pos || p.enemy?.pos }, { ref: 5 })); on('tin:sit', p => { foe('tinsit12', p, { ref: 6 }); if (p.n % 3 === 1) sting('st_sit', .9); }); on('tin:ready', p => foe('tinno12', p, { ref: 6, vary: 0 })); on('tin:down', p => foe('tindn12', p, { ref: 8, vary: 0 })); on('tin:up', p => foe('tinup12', p, { ref: 7, vary: 0 })); on('friend:fire', p => p.pos && A.play('rifle12', near(p.pos, { bus: 'enemies', group: 'efire', ref: 7, max: 110, vary: .06, send: .2, gain: .8 })));
    on('lull', p => { A.lull = p.on ? 1 : 0; if (p.on) sting('st_lull', 1.4); });
    // sixteen inches
    on('panel', p => put('panel12', p, { ref: 3, vary: 0 })); on('button:blink', p => put('blink12', p, { ref: 3, max: 34, vary: 0, send: .25 })); on('duct:in', p => { hush(3); put('ductin12', p, { ref: 3, max: 30, vary: 0, send: .25 }); }); on('duct:hold', p => { A.counting = p.on ? 1 : 0; }); on('duct:motor', () => { A.halfm = 1; A.play('mdie12', near(PIPE, { ref: 3, max: 30, vary: 0, send: .3 })); });
    on('door:sea', p => put('door12', p, { ref: 7, max: 60, vary: 0, send: .3 })); on('duct:sea', p => { hush(20); put('dsea12', p, { ref: 7, max: 80, vary: 0, send: .3 }); deaf(1.4); }); on('wool', p => { hush(60); put('wool12', p, { ref: 2.6, vary: 0 }); sting('st_gone', 3.4); });
    // six feet
    on('gate:fight', p => { A.gateOn = p.on ? 1 : 0; A.gateK = p.fade ? .03 : .1; }); on('silence', () => { hush(900); A.gateOn = 0; for (const v of A.voices) if (v.group === 'sting' || v.group === 'heavy') A.kill(v, 1.4); A.play('hush12', { ...W, vary: 0, send: 0, flat: true }); A.mute12 = 1; });
    const CUES = { n_left: ['st_birds', .4], w_stand: ['st_stand', .5], s_wen: ['st_safe', .3], d_ask2: ['st_ask', .2], d_half: ['st_half', .5], d_home2: ['st_home', .1], h_names: ['st_names', .3] };
    on('mission:radio', p => { const c = CUES[p.line]; if (c) sting(...c); }); on('axiom:adapt', () => sting('st_adapt')); on('axiom:forget', () => sting('st_forget'));
  },
  story: {
    start(A, id) { A.titled = false; for (const v of A.voices) if (v.group === 'sting') A.kill(v, 1.2); if (/^opening/.test(id)) A.play('open12', { ...M, group: 'story', late: true }); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'black') { A.wake = false; for (const v of A.voices) if (v.group === 'story' || v.group === 'title2') A.kill(v, .9); if (/^closing/.test(A.story)) A.play('st_end', { ...M, group: 'story', delay: 2.4, gain: .7 }); } if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .6); if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { for (const k of BEDS) A.setLoop(k, 0, 1.2); for (const [k] of skerrow.spatial) A.setLoop(k, 0, .8); },
};
