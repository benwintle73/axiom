// Reads assets/models/ml_*.bin, written by tools/blender/ml_lib.py: whole numbers, stored as differences, one stream per byte, gzipped. A third of the size of a GLB.
// Returns {models: {name: {material: BufferGeometry}}, x: extra}
import * as THREE from 'three';
import { isLight } from '../../build.js';
export async function loadPack(G, name) {
  const b = await (await fetch(`${G.assetBase}models/${name}${isLight(G) ? '_lo' : ''}.bin`)).arrayBuffer(), h = new Uint8Array(b, 0, 2), raw = h[0] === 0x1f && h[1] === 0x8b ? await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b;
  const B = new Uint8Array(raw), nj = new DataView(raw).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(B.subarray(4, 4 + nj))); let o = 4 + nj; const models = {};
  const zz = (n, k, out) => { let a = 0; for (let i = 0; i < n; i++) { let v = B[o + i]; if (k > 1) v |= B[o + n + i] << 8; if (k > 2) v |= B[o + 2 * n + i] << 16; a += (v >>> 1) ^ -(v & 1); out[i] = a; } o += n * k; };
  for (const M of head.m) { const parts = models[M.n] = {}; for (const p of M.p) {
    const n = p.v, t = new Int32Array(n), pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), uv = new Float32Array(n * 2), col = new Uint8Array(n * 4), box = new THREE.Box3();
    for (let c = 0; c < 3; c++) { zz(n, 3, t); for (let i = 0; i < n; i++) pos[i * 3 + c] = p.o[c] + t[i] * p.s; }
    const u = new Int32Array(n), w = new Int32Array(n); zz(n, 1, u); zz(n, 1, w); for (let i = 0; i < n; i++) { let x = (u[i] - 64) / 63, y = (w[i] - 64) / 63; const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const a = x; x = (1 - Math.abs(y)) * (x >= 0 ? 1 : -1); y = (1 - Math.abs(a)) * (y >= 0 ? 1 : -1); } const l = 127 / Math.hypot(x, y, z); nor[i * 4] = Math.round(x * l); nor[i * 4 + 1] = Math.round(y * l); nor[i * 4 + 2] = Math.round(z * l); }
    for (let c = 0; c < 2; c++) { zz(n, 3, t); for (let i = 0; i < n; i++) uv[i * 2 + c] = t[i] / p.u; }
    for (let i = 0; i < n; i++) { const k = (B[o + i] | B[o + n + i] << 8) * 3; col[i * 4] = p.c[k]; col[i * 4 + 1] = p.c[k + 1]; col[i * 4 + 2] = p.c[k + 2]; col[i * 4 + 3] = B[o + 2 * n + i] * 255 / 252; } o += n * 3;
    const m = p.i, ix = n > 65535 ? new Uint32Array(m) : new Uint16Array(m); let hw = 0; for (let i = 0; i < m; i++) { const v = B[o + i] | B[o + m + i] << 8 | B[o + 2 * m + i] << 16, a = hw - ((v >>> 1) ^ -(v & 1)); ix[i] = a; if (a >= hw) hw = a + 1; } o += m * 3;
    const g = parts[p.m] = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 4, true)); g.setIndex(new THREE.BufferAttribute(ix, 1)); g.computeBoundingBox(); g.computeBoundingSphere();
  } }
  return { models, x: head.x };
}
