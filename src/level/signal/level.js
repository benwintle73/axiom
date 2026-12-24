// Chapter 7 scenery. One group per place; the snow is ground.js, what the wind does is render/snow.js.
import * as THREE from 'three'; import { createMaterials, clock } from '../materials.js'; import { loadModels } from '../build.js'; import { worksMaterials } from '../foundry/materials.js'; import { createKit } from '../foundry/kit.js'; import { buildGround } from './ground.js';
export async function createLevel(G, progress = () => {}) {
  const group = new THREE.Group(); group.name = 'level'; const L = G.layout, zones = {}; for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); }
  const city = {}, [C, atlas] = await Promise.all([createMaterials(G, city), fetch(`${G.assetBase}textures/fo_atlas.json`).then(r => r.json())]); progress(.3); const W = await worksMaterials(G, C.M, C.T), M = W.M; progress(.5);
  const K = createKit(G, zones, M, {}, W, atlas); K.lo = G.mobile; const land = await buildGround(G, zones.moor); progress(.8); G.prints = land.prints;
  const zone = (x, z) => x > 90 ? 'archive' : z < -4.3 ? 'house' : 'moor';
  for (const b of L.boxes) { if (['edge', 'pane'].includes(b.kind)) continue; K.zone = zone(b.x, b.z); K.skin(b, /arch|chap|turbW|rock|stone/.test(b.kind) ? 'concrete' : b.surface === 'metal' ? 'metal' : 'wood', { tint: '#b0a898' }); } for (const id in L.doors) { const d = L.doors[id]; }
  K.zone = 'archive'; K.floor('archive', 'fplain', 103, 137, -41, 21); K.zone = 'house'; K.floor('house', 'foffice', -11, 11, -34, -4); K.floor('house', 'foffice', -4.6, 4.6, -42.2, -34, [], { name: 'k' }); K.build(); G.scene.add(group); group.updateMatrixWorld(true); progress(1); const b = L.bounds;
  return { group, ground: K.ground, materials: M, kit: K, land, puddleMap: { texture: null, worldRect: [b.x0, b.z0, b.x1, b.z1] }, view() { land.update(); }, update(dt) { clock.value = (clock.value + dt) % 3600; } };
}
