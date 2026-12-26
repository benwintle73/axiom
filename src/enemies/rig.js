// AXIOM's machines, bodies. Loads one GLB per model and hands out pooled instances.
// Bones are not scene nodes. A pose is world position P[i] + rotation Q[i] (a delta from the bind pose), so
// skin matrix = T(P - root) * R(Q) * T(-bind). That keeps animation, IK and wrecks in one simple space. A hidden bone gets a zero matrix: its part is not there.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { wear } from './wear.js';
// The first 21 bones of anything on two legs, in this order. B: their numbers
const NAMES = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR', 'gun', 'mag'];
export const B = Object.fromEntries(NAMES.map((n, i) => [n, i]));
// s: how much larger than drawn. Poses, feet and wrecks live in the unscaled "model space"; root positions, muzzle and eye are world space.
// plates: parts that can be missing or torn off: [parent bone, outward direction, half thickness when it lies on the floor]. far: how much the lights are fattened on the far model
export const SPECS = {
  sentinel: {
    s: 1.03, r: 1.3, wide: 1.04, blade: -.56, muzzle: [0, .033, -.51], far: .0065,
    plates: { bib: ['chest', [0, 0, -1], .06], padL: ['clavL', [-1, 0, 0], .05], padR: ['clavR', [1, 0, 0], .05], cuisL: ['thighL', [-.3, 0, -1], .05], cuisR: ['thighR', [.3, 0, -1], .05], eyeL: ['head', [0, 0, -1], .01], plate: ['head', [0, 0, -1], .06], shield: [null, [0, 0, -1], .06], long: ['gun', [0, 0, -1], .03], drum: ['chest', [0, 0, 1], .05], mast: ['chest', [0, 1, 0], .03] },
  },
  mercer: { s: 1, r: 1.3, wide: 1, blade: -.5, muzzle: [0, .030, -.49], far: .005, plates: { bib: ['chest', [0, 0, -1], .05], padL: ['clavL', [-1, 0, 0], .04], padR: ['clavR', [1, 0, 0], .04], cuisL: ['thighL', [-.3, 0, -1], .05], cuisR: ['thighR', [.3, 0, -1], .05], eyeL: ['head', [0, 0, -1], .01], armR: ['farmR', [.7, 0, -.7], .04] } }, // chapter 9 only
  scout: { s: 1.35, r: .5, far: .006, plates: { shade: ['body', [0, 1, 0], .03], legs: ['body', [0, -1, 0], .1] } },
  hunter: { s: 1.16, r: 1.1, far: .005, plates: { scapL: ['body', [-1, .2, 0], .03], scapR: ['body', [1, .2, 0], .03], back: ['rump', [0, 1, 0], .04] } },
  stalker: { s: 1, r: 1.55, far: .004, plates: { back: ['body', [0, 1, 0], .04], hip: ['rump', [0, 1, 0], .04] } }, // chapter 3 only
  architect: { s: 1.5, r: 1.5, far: .004, plates: { scapL: ['body', [-1, .2, 0], .03], scapR: ['body', [1, .2, 0], .03], back: ['rump', [0, 1, 0], .04] } }, // chapter 4 only
  reaper: {
    s: 2.12, r: 1.35, wide: 1.5, blade: 0, muzzle: [0, 0, -.5], far: .004,
    plates: { irisL: ['chest', [0, 0, -1], .02], irisR: ['chest', [0, 0, -1], .02], padL: ['clavL', [-1, 0, 0], .07], padR: ['clavR', [1, 0, 0], .07], cuisL: ['thighL', [0, 0, -1], .06], cuisR: ['thighR', [0, 0, -1], .06], greaveL: ['shinL', [0, 0, -1], .06], greaveR: ['shinR', [0, 0, -1], .06] },
    doll: { HD: [0, 1.66, .05], PK: [0, 1.40, .22], TL: [-.19, .035, -.20], TR: [.19, .035, -.20], rad: { HL: .15, HR: .15, SP: .17, SL: .17, SR: .17, NK: .16, HD: .06, PK: .10, EL: .09, ER: .09, WL: .08, WR: .08, KL: .11, KR: .11, AL: .09, AR: .09 } },
  },
};
const RED = new THREE.Color(1, .050, .018), ICE = new THREE.Color(.025, .40, 1), CALM = new THREE.Color(1, .93, .82), HEAT = new THREE.Color(1, .16, .022), v3 = a => new THREE.Vector3(...a);

export async function loadRig(G, kind, file = kind) {
  const spec = SPECS[kind] || SPECS.sentinel, url = `${G.assetBase}models/enemy_${file}`, [gltf, col, orm, nrm] = await Promise.all([new GLTFLoader().loadAsync(url + '.glb'), tex(url + '_col', true), tex(url + '_orm'), tex(url + '_nrm')]);
  const meshes = []; let mech = null; gltf.scene.traverse(o => { if (o.isSkinnedMesh) meshes.push(o); if (o.userData?.mech) mech = JSON.parse(o.userData.mech); });
  const names = mech.bones, idx = Object.fromEntries(names.map((n, i) => [n, i])), src = meshes[0].skeleton, bind = [], m = new THREE.Matrix4();
  for (const n of names) { const i = src.bones.findIndex(b => b.name === n); if (i < 0) throw new Error(`enemy_${kind}.glb has no bone ${n}`); m.copy(src.boneInverses[i]).invert(); bind.push(new THREE.Vector3().setFromMatrixPosition(m)); }
  const remap = src.bones.map(b => names.indexOf(b.name)), at = names.map(n => v3(mech.at[n])), lod = [{}, {}];
  for (const s of meshes) {
    const g = s.geometry, j = g.attributes.skinIndex, a = new Uint8Array(j.count * 4); for (let i = 0; i < j.count; i++) for (let k = 0; k < 4; k++) a[i * 4 + k] = Math.max(0, remap[j.getComponent(i, k)]);
    g.setAttribute('skinIndex', new THREE.BufferAttribute(a, 4)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 9);
    let q = s, l1 = false; while (q) { if (/lod1/i.test(q.name)) l1 = true; q = q.parent; } lod[l1 ? 1 : 0][/glow/i.test(s.material.name) ? 'glow' : /heat/i.test(s.material.name) ? 'heat' : 'body'] = s;
  }
  // beyond 13 m the lights are fatter, or they fall between the pixels
  for (const k of ['glow', 'heat']) { const s = lod[1][k]; if (!s) continue; const P = s.geometry.attributes.position, n = s.geometry.attributes.normal, F = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { F[i * 3] = P.getX(i) + n.getX(i) * spec.far; F[i * 3 + 1] = P.getY(i) + n.getY(i) * spec.far; F[i * 3 + 2] = P.getZ(i) + n.getZ(i) * spec.far; } s.geometry.setAttribute('position', new THREE.BufferAttribute(F, 3)); }
  const an = Math.min(8, G.renderer.capabilities.getMaxAnisotropy()); for (const t of [col, orm, nrm]) t.anisotropy = an;
  const mat = new THREE.MeshStandardMaterial({ name: 'machine', map: col, normalMap: nrm, aoMap: orm, roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 1, emissive: 0xc8d4e8, emissiveMap: col, emissiveIntensity: .022 }), far = mat.clone(); far.emissiveIntensity = .17; far.normalScale.multiplyScalar(.35); far.roughness = 1.35; far.envMapIntensity = .7; // calm highlights far away: a shape, not sparkle
  if (!G.mobile && G.settings.quality !== 'low' && !/^(mercer|hunter9|bench|week)$/.test(file) && (G.chapter !== 12 || kind === 'old')) await wear(G, mat, kind, spec.s);
  const glow = new THREE.MeshStandardMaterial({ name: 'machine_glow', color: 0x100404, roughness: .35, metalness: 0, emissive: ICE.clone(), emissiveIntensity: 3 }), heat = glow.clone(); heat.name = 'machine_heat'; heat.emissive.copy(HEAT);
  const hand = s => { const a = mech['hand_' + s]; if (!a) return new THREE.Quaternion(); const f = i => new THREE.Vector3(a[i], a[i + 2], -a[i + 1]); return new THREE.Quaternion().setFromRotationMatrix(basis(f(0), f(3))).invert(); }; // blender -> three axes
  return { kind, spec, s: spec.s, names, idx, bind, at, mech, lod, mat, far, glow, heat, handL: hand('L'), handR: hand('R') };
}
async function tex(u, srgb) { const t = await new THREE.TextureLoader().loadAsync(u + '.webp'); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; } // separate files, so that phones get the half-size copies
// rotation whose columns are (f, u, f x u). Handedness is fixed so left and right hands both work.
const _m = new THREE.Matrix4(), _w = new THREE.Vector3();
export function basis(f, u) { return _m.makeBasis(f, u, _w.crossVectors(f, u)); }

class PoseSkeleton extends THREE.Skeleton { // uploads what the animator wrote; ignores bone nodes
  update() { if (this.dirty && this.boneTexture) { this.boneTexture.needsUpdate = true; this.dirty = false; } }
}
export class Body { // one pooled machine: two detail levels, two or three draw calls each (shell, lights, core)
  constructor(rig, scene) {
    const n = this.n = rig.names.length; this.rig = rig; this.s = rig.s; this.P = rig.bind.map(b => b.clone()); this.Q = rig.bind.map(() => new THREE.Quaternion()); this.gone = new Uint8Array(n); this.root = new THREE.Vector3();
    const bones = rig.names.map(q => { const b = new THREE.Bone(); b.name = q; return b; }); this.skel = new PoseSkeleton(bones, bones.map(() => new THREE.Matrix4())); this.skel.computeBoneTexture(); this.skel.dirty = true;
    const own = m => { m = m.clone(); m.userData.noWet = true; return m; }; this.glowMat = own(rig.glow); this.heatMat = rig.lod[0].heat ? own(rig.heat) : null; this.sphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), rig.spec.r); this.lods = [];
    rig.lod.forEach((L, i) => {
      const mk = (s, m, lit) => { const o = new THREE.SkinnedMesh(s.geometry, m); o.bindMode = 'detached'; o.bind(this.skel, new THREE.Matrix4()); o.boundingSphere = this.sphere; o.matrixAutoUpdate = false; o.castShadow = o.receiveShadow = !!lit; o.visible = false; o.name = 'enemy'; scene.add(o); return o; };
      const set = [mk(L.body, i ? rig.far : rig.mat, true), mk(L.glow, this.glowMat)]; if (this.heatMat) set.push(mk(L.heat, this.heatMat)); this.lods.push(set);
    });
    this.base = 0; /* height of the floor it stands on, where floors are stacked: P and Q know nothing of it */ this.lod = -1; this.ember = 3; this.heat = 0; this.calm = 0; this.hot = -1; this.hue = this.hueWas = null; // hue: another colour for its lights (a machine that changed sides)
  }
  show(l) { if (l === this.lod) return; this.lod = l; for (let i = 0; i < 2; i++) for (const m of this.lods[i]) m.visible = i === l; }
  glow(v) { this.ember = v; } // base brightness, scaled for distance by enemies.js
  // k: brightness for the distance. calm 0..1: from AXIOM's colours to a soft lamp white. Its lights are blue, and turn red as they flare: that is a shot, a leap or a blow on its way
  boost(k, calm = 0) { this.glowMat.emissiveIntensity = this.ember * k * (1 - .45 * calm); if (this.heatMat) this.heatMat.emissiveIntensity = this.heat * k; const hot = this.hue ? 0 : Math.round(Math.min(1, Math.max(0, (this.ember - 4.4) / 2.4)) * 12) / 12; if (calm !== this.calm || this.hue !== this.hueWas || hot !== this.hot) { this.calm = calm; this.hot = hot; const h = this.hueWas = this.hue; this.glowMat.emissive.lerpColors(ICE, RED, hot); if (h) this.glowMat.emissive.copy(h); this.glowMat.emissive.lerp(CALM, calm); this.heatMat?.emissive.lerpColors(h || HEAT, CALM, calm); } }
  // write skin matrices from P/Q (model space), then place and scale the whole machine at the root
  commit(root, sink = 0) {
    this.root.copy(root); const a = this.skel.boneMatrices, bind = this.rig.bind, S = this.s, rx = root.x / S, ry = root.y / S, rz = root.z / S;
    for (let i = 0; i < this.n; i++) {
      const o = i * 16; if (this.gone[i]) { a.fill(0, o, o + 15); a[o + 13] = -9; a[o + 15] = 1; continue; }
      const q = this.Q[i], p = this.P[i], b = bind[i], x = q.x, y = q.y, z = q.z, w = q.w, x2 = x + x, y2 = y + y, z2 = z + z, xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2;
      const a0 = 1 - yy - zz, a1 = xy + wz, a2 = xz - wy, a4 = xy - wz, a5 = 1 - xx - zz, a6 = yz + wx, a8 = xz + wy, a9 = yz - wx, a10 = 1 - xx - yy;
      a[o] = a0; a[o + 1] = a1; a[o + 2] = a2; a[o + 3] = 0; a[o + 4] = a4; a[o + 5] = a5; a[o + 6] = a6; a[o + 7] = 0; a[o + 8] = a8; a[o + 9] = a9; a[o + 10] = a10; a[o + 11] = 0;
      a[o + 12] = p.x - rx - (a0 * b.x + a4 * b.y + a8 * b.z); a[o + 13] = p.y - ry - (a1 * b.x + a5 * b.y + a9 * b.z); a[o + 14] = p.z - rz - (a2 * b.x + a6 * b.y + a10 * b.z); a[o + 15] = 1;
    }
    this.skel.dirty = true; const h = this.P[0]; this.sphere.center.set(h.x - rx, h.y - ry, h.z - rz);
    for (const L of this.lods) for (const m of L) { m.matrix.makeScale(S, S, S).setPosition(root.x, root.y - sink + this.base, root.z); m.matrixWorld.copy(m.matrix); }
  }
}
