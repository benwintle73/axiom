// The hills round the meadow, beyond the part one can walk on. No drawing here: tools/dev/tk_dump.mjs reads it as well.
import { fbm, sm } from '../garden/height.js'; import { green } from './height.js';
export const farland = (x, z) => { const dx = Math.max(55 - x, 0, x - 145), dz = Math.max(-60 - z, 0, z - 70), d = Math.hypot(dx, dz), v = Math.exp(-(((x - 85) / 46) ** 2)); return green(x, z) * (1 - .6 * sm(40, 140, d)) + sm(20, 210, d) * (12 + 74 * fbm(x * .0085 + 3, z * .0085 + 8, 4)) * (1 - (.97 - .62 * sm(110, 215, d)) * v) - .02; };
