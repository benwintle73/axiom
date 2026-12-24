// The shape of the land, shared by the ground, what stands on it, and the Titan's feet. The valley floor is 0 wherever anyone can walk; the hills, the river bed and the cuttings are here.
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const h2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (h2(i, j) * (1 - u) + h2(i + 1, j) * u) * (1 - v) + (h2(i, j + 1) * (1 - u) + h2(i + 1, j + 1) * u) * v; };
export const fbm = (x, y, n = 4) => { let a = .5, s = 0, w = 0; for (let k = 0; k < n; k++) { s += a * vn(x, y); w += a; a *= .5; x = x * 2.03 + 17.1; y = y * 2.03 + 9.2; } return s / w; };
export const RIVER = { z: -107.5, bed: -2.7, level: -1.15 }, ROAD = { z: -197.4, half: 3.6 };
export function height(x, z) {
  const ax = Math.abs(x), n = fbm(x * .021 + 3, z * .021, 4), r = fbm(x * .11, z * .11 + 7, 3);
  // banks either side; the east one is lower, so the morning sun comes over it
  const side = ax - 43 + (n - .5) * 3, east = x > 0 ? .72 : 1, bank = side <= 0 ? 0 : (4.6 * sm(0, 7, side) + 8 * sm(5, 34, side) * (.6 + .8 * n) + 24 * sm(26, 130, side) * (.35 + 1.3 * n) + 34 * sm(110, 280, side) * n) * east + r * 1.5 * sm(0, 8, side);
  const s = z - 35, south = s <= 0 ? 0 : (8.5 * sm(0, 2.2, s + (r - .5) * 1.2) + 6 * sm(2, 30, s) + 22 * sm(24, 130, s) * (.4 + 1.2 * n)) + r * 1.2 * sm(0, 4, s);
  const q = -203.4 - z, north = q <= 0 ? 0 : 6 * sm(0, 9, q) + 9 * sm(6, 40, q) * (.5 + n) + 30 * sm(34, 170, q) * (.4 + 1.2 * n) + r * 1.2 * sm(0, 6, q);
  const dr = Math.abs(z - RIVER.z), dw = Math.abs(z - ROAD.z), far = Math.max(0, ax - 46) * .55, cut = sm(6.5, 24 + far, dr) * sm(4.4, 17 + far, dw); let h = Math.max(bank * cut, south, north * sm(4.4, 17 + far, dw));
  if (ax < 43.5 && z < 35 && z > -203.4) h = 0;
  if (dr < 5.2) h = Math.min(h, 0) + (RIVER.bed - .5 * n) * sm(5.1 - .3 * r, 2.6, dr) - .12 * sm(5.2, 4.7, dr);
  return h;
}
// what the ground is made of: [meadow, leaf litter, mud, rock, pebbles, gravel road, dry grass], each 0..1, before slopes turn it to rock
export function cover(x, z, wood) {
  const n = fbm(x * .07 + 40, z * .07, 3), m = fbm(x * .23, z * .23 + 90, 3), w = [1, 0, 0, 0, 0, 0, 0], mix = (k, a) => { a = Math.min(1, Math.max(0, a)); for (let i = 0; i < 7; i++) w[i] *= 1 - a; w[k] += a; };
  const inWood = sm(-37, -43, z + (n - .5) * 7) * sm(-99, -92, z + (n - .5) * 6), plain = sm(-112, -118, z + (n - .5) * 5) * sm(-172, -165, z - (n - .5) * 8);
  mix(6, plain * .88 + (m - .55) * 1.4 * (1 - inWood)); mix(6, sm(.52, .75, n) * .55 * (1 - inWood)); mix(1, inWood * (.72 + .5 * (m - .4)));
  const lane = Math.sin((z + 40) * .085) * 11, tr = z < -36 && z > -92 ? Math.abs(x - lane) : z >= -36 && z < 34 ? Math.abs(x - 1.2 * Math.sin(z * .12)) : z <= -113 && z > -172 ? Math.abs(x - 10 * sm(-172, -113, z) - Math.sin(z * .09) * 3) : 99; mix(2, sm(1.5, .35, tr + (m - .5) * 1.7) * .8); // the worn path
  const yard = Math.hypot((x - 12) / 24, (z + 98) / 7.5); mix(2, sm(1.15, .7, yard + (m - .5) * .5) * .9); const rb = Math.abs(x - 10), rz = sm(-88, -96, z) * sm(-126, -116, z); mix(5, sm(3.9, 2.9, rb + (m - .5) * .8) * rz);
  const rail = Math.abs(x + (z > 0 ? 0 : 0)), line = sm(-6, 6, z); mix(5, sm(2.5, 1.7, rail + (m - .5) * .8) * line); // the old railway bed out of the tunnel
  const dr = Math.abs(z - RIVER.z); mix(4, sm(7.4, 5.6, dr + (m - .5) * 2.4)); mix(2, sm(4.6, 7, Math.abs(z - ROAD.z + 0)) < .5 && Math.abs(z - ROAD.z) > ROAD.half - .5 ? .75 * (1 - sm(3.6, 6.2, Math.abs(z - ROAD.z))) : 0);
  mix(2, sm(5.5, 2.5, Math.hypot(x, (z + 184) * .8) + (m - .5) * 2) * .8); for (const s of [-9, 9]) mix(2, sm(2.2, .8, Math.abs(z + 36) + (m - .5) * 2) * sm(30, 26, Math.abs(x)) * .28);
  return w;
}
