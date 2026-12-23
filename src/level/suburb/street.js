// Ground, road, tunnel bank, edges, cars, lamps, wires, bus shelter, street cabinet, school front, and the shapes beyond the edges.
import * as THREE from 'three';
const CAR = ['#d9d6cc', '#7f9aa0', '#b9604a', '#c9b98e', '#4f6672', '#9aa894', '#c7cdd0', '#6a7d6c', '#d6a94e', '#8a5a62', '#e2ded2', '#5f7f8c'];
export function buildStreet(K) {
  const { L, P, V, H, M, put, lay, pin, wire, zone, ctx, HP, PI, lo, rand } = K;
  // ---- one flat sheet of ground, cut into road, path and lawn; left open under every dry floor
  const path = (x, z) => Math.abs(x) < 5.8 && z > -40 || z > 2.4 && z < 13.6 || z < -35.8 && Math.abs(x) < 22.4 || x > -35.4 && x < -33.8 && z > 13 && z < 19 || x > 23 && x < 28 && z > 43.2 && z < 44.8 || x > 33.2 && x < 34.8 && z > -20 && z < 3 || x > 22.4 && x < 24 && z > 13 && z < 60 || Math.abs(x) > 5 && Math.abs(x) < 9 && [50, 36, 22, -6, -21].some(c => Math.abs(z - c + (x < 0 ? .7 : -.7) * 1) < .75);
  const kind = (x, z) => L.dry.some(d => x > d.x0 && x < d.x1 && z > d.z0 && z < d.z1) ? null : (Math.abs(x) < 4.6 && z > -35.8) || (z > 3.6 && z < 12.4) ? 'road' : path(x, z) ? 'path' : 'lawn';
  const cuts = (a, b, l) => { const s = [...new Set([a, b, ...l.filter(v => v > a && v < b)])].sort((p, q) => p - q), o = [s[0]]; for (const v of s.slice(1)) { const p = o[o.length - 1], n = Math.max(1, Math.ceil((v - p) / 11)); for (let i = 1; i <= n; i++) o.push(p + (v - p) * i / n); } return o; };
  const xs = cuts(-44.8, 44.8, [-4.6, 4.6, -5.8, 5.8, -9, 9, -22.4, 22.4, 23, 24, 28, -35.4, -33.8, 33.2, 34.8, -5, 5, ...L.dry.flatMap(d => [d.x0, d.x1])]), zs = cuts(-44.8, 60, [-40, -35.8, 2.4, 3.6, 12.4, 13.6, 13, 19, 3, 43.2, 44.8, ...[50, 36, 22, -6, -21].flatMap(c => [c - 1.45, c - .05, c + .05, c + 1.45]), ...L.dry.flatMap(d => [d.z0, d.z1])]), G3 = { road: [], path: [], lawn: [] };
  for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < zs.length - 1; j++) { const k = kind((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2); if (k) G3[k].push([xs[i], xs[i + 1], zs[j], zs[j + 1]]); }
  for (const k in G3) { const p = [], u = [], n = [], ix = []; for (const [a, b, c, d] of G3[k]) { const o = p.length / 3; for (const [x, z] of [[a, d], [b, d], [b, c], [a, c]]) { p.push(x, 0, z); u.push(x / 2.4, -z / 2.4); n.push(0, 1, 0); } ix.push(o, o + 1, o + 2, o, o + 2, o + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); const m = new THREE.Mesh(g, M[k]); m.name = 'ground_' + k; m.receiveShadow = true; m.matrixAutoUpdate = false; zone.add(m); ctx.ground.push(m); }
  // kerbs, five centimetres high
  const kerb = (x0, x1, z0, z1) => { const p = [], n = [], u = [], ix = [], q = (a, nn) => { const o = p.length / 3; for (const v of a) { p.push(...v); n.push(...nn); u.push((v[0] + v[2]) / 2.4, (v[1] + (nn[1] ? v[0] : 0)) / 2.4); } ix.push(o, o + 1, o + 2, o, o + 2, o + 3); }, y = .05; q([[x0, y, z1], [x1, y, z1], [x1, y, z0], [x0, y, z0]], [0, 1, 0]); q([[x0, 0, z1], [x1, 0, z1], [x1, y, z1], [x0, y, z1]], [0, 0, 1]); q([[x1, 0, z0], [x0, 0, z0], [x0, y, z0], [x1, y, z0]], [0, 0, -1]); q([[x1, 0, z1], [x1, 0, z0], [x1, y, z0], [x1, y, z1]], [1, 0, 0]); q([[x0, 0, z0], [x0, 0, z1], [x0, y, z1], [x0, y, z0]], [-1, 0, 0]); K.raw(p, n, u, ix, 'concrete', K.chunkOf((x0 + x1) / 2, (z0 + z1) / 2), [225, 222, 214, 235]); };
  for (const s of [1, -1]) { const a = s * 4.6, b = s * 4.76, x0 = Math.min(a, b), x1 = Math.max(a, b); kerb(x0, x1, 12.4, 59.8); kerb(x0, x1, -35.8, 3.6); for (const z of [3.44, 12.4]) kerb(s > 0 ? 4.6 : -44.2, s > 0 ? 44.2 : -4.6, z, z + .16); }
  // ---- the bank with the tunnel in it, and the perimeter where Mill Road leaves
  put(P.bank, 0, 59.8, 0, { chunk: 'bank' }); for (const s of [1, -1]) put(P.perimeter, s * 44.0, 8, -s * HP, { chunk: s > 0 ? 'edgeE' : 'edgeW' });
  put(P.welcome, 7.1, 57.6, PI + .16);
  // ---- cars, dead where the water found them. Their paint has petals and silt on it
  K.boxes('car').forEach((b, i) => { put(V[i % 3 === 1 ? 'car1' : 'car0'], b.x, b.z, b.yaw + (i % 4 === 1 ? PI : 0), { tint: { paint: CAR[i % 12] }, skip: ['lamp', 'blink', 'sign', 'decal'] }); for (let k = 0; k < (lo ? 1 : 3); k++) lay('raft' + (k % 2), b.x + (rand() - .5) * .5, b.z + (rand() - .5) * .8, .8, .8, rand() * 6, { mat: 'leafs', leaves: 1, y: 1.355 + k * .004 }); });
  for (const b of K.boxes('van')) put(V.truck, b.x, b.z, b.yaw, { sx: b.hx / 1.3, sy: 2.4 / 3, sz: b.hz / 3.8, skip: ['lamp', 'blink', 'sign'], tint: { paint: '#d8d4c8' } });
  // ---- lamps stand in the hedges along the lane, poles in the fences behind the houses
  for (const [s, z] of [[-1, 42.8], [1, 29], [-1, -14], [1, 55], [1, -28]]) put(P.lamp, s * 8, z, -s * HP);
  const POLES = { '1': [47.6, 30.4, 18, -2, -17, -28.6], '-1': [47.6, 30.4, 18, -2, -17, -28.6] };
  for (const s of [1, -1]) { const q = POLES[s]; for (const z of q) put(P.pole, s * 22.6, z, 0); for (let i = 0; i < q.length - 1; i++) for (const x of lo ? [-.85, .85] : [-.85, -.4, .4, .85]) wire([s * 22.6 + x, 7.2, q[i]], [s * 22.6 + x, 7.2, q[i + 1]], .35 + .012 * (q[i] - q[i + 1])); for (const x of [-.4, .4]) wire([s * 22.6 + x, 7.2, 47.6], [s * 22.6 + x, 7.6, 60], .3); }
  for (const [z, x] of [[47.6, 20], [30.4, 20], [18, 20], [-2, 20], [-17, 20]]) for (const s of [1, -1]) wire([s * 22.6, 7.0, z], [s * x, 5.2, z + (z > 40 ? 1.4 : z > 25 ? 2 : 1)], .25); wire([22.6, 7, 18], [-22.6, 7, 18], 1.1); wire([22.6, 7, -17], [-22.6, 7, -17], 1.2);
  // ---- bus shelter, cabinet, school front
  for (const b of K.boxes('shelter')) put(P.shelter, b.x, b.z, 0); for (const b of K.boxes('cabinet')) put(P.cabinet, b.x, b.z, 0);
  put(H.school, 0, -43.8, 0); K.boxes('sandbags').forEach((b, i) => put(P.sandbags, b.x, b.z, i % 2 ? PI : 0)); for (const x of [-10.2, -6.8, 6.8, 10.2]) put(P.bagrow, x, -43.55, 0, { sx: .84 }); put(P.bagrow, 0, -43.62, 0, { sx: 1.02 });
  K.boxes('skip').forEach(b => put(P.skip, b.x, b.z, b.yaw)); K.boxes('bench').forEach(b => put(P.bench, b.x, b.z, PI));
  // shoes set out to dry on the bags, somebody's bicycle against the wing, a crate of milk
  put(P.boots, -3.4, -43.6, 0, { y: .31 }); put(P.boots, 3.2, -43.62, 0, { y: .31, tint: { paint: '#d8b8b0' } }); put(P.crate, -4.1, -43.45, .2, { y: 0, tint: { paint: '#8fa9b8' } }); put(P.bikebig, -15.4, -43.55, .03, { tilt: new THREE.Matrix4().makeRotationX(-.12) });
  // ---- beyond the edges: houses, trees and wires the fog has nearly eaten
  const T = ['#c8c2b4', '#a9b6b4', '#c9b8a4', '#b0bca8'], far = (n, x, z, yaw, i) => put(P['far' + n], x, z, yaw, { chunk: x < 0 ? 'farW' : 'farE', tint: { board: T[i % 4] } });
  [[0, 55, 26, -HP], [1, 54, -6, -HP], [0, 56, 46, -HP], [2, 55, -26, -HP], [1, 62, 10, -HP]].forEach(([n, x, z, y], i) => { far(n, x, z, y, i); far((n + 1) % 3, -x, z + 5, -y, i + 1); }); [[0, 30, -55], [1, 43, -54], [0, -31, -55], [1, -43, -56]].forEach(([n, x, z], i) => far(n, x, z, 0, i));
  // ---- on the ground: chalk, manholes, drifts, stains
  for (const [x, z] of [[1.6, 38], [-1.8, 15], [1.2, -14], [12, 8.6], [-16, 7.2], [30, 7.8]]) lay('manhole', x, z, .72, .72, rand() * 3); lay('hop', -5.2, 25.4, .95, 2.3, 0, { col: [255, 255, 255, 255] }); lay('sun', -2.7, 26.4, 2.0, 1.45, .15); lay('sun', 1.9, 34.2, 1.5, 1.1, -.3, { col: [230, 240, 255, 255] }); lay('still', 0, 4.0 - 1.1, 3.2, .86, 0); lay('hop', 5, -39, 1.1, 2.6, .5);
}
