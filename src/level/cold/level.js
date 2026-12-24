// The prologue's scenery: one group per zone. Models: tools/blender/mc_*.py. Materials: materials.js. What moves (doors, porters, steam, screens): life.js
import * as THREE from 'three'; import { greybox } from '../greybox.js'; import { createMaterials, clock } from '../materials.js'; import { Merger, loadModels, mat4 } from '../build.js'; import { hospitalMaterials } from './materials.js';
import { createLife } from './life.js';
const NOCAST = new Set(['opal', 'lume', 'tv', 'order', 'ember', 'dial', 'glass', 'frost', 'decal', 'out', 'desk', 'eye', 'lens']), FLOOR = new Set(['lino', 'qtile', 'pfloor']), THIN = new Set(['print', 'decal', 'glass', 'brass', 'frost', 'dark', 'hair', 'gloss']);
export async function createLevel(G, progress = () => {}) {
  const group = new THREE.Group(); group.name = 'level'; const L = G.layout, zones = {}, materials = {}, ground = []; for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); }
  const { T } = await createMaterials(G, materials), H = await hospitalMaterials(G, materials, T); Object.assign(materials, Object.fromEntries(Object.entries(H.M).map(([k, m]) => ['mc_' + k, m]))); progress(.4);
  const I = mat4(0, 0, 0), zoneOf = { ward: 'ward', corr: 'corridor', kit: 'kitchen', plant: 'plant' }, lib = {};
  const load = async n => { try { return lib[n] = await loadModels(G, 'mc_' + n); } catch (e) { console.log('level: no model mc_' + n, e.message); return null; } }; await Promise.all([...Object.keys(zoneOf), 'props'].map(load)); progress(.8);
  for (const n in zoneOf) { const m = lib[n], zone = zoneOf[n]; if (!m) { greybox(G, { zones, ground }, [zone]); continue; } const W = new Merger((c, k) => c.startsWith('out') || c === n ? c : n + 'x'); for (const k in m) W.put(m[k], I, k); W.build(H.M, () => zones[zone]); }
  for (const z of Object.values(zones)) for (const m of z.children) { const k = m.isMesh && m.material.name.startsWith('mc_') && m.material.name.slice(3); if (!k) continue; if (FLOOR.has(k)) { ground.push(m); m.castShadow = false; } if (NOCAST.has(k)) m.castShadow = false; if (k === 'out') { m.receiveShadow = false; m.userData.noMirror = true; } if (k === 'decal') m.renderOrder = 1; if (k === 'glass' || k === 'frost') m.renderOrder = 2; if (THIN.has(k)) m.userData.noMirror = true; }
  const life = createLife(G, { group, zones, H, props: lib.props || {}, clock }); G.scene.add(group); group.updateMatrixWorld(true); const b = L.bounds; progress(1);
  return { group, ground, materials, puddleMap: { texture: null, worldRect: [b.x0, b.z0, b.x1, b.z1] }, update(dt) { clock.value = (clock.value + dt) % 3600; life.update(dt); }, life };
}
