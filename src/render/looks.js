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
  // chapter 3: the metro with its power off. Dark, but shapes stand out against a cold haze and every surface keeps a little light. Lit: see LIT
  line: look({ amb: [.105, .150, .185], gloss: .35, fog: [.010, .012, .35, 1.3], room: [.018, .029, .040], vol: 2.6, exp: 1.85, rim: [.16, .23, .30], fill: [.17, .22, .27] }), works: look({ amb: [.100, .142, .172], gloss: .25, fog: [.0065, .009, .3, 1.3], room: [.018, .028, .038], vol: 2.2, exp: 1.85, rim: [.16, .22, .28], fill: [.17, .22, .27] }), terminus: look({ amb: [.098, .142, .172], gloss: .55, fog: [.0058, .008, .3, 1.3], room: [.017, .028, .038], vol: 2.2, exp: 1.85, rim: [.16, .22, .28], fill: [.17, .22, .27] }),
  // prologue: a hospital at night in a power cut. Snow light on the ward, green exit signs, the orange of hot metal, a red lamp
  ward: look({ amb: [.13, .165, .22], gloss: .3, fog: [.003, .003, .3, 1.2], room: [.05, .062, .085], vol: 1.4, exp: 1.6 }), corridor: look({ amb: [.09, .125, .125], gloss: .5, fog: [.005, .005, .3, 1.2], room: [.03, .046, .042], vol: 1.8, exp: 1.65 }),
  kitchen: look({ amb: [.15, .115, .09], fog: [.010, .010, .3, 1.2], room: [.07, .044, .026], vol: 2.2, exp: 1.6 }), plant: look({ amb: [.115, .125, .14], fog: [.005, .006, .3, 1.2], room: [.045, .04, .038], vol: 2, exp: 1.65 }),
  platform: look({ amb: [.12, .17, .205], gloss: .7, fog: [.006, .008, .3, 1.2], room: [.032, .046, .062], vol: 1.8, exp: 1.7, rim: [.4, .5, .6], fill: [.36, .44, .54] }),
  // chapter 4: a clear early morning
cutting: look({ sky: [.40, .55, .80], amb: [.030, .034, .040], out: 0, fog: [.002, .002, .3, 1.2], room: [.05, .055, .06], vol: 1, exp: 1.5, fill: [.5, .55, .6] }), valley: look({ sky: [1.30, 1.50, 1.82], amb: [.06, .068, .078], out: 1, fog: [.00125, .0012, .10, 1.2], room: [.3, .4, .5], vol: 1, exp: 1.18, rim: [1.1, 1., .8], fill: [.62, .70, .80] }),
  // chapter 5: a night road in the rain. The train carries its own light; the country beyond it is only a shape until the sky is lit
  ...Object.fromEntries(Object.entries({ flat: {}, stock: { amb: [.085, .088, .095], sky: [.05, .06, .08], out: .6, fog: [.004, .003, .3, 1.35], room: [.05, .042, .034], vol: 1.8, exp: 1.6 }, cars: {}, tank: {}, tail: {} }).map(([k, o]) => [k, look({ sky: [.115, .150, .200], amb: [.030, .037, .048], out: 1, gloss: .5, fog: [.0052, .0030, .16, 1.25], room: [.03, .036, .045], vol: 1.5, exp: 1.72, rim: [.55, .62, .72], fill: [.36, .42, .52], key: [.10, .13, .19], ...o })])),
  // chapter 6: a works at night. Red work light and hot metal in a big dark room; a field at noon that is indoors. hall and cast: after the line has stopped. While it runs: see LIT
  wood: look({ sky: [.13, .17, .25], amb: [.026, .032, .044], out: 1, fog: [.0030, .0022, .10, 1.25], room: [.03, .03, .04], vol: 1.2, exp: 1.85, far: .16, rim: [.62, .34, .24], fill: [.24, .29, .38], key: [.50, .15, .07] }), yard: look({ sky: [.13, .165, .235], amb: [.030, .034, .042], out: 1, fog: [.0042, .0034, .10, 1.25], room: [.04, .032, .030], vol: 1.2, exp: 1.70, far: .28, rim: [.75, .48, .30], fill: [.32, .33, .38], key: [.55, .19, .08] }),
  hall: look({ amb: [.060, .052, .056], gloss: .35, fog: [.0050, .0060, .22, 1.3], room: [.045, .014, .012], vol: 1.7, exp: 1.85, rim: [.62, .16, .12], fill: [.22, .17, .18] }), cast: look({ amb: [.062, .055, .060], gloss: .30, fog: [.0040, .0050, .16, 1.3], room: [.042, .015, .014], vol: 1.6, exp: 1.85, rim: [.62, .18, .14], fill: [.23, .19, .20] }),
  drain: look({ amb: [.088, .112, .128], gloss: .75, fog: [.012, .018, .45, 1.3], room: [.024, .030, .034], vol: 2.4, exp: 1.85, rim: [.20, .24, .28], fill: [.18, .21, .25] }), returns: look({ amb: [.085, .080, .075], gloss: .25, fog: [.005, .006, .3, 1.3], room: [.040, .032, .024], vol: 1.6, exp: 1.6, rim: [.62, .52, .40], fill: [.34, .33, .32] }),
  street: look({ amb: [.24, .25, .26], gloss: .15, fog: [.0015, .001, .3, 1.3], room: [.20, .20, .19], vol: .35, exp: 1.10, rim: [.95, .92, .86], fill: [.62, .62, .62] }), bus: look({ amb: [.070, .066, .066], gloss: .35, fog: [.004, .005, .3, 1.3], room: [.034, .028, .024], vol: 1.4, exp: 1.65, rim: [.72, .52, .34], fill: [.34, .31, .30] }), screens: look({ amb: [.15, .155, .18], sky: [.62, .50, .46], gloss: .2, fog: [.003, .003, .2, 1.3], room: [.11, .090, .085], vol: 1.6, exp: 1.45, rim: [.95, .66, .46], fill: [.46, .48, .54] }),
};
// chapter 3 with the lamps on: gold light, green shade. `sky` is the light a lit room gives to whatever sees it (per probe, so a dark platform next to it stays dark)
export const LIT = {
  hall: look({ amb: [.085, .070, .068], gloss: .4, fog: [.0036, .0045, .18, 1.35], room: [.070, .026, .016], vol: 1.35, exp: 1.55, rim: [.92, .42, .24], fill: [.36, .28, .27] }), cast: look({ amb: [.080, .068, .068], gloss: .35, fog: [.0030, .0038, .14, 1.35], room: [.062, .026, .018], vol: 1.3, exp: 1.55, rim: [.92, .44, .26], fill: [.35, .28, .28] }),
  dawn: look({ amb: [.46, .47, .53], sky: [.62, .56, .54], gloss: .5, fog: [.004, .004, .3, 1.2], room: [.17, .15, .145], vol: 1.5, exp: 1.42, rim: [.80, .60, .42], fill: [.60, .56, .56] }), // seven in the morning, every lamp off
  ward: look({ amb: [.10, .095, .08], sky: [.22, .19, .13], gloss: .4, fog: [.002, .002, .3, 1.25], room: [.045, .038, .026], vol: .5, exp: 1.2, rim: [.72, .60, .42], fill: [.42, .42, .38] }), corridor: look({ amb: [.09, .09, .08], sky: [.20, .18, .13], gloss: .6, fog: [.003, .003, .3, 1.25], room: [.04, .036, .028], vol: .6, exp: 1.25, rim: [.70, .60, .44], fill: [.42, .42, .38] }), plant: look({ amb: [.075, .080, .07], sky: [.17, .14, .09], gloss: .2, fog: [.004, .005, .3, 1.25], room: [.036, .030, .020], vol: .9, exp: 1.3, rim: [.70, .58, .40], fill: [.42, .42, .38] }),
  line: look({ amb: [.085, .115, .125], sky: [.15, .15, .11], gloss: .35, fog: [.008, .010, .35, 1.25], room: [.040, .036, .026], vol: 1.9, exp: 1.45, rim: [.62, .54, .40], fill: [.40, .42, .38] }), works: look({ amb: [.075, .100, .100], sky: [.17, .16, .11], gloss: .25, fog: [.005, .006, .3, 1.25], room: [.036, .031, .020], vol: .9, exp: 1.35, rim: [.70, .58, .40], fill: [.42, .43, .38] }), terminus: look({ amb: [.085, .120, .115], sky: [.20, .23, .19], gloss: .55, fog: [.0038, .004, .3, 1.25], room: [.022, .026, .021], vol: .5, exp: 1.24, rim: [.72, .62, .46], fill: [.42, .45, .40] }),
};
// The sky of each group. z zenith, h horizon, g glow low towards the fires, r rose above it, dark/lit smoke deck, k sharpness and height of the glow
export const SKIES = {
  // chapter 2: z straight up, h fog at eye level away from the sun, g wide glow, r tight glow, dark/lit factors for thick and thin places, k width of the two glows
  suburb: { z: [.40, .47, .52], h: [.335, .40, .405], g: [.46, .325, .155], r: [.42, .29, .13], dark: [.88, .92, .95], lit: [1.10, 1.07, 1.02], k: [5, 40] },
  roof: { z: [.42, .48, .53], h: [.35, .41, .415], g: [.48, .34, .165], r: [.42, .29, .13], dark: [.88, .92, .95], lit: [1.10, 1.07, 1.02], k: [5, 40] },
  avenue: { z: [.010, .024, .058], h: [.034, .066, .082], g: [.95, .30, .045], r: [.15, .068, .03], dark: [.012, .015, .024], lit: [.060, .085, .13], k: [3.2, 4.2] },
  plaza: { z: [.011, .026, .062], h: [.036, .070, .088], g: [.88, .28, .045], r: [.14, .066, .034], dark: [.012, .016, .026], lit: [.062, .090, .14], k: [2.8, 3.8] },
};
SKIES.valley = { z: [.10, .19, .36], h: [.29, .36, .45], g: [.34, .24, .10], r: [.42, .32, .18], dark: [1, 1, 1], lit: [1, 1, 1], k: [5, 14] };
SKIES.wood = SKIES.yard = { z: [.0075, .0125, .026], h: [.020, .023, .036], g: [.34, .075, .022], r: [.10, .030, .018], dark: [.010, .010, .015], lit: [.060, .030, .030], k: [2.6, 3.4] };
SKIES.flat = SKIES.stock = { z: [.014, .020, .032], h: [.040, .052, .070], g: [.10, .085, .070], r: [.05, .045, .045], dark: [.012, .016, .024], lit: [.060, .074, .098], k: [2.2, 3.2] };
export const LOWFOG = -8; // chapter 2, roof: the fog layer lies on the streets eight metres below
// a little standing water where a pipe has broken: x, z, radius, amount
export const POOL = { metro: [-5.4, -182.4, 2.1, 1] };
// writes into o without allocating once its arrays exist
export function mixLook(a, b, t, o = {}) { for (const k in a) { const p = a[k], q = b[k]; if (Array.isArray(p)) { const r = o[k] ||= []; for (let i = 0; i < p.length; i++) r[i] = p[i] + (q[i] - p[i]) * t; } else o[k] = p + (q - p) * t; } return o; }
