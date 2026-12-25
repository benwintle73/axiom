// Many copies of a few shapes standing still (trees, rocks). Each copy is drawn as finely as `level` asks for, and only where it can be seen:
// one set of meshes for the eye, nearest first, so that what stands behind is not worked out for nothing; another for the sun's shadow maps, filled anew for every map.
import * as THREE from 'three';
// `sun` may name another shape for the shadow of one, or none (-1). A part's `solo` is a material that writes its own depth: worn, and `pre` left out, while G.lean.
// kinds: [{ items: [{ m: Matrix4, x, y, z: middle, r: radius around it }], shapes: [finest … coarsest][{ geo, mat }] }]
export function createField(G, name, kinds, { level, casts = () => true, step = 1, sun = l => l }) {
  const group = new THREE.Group(), fr = new THREE.Frustum(), pm = new THREE.Matrix4(); let last = null, was = null; group.name = name + 's';
  for (const k of kinds) {
    const mk = shadow => k.shapes.map((parts, l) => parts.map(({ geo, mat }) => { const o = new THREE.InstancedMesh(geo, mat, Math.max(1, k.items.length)); o.name = name + l; o.frustumCulled = false; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); if (shadow) { o.castShadow = true; o.receiveShadow = false; o.layers.set(11); if (!casts(l)) return null; } else o.receiveShadow = true; group.add(o); return o; }).filter(Boolean));
    // cut-out leaves: first only their depth, cheaply, so that the costly light is worked out once per pixel and not once per leaf behind leaf
    k.pre = k.shapes.map(parts => parts.map(({ geo, pre }) => { if (!pre) return null; const o = new THREE.InstancedMesh(geo, pre, Math.max(1, k.items.length)); o.name = name + 'Pre'; o.frustumCulled = false; o.renderOrder = -50; group.add(o); return o; }));
    k.eye = mk(false); k.pre.forEach((ps, l) => ps.forEach((o, w) => { if (o) { o.instanceMatrix = k.eye[l][w].instanceMatrix; const s = k.shapes[l][w]; if (s.solo) o.userData.solo = [k.eye[l][w], s.mat, s.solo]; } })); k.sun = mk(true); k.pick = k.shapes.map(() => []); for (const a of k.items) a.l = -1;
  }
  const put = (meshes, picks) => meshes.forEach((parts, l) => { const a = picks[l], n = a.length; parts.forEach((o, w) => { o.count = n; o.visible = n > 0; if (!n) return; const M = o.instanceMatrix, A = M.array; if (w) A.set(parts[0].instanceMatrix.array.subarray(0, n * 16)); else for (let i = 0; i < n; i++) a[i].m.toArray(A, i * 16); M.clearUpdateRanges(); M.addUpdateRange(0, n * 16); M.needsUpdate = true; }); });
  const near = (a, b) => a.d - b.d;
  return { group, items: kinds.flatMap(k => k.items),
    // which shape each copy takes from here
    update(force) { const c = G.camera.position; if (last && !force && was === G.lean && last.distanceToSquared(c) < step * step) return; if (was !== G.lean) { was = G.lean; for (const k of kinds) for (const ps of k.pre) for (const o of ps) if (o?.userData.solo) { const [e, a, b] = o.userData.solo; e.material = was ? b : a; } } last = (last || new THREE.Vector3()).copy(c); for (const k of kinds) for (const a of k.items) a.l = level(a, c); },
    // for the eye. No camera: everything
    view(cam) {
      if (!last) this.update(true); const c = (cam || G.camera).position; if (cam) fr.setFromProjectionMatrix(pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const P = fr.planes;
      for (const k of kinds) { for (const q of k.pick) q.length = 0; for (const a of k.items) { if (cam) { let on = true; for (let i = 0; i < 6 && on; i++) { const n = P[i].normal; on = n.x * a.x + n.y * a.y + n.z * a.z + P[i].constant > -a.r; } if (!on) continue; } a.d = (a.x - c.x) ** 2 + (a.z - c.z) ** 2; k.pick[a.l].push(a); } for (const q of k.pick) q.sort(near); put(k.eye, k.pick); k.pre.forEach((ps, l) => { for (const o of ps) if (o) { o.count = k.pick[l].length; o.visible = o.count > 0 && !(was && o.userData.solo); } }); }
    },
    // for one of the sun's maps: a box along its light
    shade(cam) {
      if (!last) this.update(true); const e = cam.matrixWorldInverse.elements, w = cam.right, h = cam.top;
      for (const k of kinds) { for (const q of k.pick) q.length = 0; for (const a of k.items) if (Math.abs(e[0] * a.x + e[4] * a.y + e[8] * a.z + e[12]) < w + a.r && Math.abs(e[1] * a.x + e[5] * a.y + e[9] * a.z + e[13]) < h + a.r) k.pick[sun(a.l)]?.push(a); put(k.sun, k.pick); }
    },
    all() { if (!last) this.update(true); for (const k of kinds) { for (const q of k.pick) q.length = 0; for (const a of k.items) k.pick[sun(a.l)]?.push(a); put(k.sun, k.pick); } } };
}
