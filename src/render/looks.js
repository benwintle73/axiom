// How each place looks: sky and room light, haze, exposure. Colours are linear. Everything here is a uniform, so changing it never compiles anything.
// Zones on both sides of a real doorway are loaded as a pair (A south, B north of the split) and every pixel picks its own side, so nothing changes when the player steps through.
//   sky   light from the open sky, scaled by how much sky a point sees      amb  light that is always there
//   key   the burning end of the city: a wide soft light from the north, scaled by how much of that part of the sky a point sees
//   out   1 = haze takes the sky's colour, 0 = haze takes `room`            fog  density, extra near the floor, falloff, and last the strength of the baked bounce light
//   gloss how well the floor mirrors the room (0 = no mirror pass)          vol  strength of light beams in the air
//   rim, fill   viewmodel: light from ahead and above, light from the shoulder      far  how strongly distant bodies are darkened against the haze
const look = o => ({ sky: [0, 0, 0], amb: [.02, .03, .034], out: 0, gloss: 0, env: 1, fog: [.004, .004, .2, 1], room: [.02, .02, .02], vol: 1, exp: 1.42, rim: [.3, .45, .52], fill: [.4, .52, .58], far: .75, key: [0, 0, 0], ...o });
export const LOOKS = {
  lobby: look({ amb: [.14, .18, .22], fog: [.006, .008, .3, 1.1], room: [.065, .085, .115], vol: 2.6, exp: 1.6, rim: [.5, .55, .6], fill: [.46, .52, .6] }),
  avenue: look({ sky: [.20, .40, .54], amb: [.056, .094, .118], out: 1, fog: [.0062, .005, .12, 1.2], vol: .6, exp: 1.6, rim: [1.1, .62, .36], fill: [.36, .46, .62], key: [2.3, 1.12, .32] }),
  arcade: look({ amb: [.23, .32, .39], gloss: .6, fog: [.004, .004, .3, 1.2], room: [.05, .08, .11], vol: 2.2, exp: 1.75, rim: [.42, .6, .8], fill: [.42, .52, .66] }),
  plaza: look({ sky: [.22, .43, .58], amb: [.054, .092, .117], out: 1, fog: [.0056, .0045, .12, 1.2], vol: .6, exp: 1.6, rim: [.95, .62, .42], fill: [.36, .46, .62], key: [2.0, 1.05, .34] }),
  metro: look({ amb: [.15, .195, .22], gloss: 1, fog: [.0035, .004, .3, 1.1], room: [.055, .065, .08], vol: 1.6, exp: 1.6, rim: [.55, .6, .7], fill: [.46, .52, .6] }),
  // chapter 2: grey daylight in fog
  tunnel: look({ amb: [.10, .13, .15], fog: [.01, .008, .3, 1.1], room: [.10, .13, .15], vol: 1.6, exp: 1.6 }),
  suburb: look({ sky: [1.3, 1.5, 1.65], amb: [.16, .19, .21], out: 1, fog: [.024, .02, .25, 1.1], vol: .5, exp: 1.1, rim: [.8, .85, .9], fill: [.6, .66, .7], key: [.5, .42, .3], far: .5 }),
  roof: look({ sky: [1.3, 1.5, 1.65], amb: [.16, .19, .21], out: 1, fog: [.022, .02, .25, 1.1], vol: .5, exp: 1.1, rim: [.8, .85, .9], fill: [.6, .66, .7], key: [.5, .42, .3], far: .5 }),
  platform: look({ amb: [.12, .17, .205], gloss: .7, fog: [.006, .008, .3, 1.2], room: [.032, .046, .062], vol: 1.8, exp: 1.7, rim: [.4, .5, .6], fill: [.36, .44, .54] }),
};
// The sky of each group. z zenith, h horizon, g glow low towards the fires, r rose above it, dark/lit smoke deck, k sharpness and height of the glow
export const SKIES = {
  suburb: { z: [.36, .42, .48], h: [.46, .51, .55], g: [.62, .56, .46], r: [.5, .5, .48], dark: [.40, .45, .50], lit: [.50, .55, .59], k: [3, 3] },
  roof: { z: [.36, .42, .48], h: [.46, .51, .55], g: [.62, .56, .46], r: [.5, .5, .48], dark: [.40, .45, .50], lit: [.50, .55, .59], k: [3, 3] },
  avenue: { z: [.010, .024, .058], h: [.034, .066, .082], g: [.95, .30, .045], r: [.15, .068, .03], dark: [.012, .015, .024], lit: [.060, .085, .13], k: [3.2, 4.2] },
  plaza: { z: [.011, .026, .062], h: [.036, .070, .088], g: [.88, .28, .045], r: [.14, .066, .034], dark: [.012, .016, .026], lit: [.062, .090, .14], k: [2.8, 3.8] },
};
// a little standing water where a pipe has broken: x, z, radius, amount
export const POOL = { metro: [-5.4, -182.4, 2.1, 1] };
// writes into o without allocating once its arrays exist
export function mixLook(a, b, t, o = {}) { for (const k in a) { const p = a[k], q = b[k]; if (Array.isArray(p)) { const r = o[k] ||= []; for (let i = 0; i < p.length; i++) r[i] = p[i] + (q[i] - p[i]) * t; } else o[k] = p + (q - p) * t; } return o; }
