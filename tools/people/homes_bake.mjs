// The people behind the windows, as flip books: whole bodies frozen in a few steps, because at that distance, behind glass, nobody can tell, and both the browser and Unreal can draw a plain mesh.
// usage: node tools/shot.mjs tools/people/homes_bake.mjs --chapter 1 --q low      writes assets/models/homes.bin
import fs from 'fs'; import zlib from 'zlib';
export default async ({ ev }) => {
  const r = await ev(async () => {
    const { loadFolk, FolkBody, B, N } = await import('/src/people/body.js'), { Motion, def, wrap } = await import('/src/people/motion.js'), THREE = await import('three'), G = __G, scene = new THREE.Scene();
    def('lookout', { sp: 5, cp: 5, np: 4, hz: .05, L: { a: [.26, -.10, .46], e: [.8, -.7, .05], f: [.05, .45, .9], p: [-.2, -.1, 1] }, R: { a: [-.20, -.36, .36], e: [.75, -.8, .15], f: [-.9, .3, .2], p: [-.1, .1, 1] } }, 'stand');
    const F = { a: await loadFolk(G, 'folk15'), b: await loadFolk(G, 'folk') }, out = [], CAST = [['woman', 'a', 'nadia'], ['man', 'a', 'tomas'], ['old', 'a', 'elder'], ['child', 'b', 'pip']], q3 = new THREE.Quaternion();
    const pix = m => { const im = m.map.image, c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0); return x.getImageData(0, 0, c.width, c.height); };
    for (const [name, f, id] of CAST) {
      const src = F[f].people[id], mat = F[f].mat, b = new FolkBody(src, mat, scene), m = new Motion(b, id), g = src.lod[src.lod.length - 1], ix = g.index.array, map = new Map(), back = [], idx = []; if (src.prop) b.bare = true;
      const A = g.attributes, V = new THREE.Vector3(), key = i => [A.position.getX(i), A.position.getY(i), A.position.getZ(i), A.uv.getX(i).toFixed(4), A.uv.getY(i).toFixed(4)].join();
      for (let t = 0; t < ix.length; t += 3) { const q = [0, 1, 2].map(k => { const i = ix[t + k], s = key(i); let v = map.get(s); if (v === undefined) { map.set(s, v = back.length); back.push(i); } return v; }); if (q[0] !== q[1] && q[1] !== q[2] && q[0] !== q[2]) idx.push(...q); }
      const P = pix(mat), col = []; for (const i of back) { const x = Math.min(P.width - 1, Math.max(0, A.uv.getX(i) * P.width | 0)), y = Math.min(P.height - 1, Math.max(0, A.uv.getY(i) * P.height | 0)), o = (y * P.width + x) * 4; col.push(P.data[o], P.data[o + 1], P.data[o + 2]); }
      const frames = [], take = () => { b.commit(); const M = b.skel.boneMatrices, r = new Array(back.length * 3); back.forEach((i, n) => { let x = 0, y = 0, z = 0; const px = A.position.getX(i), py = A.position.getY(i), pz = A.position.getZ(i); for (let k = 0; k < 4; k++) { const w = A.skinWeight.getComponent(i, k), o = A.skinIndex.getComponent(i, k) * 16; if (!w) continue; x += w * (M[o] * px + M[o + 4] * py + M[o + 8] * pz + M[o + 12]); y += w * (M[o + 1] * px + M[o + 5] * py + M[o + 9] * pz + M[o + 13]); z += w * (M[o + 2] * px + M[o + 6] * py + M[o + 10] * pz + M[o + 14]); } r[n * 3] = Math.round(x * 4000); r[n * 3 + 1] = Math.round(y * 4000); r[n * 3 + 2] = Math.round(z * 4000); }); frames.push(r); };
      const I = o => ({ vf: 0, vr: 0, speed: 0, wet: 0, lookY: 0, lookP: 0, fear: 0, talk: 0, quick: 9, aimP: 0, hands: 1, tilt: 0, free: false, kick: 0, down: null, ...o }), run = (n, o) => { for (let i = 0; i < n; i++) m.update(I(o), 1 / 60); };
      m.pose(name === 'child' ? 'hug' : 'lookout', 9); m.snap(); run(60, { lookP: -.35 }); take(); // 0 looking out
      m.pose('cower', 7.5); for (let k = 0; k < 7; k++) { run(k < 4 ? 4 : 7, { lookP: -.2, fear: .5 }); take(); } // 1..7 going down
      m.pose('walk', 9); m.snap(); const sp = name === 'old' ? .8 : 1.1; run(200, { vf: sp, speed: sp }); { let p0 = m.ph, k = 0, want = Math.ceil(p0 * 8) / 8; for (let i = 0; i < 4000 && k < 8; i++) { const a = m.ph; m.update(I({ vf: sp, speed: sp }), 1 / 240); const w = (want + k / 8) % 1, d = (m.ph - a + 1) % 1, e = (w - a + 1) % 1; if (e <= d) { take(); k++; } } } // 8..15 one stride
      out.push({ name, h: src.k.crown.y, idx, col, frames, sp });
    }
    return out;
  });
  const parts = [], head = { q: 1 / 4000, people: [] }; let at = 0; const push = b => { const o = at; parts.push(b); at += b.length; return o; };
  const split = (a, n, k) => { const b = Buffer.alloc(n * k * 2); for (let c = 0; c < k; c++) { let v = 0; for (let i = 0; i < n; i++) { const x = a[i * k + c], d = x - v; v = x; const z = ((d << 1) ^ (d >> 31)) & 0xffff; b[c * n + i] = z & 255; b[n * k + c * n + i] = z >> 8; } } return b; };
  for (const p of r) { const nv = p.col.length / 3, o = { name: p.name, h: p.h, sp: p.sp, nv, ni: p.idx.length, idx: push(split(p.idx, p.idx.length, 1)), col: push(Buffer.from(p.col)), frames: [] }; p.frames.forEach((f, i) => { const g = i ? f.map((v, k) => v - p.frames[i - 1][k]) : f; o.frames.push(push(split(g, nv, 3))); }); head.people.push(o); console.log(p.name, p.h.toFixed(2), 'verts', nv, 'tris', p.idx.length / 3, 'frames', p.frames.length); }
  const h = Buffer.from(JSON.stringify(head)), l = Buffer.alloc(4); l.writeUInt32LE(h.length); const z = zlib.gzipSync(Buffer.concat([l, h, ...parts]), { level: 9 }); fs.mkdirSync('shots', { recursive: true }); fs.writeFileSync('shots/homes.bin', z); console.log('homes.bin', z.length);
};
