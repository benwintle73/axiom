// Shared by every zone: model loader, static merger (material x chunk) and instanced sets.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const v = new THREE.Vector3(), n3 = new THREE.Matrix3(), Y = new THREE.Vector3(0, 1, 0);
export const mat4 = (x, y, z, yaw = 0, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(Y, yaw), new THREE.Vector3(sx, sy, sz));
export const rnd = s => { let a = s | 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
export const isLight = G => G.mobile || G.settings.quality === 'low'; // phones and the low tier load the *_lo models
// models ship gzipped; pass through if the server already decoded them. Returns {model: {material: geometry}}
const inflate = b => { const h = new Uint8Array(b, 0, 2); return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; };
export async function loadModels(G, name) { const r = {}, b = await (await fetch(`${G.assetBase}models/${name}${isLight(G) ? '_lo' : ''}.glb.bin`)).arrayBuffer(); (await new GLTFLoader().parseAsync(await inflate(b), '')).scene.traverse(o => { if (o.isMesh) { const nm = o.parent.type === 'Group' && o.parent.name ? o.parent.name : o.name; (r[nm] ||= {})[o.material.name] = o.geometry; } }); return r; }
const lin = h => new THREE.Color(h).toArray().map(c => Math.sqrt(c)); // '#rrggbb' -> vertex tint
const tints = {}; export const tint = h => tints[h] ||= lin(h);

export class Merger {
  constructor(fold = null) { this.sets = new Map(); this.n = 0; this.fold = fold; } // fold(chunk, material) -> chunk: joins small sets
  // geo: indexed, position f32, normal i8x4n, uv f32, color u8x4n. t: factor for the vertex colour (rgb), seed: added to the alpha of windows so that no two bays burn alike
  add(geo, mat, m, chunk, t = null, seed = 0) {
    const P = geo.attributes.position, N = P.count, pos = new Float32Array(N * 3), src = geo.attributes.normal, nor = new Int8Array(N * 4); n3.getNormalMatrix(m);
    for (let i = 0; i < N; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; v.fromBufferAttribute(src, i).applyMatrix3(n3).normalize(); nor[i * 4] = v.x * 127; nor[i * 4 + 1] = v.y * 127; nor[i * 4 + 2] = v.z * 127; }
    let col = geo.attributes.color.array; if (t || seed) { const c = col; col = new Uint8Array(c.length); for (let i = 0; i < c.length; i++) col[i] = (i & 3) < 3 ? t ? Math.min(255, c[i] * t[i & 3]) : c[i] : seed ? (c[i] + seed) & 255 : c[i]; }
    if (this.fold) chunk = this.fold(chunk, mat); const k = chunk + '|' + mat; let s = this.sets.get(k); if (!s) this.sets.set(k, s = { chunk, mat, parts: [], nv: 0, ni: 0 }); s.parts.push({ pos, nor, uv: geo.attributes.uv.array, col, ix: geo.index.array }); s.nv += N; s.ni += geo.index.count;
  }
  // o: {tint: {material: '#hex' or [r,g,b]}, win: [fire, lit, broken], only: set, skip: set}
  put(lib, m, chunk, o = {}) { const seed = (this.n = (this.n * 73 + 41) & 255) || 7; if (!lib) return console.warn('level: missing model for', chunk); for (const k in lib) { if (o.skip?.includes(k)) continue; let t = o.tint?.[k]; if (typeof t === 'string') t = tint(t); if (k === 'win') t = o.win || [.1, .1, .2]; if (k === 'cglass' && o.win) t = [Math.min(1, .3 + o.win[2]), 1, 1]; this.add(lib[k], o.as?.[k] || k, m, chunk, t, k === 'win' ? seed : 0); } }
  build(materials, groupOf) {
    for (const { chunk, mat, parts, nv, ni } of this.sets.values()) {
      const pos = new Float32Array(nv * 3), nor = new Int8Array(nv * 4), uv = new Float32Array(nv * 2), col = new Uint8Array(nv * 4), ix = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let o = 0, q = 0;
      for (const p of parts) { pos.set(p.pos, o * 3); nor.set(p.nor, o * 4); uv.set(p.uv, o * 2); col.set(p.col, o * 4); for (let i = 0; i < p.ix.length; i++) ix[q++] = o + p.ix[i]; o += p.pos.length / 3; }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 4, true)); g.setIndex(new THREE.BufferAttribute(ix, 1)); g.computeBoundingSphere(); g.computeBoundingBox();
      if (!materials[mat]) console.warn('level: no material', mat); groupOf(chunk).add(finish(new THREE.Mesh(g, materials[mat]), `${chunk}_${mat}`, chunk, mat));
    }
    this.sets.clear();
  }
}
const NOCAST = new Set(['decal', 'glass', 'cglass', 'sign', 'lamp', 'blink', 'screen', 'win']);
export function finish(o, name, chunk, mat) { o.name = name; o.castShadow = !NOCAST.has(mat) && !String(chunk).startsWith('back'); o.receiveShadow = !['sign', 'lamp', 'blink', 'screen'].includes(mat); if (mat === 'decal') o.renderOrder = 1; if (mat === 'glass' || mat === 'cglass') o.renderOrder = 2; o.updateMatrix(); o.matrixAutoUpdate = false; return o; }
export function instanced(geo, material, list, name, chunk, mat, col = false) { // list: [{m: Matrix4, c?: Color}]
  const o = new THREE.InstancedMesh(geo, material, list.length); list.forEach((e, i) => { o.setMatrixAt(i, e.m); if (col) o.setColorAt(i, e.c); }); o.computeBoundingSphere(); return finish(o, name, chunk, mat);
}
