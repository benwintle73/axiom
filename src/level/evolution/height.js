// The floor of chapter 9, place by place. Every room where anything fights is at height 0; what goes down goes down between them. North is -z.
// x < 80: the ridge (z > 58), the way in, 2038 and the corridor, the warm tunnel. x > 80: the week, the shaft with its four decks, no names, the library, and the rooms up the stair.
import { fbm, sm } from '../garden/height.js';
export const WAY = { z0: 26, z1: 46, y: 4 }, STAIR = { z0: 136, z1: 144, y: 4 }, UP = { z0: -68, z1: -60, y: 4 }, PLATE = 1.2;
export const SHAFT = { x: 120, z: 60, hole: 5, decks: [[100, 120, 60, 80, 9], [120, 140, 60, 80, 6], [120, 140, 40, 60, 3], [100, 120, 40, 60, 0]] }; // x0 x1 z0 z1 y, in the order they are walked
export const WATER = { level: .62, outfall: [58, 66] };
const mix = (a, b, t) => a + (b - a) * t;
// the ridge: snow blown off dark rock. A dip where the door is, and one warm place that has never frozen
export function ridge(x, z) {
  const n = fbm(x * .024 + 5, z * .024 + 11, 4), r = fbm(x * .11, z * .11 + 3, 3), s = fbm(x * .05 + z * .02, z * .3, 2), path = Math.abs(x - 2.4 * Math.sin((z - 62) * .045) * sm(62, 90, z)), side = sm(5, 26, path);
  let h = 7.2 * sm(76, 140, z) + (n - .42) * 9 * side * sm(60, 78, z) + (r - .5) * 1.5 * sm(2.5, 9, path) + (s - .5) * .32 * sm(1, 4, path); // one long slope down to the door
  const ax = Math.abs(x), warm = Math.hypot(x - 58, (z - 68) * .9), off = sm(8.5, 13, ax), rough = z < 74 && off > 0 ? (fbm(x * .19 + 7, z * .10 + 2, 3) - .5) * 7 * off : 0, wall = sm(66, 57.4, z + (r - .5) * 3 * sm(3.4, 8, ax) + rough); let w = wall * sm(2.6, 6.5, ax) * (11 + 9 * n + rough * .9);
  if (off > 0 && w > .4) { const b = 2.7, q = w / b + (fbm(x * .07 + 3, 8.3, 2) - .5) * 2.4, k = Math.floor(q), t = q - k; w = Math.max(0, w + (k + sm(.30, .92, t) - q) * b * .85 * off * sm(.4, 2.4, w)); } // beds of rock, each a step back from the one below
  h += w * sm(7, 12, warm); // the rock the door is let into
  const far = Math.max(-34 - x, x - 66, z - 146, 0); h += sm(0, 60, far) * (17 * (n + .15) + 5 * (r - .4)) - sm(62, 128, far) * 46; // low shoulders all round, then down and out of sight: past them are the painted mountains
  h = mix(h, .25 + (r - .5) * .5, sm(12, 6, warm)); h = mix(h, -.85, sm(4.2, 2.4, Math.hypot(x - 58, z - 66.5))); return h;
}
export function floor(x, z) {
  if (x > 80) {
    if (z > 136) return z > STAIR.z1 ? STAIR.y : STAIR.y * Math.ceil((z - STAIR.z0) / .4) * .05; // twenty steps
    if (z > 40 && z < 80) { for (const d of SHAFT.decks) if (x >= d[0] && x < d[1] && z >= d[2] && z < d[3]) return d[4]; return x < 120 ? z >= 60 ? 9 : 0 : z >= 60 ? 6 : 3; }
    if (z < UP.z1) return z < UP.z0 ? UP.y : UP.y * Math.ceil((UP.z1 - z) / .4) * .05; return 0;
  }
  if (z > 46.4 && z < 58 && x < 8) return z < 52.4 ? WAY.y : 0; // the porch, and its twin at the top of the passage
  if (z > WAY.z0 && z < 47 && x < 8) return WAY.y * Math.min(1, (z - WAY.z0) / (WAY.z1 - WAY.z0)); return 0;
}
export const outside = (x, z) => x < 80 && z >= 58;
export const land = (x, z) => outside(x, z) ? ridge(x, z) : floor(x, z);
