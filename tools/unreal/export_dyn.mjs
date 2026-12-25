// Everything that moves in the chapter, one mesh per name the live link uses. Machines are cut into their rigid parts, one per bone; hands keep their skin weights.
import fs from 'fs'; const D = process.env.UE_DIR || '/tmp/claude-0/s/231039325608/scratchpad/unreal/', O = D + 'dyn/'; fs.rmSync(O, { recursive: true, force: true }); fs.mkdirSync(O, { recursive: true });
export default async ({ ev }) => {
  const info = await ev(async () => {
    const { catalog } = await import('/src/unreal/catalog.js'), G = __G; G.test.start(1); G.test.step(.3); const C = catalog(G), L = [], blobs = window.__blobs = []; let off = 0;
    const put = a => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); blobs.push(u); const r = [off, a.length]; off += u.length; return r; }, url = t => t?.image?.src || t?.image?.currentSrc || '';
    const mat = m => ({ name: m.name, type: m.type, color: m.color?.toArray(), emissive: m.emissive?.toArray(), ei: m.emissiveIntensity, rough: m.roughness, metal: m.metalness, opacity: m.opacity, transparent: m.transparent, additive: m.blending === 2, alphaTest: m.alphaTest, side: m.side, vc: !!m.vertexColors, clearcoat: m.clearcoat, normalScale: m.normalScale?.toArray(), flipY: m.map?.flipY, tex: Object.fromEntries(['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'aoMap'].filter(k => m[k]).map(k => [k, url(m[k]).replace(/.*\/assets\//, '').replace(/\?.*/, '')])) });
    const full = (a, n) => { const f = new Float32Array(a.count * n); for (let i = 0; i < a.count; i++) for (let j = 0; j < n; j++) f[i * n + j] = j < a.itemSize ? a.getComponent(i, j) : 1; return f; };
    const emit = (key, g, m, extra = {}, pick = null) => { const A = g.attributes, ix = g.index ? g.index.array : Uint32Array.from({ length: A.position.count }, (_, i) => i); let idx = [], map = null, back = null;
      if (pick) { map = new Int32Array(A.position.count).fill(-1); back = []; for (let t = 0; t < ix.length; t += 3) if (pick(ix[t])) for (let k = 0; k < 3; k++) { const v = ix[t + k]; if (map[v] < 0) { map[v] = back.length; back.push(v); } idx.push(map[v]); } if (!idx.length) return; } else idx = ix;
      const get = (a, n) => { if (!a) return null; const f = full(a, n); if (!back) return put(f); const r = new Float32Array(back.length * n); back.forEach((v, i) => { for (let j = 0; j < n; j++) r[i * n + j] = f[v * n + j]; }); return put(r); };
      L.push({ key, mat: mat(m), pos: get(A.position, 3), nrm: get(A.normal, 3), uv: get(A.uv, 2), col: get(A.color, 4), idx: put(Uint32Array.from(idx)), ...extra }); };
    const seen = new Set(), once = (k, f) => { if (!seen.has(k)) { seen.add(k); f(); } };
    for (const e of [...C.movers, ...C.insts]) once(e.key, () => emit(e.key, e.o.geometry, [].concat(e.o.material)[0], { lens: !!e.lens }));
    for (const e of C.skins) once(e.key, () => { const si = e.o.geometry.attributes.skinIndex; for (let b = 0; b < e.body.n; b++) emit(`${e.key}_b${b}`, e.o.geometry, e.mat, { bone: b }, v => si.getX(v) === b); });
    const h = C.hands[0].o, a = h.geometry.attributes; emit('hand', h.geometry, h.material, { skin: put(new Uint8Array(full(a.skinIndex, 4))), weight: put(full(a.skinWeight, 4)) });
    return { bytes: off, list: L, spots: G.weapons.fx.air.spots.map(v => v.toArray()), bones: Object.fromEntries(C.skins.map(e => [e.kind, e.body.rig.names])) };
  });
  const buf = Buffer.alloc(info.bytes); let at = 0; for (;;) { const s = await ev(k => { let r = ''; const B = __blobs.splice(0, 24); if (!B.length) return null; const n = B.reduce((a, b) => a + b.length, 0), u = new Uint8Array(n); let o = 0; for (const b of B) { u.set(b, o); o += b.length; } for (let i = 0; i < n; i += 32768) r += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(r); }, 0); if (s === null) break; const b = Buffer.from(s, 'base64'); b.copy(buf, at); at += b.length; }
  fs.writeFileSync(O + 'dyn.bin', buf); fs.writeFileSync(O + 'dyn.json', JSON.stringify(info)); console.log('DYN', info.list.length, 'meshes', at, info.bytes, 'fires', info.spots.length);
};
