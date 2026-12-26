// The ground of chapter 11. North is -z, and the whole walk goes north. Rooms that lie elsewhere on the plan (x > 50) stand over or under the same city, moved aside so that nothing lies on top of anything else.
import { fbm, sm } from '../garden/height.js';
export const DECK = 8, CAR = 9.1, UNDER = -7, MAST = 120, CROWN = 130, HOUSE = .45; // the railway on its bridge, the floor of a train on it, the signal room, the foot of the mast and its top, a house's floor over its porch
export const UP = { x0: -10, x1: -2, z0: 14, z1: 26, n: 44 }, DOWN = { x0: -10, x1: -2, z0: -150, z1: -138, n: 44 }, LADDER = { x0: 127.4, x1: 130.6, z0: -225, z1: -209, n: 54 }; // steps
export const VIA = { x0: -12.4, x1: .4, z0: -138, z1: 14 }, ROAD = { x: 85, half: 4.4 }, SHED = { x: 119, z: 56 };
export const side = (x, z) => x < 50 ? 'town' : z > 125 ? 'house' : z > 80 ? 'under' : z > -120 ? 'green' : 'mast';
export function green(x, z) { const v = meadow(x, z); return v + (4.1 - v) * sm(4.6, 3.2, Math.hypot(x - SHED.x, z - SHED.z)); }
function meadow(x, z) { const d = Math.abs(x - ROAD.x), n = fbm(x * .03 + 4, z * .03 + 9, 4), r = fbm(x * .2, z * .2 + 3, 3), bank = sm(ROAD.half + .6, ROAD.half + 9, d); return (n - .5) * 3.2 * bank + (r - .5) * .10 * bank + 4.2 * sm(26, 6, Math.hypot(x - SHED.x, (z - SHED.z) * .9)) + sm(24, 60, d) * 7 * n - .10 * sm(ROAD.half + 1.6, ROAD.half + .4, d) * sm(ROAD.half - .4, ROAD.half + .4, d); }
const steps = (S, z, a, b) => a + (b - a) * Math.ceil((S.z1 - z) / (S.z1 - S.z0) * S.n) / S.n;
export function floor(x, z) {
  if (x > 50) return z > 142.6 ? 0 : z > 125 ? HOUSE : z > 80 ? UNDER : z > -120 ? green(x, z) : z > LADDER.z1 ? CROWN : z > LADDER.z0 ? CROWN - (CROWN - MAST) * Math.floor((LADDER.z1 - z) / (LADDER.z1 - LADDER.z0) * LADDER.n) / LADDER.n : MAST;
  if (z < VIA.z1 && z > VIA.z0) return DECK; if (z <= UP.z1 && z >= UP.z0) return steps(UP, z, 0, DECK); if (z <= DOWN.z1 && z >= DOWN.z0) return steps(DOWN, z, DECK, 0); return 0;
}
