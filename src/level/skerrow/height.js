// The ground of chapter 12. The sea is at 0. North is -z. A beach and a cove under one wall, a ridge behind it, a passage cut into the end of the ridge; a boat, its hold and a high deck lie apart on the plan.
import { fbm, sm } from '../garden/height.js';
export const SEA = 0, BOAT = 2.2, HOLD = 0, HIGH = 48, TOP = 16, WALL = 40; // the boat's deck, the hold (moved up to 0), the Titan's back, the end of the ridge, the wall
export const T0 = { x: -36, z: 128, hx: 11, hz: 16 }, DECKB = { x0: 96, x1: 120, z0: 150, z1: 157 }, HOLDB = { x0: 96, x1: 112, z0: 168, z1: 174 };
export const cove = x => sm(58, 70, x); // 0 the long beach, 1 the cove in front of the gate
// the way up the ridge: height by z, two level places in it
export const spine = z => 2 + 5.6 * sm(-2, -56, z) + 4.4 * sm(-92, -128, z) + 4 * sm(-128, -150, z);
export function rough(x, z) {
  const n = fbm(x * .06 + 3, z * .06 + 8, 4), r = fbm(x * .35, z * .35 + 5, 3);
  if (z > 2) { const s = z - 28 * -cove(x) , w = s, y = w > 96 ? -3 : w > 62 ? -1.36 * sm(62, 86, w) - 1.64 * sm(86, 96, w) : 1.25 * sm(62, 40, w) + .95 * sm(40, 14, w); return y + (w < 70 ? (n - .5) * .55 + (r - .5) * .16 : 0) * sm(3, 9, z - 6); }
  const d = Math.max(0, Math.abs(x - 84) - 17), y = spine(z), flat = sm(-148, -153, z), out = 1 - flat * sm(9, 5, Math.abs(x - 84)); return y + ((n - .5) * 1.5 + (r - .5) * .22) * out * sm(2, -6, z) + (d > 0 ? sm(0, 5, d) * 3.4 * n * 1.6 - sm(9, 30, d) * (y + 6) : 0);
}
export function floor(x, z) {
  if (z > 160) return HOLD; if (x > 90 && z > 146) return BOAT; if (z > 110) return x < 0 ? HIGH : -3; if (z < -150) return TOP; return rough(x, z);
}
