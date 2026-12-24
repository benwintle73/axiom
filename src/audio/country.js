// The soundscape of chapter 4: the first place with no walls. Birds, wind, water, and one road a long way off.
// The birds are the alarm. They sing while nothing is wrong, and they are quiet before you know why. Machines are heard by what they do: a mason hums, a herd runs, the ground itself says that something large is walking.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js'; import { cover } from '../level/country/height.js';
// how much of each bed gets into each place, and through what (lowpass Hz)
const BED = { b_bore: { bore: [1, 20000], open: [0, 900], wood: [0, 900], plain: [0, 900] }, b_mead: { bore: [.30, 900], open: [1, 20000], wood: [.22, 2600], plain: [0, 2000] }, b_wood: { bore: [0, 700], open: [.16, 1800], wood: [1, 20000], plain: [.05, 1200] }, b_plain: { bore: [0, 700], open: [.12, 1400], wood: [0, 900], plain: [1, 20000] } };
const LAYERS = ['m_dew', 'm_wood', 'm_fight4', 'm_build', 'm_plain0', 'm_plain1', 'm_mast', 'm_road'], PASS = 40.96, RIVER = -107.5, ROAD = -197.4;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .2 }, H = { bus: 'weapons', group: 'clicker', vary: 0, send: .06 }, hyp = Math.hypot;
const at = (p, up = 1.2) => p && { x: p.x, y: (p.y || 0) + up, z: p.z };
// who sings where, how often, from how high
const SONG = { bore: [['robin', 9, 22, 0]], open: [['robin', 5, 13, 4], ['sparrow', 7, 18, 1.4], ['chickadee', 11, 26, 4], ['raven', 26, 60, 20], ['hawk', 40, 90, 34]], wood: [['thrush', 6, 15, 8], ['chickadee', 9, 20, 6], ['swainson', 13, 30, 7], ['pecker', 17, 42, 9], ['raven', 30, 70, 18]], plain: [['sparrow', 12, 30, .8], ['raven', 20, 46, 24], ['hawk', 26, 60, 40]] };
export const country = {
  bank: 'c4/', air: 74, hear: 90, thin: .7, // clean morning air carries the top of a sound a long way
  rooms: ['bore', 'open', 'wood', 'plain'], start: 'bore', wet: { bore: 1.15, open: .8, wood: .85, plain: .8 }, fell: { architect: 'ar_fall' },
  loops: [...Object.keys(BED).map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['river0', 'river', 'ambience'], ['fence0', 'fence', 'world'], ['scout0', 'sc_fly', 'enemies', true], ['scout1', 'sc_fly', 'enemies', true], ['hum0', 'ar_hum', 'enemies', true], ['hum1', 'ar_hum', 'enemies', true], ['print0', 'ar_print', 'enemies', true], ['titan0', 'tt_hum', 'enemies'], ['mast0', 'mast', 'world'], ['truck0', 'truck', 'world', true], ['truck1', 'truck', 'world', true]],
  tail(A) { const R = A.room; return R.bore > .5 ? 'bore' : R.wood > .5 ? 'wood' : 'open'; }, floor: () => 'stone', glass: () => false,
  // ---------------------------------------------------------------- the ground
  ground(A, x, z) { if (z > 33) return 'gravel'; if (Math.abs(z - ROAD) < 3.4) return 'stone'; const w = this.map ||= new Map(), k = (Math.round(x) + 64) * 512 + Math.round(-z) + 64; let s = w.get(k); if (!s) { const c = cover(x, z, A.G.layout.wood), e = [['grass', c[0] + c[6]], ['dirt', c[1] + c[2] + c[3]], ['gravel', c[4] + c[5]]]; w.set(k, s = e.sort((a, b) => b[1] - a[1])[0][0]); } return s; },
  foot(A, p) { if (p.surface !== 'wet') return false; const q = A.G.player.pos, s = (A.G.hide?.deep || 0) > .3 ? 'grass' : this.ground(A, q.x, q.z), wood = A.room.wood > .5; A.play('step_' + s, { bus: 'world', group: 'step', gain: p.crouch ? .36 : p.sprint ? 1.45 : 1, rate: p.sprint ? .96 : 1, vary: .07, pan: p.foot ? .1 : -.1, send: .07 }); if (wood && !p.crouch && Math.random() < (p.sprint ? .10 : .035)) A.play('twig', { bus: 'world', group: 'step', gain: .8, vary: .1, send: .2 }); return true; },
  land(A, p) { if (p.surface !== 'wet') return false; A.play('land_soft', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 5, .4, 1.4), vary: .05 }); return true; },
  shell(A, p) { if (!p.pos || p.pos.y > .25 || this.ground(A, p.pos.x, p.pos.z) === 'stone') return false; A.play('grass_rustle', { pos: p.pos, group: 'casing', ref: 1.2, max: 8, vary: .2, rate: 2.1, gain: .4, occ: false, send: 0 }); return true; }, // brass falls into grass, and is gone
  hit(A, p) {
    const own = p.source === 'player', o = { pos: p.point, group: 'impact', ref: 3.5, max: 70, vary: .09, gain: own ? .9 : 1.05, occ: false, send: .16 }; if (p.box?.build) return true; if (p.box?.kind === 'trunk') { A.play('im_tree', o); return true; }
    if (p.surface !== 'wet' || p.point.y > .4) return false; A.play('im_turf', o); return true;
  },
  tread(A, p, k, q) {
    if (k === 'architect') { A.play('ar_step', { pos: at(q, .2), bus: 'enemies', key: p.enemy, group: 'claw', ref: 3.4, max: 40, vary: .06, hrtf: true, send: .1 }); return true; } if (k !== 'hunter' && k !== 'sentinel') return false; const h = k === 'hunter', s = this.ground(A, q.x, q.z), v = p.speed || 2;
    A.play('step_' + (s === 'stone' ? 'gravel' : s), { pos: at(q, .2), bus: 'enemies', key: p.enemy, group: h ? 'claw' : 'estep', ref: h ? 3.6 : 5, max: h ? 40 : 46, rate: h ? 1.25 : .72, vary: .08, gain: h ? .9 : 1.5, hrtf: true, send: .06 }); if (!h) A.play('sn_step', { pos: at(q, .4), bus: 'enemies', key: p.enemy, group: 'estep', ref: 2.4, max: 30, gain: clamp(.35 + v * .08, .4, .8), vary: .05, lp: 2600 }); return true;
  },
  bark(A, p) { if (!p.enemy) return false; return A.kind(p.enemy) === 'architect' || !!p.enemy.turned || !!A.truced; },
  // ---------------------------------------------------------------- voices
  radio(A, p) { return p.who === 'OKORO' && !A.story; },
  voice(A, p) { if (/^e_[12]$/.test(p.line)) return { send: .5, pan: p.line === 'e_1' ? -.3 : .2 }; if (A.story && p.who === 'OKORO') return { pan: .28, send: .1 }; return null; },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) { const b = smooth(32.5, 38, z); w.bore += b; const k = 1 - b, t = smooth(-37, -43, z) * smooth(-98, -90, z), p = smooth(-103, -118, z); w.wood += k * t; w.plain += k * (1 - t) * p; w.open += k * (1 - t) * (1 - p); },
  beds(A, x, y, z, t) {
    const R = A.room, hush = A.hush, still = A.truced ? .55 : 1; A.out = 1 - R.bore; for (const k in BED) { let g = 0, f = 0; for (const r in R) { const b = BED[k][r]; g += R[r] * b[0]; f += R[r] * Math.log(b[1]); } A.setLoop(k, g * hush * still * (1 - .2 * (A.threat || 0)), .5); A.tone(k, Math.exp(f), .2); }
    A.emit('river0', hush > .1 ? { x: clamp(x, -46, 46), y: -.4, z: RIVER } : null, 9, 74, hush, true);
  },
  machines(A) {
    const G = A.G, B = G.layout.builds, e = G.camera.position, f = B.fence; A.emit('fence0', f.k > .6 && !A.story ? { x: clamp(e.x, -8, 8), y: 1.2, z: f.z } : null, 2.6, 26, 1, true); const s = G.mission?.stage ?? 0; A.emit('mast0', s >= 3 ? { x: 0, y: 6, z: -185 } : null, 4, 46, A.copy ? 1.5 : 1, true);
  },
  // birds are quiet while anything is wrong, and for a while after
  scared(A) { return A.truced || A.alarmed || (A.threat || 0) > .35 || (A.fright || 0) > A.G.time.t || (A.near ?? 99) < 11; },
  call: (A, m, T, start) => city.call(A, m, T, start),
  // ---------------------------------------------------------------- everything that makes a noise by existing, 15 times a second
  bodies(A, dt) {
    const G = A.G, L = G.enemies.list || [], e = G.player.pos, T = G.time.t, quiet = !!A.story || A.truced; const sc = [], ar = []; let near = 1e9; A.hunters = 0; let print = null;
    for (const m of L) {
      if (!m.alive) continue; const k = A.kind(m), d = hyp(m.pos.x - e.x, m.pos.z - e.z), on = !(m.stunT > 0); if (k === 'architect') { ar.push([d, m]); if (m.inp?.printK && m.job && !(m.foldT > 0)) { if (!print || d < print[0]) print = [d, m]; } if (m.turned && m.turned < 3.1 && !m.cooked) { m.cooked = true; const v = A.play('hk_cook', { pos: A.above(m, 1.2), bus: 'enemies', group: 'cook', key: m, ref: 5, max: 45, vary: 0, hrtf: true, occ: false, send: .15 }); if (v) (A.riders ||= []).push([v, m, 1.2]); } const q = A.breath.get(m); if (q === undefined) A.breath.set(m, T + rnd(3, 9)); else if (T > q) { A.breath.set(m, T + rnd(7, 15)); if (on && !quiet && d < 40) A.play('ar_ask', { pos: A.above(m, 1.5), bus: 'enemies', group: 'hail', key: m, ref: 5, max: 44, vary: .012, hrtf: true, send: .2 }); } continue; }
      if (k === 'scout') sc.push([d, m]); if (m.turned) { if (m.turned < 3.1 && !m.cooked) { m.cooked = true; const v = A.play('hk_cook', { pos: A.above(m, k === 'hunter' ? .7 : 1.3), bus: 'enemies', group: 'cook', key: m, ref: 5, max: 45, vary: 0, hrtf: true, occ: false, send: .15 }); if (v) (A.riders ||= []).push([v, m, 1.2]); } continue; }
      near = Math.min(near, d); if (k === 'scout') { city.call(A, m, T); continue; } const h = k === 'hunter'; if (h && m.alerted) A.hunters += smooth(40, 12, d); if (d > 80) continue; const q = A.breath.get(m); if (q === undefined) { A.breath.set(m, T + (h ? rnd(.2, 1.6) : rnd(.8, 5))); continue; } if (T < q) continue;
      A.breath.set(m, T + (h ? rnd(1.8, 3.4) : rnd(6, 11))); if (!on || quiet) continue; if (h) A.play('hn_breath', { pos: A.above(m, .7), bus: 'enemies', group: 'breath', key: m, ref: 6, max: 46, vary: .07, hrtf: true, send: .08 }); else if (!m.alerted) A.play('sn_hail', { pos: A.above(m, 1.6), bus: 'enemies', group: 'hail', key: m, ref: 8, max: 72, vary: .012, hrtf: true, send: .1 });
    }
    A.near = near; const by = (a, b) => a[0] - b[0]; sc.sort(by); ar.sort(by); for (const i of [0, 1]) { const s = sc[i]?.[1], a = ar[i]?.[1]; A.emit('scout' + i, s && A.above(s, 2.2, i), 9, 72, (s?.stunT > 0 ? .2 : 1) * (A.truced ? .5 : 1)); A.emit('hum' + i, a && !(a.foldT > 0) && !(a.stunT > 0) && !A.truced ? A.above(a, 1.1, 2 + i) : null, 3.4, 38, a?.turned ? 1.5 : 1); } A.emit('print0', print && !A.truced ? { x: print[1].anim?.tipW?.x ?? print[1].pos.x, y: 1, z: print[1].anim?.tipW?.z ?? print[1].pos.z } : null, 4.5, 50);
    if (A.riders) A.riders = A.riders.filter(([v, m, up]) => { if (v.dying || !m.alive || v.end < A.ctx.currentTime) { if (!m.alive) A.kill(v, .03); return false; } if (v.p) A.place(v.p, m.pos.x, m.pos.y + up, m.pos.z); return true; });
    const t = G.titan; A.emit('titan0', t && t.mode !== 'off' && t.mode !== 'far' && !A.story ? { x: t.eye.x, y: t.eye.y * .6, z: t.eye.z } : null, 17, 120, t?.mode === 'still' ? .10 : t?.mode === 'listen' ? .16 : .26, true); if (t?.mode === 'listen' && !quiet) { if ((A.pingT -= dt) <= 0) { A.pingT = 1.15; A.play('tt_ping', { pos: { ...at(t.eye, 0) }, bus: 'enemies', group: 'ping', ref: 26, max: 150, vary: 0, rate: 1 + .06 * (t.heard || 0), gain: .8 + .7 * (t.heard || 0), occ: false, send: .3 }); } } else A.pingT = 1.5;
    const C = G.convoy; if (C?.on) { const c = [0, 1, 2, 3, 4].map(i => C.x + i * 15).sort((a, b) => Math.abs(a - e.x) - Math.abs(b - e.x)); for (const i of [0, 1]) A.emit('truck' + i, { x: c[i], y: 1.2, z: ROAD }, 9, 130, A.hush * (.24 + .28 * clamp(C.v / 8, 0, 1)), true); A.tone('truck0', 20000); } else for (const i of [0, 1]) A.emit('truck' + i, null);
  },
  // ---------------------------------------------------------------- small life
  life(A, dt) {
    if (A.story || A.hush < .5) return; const R = A.room, amb = { bus: 'ambience', vary: .035, occ: false }, e = A.G.player.pos, bad = this.scared(A), place = R.bore > .5 ? 'bore' : R.wood > .5 ? 'wood' : R.plain > .5 ? 'plain' : 'open';
    if (!bad) for (const [k, a, b, y] of SONG[place]) if (A.every('b_' + place + k, dt, a, b)) { const p = place === 'bore' ? { x: 0, y: 3, z: 22 } : A.around(k === 'raven' || k === 'hawk' ? 30 : 12, k === 'raven' || k === 'hawk' ? 60 : 38, y + rnd(0, 2)); p.x = clamp(p.x, -70, 70); A.play(k, { ...amb, pos: p, group: 'bird', ref: 13, max: 90, hrtf: true, send: place === 'wood' ? .5 : .3 }); }
    if (place === 'bore') { if (A.every('drip', dt, 1.4, 4)) A.play('drop', { ...amb, pos: A.around(3, 8, .2), ref: 2, max: 20, vary: .15, gain: .7, send: .8 }); return; }
    if (A.every('gust', dt, place === 'wood' ? 6 : 11, place === 'wood' ? 15 : 26)) A.play('leaves', { ...amb, vary: .1, pos: A.around(6, 16, 5), ref: 7, max: 50, send: .2 }); if ((place === 'open') && !bad && A.every('bee', dt, 9, 26)) A.play('bee', { ...amb, pos: A.around(1.2, 3, .9), ref: 1.6, max: 14, hrtf: true, send: 0 }); if (place === 'wood' && A.every('twig', dt, 14, 34)) A.play('twig', { ...amb, pos: A.around(12, 28, .2), ref: 6, max: 44, hrtf: true, send: .5 }); // that one is only the wood
    const D = A.G.herds; if (D && A.every('graze', dt, .9, 2.6)) { let n = null, nd = 16; for (const d of D.list) { const l = hyp(d.x - e.x, d.z - e.z); if (d.vis && d.sp < 1 && l < nd) { nd = l; n = d; } } if (n) A.play('elk_graze', { ...amb, pos: { x: n.x, y: .4, z: n.z }, group: 'graze', ref: 2.6, max: 20, hrtf: true, send: .05 }); } if (!bad && (place === 'open' || place === 'plain') && A.every('bugle', dt, 40, 95)) A.play('elk_bugle', { ...amb, pos: A.around(70, 86, 8), ref: 40, max: 140, send: .8 });
  },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => { const t = A.G.titan; return Math.max(m.stage === 4 && m.flags?.go && !m.flags.stop ? .55 : 0, m.stage === 2 && m.flags?.work ? .34 : 0, A.alarmed ? .42 : 0, t?.mode === 'strike' ? .7 : t?.mode === 'listen' && t.near() < 30 ? .2 : 0, clamp(A.hunters || 0, 0, 1) * .5); },
  // Outside, the music is mostly not there. It comes with a reason and leaves with it: the mason's tune while something is being built for you, the wonder only while you are underneath
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, F = m?.flags || {}, d = A.dead, none = A.story || A.done, t = A.ctx.currentTime, pass = Math.floor(Math.max(0, t - (A.t0 || 0)) / PASS) % 2 === 0 ? 1 : 0, calm = 1 - smooth(.12, .3, h), work = s === 2 && F.work && !F.ok ? 1 : 0, copy = s === 4 && F.go && !F.stop ? 1 : 0, under = s === 3 && A.G.titan?.over(A.G.player.pos) ? 1 : 0, plain = s === 3 || s === 4 && !F.go ? 1 : 0, q = none || d ? 0 : 1;
    lv('m_dew', q * (s === 0 && A.outside || s === 2 && !work ? 1 : 0) * calm * (s === 0 ? Math.max(pass, .0) : .7)); lv('m_wood', q * (s === 1 ? Math.max(.55, smooth(.05, .25, h)) : s === 0 || s === 2 ? smooth(.12, .3, h) * .8 : 0) * (1 - smooth(.4, .55, h) * .7) * (1 - work)); lv('m_fight4', q * (1 - copy) * (A.truced ? 0 : 1) * smooth(.36, .58, h) * (1 - .35 * work)); lv('m_build', q * work * (1 - .45 * smooth(.45, .7, h)));
    lv('m_plain0', d ? .25 : q * plain * (A.truced ? 0 : 1) * (1 - .5 * smooth(.4, .6, h))); lv('m_plain1', .8 * q * under * (A.G.titan?.mode === 'strike' ? .2 : 1)); lv('m_mast', q * copy); lv('m_road', none ? 0 : A.truced ? 1 : 0);
  },
  stage(A, s) { A.truced = false; A.copy = false; A.alarmed = false; A.hunters = 0; A.near = 99; A.fright = 0; A.pingT = 1.5; if (s > 0) A.outside = true; for (const v of A.voices) if (/^(cook|ping|titan|herd)$/.test(v.group)) A.kill(v, .1); if (A.climbV) A.kill(A.climbV); A.climbV = null; },
  bind(A, on) {
    const foe = (e, o) => ({ pos: A.above(e, A.kind(e) === 'hunter' ? .7 : 1.2), key: e, bus: 'enemies', vary: .02, hrtf: true, occ: false, send: .22, ...o }), stop = () => { if (A.climbV) A.kill(A.climbV, .012); A.climbV = null; }, now = () => A.G.time.t, fright = s => { A.fright = Math.max(A.fright || 0, now() + s); };
    // the clicker
    on('hack:start', () => { stop(); A.play('hk_start', H); A.climbV = A.play('hk_climb', H); }); on('hack:stop', stop); on('hack:none', () => A.play('hk_none', H)); on('hack:ready', () => A.play('hk_ready', { ...H, bus: 'ui' }));
    on('hack:turn', p => { stop(); p.enemy.cooked = false; for (const v of A.voices) if (v.key === p.enemy) A.kill(v, .03); A.play('hk_turn', foe(p.enemy, { group: 'clicker', ref: 9, max: 60 })); if (A.kind(p.enemy) === 'architect') A.play('ar_mine', foe(p.enemy, { group: 'mine', ref: 10, max: 80, delay: .5, vary: 0 })); A.breath.set(p.enemy, now() + 4); }); on('hack:slip', p => { stop(); A.play('hk_slip', foe(p.enemy, { group: 'clicker', ref: 10, max: 60 })); });
    on('hack:end', p => { for (const v of A.voices) if (v.group === 'cook' && v.key === p.enemy) A.kill(v, .02); if (!p.killed) A.play('hk_end', foe(p.enemy, { ref: 7, max: 60 })); });
    // the mason and what it makes
    on('arch:fold', p => A.play('ar_fold', foe(p.enemy, { group: 'fold', ref: 6, max: 60 }))); const bp = b => ({ x: b.x, y: 1.1, z: b.z });
    on('build:start', p => A.play('bd_start', { ...W, pos: bp(p.b), group: 'build', ref: 7, max: 70 })); on('build:hit', p => A.play('bd_hit', { ...W, pos: p.point || bp(p.b), group: 'impact', ref: 5, max: 70, vary: .06, occ: false }));
    on('build:break', p => { if (p.b.kind === 'fence') A.play('fence_off', { ...W, pos: bp(p.b), ref: 13, max: 120, vary: 0, occ: false, send: .35 }); else { A.play('bd_break', { ...W, pos: bp(p.b), group: 'build', ref: 10, max: 110, occ: false, send: .3 }); fright(6); } }); on('build:done', p => { const big = p.b.kind === 'bridge'; A.play(p.b.kind === 'fence' ? 'fence_on' : 'bd_done', { ...W, pos: bp(p.b), group: 'build', ref: big ? 16 : 8, max: 100, vary: 0, occ: false, send: .3 }); if (big && !A.story && A.live !== undefined) A.play('st_safe', { ...M, delay: A.toBeat(.4) }); });
    // hiding, and the animals
    on('hide:in', () => { A.play('duck', { bus: 'world', group: 'step', send: .04 }); }); on('hide:rustle', p => A.play('grass_rustle', { bus: 'world', group: 'rustle', gain: p.fast ? 1.4 : .8, vary: .12, pan: rnd(-.4, .4), send: .05 }));
    on('herd:run', p => { A.play('elk_bark', { ...W, pos: at(p.pos, .6), group: 'herd', ref: 13, max: 110, hrtf: true, occ: false, send: .4 }); if (Math.random() < .8) A.play('wings', { ...W, pos: at(p.pos, 1), group: 'herd', ref: 9, max: 80, delay: rnd(.2, .7), occ: false }); fright(14); });
    on('herd:step', p => A.play('elk_hoof', { ...W, pos: { x: p.pos.x, y: .2, z: p.pos.z }, group: 'hoof', ref: 7, max: 70, vary: .1, gain: .7 * (p.k || 1), hrtf: true, occ: false, send: .12 })); on('weapon:fire', () => { if (!(A.fright > now() + 4)) A.play('wings', { ...W, pos: A.around(14, 26, 4), group: 'herd', ref: 9, max: 80, delay: .25, occ: false }); fright(16); }); on('enemy:fire', () => fright(12)); on('emp:burst', () => fright(16));
    // they know, and they have lost you
    on('alarm:raise', () => { A.alarmed = true; A.play('al_raise', { bus: 'ui', send: .1, vary: 0 }); if (now() - (A.alT ?? -99) > 9) A.play('st_alarm', { ...M, delay: A.toBeat(.05) }); A.alT = now(); A.stir(.3, .7); fright(10); }); on('alarm:clear', () => { if (!A.alarmed) return; A.alarmed = false; A.heat = Math.min(A.heat, .1); A.play('al_clear', { bus: 'ui', send: .1, vary: 0 }); if (!A.dead) A.play('st_safe', { ...M, delay: A.toBeat(.5), gain: .8 }); });
    // the Titan. The ground first
    const big = (pos, o) => ({ pos, bus: 'enemies', group: 'titan', ref: 24, max: 240, vary: .03, occ: false, send: .3, ...o });
    on('titan:step', p => { if (p.far) { if (!A.story) A.play('tt_far', big(at(p.pos, 1), { ref: 60, max: 330, gain: .8 })); return; } const d = p.d ?? 40, g = smooth(130, 25, d); A.play('tt_step', big(at(p.pos, 1), { ref: 20, send: .14 })); if (g < .9) A.play('tt_far', big(at(p.pos, 1), { ref: 40, gain: 1 - g })); fright(5); A.stir(.02, .15); }); on('titan:lift', p => A.play('tt_lift', big(at(p.pos, 5), { ref: 15, max: 130, rate: 1.3, gain: .4, send: .12 })) /* over before the foot is down: the blow needs a silence in front of it */);
    on('titan:listen', p => { if (p.first) return; const t = A.G.titan; A.play(p.on ? 'tt_halt' : 'tt_go', big(at(t.eye, 0), { ref: 28, vary: 0 })); A.pingT = 2.1; }); on('titan:heard', () => { A.play('tt_heard', big(at(A.G.titan.eye, 0), { bus: 'warn', ref: 40, vary: 0 })); A.warnEnd = A.ctx ? A.ctx.currentTime + 1 : 0; A.stir(.4, 1); }); on('titan:strike', p => { A.warnEnd = 0; A.play('tt_strike', big(at(p.pos, .5), { bus: 'warn', ref: 16, vary: .02 })); A.duckGun = 1; fright(20); }); on('titan:under', () => A.play('st_under', { ...M, delay: A.toBeat(.1) }));
    // out, the mast, the road
    on('country:out', () => { A.outside = true; A.play('st_out', M); }); on('mission:radio', p => { if (p.line === 't_see') A.play('st_see', { ...M, delay: .2 }); }); on('map:start', () => { A.copy = true; A.play('map_start', { ...W, pos: { x: 0, y: 1.2, z: -181.4 }, ref: 6, max: 60, occ: false }); }); on('map:done', () => { A.copy = false; A.play('map_done', { bus: 'ui', send: .1, vary: 0 }); });
    on('truce', p => { A.truced = !!p.on; if (!p.on) return; A.alarmed = false; A.heat = 0; A.play('halt_all', { bus: 'enemies', send: .4, vary: 0 }); A.play('st_truce', { ...M, delay: .6 }); for (const v of A.voices) if (/^(signal|hail|breath|call)$/.test(v.group)) A.kill(v, .05); }); on('mission:radio', p => { if (/^z_(lena|idris|oyelaran)$/.test(p.line || '')) A.play('st_win', { ...M, delay: .1 }); });
    on('axiom:adapt', () => A.play('st_adapt', M)); on('axiom:forget', () => A.play('st_forget', M));
  },
  story: {
    start(A, id) { A.titled = false; if (/^opening/.test(id)) { A.outside = false; A.play('open4', { ...M, group: 'story', late: true }); } }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .3); if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { for (const k of Object.keys(BED)) A.setLoop(k, 0, 1.2); for (const k of ['river0', 'truck0', 'truck1', 'titan0', 'mast0']) A.setLoop(k, 0, .8); },
};
