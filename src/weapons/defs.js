// Tuning for both guns. Angles in radians, metres, seconds. View space: x right, y up, -z forward.
const D = Math.PI / 180;
// Climb pattern per shot: [pitch, yaw] in degrees. Up first, then a slow right hook, then left: learnable.
const CLIMB = [[.62, 0], [.56, .05], [.52, .10], [.47, .16], [.42, .20], [.38, .22], [.35, .20], [.32, .12], [.30, 0], [.29, -.12], [.28, -.22], [.27, -.28], [.27, -.28], [.26, -.22], [.26, -.10], [.25, .04], [.25, .16], [.25, .24], [.25, .26], [.25, .20]].map(a => a.map(v => v * D));
export const DEFS = [
  {
    id: 'carbine', key: 'vk', name: 'VK-7 VANTAGE', magSize: 30, reserveMax: 180, auto: true, period: 60 / 720, damage: 27, headMult: 2, limbMult: .8, falloff: [32, 75, .62], force: 1, pellets: 1, range: 150,
    spread: { hip: .0062, ads: .00035, bloomHip: .0030, bloomAds: .00055, maxHip: .026, maxAds: .0045, move: .010, air: .022, recover: 7.5 }, climb: CLIMB,
    adsTime: .2, adsFov: .80, eye: .285, viewFov: 45, hip: { p: [.110, -.138, -.262], r: [.012, .052, -.012] },
    kick: { pos: [.10, .16, 1.55], rot: [2.1, .75, 1.7], ads: .36, heave: [.02, .055, .10], punch: [.17, .10, .22] }, flash: { color: '#ffb469', intensity: 8, dur: .05 }, bolt: .046,
  },
  {
    id: 'shotgun', key: 'bk', name: 'BREAKER 12', magSize: 6, reserveMax: 36, auto: false, period: 60 / 75, damage: 17, headMult: 1.6, limbMult: .85, falloff: [8.5, 24, .28], force: 1.6, pellets: 9, cone: .034, coneAds: .026, range: 60,
    spread: { hip: .034, ads: .026, bloomHip: .012, bloomAds: .004, maxHip: .05, maxAds: .032, move: .006, air: .015, recover: 4.5 }, climb: [[3.1 * D, .35 * D], [3.1 * D, -.4 * D]],
    adsTime: .22, adsFov: .95, eye: .255, viewFov: 46, hip: { p: [.106, -.118, -.285], r: [.012, .050, -.012] },
    kick: { pos: [.25, .75, 4.3], rot: [7.6, 1.7, 3.6], ads: .5, heave: [-.16, .34, .85], punch: [.85, .28, .75] }, flash: { color: '#ffa552', intensity: 24, dur: .08 }, bolt: .078,
  },
];
export const PUMP = { start: .13, back: .27, fwd: .31, end: .47, travel: .092 };
// ---- carbine reloads. gun: [t, x,y,z, rx,ry,rz]; mag: offset in gun space; hand: [t, anchor, finger openness on the way]
const HOME = [0, 0, 0, 0, 0, 0];
const TRAVEL = { bolt: .056, handle: .060, hand: .062 };
const RELOAD = {
  tac: {
    dur: 2.0, fireFrom: 1.52, adsFrom: 1.5, commit: 1.22,
    gun: [[0, ...HOME], [.30, .010, .078, -.085, .26, .30, -.70], [.44, .010, .084, -.090, .28, .32, -.76], [.56, .006, .060, -.092, .22, .33, -.72, 'o'], [.95, .012, .088, -.088, .32, .36, -.80], [1.20, .012, .084, -.090, .30, .36, -.79], [1.27, .012, .106, -.094, .35, .35, -.75, 'o'], [1.40, .012, .088, -.088, .29, .34, -.72], [1.52, .010, .080, -.080, .27, .30, -.64], [1.95, ...HOME]],
    mag: [[0, ...HOME], [.44, ...HOME], [.60, -.006, -.170, .012, -.10, 0, 0, 'i'], [.84, -.150, -.420, .160, -.5, .2, .3, 'o'], [.90, -.150, -.420, .160, -.5, .2, .3], [1.10, -.010, -.135, .020, -.17, 0, .05, 'o'], [1.15, 0, -.095, .004, -.03, 0, 0], [1.22, ...HOME, 'i']],
    hand: [[0, 'fore'], [.05, 'fore'], [.36, 'mag', .8], [1.26, 'mag'], [1.37, 'slapLow', .9], [1.44, 'slap', .1, 'i'], [1.50, 'slapLow', 0, 'o'], [1.84, 'fore', .8]],
    ev: [[.46, 'magout'], [1.22, 'magin'], [1.44, 'slap']],
  },
  empty: {
    dur: 2.6, fireFrom: 1.98, adsFrom: 1.96, commit: 1.86,
    gun: [[0, ...HOME], [.15, .012, .030, -.010, .12, .10, -.05], [.27, .000, .080, -.075, .12, .32, -.92, 'o'], [.60, .010, .088, -.088, .30, .36, -.80], [.92, .012, .084, -.090, .30, .36, -.79], [.99, .012, .108, -.094, .36, .35, -.75, 'o'], [1.10, .012, .088, -.088, .29, .34, -.72], [1.38, .000, .040, -.030, .06, .20, -.14], [1.50, -.002, .040, -.030, .05, .20, -.12], [1.68, .002, .036, .008, .10, .16, -.16, 'i'], [1.80, -.004, .036, -.038, .03, .19, -.10, 'o'], [2.05, -.004, .016, -.010, .03, .09, -.06], [2.5, ...HOME]],
    mag: [[0, ...HOME], [.55, -.150, -.420, .160, -.5, .2, .3], [.82, -.010, -.135, .020, -.17, 0, .05, 'o'], [.87, 0, -.095, .004, -.03, 0, 0], [.94, ...HOME, 'i']],
    hand: [[0, 'fore'], [.10, 'fore'], [.46, 'mag', .5], [.97, 'mag'], [1.06, 'slapLow', .9], [1.13, 'slap', .1, 'i'], [1.19, 'slapLow', 0, 'o'], [1.46, 'rack', .9], [1.77, 'rack'], [2.24, 'fore', .8]],
    ev: [[.22, 'magdrop'], [.94, 'magin'], [1.13, 'slap'], [1.68, 'bolt'], [1.76, 'boltfwd']],
  },
};
const RACK = [1.50, 1.68, 1.76, 1.80]; // handle: start, full back, release, home
// per gun: reload tracks, rack times, part travel, when the empty magazine is out of the gun, palm anchors for the slap (under the magazine)
export const KIT = {
  carbine: { reload: RELOAD, rack: RACK, travel: TRAVEL, away: [.22, .50], palm: [-.005, -.263, -.052] },
};
// first time in the hands: raised, turned to the light, then settled. Any trigger, aim or reload cuts it short
export const SHOW = { dur: 1.5, gun: [[0, ...HOME], [.30, -.075, .075, -.020, .22, .62, .42, 'o'], [.70, -.082, .082, -.024, .18, .70, .50], [.96, -.030, .050, -.012, .24, .00, -.40], [1.14, -.026, .046, -.014, .23, -.06, -.43], [1.5, ...HOME]] };
// pulse grenade, left hand, camera space: [t, x,y,z, rx,ry,rz]. It leaves the fingers at `release`; until then the thrown body is only drawn in the hand
// A blow up close. gun: the whole gun in view space; hand: the left hand in view space (as THROW), only where it leaves the gun
export const BLOWS = {
  jab: { dur: .44, gun: [[0, ...HOME], [.075, .045, -.015, .085, .10, -.42, -.22, 'o'], [.13, -.105, .035, -.215, .06, .62, .52, 'i'], [.20, -.115, .028, -.175, .05, .66, .55, 'o'], [.44, ...HOME]] },
  core: { dur: .72, gun: [[0, ...HOME], [.12, .060, -.070, .070, .16, -.30, -.30, 'o'], [.17, .075, -.080, .050, .20, -.36, -.34], [.31, .072, -.076, .055, .18, -.35, -.33], [.39, .090, -.100, .090, .30, -.42, -.40, 'o'], [.55, .070, -.080, .070, .20, -.32, -.30], [.72, ...HOME]],
    hand: [[0, -.10, -.20, -.30, .2, .1, .3], [.09, -.24, -.10, -.22, .9, .15, .5, 'o'], [.16, -.015, -.045, -.60, 1.35, .05, .10, 'i'], [.22, -.010, -.050, -.61, 1.35, .10, .30], [.31, -.018, -.046, -.60, 1.35, .02, -.05], [.41, -.055, -.030, -.35, 1.0, .10, 1.80, 'o'], [.53, -.068, -.045, -.35, 1.0, .12, 1.95], [.65, -.22, -.32, -.28, .5, .1, 1.0, 'i'], [.72, -.12, -.30, -.30, .2, .1, .3]] },
  slam: { dur: .60, gun: [[0, ...HOME], [.12, .005, .130, .115, .95, .16, .30, 'o'], [.20, -.075, .010, -.250, -.62, .24, .20, 'i'], [.27, -.078, -.010, -.225, -.70, .22, .18, 'o'], [.36, -.050, -.030, -.10, -.35, .12, .10], [.60, ...HOME]] },
  shot: { dur: .58, gun: [[0, ...HOME], [.08, .020, -.030, .10, .05, .10, .14, 'o'], [.13, .015, -.030, .09, .04, .10, .14], [.27, -.070, .012, -.060, -.02, .05, .06, 'i'], [.40, -.060, .010, -.03, .02, .05, .05, 'o'], [.58, ...HOME]],
    hand: [[0, -.10, -.20, -.30, .2, .1, .3], [.07, -.18, -.10, -.24, 1.2, .2, .3, 'o'], [.13, -.050, -.060, -.58, 1.45, .10, .15, 'i'], [.19, -.045, -.058, -.60, 1.45, .10, .15, 'o'], [.32, -.16, -.16, -.34, .8, .15, .3], [.44, -.13, -.28, -.32, .3, .1, .3], [.58, -.12, -.30, -.30, .2, .1, .3]] },
};
export const THROW = { release: .15, dur: .62, hand: [[0, -.23, -.30, -.24, 1.0, .1, .5], [.075, -.185, -.115, -.27, 1.55, .25, .30, 'o'], [.15, -.075, -.045, -.47, .55, .10, .10, 'i'], [.27, .010, -.170, -.50, -.65, -.05, -.35, 'o'], [.42, -.06, -.34, -.34, -.5, 0, -.3], [.62, -.10, -.36, -.30, -.3, 0, -.3]] };
// ---- shotgun: intro, repeated shell, outro (plus a pump when the chamber was empty)
export const SHELLS = {
  intro: .34, each: .50, push: .36, outro: .36,
  gun: [[0, ...HOME], [.34, .020, .080, -.080, .26, .34, -.98]], sway: [[0, 0, 0, 0, 0, 0, 0], [.30, 0, -.004, 0, -.01, 0, .02], [.36, 0, .012, .006, .035, 0, .02, 'o'], [.50, 0, 0, 0, 0, 0, 0]],
};
