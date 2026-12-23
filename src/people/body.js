// People, bodies: one file with everybody in it, one atlas, one material. A person is one skinned draw per pass (two detail levels, one shown).
// As with the machines, bones are not scene nodes: the animator writes a position P[i] and a turn Q[i] (from the bind pose) for every bone, in the person's own space (faces -Z, right +X, Y up).
import * as THREE from 'three';
export const HUM = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR', 'skFL', 'skL', 'skBL', 'skBR', 'skR', 'skFR', 'tail', 'tail2', 'prop'];
export const B = Object.fromEntries(HUM.map((n, i) => [n, i])), N = HUM.length;
const gunzip = async b => { const h = new Uint8Array(b, 0, 2); return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; };
// streams are stored as the difference from the vertex before, low bytes first and then high bytes, which gzip likes (tools/blender/folk_pack.mjs)
function undelta(u8, o, n, k) { const r = new Int16Array(n * k), L = n * k; for (let c = 0; c < k; c++) { let v = 0; for (let i = 0; i < n; i++) { const q = c * n + i, z = u8[o + q] | u8[o + L + q] << 8; v = (v + ((z >>> 1) ^ -(z & 1))) << 16 >> 16; r[i * k + c] = v; } } return r; }
export async function loadFolk(G, name = 'folk') { // name: chapter 3 brings a second file with people of its own
  const light = G.mobile || G.settings.quality === 'low', [raw, ...tx] = await Promise.all([fetch(`${G.assetBase}models/${name}${light ? '_lo' : ''}.bin`).then(r => { if (!r.ok) throw new Error(name + '.bin ' + r.status); return r.arrayBuffer(); }).then(gunzip), ...['col', 'orm', 'nrm'].map(async k => { const t = await new THREE.TextureLoader().loadAsync(`${G.assetBase}textures/${name}_${k}.webp`); t.flipY = false; t.colorSpace = k === 'col' ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = Math.min(8, G.renderer.capabilities.getMaxAnisotropy()); return t; })]);
  const u8 = new Uint8Array(raw), hl = new DataView(raw).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + hl))), base = 4 + hl, people = {};
  for (const [id, m] of Object.entries(head.people)) {
    const n = m.nv, at = k => base + m.at[k], p = undelta(u8, at('p'), n, 3), nn = undelta(u8, at('n'), n, 2), uv = undelta(u8, at('uv'), n, 2), w = undelta(u8, at('w'), n, 4), jo = undelta(u8, at('j'), n, 4), N3 = new Int8Array(n * 4), W = new Uint8Array(n * 4), J = new Uint8Array(n * 4), PF = new Float32Array(n * 3), UV = new Uint16Array(n * 2);
    for (let i = 0; i < n; i++) { let x = nn[i * 2] / 127, y = nn[i * 2 + 1] / 127, z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const a = (1 - Math.abs(y)) * Math.sign(x || 1), b = (1 - Math.abs(x)) * Math.sign(y || 1); x = a; y = b; } const l = 127 / Math.hypot(x, y, z); N3[i * 4] = x * l; N3[i * 4 + 1] = y * l; N3[i * 4 + 2] = z * l; for (let k = 0; k < 4; k++) { W[i * 4 + k] = w[i * 4 + k]; J[i * 4 + k] = jo[i * 4 + k]; } for (let k = 0; k < 3; k++) PF[i * 3 + k] = p[i * 3 + k] * head.q; UV[i * 2] = uv[i * 2] * 8; UV[i * 2 + 1] = uv[i * 2 + 1] * 8; }
    const att = { position: new THREE.BufferAttribute(PF, 3), normal: new THREE.BufferAttribute(N3, 4, true), uv: new THREE.BufferAttribute(UV, 2, true), skinIndex: new THREE.BufferAttribute(J, 4), skinWeight: new THREE.BufferAttribute(W, 4, true) };
    const lod = m.lod.map(([o, c]) => { const g = new THREE.BufferGeometry(); for (const k in att) g.setAttribute(k, att[k]); const ix = new Uint16Array(c), b0 = base + o; let v = 0; for (let i = 0; i < c; i++) { const z = u8[b0 + i] | u8[b0 + c + i] << 8; v = (v + ((z >>> 1) ^ -(z & 1))) & 0xffff; ix[i] = v; } g.setIndex(new THREE.BufferAttribute(ix, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 1.6); return g; });
    const V3 = k => new THREE.Vector3(...m.j[k]); people[id] = { id, bind: HUM.map(b => m.j[b] ? V3(b) : new THREE.Vector3()), k: { knkL: V3('knkL'), knkR: V3('knkR'), palmL: V3('palmL'), palmR: V3('palmR'), crown: V3('crown'), eye: V3('eyeL').add(V3('eyeR')).multiplyScalar(.5) }, lod, prop: !!m.j.prop };
  }
  const [col, orm, nrm] = tx, mat = new THREE.MeshStandardMaterial({ name: 'folk', map: col, normalMap: nrm, aoMap: orm, roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 1, side: THREE.DoubleSide, envMapIntensity: .8 }); mat.userData.noWet = true;
  // a weave under the atlas, so that cloth is still cloth at arm's length. Only where the atlas says "rough"
  const weave = makeWeave(); mat.onBeforeCompile = sh => { sh.uniforms.uWeave = { value: weave }; sh.fragmentShader = 'uniform sampler2D uWeave;\n' + sh.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{ vec2 q = vMapUv * 760.; float k = smoothstep(.74, .88, roughnessFactor) * smoothstep(3.6, 1.0, length(vViewPosition)); if (k > .01) { vec2 w = texture2D(uWeave, q).xy * 2. - 1.; normal = normalize(normal + tbn * vec3(w * .34 * k, 0.)); diffuseColor.rgb *= 1. - k * .30 * (texture2D(uWeave, q).z - .4); } }'); }; mat.customProgramCacheKey = () => 'folk';
  return { people, mat };
}
function makeWeave() { // over-under threads, a little uneven
  const S = 64, d = new Uint8Array(S * S * 4), h = new Float32Array(S * S), T = 8; let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647, a = Array.from({ length: 16 }, () => .8 + rnd() * .4);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const i = Math.floor(x / T), j = Math.floor(y / T), u = (x % T + .5) / T, v = (y % T + .5) / T, o = (i + j) & 1; h[y * S + x] = (o ? Math.sin(u * Math.PI) * (.6 + .4 * Math.sin(v * Math.PI)) * a[i] : Math.sin(v * Math.PI) * (.6 + .4 * Math.sin(u * Math.PI)) * a[j + 8]) * (.9 + rnd() * .2); }
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const q = (x, y) => h[((y + S) % S) * S + (x + S) % S], i = (y * S + x) * 4; d[i] = 128 + (q(x - 1, y) - q(x + 1, y)) * 110; d[i + 1] = 128 + (q(x, y - 1) - q(x, y + 1)) * 110; d[i + 2] = (1 - Math.min(1, q(x, y))) * 255; d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, S, S); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
class PoseSkeleton extends THREE.Skeleton { update() { if (this.dirty && this.boneTexture) { this.boneTexture.needsUpdate = true; this.dirty = false; } } }
export class FolkBody {
  constructor(src, mat, scene, viewScene) { // viewScene: this one can be carried, and is then drawn like the gun
    this.src = src; this.bind = src.bind; this.P = src.bind.map(v => v.clone()); this.Q = src.bind.map(() => new THREE.Quaternion()); const bones = HUM.map(n => { const b = new THREE.Bone(); b.name = n; return b; }); this.skel = new PoseSkeleton(bones, bones.map(() => new THREE.Matrix4())); this.skel.computeBoneTexture(); this.skel.dirty = true; this.sphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 1.35);
    const mk = (g, sc) => { const o = new THREE.SkinnedMesh(g, mat); o.bindMode = 'detached'; o.bind(this.skel, new THREE.Matrix4()); o.boundingSphere = this.sphere; o.matrixAutoUpdate = false; o.castShadow = o.receiveShadow = true; o.name = 'folk'; sc.add(o); return o; };
    this.lod = src.lod.map(g => mk(g, scene)); this.view = viewScene ? mk(src.lod[0], viewScene) : null; if (this.view) this.view.frustumCulled = false; this.commit();
  }
  show(l) { for (let i = 0; i < this.lod.length; i++) this.lod[i].visible = i === l; if (this.view) this.view.visible = l === 'view'; }
  place(x, y, z, yaw) { for (const m of this.lod) { m.matrix.makeRotationY(yaw).setPosition(x, y, z); m.matrixWorld.copy(m.matrix); } }
  placeM(M) { for (const m of this.lod) { m.matrix.copy(M); m.matrixWorld.copy(M); } }
  commit() {
    const a = this.skel.boneMatrices, bind = this.bind; for (let i = 0; i < N; i++) {
      const o = i * 16, q = this.Q[i], p = this.P[i], b = bind[i], x = q.x, y = q.y, z = q.z, w = q.w, x2 = x + x, y2 = y + y, z2 = z + z, xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2, a0 = 1 - yy - zz, a1 = xy + wz, a2 = xz - wy, a4 = xy - wz, a5 = 1 - xx - zz, a6 = yz + wx, a8 = xz + wy, a9 = yz - wx, a10 = 1 - xx - yy;
      a[o] = a0; a[o + 1] = a1; a[o + 2] = a2; a[o + 3] = 0; a[o + 4] = a4; a[o + 5] = a5; a[o + 6] = a6; a[o + 7] = 0; a[o + 8] = a8; a[o + 9] = a9; a[o + 10] = a10; a[o + 11] = 0; a[o + 12] = p.x - (a0 * b.x + a4 * b.y + a8 * b.z); a[o + 13] = p.y - (a1 * b.x + a5 * b.y + a9 * b.z); a[o + 14] = p.z - (a2 * b.x + a6 * b.y + a10 * b.z); a[o + 15] = 1;
    } if (this.bare) a.fill(0, B.prop * 16, B.prop * 16 + 16); /* what they usually hold is put away */ this.skel.dirty = true; this.sphere.center.copy(this.P[0]); this.sphere.center.y += .1;
  }
}
