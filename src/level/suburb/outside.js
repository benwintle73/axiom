// Everything outdoors in Alder Reach. Shared kit for street, houses, gardens, trees and life: models, one merger, cards on walls and on the ground.
import * as THREE from 'three';
import { Merger, loadModels, mat4, rnd, isLight } from '../build.js';
import { buildStreet } from './street.js'; import { buildHouses } from './houses.js'; import { buildGardens } from './gardens.js'; import { buildTrees } from './trees.js'; import { createLife } from './life.js';
const FEW = new Set(['metal', 'rubber', 'concrete', 'fabric', 'dglass', 'glass', 'chrome', 'warm', 'bark', 'mark', 'card', 'paving', 'decal']);
export async function buildOutside(G, ctx) {
  const L = G.layout, lo = isLight(G), { S: M, X, at } = ctx.suburb, rand = rnd(2090), zone = ctx.zones.suburb, [H, P, F, V] = await Promise.all(['sb_houses', 'sb_props', 'sb_trees', 'city_vehicles'].map(n => loadModels(G, n)));
  // chunks: 3 across, 4 down for the big sets, halves for the small ones; what stands beyond the edge has its own
  const chunkOf = (x, z) => 'g' + (x < 0 ? 0 : 1) + (z > 31 ? 0 : z > 3 ? 1 : 2), S = new Merger((c, m) => FEW.has(m) && c[0] === 'g' ? 'h' + (c[2] > 1 ? 1 : 0) : c), PI = Math.PI;
  const K = { G, L, lo, rand, S, H, P, F, V, M, X, at, zone, ctx, PI, HP: PI / 2, chunkOf,
    // a model at x, z. o: {y, s, sy, tint, skip, chunk, tilt: Matrix4}
    put(lib, x, z, yaw = 0, o = {}) { const m = mat4(x, o.y || 0, z, yaw, o.sx ?? o.s ?? 1, o.sy ?? o.s ?? 1, o.sz ?? o.s ?? 1); if (o.tilt) m.multiply(o.tilt); S.put(lib, m, o.chunk || chunkOf(x, z), { win: [1, 1, 1], ...o }); },
    raw(pos, nor, uv, ix, mat, chunk, col = [255, 255, 255, 255]) { const g = new THREE.BufferGeometry(), n = pos.length / 3, N = new Int8Array(n * 4), C = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { N.set([nor[i * 3] * 127, nor[i * 3 + 1] * 127, nor[i * 3 + 2] * 127], i * 4); C.set(col, i * 4); } g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2)); g.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); g.setIndex(ix); S.add(g, mat, new THREE.Matrix4(), chunk); },
    // picture on the ground (yaw turns it) or on a wall facing yaw
    lay(rect, x, z, w, h, yaw = 0, o = {}) { const r = (o.leaves ? at.leaves : at.cards)[rect], c = Math.cos(yaw), s = Math.sin(yaw), y = o.y ?? .014 + rand() * .01, p = []; for (const [a, b] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) { const lx = a * w / 2, lz = b * h / 2; p.push(x + lx * c + lz * s, y, z - lx * s + lz * c); } K.raw(p, [0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], [r[0], r[1], r[2], r[1], r[2], r[3], r[0], r[3]], [0, 1, 2, 0, 2, 3], o.mat || 'mark', o.chunk || chunkOf(x, z), o.col); },
    pin(rect, x, y, z, w, h, yaw, o = {}) { const r = at.cards[rect], c = Math.cos(yaw), s = Math.sin(yaw), p = []; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) p.push(x + a * w / 2 * c, y + b * h / 2, z - a * w / 2 * s); K.raw(p, [s, 0, c, s, 0, c, s, 0, c, s, 0, c], [r[0], r[1], r[2], r[1], r[2], r[3], r[0], r[3]], [0, 1, 2, 0, 2, 3], o.mat || 'card', o.chunk || chunkOf(x, z), o.col); },
    wire(a, b, sag, r = .014, chunk, col = [70, 74, 78, 255]) { const n = lo ? 7 : 12, p = [], q = [], uv = [], ix = [], dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l; for (let i = 0; i <= n; i++) { const t = i / n, x = a[0] + dx * t, y = a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t), z = a[2] + dz * t; for (const [u, v] of [[1, -.6], [-1, -.6], [0, 1.2]]) { p.push(x + nx * u * r, y + v * r, z + nz * u * r); q.push(nx * u * .8, v * .7, nz * u * .8); uv.push(0, 0); } if (i < n) for (let k = 0; k < 3; k++) { const c = i * 3 + k, d = i * 3 + (k + 1) % 3; ix.push(c, c + 3, d, d, c + 3, d + 3); } } K.raw(p, q, uv, ix, 'rubber', chunk || chunkOf((a[0] + b[0]) / 2, (a[2] + b[2]) / 2), col); },
    boxes: k => L.boxes.filter(b => b.kind === k && b.z < 62 && b.z > -65) };
  buildStreet(K); buildHouses(K); buildGardens(K); const trees = buildTrees(K), life = createLife(K, trees);
  S.build({ ...ctx.materials, ...M, win: M.pane }, () => zone); for (const o of zone.children) if (/^far|^back/.test(o.name)) o.castShadow = false;
  return life;
}
