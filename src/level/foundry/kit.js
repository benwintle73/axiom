// What every place of the works is put together from: models set down and merged by piece of ground, plain walls with uv in metres, floors, painted lines, stencils.
import * as THREE from 'three';
import { Merger, mat4, tint } from '../build.js';
const TILE = { concrete: 2.4, brick: 2.4, cheq: .8, metal: 1.6, paint: 1.6, mmetal: 1.6, mpaint: 1.6, wood: 1.6, tile: 1.2, stone: 2.4, asphalt: 2.4, paving: 2.4, fabric: .8, iron: 1.6 };
const DARK = new Set(['fsign', 'line', 'lamp', 'lampL', 'mlamp', 'wpane', 'hot', 'core', 'record', 'glass', 'cglass', 'decal', 'beltin', 'belt', 'gHot', 'gCold', 'gRed', 'water', 'mural', 'studio']), GLOW = new Set(['lamp', 'lampL', 'mlamp', 'hot', 'core', 'record', 'gHot', 'gCold', 'gRed', 'mural', 'studio']);
export { mat4 };
const geo = (P, N, U, C, I) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(Int8Array.from(N, v => v * 127), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(U), 2)); g.setAttribute('color', new THREE.BufferAttribute(Uint8Array.from(C, v => Math.min(255, v * 255)), 4, true)); g.setIndex(I); return g; };
const sq = t => typeof t === 'string' ? tint(t) : t || [1, 1, 1];
export function createKit(G, zones, M, P, X, atlas) {
  const L = G.layout, W = new Merger(), I = new THREE.Matrix4(), zoneOf = (x, z) => (L.zones.find(q => x >= q.x0 - 1 && x <= q.x1 + 1 && z >= q.z0 && z < q.z1) || L.zones[0]).id;
  const K = { G, L, M, P, W, zones, X, zone: null, lamp: 'lamp', cell: 24,
    chunk: (x, z) => `${K.zone || zoneOf(x, z)}~${Math.floor(z / K.cell)}${Math.abs(x) > 40 && x < 60 ? 'b' : ''}`,
    // a model. o: as, tint, skip, s: [sx, sy, sz]
    at(n, x, y, z, yaw = 0, o = {}) { if (!P[n]) return console.warn('works: no model', n); const s = o.s || [1, 1, 1]; W.put(P[n], mat4(x, y, z, yaw, ...s), o.chunk || K.chunk(x, z), { ...o, as: { lamp: K.lamp, ...o.as } }); },
    mat(n, m, x, z, o = {}) { W.put(P[n], m, o.chunk || K.chunk(x, z), { ...o, as: { lamp: K.lamp, ...o.as } }); },
    // the same model on its own, for what moves: a group of meshes
    own(n, o = {}) { const g = new THREE.Group(); g.name = 'fo_' + n; for (const k in P[n]) { if (o.skip?.includes(k)) continue; const mk = o.as?.[k] || (M['m' + k] ? 'm' + k : k), q = new THREE.Mesh(P[n][k], M[mk]); q.name = 'fo_' + n; q.castShadow = !DARK.has(k); q.receiveShadow = !GLOW.has(k); g.add(q); } return g; },
    // a plain block. faces: which sides are drawn (x X y Y z Z)
    // a plate that moves with something
    plate(x, y, z, c = '#5a5a56') { const g = new THREE.BoxGeometry(x, y, z), t = tint(c), n = g.attributes.position.count, C = new Uint8Array(n * 4); for (let i = 0; i < n; i++) C.set([t[0] * 255, t[1] * 255, t[2] * 255, 220], i * 4); const u = g.attributes.uv, N = g.attributes.normal; for (let i = 0; i < n; i++) u.setXY(i, u.getX(i) * (Math.abs(N.getX(i)) > .5 ? z : x) / 1.6, u.getY(i) * (Math.abs(N.getY(i)) > .5 ? z : y) / 1.6); g.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); return g; },
    skin(b, m, o = {}) {
      const T = o.tile || TILE[m] || 2.4, c = sq(o.tint), Q = [], N = [], U = [], C = [], ix = [], f = o.faces || 'xXyYzZ', y0 = b.y - b.hy, y1 = b.y + b.hy, cs = Math.cos(b.yaw || 0), sn = Math.sin(b.yaw || 0), foot = y0 < .05 && y0 > -.05 && b.hy > .5, rows = foot ? [y0, Math.min(y0 + .7, y1 - .01), y1] : [y0, y1], sh = o.shade ?? .5;
      const v = (x, y, z, n, u, w, a) => { Q.push(b.x + x * cs + z * sn, y, b.z - x * sn + z * cs); N.push(n[0] * cs + n[2] * sn, n[1], -n[0] * sn + n[2] * cs, 0); U.push(u / T, w / T); C.push(c[0], c[1], c[2], a); };
      const side = (n, a, d) => { for (let i = 0; i < rows.length - 1; i++) { const o0 = Q.length / 3; for (const [q, y, r] of [[a, rows[i], i], [d, rows[i], i], [d, rows[i + 1], i + 1], [a, rows[i + 1], i + 1]]) v(q[0], y, q[1], n, (n[0] ? b.z + q[1] : b.x + q[0]) * (n[0] ? -n[0] : n[2]), y, foot && r === 0 ? sh : 1); ix.push(o0, o0 + 1, o0 + 2, o0, o0 + 2, o0 + 3); } }, { hx, hz } = b;
      if (f.includes('X')) side([1, 0, 0], [hx, hz], [hx, -hz]); if (f.includes('x')) side([-1, 0, 0], [-hx, -hz], [-hx, hz]); if (f.includes('Z')) side([0, 0, 1], [-hx, hz], [hx, hz]); if (f.includes('z')) side([0, 0, -1], [hx, -hz], [-hx, -hz]);
      for (const [k, s] of [['Y', 1], ['y', -1]]) if (f.includes(k)) { const o0 = Q.length / 3, y = s > 0 ? y1 : y0; for (const [x, z] of s > 0 ? [[-hx, hz], [hx, hz], [hx, -hz], [-hx, -hz]] : [[-hx, -hz], [hx, -hz], [hx, hz], [-hx, hz]]) v(x, y, z, [0, s, 0], b.x + x, -(b.z + z), 1); ix.push(o0, o0 + 1, o0 + 2, o0, o0 + 2, o0 + 3); }
      W.add(geo(Q, N, U, C, ix), m, I, o.chunk || K.chunk(b.x, b.z)); },
    box(x, y, z, sx, sy, sz, m, o = {}) { K.skin({ x, y, z, hx: sx / 2, hy: sy / 2, hz: sz / 2, yaw: o.yaw || 0 }, m, o); },
    // every block of these kinds as it stands in the layout
    skins(kinds, m, o = {}) { for (const b of L.boxes) if (kinds.includes(b.kind) && (!o.when || o.when(b))) K.skin(b, m, o); },
    // a floor: returned as well, because the lights want to know what mirrors. holes: [x0, x1, z0, z1]
    floor(zone, m, x0, x1, z0, z1, holes = [], o = {}) {
      const xs = [...new Set([x0, x1, ...holes.flatMap(h => h.slice(0, 2))])].sort((a, b) => a - b), zs = [...new Set([z0, z1, ...holes.flatMap(h => h.slice(2))])].sort((a, b) => a - b), Q = [], N = [], U = [], C = [], ix = [], c = sq(o.tint), y = o.y || 0;
      for (let i = 0; i < xs.length - 1; i++) for (let k = 0; k < zs.length - 1; k++) { const mx = (xs[i] + xs[i + 1]) / 2, mz = (zs[k] + zs[k + 1]) / 2; if (holes.some(h => mx > h[0] && mx < h[1] && mz > h[2] && mz < h[3])) continue; const s = Q.length / 3; for (const [x, z] of [[xs[i], zs[k + 1]], [xs[i + 1], zs[k + 1]], [xs[i + 1], zs[k]], [xs[i], zs[k]]]) { Q.push(x, y, z); N.push(0, 1, 0, 0); U.push(x / 2.4, -z / 2.4); C.push(...c, 1); } ix.push(s, s + 1, s + 2, s, s + 2, s + 3); }
      const q = new THREE.Mesh(geo(Q, N, U, C, ix), M[m]); q.name = 'ground_' + zone + (o.name || ''); q.receiveShadow = true; zones[zone].add(q); K.ground.push(q); return q; },
    ground: [],
    // paint on the floor
    stripe(x0, x1, z0, z1, t = '#d8a21c') { const c = sq(t), y = .006; W.add(geo([x0, y, z1, x1, y, z1, x1, y, z0, x0, y, z0], [0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0], [x0, -z1, x1, -z1, x1, -z0, x0, -z0].map(v => v / 2.4), [...c, 1, ...c, 1, ...c, 1, ...c, 1], [0, 1, 2, 0, 2, 3]), 'line', I, K.chunk((x0 + x1) / 2, (z0 + z1) / 2)); },
    // a stencil out of the works' sheet, w metres wide. flat: on the floor
    sign(n, x, y, z, yaw, w, o = {}) { const r = atlas[n]; if (!r) return console.warn('works: no sign', n); const h = o.h || w * (r[3] - r[1]) / (r[2] - r[0]), a = w / 2, b = h / 2, c = sq(o.tint), m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(o.flat ? -Math.PI / 2 : 0, yaw, 0, 'YXZ')).setPosition(x, y, z); W.add(geo([-a, -b, 0, a, -b, 0, a, b, 0, -a, b, 0], [0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0], [r[0], r[1], r[2], r[1], r[2], r[3], r[0], r[3]], [...c, 1, ...c, 1, ...c, 1, ...c, 1], [0, 1, 2, 0, 2, 3]), 'fsign', m, K.chunk(x, z)); },
    // a round pipe or cable through points
    pipe(pts, r, m = 'metal', t = '#5b6a62', seg = 8, n = 0) { const cv = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)), false, 'catmullrom', .15), g = new THREE.TubeGeometry(cv, n || Math.max(2, (pts.length - 1) * (G.mobile ? 3 : 6)), r, G.mobile ? 5 : seg), k = g.attributes.position.count, c = sq(t), C = []; for (let i = 0; i < k; i++) C.push(...c, 1); const u = g.attributes.uv, U = []; const len = cv.getLength(); for (let i = 0; i < k; i++) U.push(u.getX(i) * len / 1.6, u.getY(i) * r * 6.28 / 1.6); const N = []; for (let i = 0; i < k; i++) N.push(g.attributes.normal.getX(i), g.attributes.normal.getY(i), g.attributes.normal.getZ(i), 0); const p = pts[0]; W.add(geo(g.attributes.position.array, N, U, C, Array.from(g.index.array)), m, I, K.chunk(p[0], p[2])); },
    build() { W.build(M, c => zones[c.split('~')[0]]); for (const k in zones) zones[k].traverse(o => { if (!o.isMesh || !o.name.includes('~')) return; const m = o.name.slice(o.name.lastIndexOf('_') + 1); if (DARK.has(m) || o.name.includes('b_') || o.name.includes('~far')) o.castShadow = false; if (GLOW.has(m)) o.receiveShadow = false; if (m === 'fsign' || m === 'line') o.renderOrder = 1; }); },
  };
  return K;
}
