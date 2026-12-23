// Chapter 2, inner places: road tunnel, the insides of three homes, school hall, the lift at both ends of its ride, the roof, what lies drowned below it, and the boats. Models: tools/blender/si_*.py (world coordinates, except lift, boats and what stands below).
// Chunks are hidden when the fog hides them. The lighting module bakes shadow maps from whatever is visible, so every chunk also has one position-only stand-in that is always there but only drawn into shadow maps.
import * as THREE from 'three';
import { Merger, loadModels, mat4, isLight } from '../../build.js';
import { insideMaterials } from './materials.js';
const NEAR = 47, WATER = -8, GROUND = new Set(['floor', 'roof', 'road']), CAST = new Set(['wall', 'coat', 'wood', 'steel', 'cloth', 'gloss', 'dark', 'print', 'stone', 'conc', 'concrete', 'tile', 'paper', 'solar', 'lap', 'shing']);
const ZONE = { tunnel: 'tunnel', marrin: 'suburb', haddad: 'suburb', brandt: 'suburb', school: 'suburb', cabLow: 'suburb', cabTop: 'roof', roof: 'roof', below: 'roof' };
export async function buildInside(G, ctx) {
  const L = G.layout, { zones } = ctx, lo = isLight(G), json = n => fetch(`${G.assetBase}models/si_${n}.json`).then(r => r.json());
  const [M, H, S, T, R, B, V, P] = await Promise.all([insideMaterials(G, ctx), ...['homes', 'school', 'tunnel', 'roof', 'boats'].map(n => loadModels(G, 'si_' + n)), loadModels(G, 'city_vehicles'), json('roof')]);
  const W = new Merger(), I = mat4(0, 0, 0), chunks = {}, mats = { ...ctx.materials, ...M };
  for (const n of ['marrin', 'haddad', 'brandt']) W.put(H[n], I, n); W.put(S.school, I, 'school'); W.put(T.tunnel, I, 'tunnel'); W.put(R.roof, I, 'roof');
  // the lift: twins stand the same way round, so the ride never shows; the end that stays shut carries the same leaf as the door
  for (const [c, z, s] of [['cabLow', -62.2, 1], ['cabTop', -68.2, -1]]) { W.put(S.cab, mat4(0, 0, z), c); W.put(S.cableaf, mat4(0, 1.2, z - s * 1.9), c); }
  for (const [n, x, y, z, yaw, sx, sy, sz] of P.below) W.put(R[n], mat4(x, y, z, yaw, sx, sy, sz), 'below');
  const cars = Object.keys(V).filter(k => /^car\d/.test(k)); L.boxes.filter(b => b.kind === 'car' && b.z > 60).forEach((b, i) => W.put(V[cars[i % cars.length]], mat4(b.x, 0, b.z, b.yaw), 'tunnel', { tint: { paint: ['#8f9a98', '#7c4a3a', '#5f7480'][i % 3] }, win: [0, 0, .2], skip: ['blink', 'sign', 'lamp'] }));
  W.build(mats, c => { if (!chunks[c]) { const g = chunks[c] = new THREE.Group(); g.name = 'si_' + c; zones[ZONE[c]].add(g); } return chunks[c]; });
  // ---- shadow stand-ins, ground list, what to leave out of mirrors
  const pm = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }); pm.name = 'si_shadow'; const only = function (r, s, cam) { this.geometry.setDrawRange(0, cam === G.camera ? 0 : Infinity); };
  const SMALL = new Set(['glass', 'sign', 'print', 'steel']), box = new THREE.Box3(), list = []; for (const c in chunks) { const g = chunks[c]; let nv = 0, ni = 0; const parts = []; box.makeEmpty();
    for (const m of g.children) { const k = m.name.slice(c.length + 1); m.frustumCulled = true; box.union(m.geometry.boundingBox); if (SMALL.has(k) && c !== 'roof') m.userData.noMirror = true; if (GROUND.has(k)) { ctx.ground.push(m); m.castShadow = false; } else if (m.castShadow && CAST.has(k) && c !== 'below') { parts.push(m.geometry); nv += m.geometry.attributes.position.count; ni += m.geometry.index.count; } if (k !== 'leaf' || c === 'below') m.castShadow = false; }
    // walls and ceilings as solid blocks a little thinner than they look, so that no light creeps in along an edge
    const [X0, X1, Z0, Z1] = [box.min.x, box.max.x, box.min.z, box.max.z], slab = (x, y, z, hx, hy, hz) => { const q = new THREE.BoxGeometry(hx * 2, hy * 2, hz * 2).translate(x, y, z); parts.push(q); nv += 24; ni += 36; }; if (parts.length && c !== 'roof') { for (const b of L.boxes) if (/(Wall|Inner|Roof)$/.test(b.kind) && b.x > X0 - .5 && b.x < X1 + .5 && b.z > Z0 - .5 && b.z < Z1 + .5 && !/^roof/.test(b.kind)) slab(b.x, b.y, b.z, b.hx - .035 * (b.hx < .4), b.hy, b.hz - .035 * (b.hz < .4)); const y = c === 'school' ? 3.75 : 3.15; if (/^(school|marrin|haddad|brandt)$/.test(c)) slab((X0 + X1) / 2, y, (Z0 + Z1) / 2, (X1 - X0) / 2 + .1, .1, (Z1 - Z0) / 2 + .1); }
    list.push([g, box.clone()]); if (!parts.length) continue; const pos = new Float32Array(nv * 3), ix = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let o = 0, q = 0; for (const p of parts) { pos.set(p.attributes.position.array, o * 3); const a = p.index.array; for (let i = 0; i < a.length; i++) ix[q++] = a[i] + o; o += p.attributes.position.count; }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setIndex(new THREE.BufferAttribute(ix, 1)); geo.computeBoundingSphere(); const s = new THREE.Mesh(geo, pm); s.name = 'si_shadow_' + c; s.castShadow = true; s.userData.noMirror = true; s.onBeforeRender = only; s.matrixAutoUpdate = false; zones[ZONE[c]].add(s); }
  // ---- lift doors: level.js moves whatever stands in ctx.doorMesh
  const kit = lib => { const g = new THREE.Group(); for (const k in lib) { const m = new THREE.Mesh(lib[k], mats[k]); m.name = 'si_' + k; m.castShadow = CAST.has(k); m.receiveShadow = k !== 'lamp' && k !== 'sign'; if (k === 'decal') m.renderOrder = 1; g.add(m); } return g; };
  for (const id of ['stairLow', 'stairTop']) { const g = kit(S.cableaf); g.name = 'door_' + id; zones[id === 'stairLow' ? 'suburb' : 'roof'].add(g); ctx.doorMesh[id] = g; }
  // ---- boats. The small one comes out of the fog along the same line the sound does, turns, lies at the ladder and leaves with one more passenger each time
  const SEA = [new THREE.Vector3(60, WATER, -70), new THREE.Vector3(22, WATER, -85.5)], punt = kit(B.punt), man = kit(B.ferryman), riders = [[0, .16, .12], [-.28, .16, -.98], [.3, .16, -.94], [0, .16, 1.1]].map(([x, y, z], i) => { const r = kit(B.rider); r.position.set(x, y, z); r.rotation.y = [Math.PI, .3, -.2, Math.PI][i]; r.visible = false; punt.add(r); return r; }), big = [kit(B.work1), kit(B.work2)];
  man.position.set(0, -.07, -1.42); punt.add(man); const fleet = new THREE.Group(); fleet.name = 'si_boats'; fleet.add(punt, ...big); zones.roof.add(fleet); for (const b of [punt, ...big]) b.visible = false; fleet.traverse(o => { if (o.isMesh) o.castShadow = false; });
  const st = { mode: null, t: 0, T: 14 }, ok = { t: -1 }, END = [[29.4, -91.2, 2.5], [31.5, -79.6, 2.05]], FROM = [[66, -99], [70, -74]], set = (mode, T) => { st.mode = mode; st.t = 0; st.T = T; punt.visible = mode !== null; }, turn = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k, ss = k => k * k * (3 - 2 * k), cl = k => Math.min(1, Math.max(0, k)), ev = G.events;
  const reset = () => { set(null, 1); ok.t = -1; for (const b of big) b.visible = false; for (const r of riders) r.visible = false; };
  ev.on('boat:come', p => { for (const r of riders) r.visible = false; set('come', p?.t || 14); }); ev.on('boat:here', () => set('here', 1)); ev.on('boat:go', p => { riders.forEach((r, i) => { r.visible = i < ((p?.trip || 0) + 2); }); set('go', 14); }); ev.on('roof:start', reset); ev.on('roof:okoro', () => { ok.t = 0; for (const b of big) b.visible = true; });
  const float = (o, t, a, s) => { o.position.y = WATER + Math.sin(t * .9 + s) * a; o.rotation.z = Math.sin(t * .7 + s * 2) * a * .5; o.rotation.x = Math.sin(t * .53 + s) * a * .3; };
  const IN = Math.atan2(SEA[1].x - SEA[0].x, SEA[1].z - SEA[0].z), OUT = IN + Math.PI; let clk = 0;
  function boats(dt) {
    clk += dt; if (st.mode) { st.t += dt; const k = cl(st.t / st.T), f = st.mode === 'here' ? 1 : st.mode === 'come' ? k * (2 - k) : k * k; if (st.mode === 'go') { punt.position.lerpVectors(SEA[1], SEA[0], f); punt.rotation.y = turn(Math.PI, OUT, ss(cl(k * 3))); if (k >= 1) set(null, 1); } else { punt.position.lerpVectors(SEA[0], SEA[1], f); punt.rotation.y = turn(IN, Math.PI, ss(cl((f - .82) / .18))); }
      float(punt, clk, .035, 1); const work = st.mode === 'here' ? .12 : 1, w = Math.sin(clk * 2.5); man.rotation.x = .05 + .15 * work * w; man.rotation.z = -.03 * work * Math.cos(clk * 2.5); man.position.y = -.07 - .02 * work * Math.max(0, w); }
    if (ok.t >= 0) { ok.t += dt; big.forEach((b, i) => { const k = cl((ok.t + 5 - i * 1.5) / 11), f = k * (2 - k), [x, z, yaw] = END[i], [fx, fz] = FROM[i]; b.position.x = fx + (x - fx) * f; b.position.z = fz + (z - fz) * f; b.rotation.y = turn(Math.atan2(x - fx, z - fz), yaw, ss(cl((f - .6) / .4))); float(b, clk, .06, i * 2.3); }); }
  }
  const see = cam => { const p = cam.position; for (const [g, b] of list) g.visible = b.distanceToPoint(p) < NEAR; }; if (ctx.progress) ctx.progress();
  return { materials: M, chunks, update(dt) { boats(dt); see(G.camera); } };
}
