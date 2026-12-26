// The ground of chapter 10, from the station up. North is -z. x > 120: rooms that stand over the same spot in the hospital, moved aside so that they never lie on top of each other.
import { fbm, sm } from '../garden/height.js';
export const STREET = 12, TOP = 31, WING = 32, PLANT = 28, WARD = 45, MOTOR = 49, SIDE = { ward: 120, motor: 200 };
export const STAIR = { x0: 45, x1: 50, z0: -76.6, z1: -52.2, n: 62 }; // climbs to the north
export const HILL = { z0: -190, z1: -330, x: z => 45 - 6 * sm(-214, -262, z) + 9 * sm(-268, -322, z), half: 7.2 }; // the middle of the avenue, and half its width with the pavements
export const BENCH = [-216, -240, -264, -288, -312]; // five places where the slope rests
const mix = (a, b, t) => a + (b - a) * t, slope = z => { const t = Math.min(1, Math.max(0, (HILL.z0 - z) / (HILL.z0 - HILL.z1))); let h = 13 + 18 * (t * t * (3 - 2 * t) * .3 + t * .7); for (const b of BENCH) { const d = Math.abs(z - b); if (d < 5) { const t2 = (HILL.z0 - b) / (HILL.z0 - HILL.z1), l = 13 + 18 * (t2 * t2 * (3 - 2 * t2) * .3 + t2 * .7); h = mix(l, h, sm(1.5, 5, d)); } } return h; };
export const road = z => z > -106 ? STREET : z > HILL.z0 ? STREET + (z + 106) / (HILL.z0 + 106) * 1 : slope(z);
export function snow(x, z) {
  const n = fbm(x * .023 + 2, z * .023 + 8, 4), r = fbm(x * .12 + 1, z * .12, 3), s = fbm(x * .05 + z * .03, z * .24, 2), y = road(z);
  if (z > HILL.z0 - 2) { // the street: a trodden middle, ploughed banks nobody has ploughed for years, drifts against the walls
    const d = Math.abs(x - 40), bank = sm(5.4, 7.2, d) * sm(10.4, 8.2, d) * .42 * (.4 + n), wall = sm(15, 20, d) * .8 * r; let h = y + bank * sm(-108, -112, z) + wall + (s - .5) * .14 * sm(1.4, 4, d) + (r - .5) * .16; if (z > -112) h = mix(y + (r - .5) * .06, h, sm(-107, -112, z)); return mix(h, slopeSide(x, z, n, r, s), sm(HILL.z0 + 6, HILL.z0 - 2, z)); }
  if (z > HILL.z1 + 2) return slopeSide(x, z, n, r, s);
  const yard = TOP + (r - .5) * .12 + (n - .5) * .3 * sm(3, 9, Math.abs(x - 48)), far = Math.max(20 - x, x - 78, 0); return mix(yard, slopeSide(x, HILL.z1, n, r, s), sm(HILL.z1 - 6, HILL.z1 + 2, z)) + sm(0, 30, far) * 7 * n;
}
function slopeSide(x, z, n, r, s) { const d = Math.abs(x - HILL.x(z)), y = road(z); return y + (s - .5) * .2 * sm(1.6, 4, d) + (r - .5) * .14 + sm(4.6, 6.2, d) * sm(9.2, 7, d) * .34 * (.4 + n) + sm(HILL.half + 1, 26, d) * (1.4 + 6.4 * (n - .3)) + sm(22, 60, d) * 9 * n; }
export const outside = (x, z) => x < 120 && z < -106 && z > -361.4;
export function floor(x, z) {
  if (x > 212) return MOTOR; if (x > 120) return WARD;
  if (z < -361.4) { if (z > -363.4 && x > 44.4 && x < 53.6) return TOP + Math.ceil((-361.4 - z) / .4) * .2; if (x > 24 && x < 42.2 && z < -368 && z > -384) return PLANT; if (x > 42 && x < 44.2 && z < -368 && z > -388) return WING - Math.ceil(Math.min(8, Math.max(0, z + 384)) / .4) * .2; return WING; }
  if (z < -80) return STREET; if (x > STAIR.x0 && z < STAIR.z1 && z > -80) return z < STAIR.z0 ? STREET : STREET * Math.ceil((STAIR.z1 - z) / (STAIR.z1 - STAIR.z0) * STAIR.n) / STAIR.n; return 0;
}
export const land = (x, z) => outside(x, z) ? snow(x, z) : floor(x, z);
