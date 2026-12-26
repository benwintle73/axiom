// AXIOM's mind: watches how the player fights and answers with changes the player can beat. Pure logic, no rendering, no clock of its own.
//
//   const mind = new Mind({ onAdapt, onForget });
//   mind.kill({ dist, part, by })   a machine went down
//   mind.update(dt, { fighting, indoors, speed })   every tick
//   mind.level('shield')   0..3, read by the spawner and by each machine's behaviour
//
// Habits are shares of recent behaviour, so killing more machines never punishes: only killing them all the same way does.
export const ANSWERS = {
  range:     { id: 'shield', name: 'SHIELD CARRIERS', counter: 'Flank them, hit the legs, or use an EMP', saw: '% of kills from long range' },
  heads:     { id: 'plate',  name: 'HEAD PLATING', counter: 'The chest core is uncovered', saw: '% of kills to the head' },
  explosive: { id: 'spread', name: 'DISPERSED FORMATION', counter: 'Each one is alone now', saw: '% of kills by explosion' },
  indoors:   { id: 'sweep',  name: 'INTERIOR SWEEP', counter: 'Their lights give them away', saw: '% of the fight indoors' },
  still:     { id: 'flush',  name: 'FLUSHING CHARGES', counter: 'Listen for the beep and move', saw: '% of the fight holding still' },
  close:     { id: 'keep',   name: 'STAND-OFF RANGE', counter: 'Break their line of sight', saw: '% of kills up close' },
  hack:      { id: 'harden', name: 'HARDENED UNITS', counter: 'An EMP strips the hardening', saw: '% of kills by intrusion' },
  legs:      { id: 'greave', name: 'LEG GUARDS', counter: 'The guards make them slow to turn', saw: '% of kills to the legs' },
  reload:    { id: 'rush',   name: 'RELOAD RUSH', counter: 'Reload behind cover, or let them come', saw: '% of reloads in the open' },
  slide:     { id: 'trip',   name: 'LOW FIRE', counter: 'Jump: they are aiming at the floor', saw: '% of kills from a slide' },
  onegun:    { id: 'tune',   name: 'TUNED ARMOR', counter: 'It is tuned to one gun. Use another', saw: '% of kills with one gun' },
  retreat:   { id: 'cutoff', name: 'CUT-OFF TEAM', counter: 'They split up to get behind you. Hit the half in front', saw: '% of the fight falling back' },
};
// ... and the nearest of them says so, in the open, so that you know it was you. Spoken by tools/audio/learned.py
export const HEARD = {
  range: 'Long range shots logged. Bring up the shields.',
  heads: 'Head shots logged. Adding armor.',
  explosive: 'Explosives logged. Spread out.',
  indoors: 'Target stays indoors. Search every room.',
  still: 'Target is holding still. Flush them out.',
  close: 'Target gets close. Keep your distance.',
  hack: 'Intrusion logged. Hardening all units.',
  legs: 'Leg shots logged. Guard your legs.',
  reload: 'Target reloads in the open. Rush the next one.',
  slide: 'Target slides. Aim low.',
  onegun: 'Same weapon every time. Armor adjusted.',
  retreat: 'Target falls back. Get behind them.',
  more: 'Pattern confirmed. Adding more.',
  lost: 'Target has changed. Pattern discarded.',
};
export const TUNE = {
  memory: 14,        // kills it remembers, fading
  timeMemory: 75,    // seconds of fighting it remembers, fading
  minKills: 6,       // never answers before this many
  minTime: 25,       // or before this many seconds of fighting, for habits of place
  on: { range: .55, heads: .5, explosive: .45, indoors: .7, still: .5, close: .6, hack: .4, legs: .5, reload: .6, slide: .4, onegun: .85, retreat: .5 }, // share at which a habit counts
  off: .7,           // forgets when the share falls under on * off
  reloads: 8, minReloads: 4, // reloads it remembers, and how many it needs
  step: .16, stepOf: { onegun: .05 },         // each further step of share is one level more
  maxActive: 2, maxLevel: 3, gap: 20, // seconds between two changes
};
const TIMED = new Set(['indoors', 'still', 'retreat']);
export class Mind {
  constructor({ onAdapt = () => {}, onForget = () => {}, tune = {} } = {}) { this.T = { ...TUNE, ...tune }; this.onAdapt = onAdapt; this.onForget = onForget; this.reset(); }
  reset() { this.kills = 0; this.seen = 0; this.weight = 0; this.fight = 0; this.sum = Object.fromEntries(Object.keys(ANSWERS).map(k => [k, 0])); this.active = new Map(); this.wait = 0; this.side = { l: 0, r: 0 }; this.loads = 0; this.guns = {}; }
  // which way you step when something is aimed at you. n < 0 left; -1 a dodge, small numbers for a strafe. favours(): 'left', 'right' or null
  lean(n) { const s = this.side, f = 1 - Math.min(1, Math.abs(n)) * .03; s.l *= f; s.r *= f; if (n < 0) s.l -= n; else s.r += n; }
  favours() { const { l, r } = this.side; return l + r < 2 ? null : l >= r ? 'left' : 'right'; }
  kill({ dist = 15, part = 'torso', by = 'gun', gun: id = null, sliding = false } = {}) {
    const f = 1 - 1 / this.T.memory; this.kills++; this.weight = this.weight * f + 1; const gun = by === 'gun';
    const hit = { range: gun && dist > 28, heads: gun && part === 'head', explosive: by === 'explosive', close: dist < 8 && by !== 'hack', hack: by === 'hack', legs: gun && part === 'leg', slide: sliding };
    for (const k in hit) this.sum[k] = this.sum[k] * f + (hit[k] ? 1 : 0);
    for (const k in this.guns) this.guns[k] *= f; if (gun && id) this.guns[id] = (this.guns[id] || 0) + 1; this.sum.onegun = Math.max(0, ...Object.values(this.guns));
  }
  // you changed magazines. open: with something looking at you
  reloaded(open) { const f = 1 - 1 / this.T.reloads; this.loads = this.loads * f + 1; this.sum.reload = this.sum.reload * f + (open ? 1 : 0); }
  favourite() { let b = null; for (const k in this.guns) if (!b || this.guns[k] > this.guns[b]) b = k; return b; } // the gun it tunes its armor to
  update(dt, { fighting = false, indoors = false, speed = 0, back = false } = {}) {
    this.wait = Math.max(0, this.wait - dt);
    if (fighting) { const f = Math.exp(-dt / this.T.timeMemory); this.seen += dt; this.fight = this.fight * f + dt; this.sum.indoors = this.sum.indoors * f + (indoors ? dt : 0); this.sum.still = this.sum.still * f + (speed < .6 ? dt : 0); this.sum.retreat = this.sum.retreat * f + (back ? dt : 0); }
    if (this.wait <= 0) this.think();
  }
  share(k) { const w = k === 'reload' ? this.loads : TIMED.has(k) ? this.fight : this.weight; return w > 0 ? this.sum[k] / w : 0; }
  ready(k) { return k === 'reload' ? this.loads >= this.T.minReloads : TIMED.has(k) ? this.seen >= this.T.minTime : this.kills >= this.T.minKills * (k === 'onegun' ? 2 : 1); }
  want(k) { const s = this.share(k) - this.T.on[k]; return this.ready(k) && s >= 0 ? Math.min(this.T.maxLevel, 1 + Math.floor(s / (this.T.stepOf[k] || this.T.step) + 1e-6)) : 0; }
  // one change at a time, so each can be noticed: forget first, then deepen or add the strongest habit
  think() {
    for (const [k, n] of this.active) if (this.share(k) < this.T.on[k] * this.T.off) { n > 1 ? this.active.set(k, n - 1) : this.active.delete(k); this.wait = this.T.gap / 2; this.onForget({ habit: k, level: n - 1, ...ANSWERS[k] }); return; }
    let best = null, bs = 0; for (const k in ANSWERS) { const now = this.active.get(k) || 0, w = this.want(k); if (w <= now || (!now && this.active.size >= this.T.maxActive)) continue; const s = this.share(k) / this.T.on[k]; if (s > bs) { bs = s; best = k; } }
    if (best) { const level = (this.active.get(best) || 0) + 1; this.active.set(best, level); this.wait = this.T.gap; this.onAdapt({ habit: best, level, percent: Math.round(this.share(best) * 100), ...ANSWERS[best] }); }
  }
  level(id) { for (const [k, n] of this.active) if (ANSWERS[k].id === id) return n; return 0; }
  // carried from chapter to chapter
  save() { return JSON.parse(JSON.stringify({ kills: this.kills, seen: this.seen, weight: this.weight, fight: this.fight, sum: this.sum, loads: this.loads, guns: this.guns, active: [...this.active], side: this.side })); }
  load(s) { this.reset(); if (!s) return; for (const k of ['kills', 'seen', 'weight', 'fight', 'loads']) if (Number.isFinite(s[k])) this[k] = s[k]; for (const k of ['l', 'r']) if (Number.isFinite(s.side?.[k])) this.side[k] = s.side[k]; for (const k in s.guns || {}) if (Number.isFinite(s.guns[k])) this.guns[k] = s.guns[k]; for (const k in this.sum) if (Number.isFinite(s.sum?.[k])) this.sum[k] = s.sum[k]; for (const [k, n] of s.active || []) if (ANSWERS[k]) this.active.set(k, n); }
}
