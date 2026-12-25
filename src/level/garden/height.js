// The shape of the ground, place by place. Four places that never see one another: the line and its streetcar (x > 100), the lane and the house (x 50..100), the town (z < 50) and the pass (z > 50).
// Wherever anybody can walk it is level or a plain ramp. North is -z.
export const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }; const mix = (a, b, t) => a + (b - a) * t;
const h2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (h2(i, j) * (1 - u) + h2(i + 1, j) * u) * (1 - v) + (h2(i, j + 1) * (1 - u) + h2(i + 1, j + 1) * u) * v; };
export const fbm = (x, y, n = 4) => { let a = .5, s = 0, w = 0; for (let k = 0; k < n; k++) { s += a * vn(x, y); w += a; a *= .5; x = x * 2.03 + 17.1; y = y * 2.03 + 9.2; } return s / w; };
export const RIVER = { x: -58, half: 10.5, level: -2.7, bed: -4.4 }, STREAM = { x: 95.6, half: 1.5, level: -.62 }, CAR = { x: 110, z: 0, y: .3 }, RAIL = { z: 35.5 };
// ---- the town: a valley floor, a warm river along its west side, wooded hills all round
export function town(x, z) {
  const n = fbm(x * .017 + 3, z * .017 + 5, 4), r = fbm(x * .09, z * .09 + 7, 3), rx = RIVER.x + 7 * Math.sin(z * .021 + 1) * sm(60, 160, Math.abs(z + 20)), dr = Math.abs(x - rx);
  let h = 0; const e = x - 46, w = rx - RIVER.half - 6 - x, s = z - 44, q = -92 - z;
  h += (4 * sm(0, 16, e) + 15 * sm(10, 70, e) * (.5 + n) + 24 * sm(60, 260, e) * (.25 + 1.2 * n)); h += (1.2 * sm(0, 10, w) + 14 * sm(14, 90, w) * (.4 + n) + 24 * sm(70, 280, w) * (.3 + 1.2 * n)) * 1;
  const cut = sm(4, 46, Math.abs(z - RAIL.z)); // the line comes in along the valley
  h += (2.4 * sm(0, 14, s) + 12 * sm(10, 70, s) * (.4 + n) + 22 * sm(60, 260, s) * (.3 + 1.2 * n)) * sm(2, 30, dr) + (3 * sm(0, 12, q) + 14 * sm(8, 60, q) * (.4 + n) + 22 * sm(50, 240, q) * (.3 + 1.2 * n)) * sm(2, 34, dr); h *= mix(.18, 1, cut); h += r * 1.3 * sm(1, 9, h);
  h = mix(h, RIVER.bed, sm(RIVER.half + 3.5, RIVER.half - 1.4, dr + (r - .5) * 1.6)); return h;
}
// ---- the lane and the house: garden ground, a bank down to a stream
export function house(x, z) {
  const n = fbm(x * .02 + 9, z * .02 + 1, 4), r = fbm(x * .11 + 4, z * .11, 3), c = Math.hypot(Math.max(55 - x, 0, x - 99), Math.max(-46 - z, 0, z - 4)), sx = STREAM.x + 1.1 * Math.sin(z * .19), d = Math.abs(x - sx);
  let h = (2.4 * sm(0, 14, c) + 15 * sm(10, 70, c) * (.4 + n) + 22 * sm(60, 240, c) * (.3 + 1.2 * n)) * sm(1, 22, d) + r * 1.1 * sm(1, 9, c); h = mix(h, -1.0, sm(STREAM.half + 1.5, STREAM.half - .4, d + (r - .5) * .5)); return h;
}
// ---- the pass: a shelf in a mountain. West the slope, east nothing
export function pass(x, z) {
  const n = fbm(x * .03 + 13, z * .03 + 2, 4), r = fbm(x * .12 + 2, z * .10, 3), w = -21 - x + 3 * Math.sin(z * .06), e = x - 11.5 + 1.2 * Math.sin(z * .13), t = Math.min(1, Math.abs(x) / 5);
  return (n - .5) * .5 * t * sm(2, 8, Math.abs(x)) + 7 * sm(0, 9, w) + 30 * sm(6, 46, w) * (.7 + .5 * n) + 70 * sm(40, 200, w) * (.5 + n) + r * 2.4 * sm(1, 9, w) - 11 * sm(0, 7, e) - 46 * sm(5, 50, e) * (.7 + .5 * n) - r * 2 * sm(1, 9, e);
}
export const place = (x, z) => x > 100 ? 'line' : z > 50 ? 'pass' : x > 50 ? 'house' : 'town';
export function land(x, z) { switch (place(x, z)) { case 'line': return CAR.y; case 'pass': return pass(x, z); case 'house': return house(x, z); } return town(x, z); }
// what the green ground is made of: [lawn, leaf litter, soil, rock, pebbles, gravel, dry grass]
export function cover(x, z) {
  const n = fbm(x * .07 + 40, z * .07, 3), m = fbm(x * .31, z * .31 + 90, 3), w = [1, 0, 0, 0, 0, 0, 0], mixin = (k, a) => { a = Math.min(1, Math.max(0, a)); for (let i = 0; i < 7; i++) w[i] *= 1 - a; w[k] += a; };
  if (x > 50) { const d = Math.abs(x - 61 - .5 * Math.sin(z * .2)); mixin(5, sm(2.3, 1.7, d + (m - .5) * .8)); const s = Math.abs(x - STREAM.x - 1.1 * Math.sin(z * .19)); mixin(4, sm(2.9, 2, s + (m - .5) * 1.2)); mixin(1, sm(.55, .7, n) * .4); for (const [a, b, c, e] of BEDS_H) mixin(2, sm(.3, 0, Math.hypot(Math.max(a - x, 0, x - b), Math.max(c - z, 0, z - e)))); return w; }
  mixin(1, sm(.60, .75, n) * .35 * sm(40, 52, Math.abs(x))); const dr = Math.abs(x - RIVER.x); mixin(4, sm(15, 12.6, dr + (m - .5) * 2)); mixin(5, sm(2.6, 2.1, Math.abs(z - RAIL.z) + (m - .5) * .4)); for (const [a, b, c, e] of BEDS_T) mixin(2, sm(.3, 0, Math.hypot(Math.max(a - x, 0, x - b), Math.max(c - z, 0, z - e)))); return w;
}
// flower beds: x0 x1 z0 z1
export const BEDS_T = [[-8.3, -6.9, -21, 24], [6.9, 8.3, -21, 24], [-15, -5, -60.6, -58.8], [5, 15, -60.6, -58.8]], BEDS_H = [[65.6, 67.4, -33.8, -29.4], [65.6, 67.4, -25.2, -16], [78.6, 80.2, -40, -35.4]];
