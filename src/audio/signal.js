// The soundscape of chapter 7. Snow takes every sound away, so what is left is either yours or somebody else's.
// The wind is an instrument: the mission plays it (G.snow.wind). When it drops you can hear the house, and what is walking round it. The score is hardly ever there, and never while something is listening.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js';
const BEDS = ['b_moor', 'b_gale', 'b_house', 'b_power', 'b_vault', 'b_hut', 'b_thaw'], LAYERS = ['m_moor7', 'm_white7', 'm_house7', 'm_vault7', 'm_climb7', 'm_down7', 'm_night7', 'm_table7', 'm_letter7', 'm_north7'], hyp = Math.hypot;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .16 }, at = (p, up = 0) => ({ x: p.x, y: (p.y || 0) + up, z: p.z }), pt = p => Array.isArray(p) ? { x: p[0], y: p[1], z: p[2] } : at(p);
const WHEEL = { x: 20.6, y: 1, z: 45.2 }, MAST = { x: 56, y: 19, z: 21 }, POT = { x: -3.4, y: 1.1, z: -41.7 };
export const signal = {
  bank: 'c7/', air: 46, hear: 60, thin: .8, rooms: ['moor', 'house', 'vault', 'hut'], start: 'moor', wet: { moor: .5, house: .8, vault: 1.15, hut: .8 },
  loops: [...BEDS.map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['wheel0', 'wheel', 'world'], ['wires0', 'wires', 'world'], ['lampA', 'lamp7', 'world', true], ['lampB', 'lamp7', 'world', true], ['guest0', 'guest', 'enemies', true], ['brew0', 'brew', 'world', true], ['titan0', 'tt_hum', 'enemies'], ['hiss0', 'hiss7', 'ui']],
  tail(A) { const R = A.room; return R.vault > .5 ? 'vault' : R.house > .5 ? 'house' : R.hut > .5 ? 'hut' : 'moor'; }, floor(A) { return A.room.vault > .5 ? 'stone' : 'wood'; }, glass: () => false,
  // ---------------------------------------------------------------- the ground
  foot(A, p) { if (p.surface !== 'snow') { A.play(p.surface === 'wood' ? 'step_wood' : 'step_stone', { bus: 'world', group: 'step', gain: p.crouch ? .30 : p.sprint ? 1.1 : .62, vary: .06, pan: p.foot ? .1 : -.1, send: .16 }); return true; } const g = lerp(1, .62, A.G.snow?.wind || 0); A.play('step_snow', { bus: 'world', group: 'step', gain: g * (p.crouch ? .5 : p.sprint ? 1.4 : 1), rate: p.sprint ? 1.06 : p.crouch ? .93 : 1, vary: .07, pan: p.foot ? .1 : -.1, send: .04 }); return true; },
  land(A, p) { if (p.surface !== 'snow') return false; A.play('land_snow', { bus: 'world', group: 'step', gain: clamp((p.speed || 4) / 5, .4, 1.4), vary: .05 }); return true; },
  shell(A, p) { if (A.room.moor < .5) return false; return true; }, // brass goes into the snow and is not heard of again
  hit(A, p) { if (p.surface !== 'snow') return false; A.play('step_snow', { pos: p.point, group: 'impact', ref: 3, max: 40, rate: 1.7, vary: .12, gain: .9, occ: false, send: .03 }); return true; },
  bark: () => true,
  // ---------------------------------------------------------------- voices: his is in his head. The other one is on the wall, against his ears, or on the far side of the table
  radio: () => false,
  voice(A, p) {
    if (p.who === 'KADE' || p.who === 'JUNO' || A.story) return null; if (p.at === 'phones') return { bus: 'voice', send: 0 }; const one = A.G.one?.e;
    if (Array.isArray(p.at)) return { pos: pt(p.at), ref: 9, max: 90, occ: false, send: .32 }; if (p.at === 'echo' && one) return { pos: { x: one.pos.x, y: 1.15, z: one.pos.z }, ref: 4, max: 24, hrtf: true, occ: false, send: .12 }; return { send: .3 };
  },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) { if (x > 90) { w.vault += 1; return; } if (x > 47.1 && x < 52.9 && z > 12.5 && z < 17.7) { w.hut += 1; return; } if (x > 17.6 && x < 23 && z > 42 && z < 48.4) { w.hut += 1; return; } if (z > -4.6 || Math.abs(x) > 11.4) { const k = z > -4.6 && z < -3.2 && Math.abs(x) < 1.2 ? smooth(-3.2, -4.6, z) * .5 : 0; w.house += k; w.moor += 1 - k; return; } w.house += 1; },
  beds(A, x, y, z) {
    const G = A.G, R = A.room, S = G.snow || {}, h = A.hush, wind = clamp(S.wind || 0, 0, 1), wh = clamp(S.white || 0, 0, 1), set = (k, v, f) => { A.setLoop(k, v * h, .5); if (f) A.tone(k, f, .3); }, dawn = (G.mission?.stage ?? 0) === 9 ? 1 : 0, gale = Math.max(smooth(.35, 1, wind), wh * .9), shed = x > 17 && x < 24 && z > 40 ? 1 : 0;
    const out = R.moor, front = G.layout?.doors?.front?.open || 0, leak = R.house * (.10 + .10 * smooth(-12, -5, z) * front) + (R.hut ? .1 * shed : 0); set('b_moor', out * (1 - .7 * gale) * (1 - dawn * .7)); set('b_gale', out * gale + leak * 1.6 * (.35 + .65 * gale), out > .5 ? 20000 : 520); set('b_house', R.house * (1 - .6 * dawn) * (.55 + .45 * wind)); set('b_vault', R.vault);
    set('b_hut', R.hut * (.18 + .82 * wind) * (shed ? .35 : 1)); set('b_power', R.house * (G.power?.v?.[z < -34 ? 'kitchen' : 'house'] ?? 0)); set('b_thaw', dawn * (out + R.house * .3 * front), out > .5 ? 20000 : 1400);
  },
  machines() { },
  call: (A, m, T, start) => city.call(A, m, T, start),
  bodies(A, dt) {
    const G = A.G, one = G.one, e = one?.e, P = G.player.pos, m = G.mission, st = m?.stage ?? 0, F = m?.flags || {}, quiet = !!A.story, T = G.time.t, lv = id => G.power?.v?.[id] ?? 0; A.near = 99;
    A.emit('wheel0', st >= 3 && lv('house') > .3 && P.x < 90 ? WHEEL : null, 5, 46, .9, true); A.emit('wires0', P.x < 90 && st < 9 ? MAST : null, 16, 70, .15 + .85 * clamp(G.snow?.wind || 0, 0, 1), true);
    // the two nearest tubes that are lit, below
    let a = null, b = null, da = 1e9, db = 1e9; if (P.x > 90) for (const l of G.layout.lights || []) { const q = l.p; if (!q || q[0] < 90 || l.pw && lv(l.pw) < .4) continue; if (q[0] < 90) continue; const d = hyp(q[0] - P.x, q[2] - P.z); if (d < da) { b = a; db = da; a = pt(q); da = d; } else if (d < db) { b = pt(q); db = d; } } A.emit('lampA', a, 1.8, 16, .8, true); A.emit('lampB', b, 1.8, 16, .6, true);
    const near = one && one.mode === 'guest' && e?.pos ? { x: e.pos.x, y: 1.1, z: e.pos.z } : null; A.emit('guest0', quiet ? null : near, 1.8, 16, .55 + .25 * clamp((one?.glow || 1) - 1, 0, 2), true); A.emit('brew0', F.brewing || A.brew && st >= 7 && st < 9 && P.x < 20 ? POT : null, 1.6, 14, .8, true); A.setLoop('hiss0', A.cans ? .8 : 0, .3);
    const t = G.walker; A.emit('titan0', t && t.mode !== 'off' && t.eye && !quiet ? { x: t.eye.x, y: t.eye.y * .6, z: t.eye.z } : null, 17, 120, .22, true);
    // it is on the ceiling, or out in the snow. A breath of metal now and then: never twice from the same place
    if (e?.alive && one.mode === 'vault' && e.up) { const q = A.breath.get(e); if (q === undefined) A.breath.set(e, T + rnd(2, 5)); else if (T > q) { A.breath.set(e, T + rnd(3, 7)); A.play('sk_tick', { pos: { x: e.pos.x, y: 3, z: e.pos.z }, bus: 'enemies', group: 'stalk', key: e, ref: 6, max: 28, vary: .05, hrtf: true, occ: false, send: .5 }); } }
    A.close = e?.alive && one.mode === 'hunt' ? smooth(40, 6, hyp(e.pos.x - P.x, e.pos.z - P.z)) : 0;
  },
  // ---------------------------------------------------------------- small life: there is hardly any, and the house has the most
  life(A, dt) {
    if (A.story || A.hush < .5) return; const R = A.room, st = A.G.mission?.stage ?? 0, amb = { bus: 'ambience', vary: .08, occ: false, send: .2 }; if (R.moor > .6 && st < 6 && A.every('shed', dt, 26, 60)) A.play('shed7', { ...amb, pos: A.around(12, 30, 2), ref: 9, max: 60, gain: .5 });
    if (R.house > .6 && st !== 8 && A.every('board', dt, 13, 34)) A.play('groan3', { ...amb, pos: A.around(4, 10, 2.6), ref: 3, max: 24, gain: .13, lp: 1400, send: .5 }); if (R.vault > .6 && A.every('glass', dt, 6, 16)) A.play('sk_tick', { ...amb, pos: A.around(8, 18, 1.4), ref: 4, max: 30, gain: .16, rate: 1.3, hrtf: true, send: .6 });
    { const B = R.moor > .6 && A.G.alive?.small?.birds, e = A.G.player.pos; if (B && (A.G.snow?.white || 0) < .5 && A.every('raven', dt, 22, 50)) { let n = null, nd = 38; for (const b of B) { const d = hyp(b.x - e.x, b.z - e.z); if (b.f.raven && b.st === 'sit' && !b.go && d < nd) { nd = d; n = b; } } if (n) A.play('raven_say', { ...amb, pos: { x: n.x, y: n.y + .4, z: n.z }, group: 'raven', ref: 8, max: 90, hrtf: true, send: .25 }); }
      const w = A.G.snow?.wind || 0; if (R.moor > .6 && w > .15 && A.every('rag', dt, 1.1 / (.3 + w), 3 / (.3 + w))) { let q = null, qd = 7; for (const p of A.G.layout.poles || []) { const d = hyp(p[0] - e.x, p[1] - e.z); if (d < qd) { qd = d; q = p; } } if (q) A.play('rag7', { ...amb, pos: { x: q[0] + .3, y: (A.G.layout.land?.at(q[0], q[1]) || 0) + 2, z: q[1] + .2 }, group: 'rag', ref: 1.8, max: 12, gain: .4 + w, send: .04 }); } }
    const D = A.G.elk; if (D?.list && A.every('graze', dt, 1.4, 4)) for (const d of D.list) if (hyp(d.x - A.G.player.pos.x, d.z - A.G.player.pos.z) < 14) { A.play('elk_graze', { ...amb, pos: { x: d.x, y: .6, z: d.z }, group: 'graze', ref: 2.6, max: 20, hrtf: true }); break; }
  },
  // ---------------------------------------------------------------- danger and the score
  threat: (A, m) => { const s = m.stage, F = m.flags || {}; return Math.max(s === 6 ? .35 + .5 * (A.close || 0) : 0, s === 4 && F.d ? .3 : 0, A.G.one?.mode === 'vault' ? .2 : 0); },
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, F = m?.flags || {}, q = A.story || A.done || A.dead ? 0 : 1, wh = A.G.snow?.white || 0, t = A.G.time.t, still = (A.stillT || 0) > t ? 0 : 1, over = s === 8 && A.G.one?.mode === 'guest' && A.sat ? 1 : 0;
    lv('m_moor7', q * still * (s === 0 ? .9 * (1 - smooth(.2, .6, wh)) : s === 1 && !F.go ? .5 : 0)); lv('m_white7', q * still * (s === 0 ? smooth(.3, .7, wh) : 0)); lv('m_house7', q * still * (s === 2 && !A.sagged ? 1 : s === 3 && !F.w ? .6 : 0)); lv('m_vault7', q * still * (s === 4 && (F.r || F.back) && !F.none || s === 4 && F.back ? 1 : 0));
    lv('m_climb7', q * still * (s === 5 && !F.in ? 1 : 0)); lv('m_down7', q * (s === 6 && F.h && !F.i ? 1 : 0)); lv('m_night7', q * (s === 7 && F.sat && !F.up ? 1 : 0)); lv('m_table7', q * over * still); lv('m_letter7', q * (A.reading ? 1 : 0)); lv('m_north7', q * (s === 9 && F.out ? 1 : 0));
  },
  stage(A, s) { A.cans = 0; A.sat = 0; A.sagged = 0; A.reading = 0; A.stillT = 0; if (s !== 8) A.brew = 0; for (const v of A.voices) if (/^(titan|drop)$/.test(v.group)) A.kill(v, .1); },
  mute: A => (A.G.mission?.stage ?? 0) >= 7,
  bind(A, on) {
    const near = (p, o) => ({ ...W, pos: pt(p), occ: false, ...o }), hand = (k, o) => A.play(k, { bus: 'world', vary: .03, send: .14, ...o }), sting = (k, d = 0) => A.play(k, { ...M, delay: d }), big = (p, o) => ({ pos: p, bus: 'enemies', group: 'titan', vary: .03, max: 220, occ: false, send: .2, ...o }), foe = (e, o) => ({ pos: { x: e.pos.x, y: Math.max(.6, e.pos.y), z: e.pos.z }, key: e, bus: 'enemies', vary: .03, hrtf: true, occ: false, send: .16, ...o }), hush = s => { A.stillT = Math.max(A.stillT || 0, A.G.time.t + s); };
    // the machine that is always one step behind
    on('stalker:step', p => {
      const q = p.pos; if (!q || A.story) return; if (p.wood) { A.play('roof7', near(q, { bus: 'enemies', ref: 5, gain: .7, lp: 2200 })); return; } if (p.guest) { A.play('sk_foot', near(q, { bus: 'enemies', group: 'stalk', ref: 3, max: 24, gain: .4, hrtf: true })); return; }
      const e = p.enemy, up = q.y > 2 && q.x > 90 || e?.up; if (up) { A.play('sk_step', { pos: { x: q.x, y: 3, z: q.z }, bus: 'enemies', key: e, group: 'stalk', ref: 7, max: 44, vary: .05, hrtf: true, occ: false, send: .3, gain: .95 }); return; }
      if (q.x < 90) A.play('foot_snow', { pos: at(q, .1), bus: 'enemies', key: e, group: 'stalk', ref: p.run ? 7 : 5, max: 46, gain: p.run ? 1.1 : .9, vary: .06, hrtf: true, occ: false, send: .06 }); else A.play('sk_foot', foe(e, { group: 'stalk', ref: 4, max: 34 }));
    });
    on('stalker:dust', p => { const q = p.pos; if (q) A.play('dust', { pos: { x: q.x, y: .9, z: q.z }, bus: 'world', group: 'dust', ref: 3.4, max: 26, vary: .08, hrtf: true, occ: false, send: .25, gain: clamp(.35 + (p.n || 2) * .16, .4, 1.1), delay: .28 }); }); on('stalker:show', p => p.enemy && A.play('sk_show', foe(p.enemy, { group: 'heavy', ref: 7, max: 60 })));
    on('stalker:drop', p => { const e = p.enemy; if (!e) return; A.play('sk_drop', foe(e, { bus: 'warn', group: 'drop', ref: 9, max: 60, gain: 1.4, send: .3 })); A.stir(.18, .8); }); on('stalker:strike', p => { if (p.enemy) A.play('sk_strike', foe(p.enemy, { bus: 'warn', group: 'drop', gain: 1.3, ref: 6, max: 44 })); A.stir(.2, 1); });
    on('enemy:land', p => { const q = p.pos; if (!q) return; A.play('sk_land', { pos: at(q, .3), bus: 'enemies', group: 'heavy', ref: 6, max: 50, vary: .04, occ: false, send: .2 }); if (q.x < 90) A.play('land_snow', { pos: at(q, .2), bus: 'enemies', ref: 5, max: 40, occ: false }); }); on('signal:hurt', p => { A.play('sk_fall', { pos: pt(p.pos), bus: 'enemies', group: 'heavy', ref: 6, max: 60, occ: false, send: .2 }); });
    on('enemy:death', p => { const e = p.enemy; if (e) A.play('sk_fall', foe(e, { group: 'heavy', ref: 7, max: 60 })); });
    // the one that is not about you
    on('titan:step', p => { const d = p.d ?? 40, g = smooth(130, 25, d), q = at(p.pos, 1); A.play('tt_step', big(q, { ref: 20, send: .14 })); if (g < .9) A.play('tt_far', big(q, { ref: 40, gain: 1 - g })); A.stir(.02, .15); }); on('titan:lift', p => A.play('tt_lift', big(at(p.pos, 2), { ref: 12, max: 90 })));
    on('rats:run', p => p.mouse && A.play('mouse7', { ...W, pos: at(p.pos, .02), group: 'raven', ref: 1.6, max: 12, hrtf: true, occ: false, send: .1 }));
    on('elk:step', p => A.play('step_snow', { ...W, pos: at(p.pos, .1), group: 'hoof', ref: 5, max: 40, rate: .84, vary: .1, gain: .7 * (p.k || 1), hrtf: true, occ: false, send: .05 }));
    // doors and hands
    on('door:leaf', p => { if (p.slam) { A.play('shut7', near(p.pos, { ref: 6 })); return; } A.play('leaf7', near(p.pos, { ref: 4, vary: .05 })); });
    on('signal:stone', p => { hand('brush7'); if (p.n === 4 || A.G.mission?.count5 >= 5) { hush(24); } }); on('signal:hot', () => { hand('mug7', { gain: .8 }); hand('wool7', { delay: .1 }); }); on('signal:sag', () => { A.sagged = 1; hand('sag7', { vary: 0 }); }); on('signal:ice', p => hand('ice7', { pos: pt(p.pos), ref: 4, take: Math.min(2, (p.n || 1) - 1), occ: false }));
    on('signal:wheel', p => { A.play('wheel7', near(p.pos, { ref: 6, vary: 0 })); A.play('lit7', near({ x: 0, y: 2.5, z: -6 }, { ref: 14, max: 120, delay: 1.6 })); hush(30); }); on('signal:speakers', () => A.play('say7', near({ x: -28, y: 3.2, z: 12.6 }, { ref: 14, max: 120 })));
    on('signal:speaker', p => { if (p.pos) A.play('say7', near(p.pos, { bus: 'voice', ref: 8, max: 90, gain: .7 })); }); on('signal:roll', p => A.play('roll7', near(p.pos, { ref: 7, max: 60, vary: 0 }))); on('signal:row', p => { const z = [9, 3, -6, -13, -24][p.i ?? 0]; A.play(p.on ? 'row_on' : 'row_off', near({ x: 120, y: 2.9, z }, { ref: 9, max: 60 })); });
    on('signal:key', () => hand('keys7', { gain: 1 })); on('signal:dig', p => hand('dig7', { take: Math.min(2, (p.n || 1) - 1) })); on('signal:pieces', () => hand('shards7')); on('signal:phones', p => { if (p.on) { hand('cans7'); A.cans = 1; hush(99); } else A.cans = 0; }); on('signal:plug', () => { hand('plug7'); }); on('signal:battery', () => { hand('batt7'); A.cans = 0; sting('st_dead', 7.6); });
    on('signal:chair', p => { if (p?.pos) A.play('chair7', near(p.pos, { ref: 3 })); }); on('signal:mug', () => hand('mug7')); on('signal:pour', () => { hand('pour7', { vary: 0, delay: .3 }); A.brew = 1; }); on('signal:sweater', () => hand('wool7')); on('signal:letter', p => { if (p.on === 2) { hand('paper7', { take: 0 }); hand('paper7', { take: 1, delay: .9 }); A.reading = 1; } else hand('paper7', { take: p.on ? 2 : 0 }); });
    // the long night
    on('signal:clock', () => { hand('clock7', { gain: 1, vary: 0, delay: .5 }); }); on('signal:round', p => { const k = p.kind, q = pt(p.pos), n = { slam: 'slam7', step: 'wall7', scratch: 'scratch7', roof: 'roof7', knock: 'knock7' }[k]; if (!n) return; A.play(n, { ...W, pos: q, bus: k === 'slam' ? 'warn' : 'enemies', ref: k === 'slam' ? 12 : 5, max: 60, hrtf: true, occ: false, vary: .03, send: .2 }); if (k === 'slam') A.stir(.3, 1); });
    on('signal:timer', p => { A.play('timer7', near(p.pos, { ref: 5, vary: 0, bus: 'warn' })); A.brew = 1; }); on('signal:unfold', p => { A.play('unfold7', near(p.pos, { bus: 'enemies', ref: 4, vary: 0, hrtf: true })); sting('st_unf', .6); }); on('signal:fell', p => { A.duckGun = 1; A.play('fell7', near(p.pos, { bus: 'enemies', ref: 7, vary: 0 })); });
    on('signal:sit', () => A.play('chair7', near({ x: 0, y: .5, z: -36.8 }, { bus: 'enemies', ref: 3, gain: .5, rate: 1.1 }))); on('signal:slipper', () => hand('wool7', { gain: .6 }));
    on('mission:radio', p => {
      const k = p.line, note = i => { const e = A.G.one?.e; if (e) A.play('note7', { pos: { x: e.pos.x, y: 1.2, z: e.pos.z }, bus: 'enemies', ref: 3, max: 20, take: i, vary: 0, hrtf: true, occ: false, send: .3, delay: Math.max(.2, (p.dur || 3) - .5) }); };
      if (k === 'm_long') { hush(26); sting('st_seen', .1); } if (k === 'g_six') sting('st_six', .3); if (k === 'v_dad') sting('st_dad', 1.); if (k === 'r_jan') { hush(99); sting('st_jan', .2); } if (k === 'c_hello') { hush(4); sting('st_hello', .2); A.sat = 1; } if (k === 'c_rem') note(0); if (k === 'c_moved') note(1); if (k === 'c_bye') note(2); if (k === 'c_alive') hush(16); if (k === 'c_yes') { note(3); sting('st_yes', 1.1); }
      if (k === 'c_smell') { A.play('sniff7', { bus: 'enemies', send: .1, vary: 0, delay: Math.max(0, (p.dur || 5) - .6) }); } if (k === 'c_good') note(0); if (k === 'j_6') { A.reading = 1; setTimeout(() => { A.reading = 0; }, (p.dur || 5) * 1000 + 3500); } if (k === 'w_north') sting('st_safe', .4);
    });
    on('mission:stage', p => { if (p.stage === 9) sting('st_sun', 1.2); }); on('axiom:adapt', () => sting('st_adapt')); on('axiom:forget', () => sting('st_forget'));
  },
  story: {
    start(A, id) { A.titled = false; if (/^opening/.test(id)) A.play('open7', { ...M, group: 'story', late: true }); else if (/^closing/.test(id)) A.play('st_end', { ...M, group: 'story' }); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { for (const v of A.voices) if (v.group === 'story') A.kill(v, .3); if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { for (const k of BEDS) A.setLoop(k, 0, 1.2); for (const [k] of signal.spatial) A.setLoop(k, 0, .8); },
};
