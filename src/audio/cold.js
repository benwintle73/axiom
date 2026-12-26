// The soundscape of the prologue: a hospital in a power cut, heard by a child of eight. Nothing here is loud until he makes it so.
// The ward is ten sleepers, a pump and a clock; then the fans you had stopped hearing go, and you hear that you had. The corridor is two notes from the dark that sound friendly. The kitchens roar, the cellar does not answer, and then something does.
// Mum is in bed R4, Grace walks, the Steward is in the ceiling. Sounds: tools/audio/build0.py. Same form as metro.js
import { clamp, lerp, smooth, rnd } from './util.js'; import { suburb } from './suburb.js';
const LAYERS = ['m_ward', 'm_halls', 'm_seen', 'm_oven', 'm_crank', 'm_a1', 'm_a2', 'm_a3'], BEDS = ['b_ward', 'b_snow', 'b_kitchen', 'b_plant', 'b_dawn', 'hum'], V3 = (x, y, z) => ({ x, y, z }), hyp = Math.hypot;
const CLOCK = V3(-1.75, 2.72, 2.15), PUMP = V3(6.4, 1.15, 4.7), TV = V3(3.4, 2.42, 2.45), PHONE = V3(-1.15, .95, 13.1), GEN = V3(0, 1, -90.4), ORDER = V3(-3.4, 1.7, -51.4), DOORS = V3(0, 1.3, 2), BEDS_AT = [19.6, 16.2, 12.8, 9.4, 6].flatMap(z => [V3(-5.7, .8, z), V3(5.7, .8, z)]).slice(0, 9);
const OVENS = [V3(-7, 1, -37.8), V3(7, 1, -44.4), V3(-7, 1, -49.6)], WARM = [V3(7, 1, -55.4), V3(-7, 1, -55.4), V3(7, 1, -38.4)], PLUG = ['steam1', 'steam2', 'steam3'], GLASS = { ward: [[-2.6, 21.8], [2.6, 21.8], [-6.8, 17.9], [-6.8, 14.5], [-6.8, 11.1], [-6.8, 7.7]], corridor: [[-6.8, -15.5], [-6.8, -19.5]] }, IRON = [[-6.7, 11.1], [-6.7, 17.9], [-5.2, 21.7], [5.2, 21.7], [6.8, 3.4]];
const HORNS = [[0, 3.25, 7], [0, 3.25, 15], [0, 2.9, -4], [0, 2.9, -12], [0, 2.9, -17.5], [0, 2.9, -26], [0, 2.9, -33], [-3.5, 3.1, -41], [3.5, 3.1, -47], [-3.5, 3.1, -54], [0, 2.8, -60], [0, 2.8, -78], [-4.4, 3.8, -85], [4.4, 3.8, -91], [-4.4, 3.8, -98]].map(p => V3(...p)); // ceiling loudspeakers, all on one line
const BELL = new Set(['p_steward', 'g_heard', 's_sum']), M = { bus: 'music', vary: 0, send: 0 }, W = { bus: 'world', vary: .02, send: .25 }, O = { ...W, occ: false }, SLOT = 4;
export const cold = {
  bank: 'c0/', air: 40, hear: 60, thin: .85,
  rooms: ['ward', 'corridor', 'hall', 'kitchen', 'plant', 'cab'], start: 'ward', wet: { ward: .8, corridor: 1.15, hall: 1, kitchen: 1, plant: 1.15, cab: .7 },
  loops: [...BEDS.map(k => [k, 'ambience']), ['gen', 'ambience'], ...LAYERS.map(k => [k, 'music'])],
  spatial: [['pumpA', 'pump', 'world'], ['pumpB', 'pumpb', 'world'], ['tv0', 'tv', 'world'], ['gen0', 'gen', 'world'], ...[0, 1, 2, 3].flatMap(i => [['ph' + i, 'pt_hum', 'enemies', true], ['pr' + i, 'pt_roll', 'enemies', true]]), ...[0, 1, 2, 3].map(i => ['ov' + i, 'oven', 'world']), ...[0, 1, 2].map(i => ['sm' + i, 'steam', 'world'])],
  tail: () => 'ward', glass: () => false, call() { }, threat: A => A.come || 0,
  floor(A) { const R = A.room; return R.cab > .5 ? 'metal' : R.kitchen > .5 ? 'tile' : R.plant > .5 ? 'stone' : 'lino'; },
  // slippers: the floor of the room decides, whatever the box under him is called. A child hears his own feet better than anything
  foot(A, p) { A.play('step_' + (p.surface === 'wood' ? 'wood' : this.floor(A)), { bus: 'world', group: 'step', gain: p.crouch ? .36 : p.sprint ? 1.45 : 1, rate: p.sprint ? 1.03 : 1, vary: .05, pan: p.foot ? .1 : -.1, send: .12 + .12 * (A.room.corridor + A.room.plant) }); return true; },
  // ---------------------------------------------------------------- people
  who: (A, id) => A.G.folk?.where?.(id) || (id === 'mum' ? V3(6.2, 1.25, 6) : V3(.2, 1.5, 14)), near: suburb.near,
  voice(A, p, delay) {
    for (const v of A.voices) if (v.group === 'pa') A.kill(v, .05); const e = A.G.camera.position;
    if (p.who === 'KADE') return null; if (p.who === 'YOUNG KADE') return p.line === 'g_run' ? { send: .1, gain: 1.7, delay: delay + .4 } : { send: .07 }; // the man is in your head; the boy is you, so he is in the room but nowhere in it
    if (p.who === 'TELEVISION') { A.said = (A.ctx?.currentTime || 0) + p.dur; return { pos: TV, ref: 5, max: 60, send: .16 }; } if (p.who === 'A VOICE') return { pos: this.near(e, PHONE, 3), ref: 3, max: 60, occ: false, send: .1 };
    if (p.who === 'THE STEWARD') {
      const h = A.G.porters?.held; if (p.line === 'p_take' && h) return { pos: V3(h.pos.x, 1.3, h.pos.z), ref: 3, max: 40, occ: false, hrtf: true, send: .15, delay: delay + .55 }; // these words come out of the one that is holding you
      const [a, b] = HORNS.map(q => [hyp(q.x - e.x, q.y - e.y, q.z - e.z), q]).sort((x, y) => x[0] - y[0]), at = delay + (BELL.has(p.line) ? 1.05 : 0), q = { bus: 'voice', group: 'pa', vary: 0, flat: true, occ: false }; if (at > delay) A.play('st_bell', { ...q, pos: a[1], ref: 5, max: 90, send: .3, delay });
      A.play('v_' + p.line, { ...q, pos: b[1], ref: 6, max: 90, gain: .4, lp: 3800, send: .4, delay: at + (b[0] - a[0]) / 343 }); return { pos: a[1], ref: 5, max: 90, occ: false, send: p.line[0] === 'q' ? .18 : .24, gain: p.line[0] === 'q' ? 1.2 : 1.08, delay: at };
    }
    const q = this.who(A, p.who === 'MUM' ? 'mum' : 'grace'); if (hyp(q.x - e.x, q.z - e.z) < .4) return { send: .1 }; return { pos: this.near(e, q, 5), ref: 3, max: 60, occ: false, hrtf: true, send: .14 };
  },
  // ---------------------------------------------------------------- rooms
  weights(A, x, z, w) {
    let left = 1; const D = A.G.layout.doors; if (Math.abs(x) < 1.9) for (const [id, c] of [['liftTop', -60], ['liftLow', -78]]) { const k = smooth(2.4, 1.7, Math.abs(z - c)) * (1 - .4 * (D[id]?.open ?? 0)); w.cab += k; left -= k; }
    const a = smooth(.9, 2.9, z); w.ward += left * a; left *= 1 - a; const k = smooth(-35, -37, z); if (z < -68) { w.plant += left; return; } w.kitchen += left * k; left *= 1 - k; const h = smooth(-23.2, -21.4, z) * smooth(-11.8, -13.6, z); w.hall += left * h; w.corridor += left * (1 - h);
  },
  beds(A, x, y, z, t, dt) {
    const R = A.room, G = A.G, D = G.layout.doors, v = G.power?.v || {}, m = G.mission, s = m?.stage ?? 0, H = A.hush, dawn = v.dawn > .5, o = (k, a, b) => lerp(a, b, D[k]?.open ?? 1), set = (k, g, f, tau = .35) => { A.setLoop(k, g * H, tau); A.tone(k, f, .2); }, hall = R.corridor + R.hall;
    A.out = 0; A.come = 0; for (const p of G.porters?.list || []) if (p.state === 'come') A.come = Math.max(A.come, .9); else if (p.look > .1) A.come = Math.max(A.come, .4 * p.look); const hush = 1 - .5 * A.come; // when one of them has seen you the building goes quiet: that is you, not the building
    // through a door that is shut you get the floor of the sound; through one that is open, its corner
    set('b_ward', dawn ? 0 : R.ward + hall * o('ward', .06, .42) * Math.exp(-Math.max(0, 2 - z) / 6), R.ward > .5 ? 20000 : o('ward', 300, 3400)); const wind = s === 4 ? .8 : 1; set('b_snow', (dawn ? .10 : wind) * (R.ward + R.hall * .9) + R.corridor * .34 * hush + R.kitchen * .05, R.ward + R.hall > .5 ? 20000 : R.corridor > .5 ? 1100 : 260);
    set('b_kitchen', R.kitchen + R.cab * (z > -68 ? .3 : 0) + hall * o('kit', .10, .5) * Math.exp(-Math.max(0, z + 36) / 5), R.kitchen > .5 ? 20000 : hall > .5 ? o('kit', 260, 2600) : 700); set('b_plant', R.plant + R.cab * (z < -68 ? o('liftLow', .15, .6) : .06), R.plant > .5 ? 20000 : 600); set('b_dawn', dawn ? 1 : 0, 20000, 1.2);
    const lit = z > 2 ? v.ward || 0 : z < -68 ? v.plant || 0 : z > -36 ? v.corridor || 0 : 0; A.lit = lit; set('hum', lit, 20000, .06);
    set('gen', s === 4 && !dawn && (v.ward > .5) ? R.ward * .22 : 0, 190, .3); // four floors down, in the soles of his feet
    // the ward clock: a second is a second, until it asks. Then the hand lifts and is not put down
    if (s === 0 || s === 4) { if (R.ward + hall > .3 && !A.stopped && !dawn && H > .3) { if (!(A.tickT > t - .5)) A.tickT = t + .1; if (A.tickT < t + .12) { const c = { pos: CLOCK, bus: 'ambience', group: 'clock', ref: 3.4, max: 26, vary: .004, send: .22, delay: Math.max(0, A.tickT - t) }; if (A.stopping) { A.stopping = false; A.stopped = true; A.play('ck_stop', { ...c, ref: 6 }); } else { A.tick = !A.tick; A.play(A.tick ? 'ck_a' : 'ck_b', c); } A.tickT += 1; } } }
  },
  machines(A) { // slow poll: what stands still
    const G = A.G, v = G.power?.v || {}, m = G.mission, s = m?.stage ?? 0, t = A.ctx.currentTime, H = A.hush, e = G.camera.position, mains = v.ward > .5 || v.dawn > .5, D = G.layout.doors, ward = e.z > -8;
    A.emit('pumpA', ward && mains ? PUMP : null, 2.4, 22, H * (s === 4 ? .8 : 1)); A.emit('pumpB', ward && !mains ? PUMP : null, 2.6, 24, H); A.emit('tv0', s === 0 && v.ward > .5 && !(t < (A.said || 0)) ? TV : null, 2.6, 26, H);
    const hot = s === 2 || s === 1 && e.z < -28; OVENS.forEach((p, i) => A.emit('ov' + i, hot && !((D[PLUG[i]]?.open ?? 0) > .5) ? p : null, 2.6, 20, H)); let n = null, d = 1e9; if (s === 2) for (const p of WARM) { const q = hyp(p.x - e.x, p.z - e.z); if (q < d) { d = q; n = p; } } A.emit('ov3', n, 2.2, 13, .6 * H); PLUG.forEach((k, i) => { const q = D[k]; A.emit('sm' + i, hot && q && (q.open ?? 0) < .5 ? A.steam ? A.steam[i] : (A.steam = PLUG.map(u => V3(D[u].x, 1.2, D[u].z)))[i] : null, 2.4, 17, H, true); });
    A.emit('gen0', s === 3 && v.plant > .5 && t > (A.runs || 0) ? GEN : null, 7, 70, H);
  },
  // ---------------------------------------------------------------- the porters: each keeps its own hum and its own wheels
  bodies(A, dt) {
    const G = A.G, L = G.porters?.list || [], S = A.slots ||= Array(SLOT).fill(null), t = A.ctx.currentTime; for (let i = 0; i < SLOT; i++) if (S[i] && !L.includes(S[i])) S[i] = null; for (const p of L) if (!S.includes(p)) { const i = S.indexOf(null); if (i >= 0) S[i] = p; }
    S.forEach((p, i) => {
      const h = A.loops.get('ph' + i), r = A.loops.get('pr' + i); if (!h || !r) return; if (!p) { A.setLoop('ph' + i, 0, .3); A.setLoop('pr' + i, 0, .2); return; } const q = p.ear ||= V3(0, .5, 0), u = (p.speed || 0) / 1.15, rush = p.state === 'come'; q.x = p.pos.x; q.z = p.pos.z;
      A.emit('ph' + i, q, 3.2, 32, (rush ? 1.35 : .8) * A.hush); A.emit('pr' + i, q, 3, 30, Math.min(1.5, .12 * (u > .02) + .88 * u) * (u > .02 ? 1 : 0) * A.hush); h.src.playbackRate.setTargetAtTime(.94 + .10 * u + (rush ? .12 : 0), t, .18); r.src.playbackRate.setTargetAtTime(clamp(.55 + .45 * u, .5, 1.6), t, .15);
      const up = p.look > .14; if (up && !p.felt && !rush && !p.rush) A.play('pt_wait', { ...this.of(p), vary: .004 }); p.felt = up; // one held note: it thinks it has seen something. You have half a second
      if (p.state === 'round' && !p.rush && !(p.look > .05) && t > (p.pingT ??= t + rnd(2, 5))) { p.pingT = t + rnd(5.5, 9); A.play('pt_ping', { ...this.of(p), vary: .003 }); }
    });
  },
  of: p => ({ pos: V3(p.pos.x, 1.2, p.pos.z), bus: 'enemies', group: 'porter', key: p, ref: 4.5, max: 42, hrtf: true, send: .3 }),
  // ---------------------------------------------------------------- small life
  life(A, dt) {
    const G = A.G, R = A.room, s = G.mission?.stage ?? 0, v = G.power?.v || {}, dawn = v.dawn > .5, on = A.hush > .5, bed = i => BEDS_AT[(i ?? Math.random() * 8 | 0) % 8], amb = { bus: 'ambience', vary: .05, send: .22 }; if (!on) return; const ward = R.ward > .5, hall = R.corridor + R.hall > .5, busy = s === 4 && (A.asking || 0) > 0;
    if (ward && !busy && A.every('turn', dt, 13, 26)) A.play('turnover', { ...amb, pos: bed(), group: 'sleep', ref: 3, max: 24 }); if (ward && !busy && !dawn && A.every('mutter', dt, 24, 50)) A.play('mutter', { ...amb, pos: bed(), group: 'sleep', ref: 3, max: 22 }); if (ward && !busy && A.every('cough', dt, 30, 60)) A.play('cough', { ...amb, pos: bed(), group: 'sleep', ref: 3, max: 24, rate: rnd(.92, 1.1) });
    if ((ward || hall) && A.every('iron', dt, 9, 21)) { const p = IRON[Math.random() * 5 | 0]; A.play('radiator', { ...amb, pos: ward ? V3(p[0], .5, p[1]) : V3(rnd() > .5 ? 2 : -2, .5, G.player.pos.z + rnd(-9, 9)), ref: 3, max: 26, vary: .09 }); }
    if ((ward || hall) && !dawn && A.every('gust', dt, busy ? 9 : 14, 27)) { const L = GLASS[ward ? 'ward' : 'corridor'], p = L[Math.random() * L.length | 0]; A.play('gust', { ...amb, pos: V3(p[0], 1.9, p[1]), group: 'gust', ref: 6, max: 40, occ: false }); }
    if (ward && !(v.ward > .5) && !dawn && A.every('beep', dt, 11, 11.01)) A.play('pump_beep', { ...amb, pos: PUMP, ref: 3, max: 26, vary: 0 }); if (ward && dawn && A.every('bird', dt, 3, 8)) { const p = GLASS.ward[Math.random() * 6 | 0]; A.play('birds', { ...amb, pos: V3(p[0] * 1.6, 3, p[1] * 1.1), ref: 6, max: 60, occ: false, lp: 5200 }); }
    if (R.kitchen > .5) { if (A.every('drip', dt, 1.6, 5)) A.play('drip', { ...amb, pos: A.around(2, 7, .9), ref: 2.4, max: 20, occ: false }); if (A.every('order', dt, 7, 15)) A.play('order', { ...amb, pos: ORDER, ref: 3.4, max: 24 }); if (A.every('spit', dt, 2.5, 6)) { const i = PLUG.findIndex(k => (G.layout.doors[k].open ?? 0) < .5); if (i >= 0) A.play('spit', { ...amb, pos: A.steam?.[i] || ORDER, ref: 3, max: 18, occ: false }); } } if (R.plant > .5 && !(v.plant > .5)) { if (A.every('drip', dt, 1.4, 4.4)) A.play('drip', { ...amb, pos: A.around(3, 9, .6), ref: 3, max: 26, occ: false, rate: rnd(.7, .95), send: .5 }); if (A.every('iron', dt, 6, 15)) A.play('radiator', { ...amb, pos: V3(rnd() > .5 ? 5.4 : -5.4, 1.4, -96), ref: 5, max: 30, rate: rnd(.55, .75), send: .5 }); }
  },
  // ---------------------------------------------------------------- score. Mostly it is not there
  score(A, h, lv, m) {
    const s = m?.stage ?? 0, st = m?.step || 0, cin = A.story || A.done || A.dead || !(A.hush > .4) || (m?.takeT || 0) > 0, k = {}, R = A.room; if (!cin) {
      if (s === 0) { k.m_ward = st === 0 ? .7 : st >= 4 ? .75 : 0; if (st === 3) { k.m_halls = A.come > .5 ? .25 : .85; k.m_seen = A.come > .5 ? 1 : 0; } } if (s === 1) { k.m_halls = A.come > .5 ? .25 : .85; k.m_seen = A.come > .5 ? 1 : 0; }
      if (s === 2) k.m_oven = [.9, .75, .6, .3][m.out || 0]; if (s === 3) { const run = A.G.power?.v.plant > .5; if (!run) { k.m_halls = st < 2 ? A.come > .5 ? .2 : .7 : 0; k.m_crank = st < 2 ? 0 : [.45, .75, 1][st - 2] ?? 0; k.m_seen = st < 2 && A.come > .5 ? 1 : 0; } }
      if (s === 4) { const n = A.asking || 0; k.m_ward = n || A.over ? 0 : .6; if (n > 0 && !A.over && !A.dipped) { k.m_a1 = 1; k.m_a2 = n > 1 ? .55 + .15 * (n - 1) : 0; k.m_a3 = n > 3 ? .55 + .4 * (n - 4) : 0; } }
    } for (const q of LAYERS) lv(q, k[q] || 0, q === 'm_seen' ? 0 : q === 'm_crank' || q[2] === 'a' ? 1.28 : 2.56);
  },
  hold(A, tau = .06, not = '') { const t = A.ctx?.currentTime || 0; for (const k of LAYERS) if (k !== not && A.layer[k]) { A.layer[k] = 0; A.setLoop(k, 0, tau, t); } },
  drop(A, tau, ...g) { for (const v of A.voices) if (g.includes(v.group)) A.kill(v, tau); },
  lamps(A, id, from, late, all, o = {}) { const L = (A.G.layout.lights || []).filter(l => l.pw === id && l.type === 'opal').map(l => [hyp(l.p[0] - from.x, l.p[2] - from.z), V3(...l.p)]).sort((a, b) => a[0] - b[0]), n = L.length; for (let i = 0; i < Math.min(3, n); i++) A.play('relay', { ...O, pos: L[Math.min(n - 1, i * 2)][1], group: 'relay', ref: 4, max: 60, vary: .05, delay: late * .4 + i * .12, ...o }); L.forEach(([, p], i) => A.play('lamp_on', { ...O, pos: p, group: 'lamp', ref: 4, max: 60, vary: .06, delay: late + all * (i / n) ** .9, ...o })); },
  stage(A, s) { A.asking = 0; A.over = A.dipped = A.stopping = false; A.stopped = false; A.said = 0; if (s !== 3) this.drop(A, .35, 'gen'); },
  bind(A, on) {
    const now = () => A.ctx?.currentTime || 0, at = (p, y) => { const q = A.at(p); return V3(q.x, y, q.z); };
    on('mission:stage', () => { A.staged = now(); }); on('cold:nurse', p => p.pos && A.play('nurse', { bus: 'world', pos: V3(p.pos.x, .1, p.pos.z), group: 'nurse', ref: 2.8, max: 22, vary: .05, pan: 0, send: .16 }));
    on('cold:dark', () => { this.hold(A, .05); A.play('dark', { ...M, bus: 'world', group: 'dark' }); A.play('batt_on', { ...O, pos: PUMP, ref: 3.4, max: 30, delay: 1.5, vary: 0 }); A.play('st_dark', { ...M, delay: .9 }); A.timers.beep = 7; A.timers.turn = 4; A.timers.mutter = 2.6; });
    const click = k => { if (now() - (A.staged ?? -9) > .1) A.play(k, { bus: 'world', group: 'torch', vary: .02, send: .05 }); }; on('torch:on', () => click('torch_on')); on('torch:off', () => click('torch_off')); on('mission:pickup', p => { if (p.id !== 'torch') return; this.drop(A, .005, 'torch'); A.play('torch_get', { bus: 'world', vary: 0, send: .08 }); }); on('cold:scarf', () => A.play('scarf', { bus: 'world', vary: 0, send: .06, delay: .5 }));
    // doors and the lift
    on('door:open', p => { const id = p.id || ''; if (id === 'ward' || id === 'kit') A.play('leaf_open', { ...O, pos: A.at(p.pos), ref: 4, max: 50 }); if (id === 'liftTop') A.play('slide_open', { ...O, pos: A.at(p.pos), ref: 6, max: 50 }); }); on('ride:start', () => { A.cabV = A.play('slide_shut', { ...W, vary: 0 }); }); on('ride:move', () => A.play('lift_run', { ...W, group: 'lift', vary: 0, rate: 1.05, send: .2 })); on('ride:stop', () => A.play('slide_open', { ...W, vary: 0 }));
    // the porters
    on('porter:see', ({ porter: p }) => { if (!p) return; this.drop(A, .04, 'porter'); A.play('pt_see', { ...this.of(p), group: 'porter2', ref: 7, max: 60, vary: 0, occ: false, gain: p.rush ? .5 : 1 }); A.play('pt_come', { ...this.of(p), group: 'porter2', ref: 5, delay: .32, gain: p.rush ? .6 : 1 }); }); on('porter:lose', ({ porter: p }) => p && A.play('pt_lose', { ...this.of(p), vary: 0 })); on('porter:turn', ({ porter: p }) => p && A.play('pt_turn', { ...this.of(p), group: 'ptturn', ref: 3, max: 26, gain: .8 }));
    on('porter:take', ({ porter: p }) => { this.hold(A, .12); this.drop(A, .05, 'porter', 'porter2'); A.play('pt_hug', { ...O, pos: p ? V3(p.pos.x, .9, p.pos.z) : undefined, ref: 4, max: 30, vary: 0, hrtf: true, send: .14 }); A.play('st_taken', { ...M, delay: .25 }); });
    // the kitchens and the cellar
    on('cold:plug', p => A.play('plug', { ...O, pos: at(p.p, 1), ref: 4, max: 60, vary: .03, gain: .85 + .08 * (p.n || 1) })); on('cold:fuel', p => A.play('fuel', { ...O, pos: at(p.p, .9), ref: 4, max: 40, vary: 0 })); on('cold:prime', p => A.play('prime', { ...O, pos: at(p.p, 1), ref: 4, max: 40, vary: 0 }));
    on('cold:crank', p => A.play('crank' + ((p.n || 1) - 1), { ...O, pos: at(p.p, .9), group: 'crank', ref: 5, max: 60, vary: 0, from: p.n === 3 ? 1.3 : 0 })); on('cold:generator', () => { this.hold(A, .15); A.play('gen_start', { ...O, pos: GEN, group: 'gen', ref: 8, max: 90, vary: 0, gain: .65, delay: .35 }); A.play('clunk', { ...O, pos: V3(-6, 1.6, -101), ref: 12, max: 90, vary: 0, gain: .8, delay: .5 }); A.play('st_alive', { ...M, delay: .45 }); this.lamps(A, 'plant', GEN, .55, 1.3); A.runs = now() + 4.7; });
    // the asking
    on('cold:back', () => this.lamps(A, 'corridor', DOORS, .5, 2.6, { lp: 2400, gain: .6 })); on('cold:ask', p => { const n = p.n || 0; A.asking = n + 1; A.dipped = false; if (n === 0 && !A.stopped) A.stopping = true; A.play('ask' + Math.min(4, n), { ...M, group: 'ask' }); });
    on('cold:window', p => { this.winV = A.play('window', { ...M, group: 'window', rate: clamp(1.6 / (p.w || 1), .6, 3.2) }); }); on('cold:wait', p => { const n = Math.min(4, p.n || 0); this.drop(A, .025, 'window', 'ask'); A.play('held' + n, { ...M, group: 'held' }); if (n < 4) return; A.over = true; this.hold(A, .35); A.play('arrive', { bus: 'world', pos: DOORS, ref: 9, max: 60, vary: 0, occ: false, send: .4, group: 'arrive', delay: 3.4 }); });
    on('cold:miss', () => { this.drop(A, .03, 'window', 'ask'); A.dipped = true; this.hold(A, .06); A.play('pw_dip', { ...W, vary: 0 }); A.play('st_miss', M); }); on('power:on', p => { if (p.id === 'ward' && !p.quiet && A.dipped) this.lamps(A, 'ward', DOORS, .1, .7); });
  },
  story: {
    start(A, id) { A.began = A.G.time.t; cold.hold(A, .3); cold.drop(A, .25, 'held', 'arrive', 'dark'); if (/^opening/.test(id)) A.play('open0', { ...M, group: 'story', late: true }); if (/^closing/.test(id)) A.play('after0', { ...M, group: 'story', late: true }); }, blackout() { },
    shot(A, n) { if (n === 'live') A.wake = true; if (n === 'black') A.wake = false; },
    end(A, id) { const c = /^closing/.test(id), cut = A.G.time.t - (A.began || 0) < 36.5; if (c && !cut) return; for (const v of A.voices) if (v.group === 'story') A.kill(v, .3); if (c) A.play('after0', { ...M, group: 'title', from: 36.95 }); }, // skipped: the title still gets its four notes
  },
  finale(A) { for (const k of [...BEDS, 'gen']) A.setLoop(k, 0, 1.2); for (const k of ['pumpA', 'pumpB', 'tv0', 'gen0']) A.setLoop(k, 0, .8); },
};
