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
  // chapter 2: first light in fog. Here fog = even part, layer on the water, falloff, bounce light; it swallows everything at 35 to 45 m. See dawn.js
  tunnel: look({ amb: [.29, .335, .35], fog: [.006, .010, .3, 1.2], room: [.085, .11, .12], vol: 1.3, exp: 1.65, rim: [.6, .66, .68], fill: [.42, .48, .5] }),
  suburb: look({ sky: [.92, 1.08, 1.12], amb: [.10, .125, .135], out: 1, fog: [.018, .044, .20, 1.2], room: [.10, .095, .085], vol: 1, exp: 1.12, rim: [.95, .92, .85], fill: [.55, .62, .64], key: [1.25, .92, .55], far: .8 }),
  roof: look({ sky: [.95, 1.08, 1.12], amb: [.10, .125, .135], out: 1, fog: [.013, .046, .19, 1.2], room: [.10, .095, .085], vol: 1, exp: 1.12, rim: [.95, .92, .85], fill: [.55, .62, .64], key: [1.35, .98, .58], far: .8 }),
  // chapter 3: the metro. Stand-ins until the render module has made them
  line: look({ amb: [.10, .14, .17], fog: [.008, .008, .3, 1.2], room: [.03, .042, .055], vol: 2, exp: 1.7 }), works: look({ amb: [.13, .16, .18], fog: [.004, .005, .3, 1.2], room: [.05, .05, .05], vol: 1.8, exp: 1.6 }), terminus: look({ amb: [.13, .16, .18], gloss: .6, fog: [.004, .005, .3, 1.2], room: [.045, .05, .055], vol: 1.8, exp: 1.6 }),
  // prologue: a hospital at night in a power cut. Snow light on the ward, green exit signs, the orange of hot metal, a red lamp
  ward: look({ amb: [.13, .165, .22], gloss: .3, fog: [.003, .003, .3, 1.2], room: [.05, .062, .085], vol: 1.4, exp: 1.6 }), corridor: look({ amb: [.09, .125, .125], gloss: .5, fog: [.005, .005, .3, 1.2], room: [.03, .046, .042], vol: 1.8, exp: 1.65 }),
  kitchen: look({ amb: [.15, .115, .09], fog: [.010, .010, .3, 1.2], room: [.07, .044, .026], vol: 2.2, exp: 1.6 }), plant: look({ amb: [.115, .125, .14], fog: [.005, .006, .3, 1.2], room: [.045, .04, .038], vol: 2, exp: 1.65 }),
  platform: look({ amb: [.12, .17, .205], gloss: .7, fog: [.006, .008, .3, 1.2], room: [.032, .046, .062], vol: 1.8, exp: 1.7, rim: [.4, .5, .6], fill: [.36, .44, .54] }),
};
// The sky of each group. z zenith, h horizon, g glow low towards the fires, r rose above it, dark/lit smoke deck, k sharpness and height of the glow
export const SKIES = {
  // chapter 2: z straight up, h fog at eye level away from the sun, g wide glow, r tight glow, dark/lit factors for thick and thin places, k width of the two glows
  suburb: { z: [.40, .47, .52], h: [.335, .40, .405], g: [.46, .325, .155], r: [.42, .29, .13], dark: [.88, .92, .95], lit: [1.10, 1.07, 1.02], k: [5, 40] },
  roof: { z: [.42, .48, .53], h: [.35, .41, .415], g: [.48, .34, .165], r: [.42, .29, .13], dark: [.88, .92, .95], lit: [1.10, 1.07, 1.02], k: [5, 40] },
  avenue: { z: [.010, .024, .058], h: [.034, .066, .082], g: [.95, .30, .045], r: [.15, .068, .03], dark: [.012, .015, .024], lit: [.060, .085, .13], k: [3.2, 4.2] },
  plaza: { z: [.011, .026, .062], h: [.036, .070, .088], g: [.88, .28, .045], r: [.14, .066, .034], dark: [.012, .016, .026], lit: [.062, .090, .14], k: [2.8, 3.8] },
};
export const LOWFOG = -8; // chapter 2, roof: the fog layer lies on the streets eight metres below
// a little standing water where a pipe has broken: x, z, radius, amount
export const POOL = { metro: [-5.4, -182.4, 2.1, 1] };
// writes into o without allocating once its arrays exist
export function mixLook(a, b, t, o = {}) { for (const k in a) { const p = a[k], q = b[k]; if (Array.isArray(p)) { const r = o[k] ||= []; for (let i = 0; i < p.length; i++) r[i] = p[i] + (q[i] - p[i]) * t; } else o[k] = p + (q - p) * t; } return o; }
