// The soundscape of chapter 14. A warm evening after rain, and nothing in it is anything but what it seems. Everybody has gone home by the end, and then one building, breathing.
// What moves, rolls and rings is read from the simulation (G.level.w, the citizens, the mission's own flags), never from a cue.
import { clamp, lerp, smooth, rnd } from './util.js'; import { city } from './city.js';
import { CROSS, CAR, SAPLING, BIBI, SINK, SCREEN, F7 } from '../level/perfect/layout.js';
const BEDS = ['b_eve14', 'b_walk14', 'b_wet14', 'b_foyer14', 'b_cab14', 'b_flat14', 'b_late14', 'b_vent14', 'b_three14'], LAYERS = ['m_home14', 'm_late14'], hyp = Math.hypot;
const M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .03, send: .12 }, pt = p => Array.isArray(p) ? { x: p[0], y: p[1], z: p[2] } : { x: p.x, y: p.y || 0, z: p.z };
const PIANO = { x: -17.4, y: 9.4, z: 5 }, COUNTER = { x: 15.8, y: 1.3, z: BIBI[1] }, TAP = { x: SINK[0], y: 1.1, z: SINK[1] }, WALL = { x: SCREEN.x, y: SCREEN.y, z: SCREEN.z }, DESK = { x: 74.6 + 60, y: .6, z: -3.4 }, CLOCK = { x: 120.2, y: .95, z: -2.2 }, OPENS = { x: 124, y: 1.6, z: -8.6 };
export const perfect = {
  bank: 'c14/', air: 70, hear: 40, thin: .8, rooms: ['eve', 'foyer', 'cab', 'flat'], start: 'eve', wet: { eve: .55, foyer: .75, cab: .6, flat: .5 },
  loops: [...BEDS.map(k => [k, 'ambience']), ...LAYERS.map(k => [k, 'music'])],
  spatial: [['piano0', 'piano14', 'ambience'], ['cafe0', 'cafe14', 'ambience'], ['nine0', 'nine14', 'world'], ['nine1', 'nine14', 'world'], ['idle0', 'idle14', 'world'], ['idle1', 'idle14', 'world'], ['muzak0', 'lift14', 'ambience'], ['rope0', 'rope14', 'world'], ['tap0', 'tap14', 'world'], ['desk0', 'desk14', 'ambience']],
  tail: () => 'street', floor: () => 'stone', glass: () => false,
  // ---------------------------------------------------------------- the ground
  foot(A, p) {
    const R = A.room, late = A.G.mission?.stage === 5, k = R.flat > .5 ? 'step_flat14' : R.foyer > .5 || R.cab > .5 ? late ? 'step_late14' : 'step_foyer14' : p.surface === 'grass' ? 'step_grass14' : 'step_wet14'; if (A.still14) return true;
    A.play(k, { bus: 'world', group: 'step', rate: p.sprint ? 1.04 : 1, vary: .05, pan: p.foot ? .1 : -.1, send: R.foyer > .5 ? .16 : .08, gain: p.crouch ? .45 : p.sprint ? 1.35 : R.cab > .5 ? .6 : 1 }); return true;
  },
  bark: () => true, tread: () => true,
  // ---------------------------------------------------------------- voices
  radio: () => false,
  voice(A, p) {
    const w = p.who || '', e = A.G.player.pos; if (A.story || w === 'KADE') return null; const q = p.at && (Array.isArray(p.at) || p.at.x !== undefined) ? pt(p.at) : null; if (!q) return { send: .05 };
    if (w === 'JUNO') return { pos: { x: WALL.x + .4, y: 1.45, z: WALL.z }, ref: 7, max: 60, hrtf: false, occ: false, send: .04 }; // a wall is not a small thing, and she is not a small sound
    if (w === 'WALL') return { pos: WALL, ref: 7, max: 60, occ: false, send: .06 }; if (w === 'ELEVATOR') return { pos: q, ref: 4, max: 30, hrtf: true, occ: false, send: .06 };
    if (hyp(q.x - e.x, q.z - e.z) > 60) return { send: .06 }; return { pos: q, ref: w === 'BIBI' || w === 'CHILD' ? 8 : 5, max: 90, hrtf: true, occ: false, send: .06 };
  },
  // ---------------------------------------------------------------- places
  weights(A, x, z, w) { if (x > 80) { w[z > 6.1 && Math.abs(x - F7.x) < 1.7 ? 'cab' : 'flat'] += 1; return; } if (z > 41.1) { w.cab += 1; return; } const k = smooth(26.6, 29.4, z); w.foyer += k; w.eve += 1 - k; },
  beds(A, x, y, z) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, F = m?.flags || {}, h = A.still14 ? 0 : A.hush, R = A.room, D = G.layout.doors || {}, set = (k, v, f, t = .5) => { A.setLoop(k, clamp(v, 0, 1.4) * h, A.still14 ? .03 : t); if (f) A.tone(k, f, .3); };
    // the street gets in as far as the doors let it; and with the lift shut there is no street at all
    const day = st < 3 ? 1 : 0, out = day * (R.eve + R.foyer * (.22 + .4 * (D.front?.open || 0)) + R.cab * .10 * (D.liftL?.open || 0)), f = R.eve > .6 ? 20000 : lerp(700, 3600, D.front?.open || 0);
    set('b_eve14', out, f); set('b_walk14', out * .9, f); set('b_wet14', day * R.eve); set('b_foyer14', day * R.foyer); set('b_cab14', R.cab);
    A.dark14 = lerp(A.dark14 ?? 0, st === 4 ? 1 : 0, .02); set('b_flat14', R.flat * (1 - A.dark14) + (st === 3 ? .15 * R.cab : 0)); set('b_late14', R.flat * A.dark14 * (F.bed ? .7 : 1)); const three = st === 5 ? 1 : 0; set('b_vent14', three * R.foyer, 0, .7); set('b_three14', three * (R.foyer * .8 + R.eve), R.foyer > .5 ? 1500 : 20000, .7);
  },
  machines() { },
  call: (A, m, T, start) => city.call(A, m, T, start),
  bodies(A, dt) {
    const G = A.G, m = G.mission, st = m?.stage ?? 0, F = m?.flags || {}, e = G.player.pos, w = G.level?.w, R = A.room, D = G.layout.doors || {}, quiet = !!A.story || A.still14, emit = (key, q, ref, max, v, open = true) => A.emit(key, !quiet && v > .01 && q ? q : null, ref, max, v * A.hush, open), street = st < 2 && R.cab < .5, near = (p, o) => ({ ...W, pos: p, occ: false, ...o });
    emit('piano0', street ? PIANO : null, 15, 120, R.foyer > .5 ? .4 : 1); emit('cafe0', street ? COUNTER : null, 3.4, 34, 1);
    // the number nine, both of them: a tick over at the crossing, and a song when it rolls
    const T = w?.tram, C = A.nine14 ||= [{ v: 0, s: 1 }, { v: 0, s: 1 }]; for (let i = 0; i < 2; i++) {
      const c = C[i], on = street && T?.on && T.pos, v = on ? T.v[i] : 0, q = on ? T.pos(i) : null, p = q && pt(q), u = on ? T.u[i] : 0, d = p ? hyp(p.x - e.x, p.z - e.z) : 999, l = A.loops.get('nine' + i);
      emit('nine' + i, p, 7, 95, on && u > -90 ? smooth(.05, 6, v) : 0); emit('idle' + i, p, 5, 50, on && u > -50 ? 1 - .6 * smooth(.2, 5, v) : 0); if (l?.src?.playbackRate) l.src.playbackRate.value = lerp(.62, 1, clamp(v / 7.5, 0, 1));
      if (on && d < 90) {
        if (c.s && v < 2.1 && v < c.v - .001) { c.s = 0; A.play('tstop14', near(p, { ref: 7, max: 80, key: c, group: 'heavy' })); } else if (!c.s && v > .1 && v > c.v + .001) { c.s = 1; A.play('tbell14', near(p, { ref: 9, max: 90, vary: .004 })); A.play('tgo14', near(p, { ref: 7, max: 80, delay: .35, group: 'heavy' })); }
        else if (c.u < -34 && u >= -34 && v > 2) A.play('tbell14', near(p, { ref: 9, max: 90, vary: .004 }));
      } c.v = v; c.u = u;
    }
    // the ceiling of the lift plays to whoever is under it, and a little to whoever is waiting
    const up = e.x > 80, cab = up ? { x: F7.x, y: 2.7, z: F7.z } : { x: 0, y: 2.7, z: 43.1 }, door = D[up ? 'liftF' : 'liftL']?.open || 0; emit('muzak0', st > 0 && st < 4 && !F.sat ? cab : null, 2.4, 16, (R.cab > .5 ? .8 : .55 * door) * (m?.talking ? .7 : 1)); emit('rope0', A.going14 && R.cab > .4 ? { x: cab.x, y: 3.4, z: cab.z } : null, 2.6, 14, 1);
    emit('tap0', st === 4 && F.job === 1 && (m.useT || 0) > .05 ? TAP : null, 2.2, 14, 1); emit('desk0', w?.mode === 'call' ? DESK : null, 6, 20, 1);
    // the ball, whenever it comes down
    const B = w?.ball; if (B) { const vy = B.v.y; if ((A.fell14 || 0) < -.8 && vy >= 0 && !quiet) A.play('bounce14', near(pt(B.pos), { ref: 4, max: 50, gain: clamp(-A.fell14 / 4, .2, 1), vary: .05 })); A.fell14 = vy; }
    // sitting down, and getting up again
    const s = G.player.sit || 0; if (!quiet && (A.sat14 || 0) <= .04 && s > .04) A.play('sit14', { ...W, send: .08 }); if (!quiet && A.sat14 > .5 && s === 0) A.play('sit14', { ...W, send: .08, gain: .7, rate: 1.08 }); A.sat14 = s;
    // rubber soles
    if (!quiet) for (const c of G.enemies.list || []) { if (!c.alive || !c.cit) continue; const q = c.pos, o = c.ear14 ||= { x: q.x, z: q.z, d: 0 }; const l = hyp(q.x - o.x, q.z - o.z); o.x = q.x; o.z = q.z; if (l > 1.5) continue; o.d += l; if (o.d > .66) { o.d = 0; A.play('tread14', { pos: { x: q.x, y: .1, z: q.z }, bus: 'enemies', group: 'estep', key: c, ref: 2.4, max: 20, vary: .05, send: .1 }); } }
  },
  life(A, dt) {
    if (A.story || A.still14 || A.hush < .5) return; const st = A.G.mission?.stage ?? 0, R = A.room, amb = (k, o) => A.play(k, { bus: 'ambience', vary: .04, occ: false, group: 'bird', send: .2, ...o });
    if (st < 2 && R.eve > .5) {
      if (A.every('laugh', dt, 9, 19)) amb('laugh14', { pos: A.around(11, 24, 1.6), ref: 8, max: 60, vary: .06 }); if (A.every('bike', dt, 16, 34)) amb('bike14', { pos: { x: rnd(-1, 1) * 12, y: 1, z: A.G.player.pos.z + (Math.random() < .5 ? -1 : 1) * rnd(9, 20) }, ref: 7, max: 60 });
      if (A.every('sash', dt, 24, 48)) amb('sash14', { pos: { x: Math.random() < .5 ? -18 : 18, y: rnd(5, 14), z: A.G.player.pos.z + rnd(-14, 14) }, ref: 8, max: 60 }); if (A.every('bell', dt, 26, 50)) amb('tbell14', { pos: { x: Math.random() < .5 ? -70 : 70, y: 3, z: CROSS }, ref: 14, max: 130, gain: .7 });
    } else if (st === 3 || st === 4) { if (R.flat > .5 && A.every('bell7', dt, 34, 70)) amb('tbell14', { pos: OPENS, ref: 2, max: 40, gain: st === 3 ? .5 : .3, lp: 1700 }); }
  },
  // ---------------------------------------------------------------- the score
  threat: () => 0,
  score(A, h, lv, m) { const s = m?.stage ?? 0, F = m?.flags || {}, q = A.story || A.done || A.still14 ? 0 : 1, T = A.G.time.t; lv('m_home14', q * (s === 3 && F.key && !F.sat ? .9 : 0)); lv('m_late14', q * (s === 4 && !F.bed && T > (A.late14 || 0) ? .8 : 0)); },
  stage(A, s) { A.quiet = s > 1; A.going14 = false; A.late14 = A.G.time.t + 9; if (A.still14 && A.ctx) A.wet.gain.setTargetAtTime(.8, A.ctx.currentTime, .1); A.still14 = false; if (s === 0 || s === 5) for (const v of A.voices) if (v.group === 'sting') A.kill(v, 1.2); },
  mute: A => { const s = A.G.mission?.stage ?? 0; return s === 2 || s === 5; },
  bind(A, on) {
    const G = A.G, near = (p, o) => ({ ...W, pos: pt(p), occ: false, vary: 0, ref: 4, max: 40, ...o }), hand = (k, o) => A.play(k, { ...W, vary: 0, send: .1, ...o }), sting = (k, d = 0, g = 1) => A.play(k, { ...M, delay: d, gain: g, group: 'sting' }), wall = (k, o) => A.play(k, near(WALL, { ref: 6, send: .08, ...o }));
    // nothing at all: not a tail, not a room
    const nothing = () => { A.still14 = true; if (!A.ctx) return; for (const v of [...A.voices]) A.kill(v, .02); for (const [k] of A.loops) if (k !== 'carrier') A.setLoop(k, 0, .03); A.layer = {}; A.wet.gain.setTargetAtTime(0, A.ctx.currentTime, .03); };
    // the street
    on('hush', () => { const e = G.mission?.m4471; A.play('hush14', near(e?.pos ? { x: e.pos.x, y: 1.6, z: e.pos.z } : { x: G.player.pos.x + 1, y: 1.6, z: G.player.pos.z }, { ref: 6 })); }); on('kick', p => A.play('kick14', p.pos ? near(p.pos, { vary: .03 }) : { ...W })); on('touch:car', () => A.play('car14', near([CAR.x - .9, 1, CAR.z]))); on('tree:tied', () => A.play('tree14', near([SAPLING[0], 1.5, SAPLING[1]])));
    on('cake:give', () => hand('cake_give')); on('cake:take', () => hand('cake_take')); on('cake:down', () => hand('cake_down'));
    // doors
    on('told:door', p => { const k = /glass/.test(p.kind) ? 'glass' : /lift/.test(p.kind) ? 'lift' : 'door'; A.play(`${k}_${p.open ? 'up' : 'down'}`, near(p.pos || [G.player.pos.x, 1.2, G.player.pos.z], { ref: 4.5, vary: .01, send: .16 })); if (p.id === 'key' && p.open) sting('st_door', .7); });
    on('lift:go', () => { A.going14 = true; hand('lgo14', { send: .16 }); }); on('lift:stop', p => { A.going14 = false; hand(p.soft ? 'lsoft14' : 'lstop14', { send: .16, group: 'heavy' }); }); on('lift:bell', p => A.play('lbell14', near(p.pos || [G.player.pos.x, 2.4, G.player.pos.z], { ref: 5, send: .2 })));
    // the wall
    on('call:ring', () => wall('ring14')); on('call:on', () => wall('call_on')); on('call:off', () => { wall('call_off'); sting('st_said', .9); }); on('bar:on', p => wall('bar_on', { take: clamp((p.n || 1) - 1, 0, 2) })); on('bar:off', () => wall('bar_off')); on('bar:clear', () => wall('bar_clear', { delay: .12 }));
    on('plate', () => A.play('plate14', near(TAP, { ref: 3 }))); on('wheel', () => A.play('wheel14', near(CLOCK, { ref: 3 }))); on('light:out', () => hand('light14'));
    // twelve minutes past three
    on('phone:press', () => hand('press14', { send: .03 })); on('air:stop', nothing); on('red', () => { A.play('red14', { bus: 'world', vary: 0, send: 0, flat: true, group: 'title2' }); }); on('cut:black', nothing);
    const CUES = { o_kade: ['st_open', .3], m_thank: ['st_over', .9], v_tree2: ['st_tree', .4], j_many: ['st_many', .3], j_light: ['st_north', .8], b_wait: ['st_wait', .6], p_right: ['st_right', .5] };
    on('mission:radio', p => { const c = CUES[p.line]; if (c) sting(...c); if (p.line === 'h_emi') hand('photo14', { take: 0 }); if (p.line === 'h_clock') hand('photo14', { take: 1, gain: .8 }); });
  },
  story: {
    start(A) { A.titled = false; for (const v of A.voices) if (v.group === 'sting') A.kill(v, 1.2); if (A.still14 && A.ctx) A.wet.gain.setTargetAtTime(.8, A.ctx.currentTime, .1); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'black') A.wake = false; if (n === 'title') { A.titled = true; A.wake = false; A.play('st_title', { ...M, group: 'title' }); } },
    end(A, id) { if (/^closing/.test(id) && !A.titled) A.play('st_title', { ...M, group: 'title' }); },
  },
  finale(A) { if (A.still14) A.wet.gain.setTargetAtTime(0, A.ctx.currentTime, .01); for (const k of BEDS) A.setLoop(k, 0, 1.2); for (const [k] of perfect.spatial) A.setLoop(k, 0, .8); },
};
