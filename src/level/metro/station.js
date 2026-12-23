// The Terminus: vaults, platforms, trains and the pressure lock (both twins), with soft light from its own lamps worked out per vertex. home.js brings the people's things, life.js moves what moves. Models: tools/blender/mt_*.py
import * as THREE from 'three';
import { Merger, loadModels, mat4 } from '../build.js';
import { stationMaterials, addLum } from './materials.js';
import { buildHome } from './home.js';
import { createLife } from './life.js'; import { UPGRADES } from '../../core/craft.js';
export async function buildStation(G, ctx) {
  const Z = ctx.zones.terminus, json = n => fetch(`${G.assetBase}models/mt_${n}.json`).then(r => r.json()), [{ M, X }, H, K, R, O, lamps, l2] = await Promise.all([stationMaterials(G, ctx.materials, ctx.textures), ...['hall', 'kit', 'train', 'home'].map(n => loadModels(G, 'mt_' + n)), json('lamps'), json('lamps2')]);
  const all = [...lamps, ...l2.home, ...l2.train.map(l => [l[0] - 16.5, l[1], l[2] - 43.4, ...l.slice(3)])];
  const BIG = new Set(['stone', 'tile', 'floor', 'nave', 'bronze', 'globe']), W = new Merger((c, m) => c.startsWith('lock') || BIG.has(m) ? c : 'all'), I = mat4(0, 0, 0); for (const k in H) W.put(H[k], I, k); W.put(O.base, I, 'hall'); W.put(R.carhome, mat4(-16.5, 0, -43.4), 'west'); W.put(R.car, mat4(6.5, 0, -46), 'mid');
  // the lock: twins stand the same way round, so the ride never shows; the end that stays shut carries the same leaf as the door
  for (const [c, z, s] of [['lockLow', 6.1, 1], ['lockTop', -12.1, -1]]) { W.put(K.cab, mat4(0, 0, z), c); W.put(K.leaf, mat4(0, 0, z - s * 1.9), c); }
  UPGRADES.forEach((u, i) => { const k = K[u.id]; k && W.put(k, mat4(G.layout.tools[i][0], 2.5, -14.238, 0, 1.06, 1.03, .012), 'hall', { as: Object.fromEntries(Object.keys(k).map(n => [n, 'outline'])) }); }); // what hangs where: painted shadows
  W.build(M, c => c === 'lockLow' ? ctx.zones.works : Z);
  const FLOOR = new Set(['floor', 'bed']), NOCAST = new Set(['globe', 'fan', 'sky', 'nave', 'decal', 'lume', 'flame', 'pane', 'dial', 'glass', 'outline']), THIN = new Set(['bronze', 'print', 'decal', 'glass', 'dark', 'gloss', 'lume', 'cloth', 'steel', 'outline']);
  const dress = m => { const k = m.material.name.slice(3); addLum(m.geometry, all); if (FLOOR.has(k)) { ctx.ground.push(m); m.castShadow = false; } if (NOCAST.has(k)) m.castShadow = false; if (k === 'decal') m.renderOrder = 1; if (THIN.has(k) && !m.name.startsWith('hall')) m.userData.noMirror = true; };
  for (const z of [Z, ctx.zones.works]) for (const m of z.children) if (m.isMesh && m.material.name.startsWith('mt_') && !m.geometry.attributes.lum) dress(m);
  for (const id of ['lockLow', 'lockTop']) { const g = new THREE.Group(), z = id === 'lockLow' ? 8 : -14; g.name = 'door_' + id; const inner = new THREE.Group(); inner.position.y = -1.2; for (const k in K.leaf) { const geo = K.leaf[k].clone(), m = new THREE.Mesh(addLum(geo, all, mat4(0, 0, z)), M[k]); m.name = 'mt_leaf_' + k; m.castShadow = !NOCAST.has(k); m.receiveShadow = true; if (k === 'decal') m.renderOrder = 1; inner.add(m); } g.add(inner); ctx.zones[id === 'lockLow' ? 'works' : 'terminus'].add(g); ctx.doorMesh[id] = g; }
  const home = buildHome(G, { Z, H: O, M, lamps: all, clock: ctx.clock, noise: ctx.textures.noise }), life = createLife(G, { Z, root: Z.parent, K, M, X });
  return { materials: M, update(dt) { life.update(dt); home.update(dt); } };
}
