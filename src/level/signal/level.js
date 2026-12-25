// Chapter 7 scenery. The snow is ground.js, what stands on it and under it art.js, what the wind does render/snow.js.
import * as THREE from 'three'; import { createMaterials, clock } from '../materials.js'; import { buildGround } from './ground.js'; import { buildArt } from './art.js'; import { buildLife } from './life.js'; import { createTitanArt } from '../country/titan_art.js'; import { Titan } from '../../enemies/titan.js'; import { TITAN } from './prints.js'; import { land as height } from './height.js'; import { createCull } from './cull.js';
export async function createLevel(G, progress = () => {}) {
  const group = new THREE.Group(); group.name = 'level'; const L = G.layout, zones = {}; for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); }
  const C = await createMaterials(G, {}); progress(.3); const land = await buildGround(G, zones.moor); G.prints = land.prints; progress(.55); const art = await buildArt(G, C.M, clock, zones), life = await buildLife(G, zones); progress(.95);
  // the big one that goes by in the storm. It leaves holes you can stand in
  const any = { ...C, ...C.M, ...art.M }, big = await createTitanArt(G, new Proxy(any, { get: (t, k) => t[k] || t.metal })), W = G.walker = new Titan(G); W.land = height; group.add(big.group); G.events.on('titan:step', p => { if (W.mode !== 'off') G.prints.add(TITAN, p.pos.x, p.pos.z, W.yaw, {}); });
  G.scene.add(group); group.updateMatrixWorld(true); const cull = createCull(G, zones); progress(1); const b = L.bounds;
  return { group, cull, ground: art.ground, materials: art.M, art, land, puddleMap: { texture: null, worldRect: [b.x0, b.z0, b.x1, b.z1] }, machines() { life.husks(); }, view(cam) { cull.view(cam); if (cam) land.update(); }, update(dt) { clock.value = (clock.value + dt) % 3600; art.update(dt); life.update(dt); if (W.mode !== 'off') W.update(dt * 1.5); big.update(W, dt); } };
}
