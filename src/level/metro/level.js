// Chapter 3 scenery: one group per zone. Line 4 and the power station: ./line/line.js (buildLine). The Terminus: ./station.js (built), home.js (lived in), life.js (what moves). Moves the doors, and stands what you build on the pads.
import * as THREE from 'three'; import { greybox } from '../greybox.js'; import { createMaterials, clock } from '../materials.js';
export async function createLevel(G, progress = () => {}) {
  const group = new THREE.Group(); group.name = 'level'; const L = G.layout, zones = {}, materials = {}, ground = []; for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); }
  const { T } = await createMaterials(G, materials), ctx = { zones, materials, textures: T, clock, ground, progress, doorMesh: {} }, parts = [];
  // each side is built on its own; one that is missing or broken leaves grey boxes and never stops the game
  const part = async (ids, load) => { const n0 = ground.length; try { const p = await (await load())(G, ctx); parts.push(p); return true; } catch (e) { console.log(`level: ${ids.join(' and ')} in grey boxes:`, e.message); ground.length = n0; for (const id of ids) zones[id].clear(); for (const k in L.doors) if (!L.doors[k].pad && ids.includes(L.doors[k].z < -3 ? 'terminus' : 'works')) delete ctx.doorMesh[k]; greybox(G, { zones, ground }, ids); return false; } };
  await part(['line', 'works'], () => import('./line/line.js').then(m => m.buildLine)); progress(.5);
  const station = await part(['terminus'], () => import('./station.js').then(m => m.buildStation)); progress(1);
  // a door nobody has drawn is a plain steel leaf; pads are drawn by life.js
  const plain = new THREE.MeshStandardMaterial({ color: 0x5b6670, roughness: .5, metalness: .6 }), D = [], P = []; for (const d of Object.values(L.doors)) { if (d.pad && station) continue; let m = ctx.doorMesh[d.id]; if (!m) { m = new THREE.Mesh(new THREE.BoxGeometry(d.hx * 2, d.hy * 2, d.hz * 2), plain); zones[d.z < -3 ? 'terminus' : 'works'].add(m); } m.position.set(d.x, d.y, d.z); (d.pad ? P : D).push([d, m]); }
  G.scene.add(group); group.updateMatrixWorld(true); const b = L.bounds;
  return { group, ground, materials, puddleMap: { texture: null, worldRect: [b.x0, b.z0, b.x1, b.z1] }, update(dt) { clock.value = (clock.value + dt) % 3600; for (const [d, m] of D) m.position.y = d.y + (d.open || 0) * d.hy * 2.04; for (const [d, m] of P) m.visible = !!d.solid; for (const p of parts) p?.update?.(dt); } };
}
