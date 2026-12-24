import * as THREE from 'three'; import { createHerds } from './herds.js'; import { createTitanArt } from './titan_art.js'; import { buildLand } from './land.js'; import { buildGrass } from './grass.js'; import { floraMaterials, buildTrees, buildHerbs } from './flora.js'; import { buildRocks } from './rocks.js'; import { clock } from '../materials.js'; import { makeNoise } from '../../render/sky.js'; import { buildProps } from './props.js';
export async function createLevel(G) {
  const group = new THREE.Group(), L = G.layout, zones = {}, materials = {}, ground = []; for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); } 
  const g = zones.valley, land = await buildLand(G, g), grass = buildGrass(G, g, makeNoise()); ground.push(land.group); const flora = await floraMaterials(G), trees = buildTrees(G, g, flora), herbs = buildHerbs(G, g, flora), rocks = buildRocks(G, g, land.tex, flora.pine);
  const props = await buildProps(G, zones, materials, makeNoise()); ground.push(props.road); const titan = await createTitanArt(G, materials); g.add(titan.group); const herds = await createHerds(G, g); G.scene.add(group); group.updateMatrixWorld(true); const b = L.bounds;
  return { group, ground, materials, view(cam) { trees.view(cam); rocks.view(cam); }, shade(cam) { trees.shade(cam); rocks.shade(cam); }, shadeAll() { trees.all(); rocks.all(); }, puddleMap: { texture: null, worldRect: [b.x0, b.z0, b.x1, b.z1] }, update(dt) { clock.value = (clock.value + dt) % 3600; grass.update(); trees.update(); rocks.update(); herbs.update();
    props.update(dt);
    if (G.titan) titan.update(G.titan, dt); herds.update(dt);
  } };
}
