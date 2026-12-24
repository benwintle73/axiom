// The shape of the snow field. One function for the ground that is drawn, for the feet that stand on it and for the light bake. South is +z.
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
const h2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (h2(i, j) * (1 - u) + h2(i + 1, j) * u) * (1 - v) + (h2(i, j + 1) * (1 - u) + h2(i + 1, j + 1) * u) * v; };
export const fbm = (x, y, n = 4) => { let a = .5, s = 0, w = 0; for (let k = 0; k < n; k++) { s += a * vn(x, y); w += a; a *= .5; x = x * 2.03 + 17.1; y = y * 2.03 + 9.2; } return s / w; };
// nearest point of a line of points: [distance, value of the third number there, how far along]
export const along = (P, x, z) => { let bd = 1e9, v = 0, s = 0, l = 0; for (let i = 0; i < P.length - 1; i++) { const [ax, az, av] = P[i], [bx, bz, bv] = P[i + 1], dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz), t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (L * L))), d = Math.hypot(x - ax - dx * t, z - az - dz * t); if (d < bd) { bd = d; v = av + (bv - av) * t; s = l + L * t; } l += L; } return [bd, v, s]; };
export const HILL = { x: 50, z: 15, y: 8 }, STONES = { x: -28, z: 40, y: 2.3 };
// the way up to the hut: x, z, height
export const PATH = [[33.6, 24, .55], [38, 30, 1.7], [44, 35.4, 3.5], [51, 36, 5.3], [56.2, 30.4, 6.9], [55, 23.4, 7.9], [51.4, 19.6, 8]];
// the creek: x, z, half width
export const CREEK = [[41, -120, 2.4], [38, -40, 2.4], [35, -4, 2.3], [30, 14, 2.1], [29.4, 24, 2.0], [27.2, 38, 2.2], [26.4, 48, 2.3], [31, 68, 2.4], [42, 92, 2.6], [58, 112, 3], [90, 130, 4]];
export const POLES = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(i => { const z = 132 - i * 11.6; return [7 * Math.sin((z - 6) * .043) * sm(4, 40, z), z]; }).concat([[3.4, 7.5]]);
export const POLES2 = [[24, 2], [25.4, -10], [27, -22], [28, -34], [29.4, -48], [30.4, -62], [31.6, -78]]; // north from the creek
// ground that has to be level because something stands on it: x0, x1, z0, z1, height, how wide the slope around it is
export const FLATS = [[-6.4, 6.4, 140.6, 160, .3, 6], [-13, 13, -48, -1.2, 0, 7], [-41, -26, 1.6, 14.4, .15, 5], [16.4, 24, 41, 49.4, 0, 2.6], [45.6, 54.4, 10.6, 19.8, 8, 3]];
export function land(x, z) {
  if (x > 98) return 0; // the archive has its own floor
  const n = fbm(x * .024 + 3, z * .024 + 11, 4), r = fbm(x * .10 + 40, z * .072 + 7, 3), wide = Math.abs(x - 1), S = z - 60;
  let h = (n - .5) * 3.0 + (r - .5) * .9; // long swells and drifts
  h += sm(50, 78, wide) * 11 + sm(70, 220, wide) * 46 * (.35 + n) + sm(158, 190, z) * 9 + sm(180, 330, z) * 40 * (.3 + n) + sm(-60, -260, z) * 34 * (.2 + n) * sm(10, 60, Math.abs(x - 30));
  h += STONES.y * sm(17, 4.5, Math.hypot(x - STONES.x, (z - STONES.z) * .85)); // the rise with the view
  { const d = Math.hypot(x - HILL.x, (z - HILL.z - 5) * .86); h = mix(h, HILL.y + (n - .5) * .4, sm(25, 7.2, d)); const [p, y] = along(PATH, x, z); h = mix(h, y, sm(3.6, 1.1, p)); }
  { const [p, , ] = along(POLES, x, z); h = mix(h, (n - .5) * 1.5 + (r - .5) * .35, sm(9, 2, p) * sm(158, 140, z) * sm(4, 14, z)); } // the way between the poles is easy
  { const [d, w] = along(CREEK, x, z), k = sm(w + 5.5, w + .2, d); h = mix(h, Math.min(h, .1), sm(w + 9, w + 3, d) * (1 - sm(34, 40, x) * sm(0, 10, z) * sm(60, 40, z))); h -= k * 1.35 * (1 - .15 * n); } // cut into the peat
  for (const [a, b, c, d, y, s] of FLATS) { const e = Math.hypot(Math.max(a - x, 0, x - b), Math.max(c - z, 0, z - d)); if (e < s) h = mix(y, h, sm(0, s, e)); }
  return h;
}
