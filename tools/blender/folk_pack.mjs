// People for chapter 2, step 5: detail levels (light ones reuse the vertices of the full one) and the two files the game loads.
// node folk_pack.mjs in_dir   -> assets/models/folk.bin, folk_lo.bin
import fs from 'fs'; import path from 'path'; import zlib from 'zlib'; import { fileURLToPath } from 'url'; import { MeshoptSimplifier as MS } from '../../vendor/addons/libs/meshopt_simplifier.module.js';
await MS.ready; const dir = process.argv[2], root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), meta = JSON.parse(fs.readFileSync(dir + '/folk.json')), Q = .0001;
const SETS = { folk: [[.70, .003], [.40, .004], [.13, .02]], folk_lo: [[.44, .004], [.13, .02]] };
for (const [name, L] of Object.entries(SETS)) {
  const chunks = [], people = {}; let off = 0, T = []; const push = b => { const o = off; chunks.push(b); off += b.length; return o; };
  const delta = (a, n, k) => { const o = Buffer.alloc(n * k * 2), H = n * k; for (let c = 0; c < k; c++) { let p = 0; for (let i = 0; i < n; i++) { const v = a[i * k + c], d = (v - p) << 16 >> 16, z = ((d << 1) ^ (d >> 15)) & 0xffff, q = c * n + i; o[q] = z & 255; o[H + q] = z >> 8; p = v; } } return o; };
  for (const [id, m] of Object.entries(meta.people)) {
    const vb = fs.readFileSync(`${dir}/${id}.v`), V = new Float32Array(vb.buffer, vb.byteOffset, vb.length / 4), fb = fs.readFileSync(`${dir}/${id}.f`), F = new Uint32Array(new Uint32Array(fb.buffer, fb.byteOffset, fb.length / 4)), n = m.nv, S = 16, pos = new Float32Array(n * 3), att = new Float32Array(n * 5); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) pos[i * 3 + k] = V[i * S + k]; for (let k = 0; k < 5; k++) att[i * 5 + k] = V[i * S + 3 + k]; }
    const lods = L.map(([r, e]) => { if (r === 1 || r > .6 && (id === "pip" || id === "teo")) return F; const want = Math.floor(F.length * (r === .44 && (id === "pip" || id === "teo") ? .66 : r) / 3) * 3; let [ix] = MS.simplifyWithAttributes(F, pos, 3, att, 5, [.12, .12, .12, .6, .6], null, want, e * 4, []); if (ix.length > want * 1.15) [ix] = MS.simplifySloppy(F, pos, 3, null, want, .2); return ix; });
    // vertices in the order they are used
    const re = new Int32Array(n).fill(-1), ord = []; for (const ix of [...lods]) for (const v of ix) if (re[v] < 0) { re[v] = ord.length; ord.push(v); } const nv = ord.length, p = [], nn = [], uv = [], w = [], j = [];
    for (const v of ord) { const o = v * S; for (let k = 0; k < 3; k++) p.push(Math.round(V[o + k] / Q / 3)); let [x, y, z] = V.subarray(o + 3, o + 6), l = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; x /= l; y /= l; if (z < 0) { const a = (1 - Math.abs(y)) * Math.sign(x || 1), b = (1 - Math.abs(x)) * Math.sign(y || 1); x = a; y = b; } nn.push(Math.round(x * 127), Math.round(y * 127)); uv.push(Math.round(V[o + 6] * 8191), Math.round(V[o + 7] * 8191)); const ws = [0, 1, 2, 3].map(k => Math.round(V[o + 8 + k] * 31) * 8), s = ws.reduce((a, b) => a + b); ws[0] += 255 - s; for (let k = 0; k < 4; k++) { w.push(ws[k]); j.push(ws[k] ? V[o + 12 + k] : 0); } }
    const at = { p: push(delta(p, nv, 3)), n: push(delta(nn, nv, 2)), uv: push(delta(uv, nv, 2)), w: push(delta(w, nv, 4)), j: push(delta(j, nv, 4)) }, lod = lods.map(ix => { const a = Array.from(ix, v => re[v]); return [push(delta(a, a.length, 1)), a.length]; });
    people[id] = { nv, at, lod, j: m.j }; T.push(`${id} ${nv}v ${lod.map(l => l[1] / 3).join('/')}`);
  }
  const h = Buffer.from(JSON.stringify({ q: Q * 3, people })), n = Buffer.alloc(4); n.writeUInt32LE(h.length); const out = zlib.gzipSync(Buffer.concat([n, h, ...chunks]), { level: 9 }); fs.writeFileSync(`${root}/assets/models/${name}.bin`, out); console.log(name, (out.length / 1e6).toFixed(3), 'MB\n ', T.join('\n  '));
}
