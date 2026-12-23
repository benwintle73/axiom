// How each place looks: sky and room light, haze, exposure. Colours are linear. Everything here is a uniform, so changing it never compiles anything.
// Zones on both sides of a real doorway are loaded as a pair (A south, B north of the split) and every pixel picks its own side, so nothing changes when the player steps through.
//   sky   light from the open sky, scaled by how much sky a point sees      amb  light that is always there
//   sw    colour of the switchable bounce light stored in the probes (engine lamps, sun on the bridge)
//   out   1 = haze takes the sky's colour, 0 = haze takes `room`            fog  density, extra near the floor, falloff, and last the strength of the baked bounce light (1; less when its lamps give way to the sun)
//   wet   standing film of water on the floor where it does not rain       vol  strength of light beams in the air
//   rim, fill   viewmodel: light from ahead and above, light from the shoulder      far  how strongly distant bodies are darkened against the haze
const look = o => ({ sky: [0, 0, 0], amb: [.02, .03, .034], sw: [0, 0, 0], out: 0, wet: 0, env: 1, fog: [.004, .004, .2, 1], room: [.02, .02, .02], vol: 1, exp: 1.42, rim: [.3, .45, .52], fill: [.4, .52, .58], far: 1, key: [0, 0, 0], ...o });
export const LOOKS = {
  lobby: look({ amb: [.14, .15, .19], fog: [.004, .006, .3, 1], room: [.10, .085, .085], exp: 1.8, rim: [.6, .5, .45], fill: [.5, .5, .55] }),
  avenue: look({ sky: [.62, .50, .62], amb: [.085, .075, .11], out: 1, fog: [.0045, .005, .16, 1], vol: .8, exp: 1.7, rim: [1.1, .62, .4], fill: [.42, .46, .6], key: [2.6, .9, .4] }),
  arcade: look({ amb: [.10, .125, .17], fog: [.003, .003, .3, 1], room: [.055, .075, .11], exp: 1.95, rim: [.45, .6, .8], fill: [.42, .5, .62] }),
  plaza: look({ sky: [.60, .52, .68], amb: [.09, .085, .125], out: 1, fog: [.0040, .0045, .16, 1], vol: .8, exp: 1.7, rim: [.95, .62, .5], fill: [.42, .46, .6], key: [2.2, .9, .5] }),
  metro: look({ amb: [.17, .19, .22], fog: [.003, .003, .3, 1], room: [.085, .09, .105], exp: 1.8, rim: [.6, .62, .7], fill: [.5, .55, .6] }),
  platform: look({ amb: [.09, .11, .14], fog: [.006, .008, .3, 1], room: [.035, .045, .06], exp: 1.8, rim: [.45, .52, .6], fill: [.4, .46, .54] }),
};
// The sky of each group. z zenith, h horizon, g glow low towards the bright side, r rose above it, dark/lit clouds, k sharpness and height of the glow, city 1 = skyline
export const SKIES = {
  avenue: { z: [.030, .034, .060], h: [.20, .11, .10], g: [1.5, .42, .10], r: [.34, .10, .07], dark: [.020, .020, .034], lit: [.30, .15, .12], k: [2.2, 5], city: 1, sun: 0 },
  plaza: { z: [.030, .036, .066], h: [.19, .115, .115], g: [1.3, .40, .12], r: [.30, .10, .08], dark: [.020, .021, .036], lit: [.27, .15, .13], k: [2.2, 5], city: 1, sun: 0 },
};
// writes into o without allocating once its arrays exist
export function mixLook(a, b, t, o = {}) { for (const k in a) { const p = a[k], q = b[k]; if (Array.isArray(p)) { const r = o[k] ||= []; for (let i = 0; i < p.length; i++) r[i] = p[i] + (q[i] - p[i]) * t; } else o[k] = p + (q - p) * t; } return o; }
