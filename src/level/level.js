// Chapter 1 scenery: one group per zone (zone_lobby, zone_avenue, ...), so the renderer can switch off what cannot be seen. Moves the doors.
import * as THREE from 'three';
import { createMaterials, clock } from './materials.js'; import { buildStreet } from './street.js'; import { buildInside } from './inside/inside.js';
export async function createLevel(G, progress = () => {}) {
  const group = new THREE.Group(); group.name = 'level'; const L = G.layout, zones = {}, materials = {}, ground = [];
  for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); }
  const { T } = await createMaterials(G, materials, undefined, true), ctx = { zones, materials, textures: T, clock, ground, progress }, parts = [await buildStreet(G, ctx), await buildInside(G, ctx)], at = z => zones[(L.zones.find(o => z >= o.z0 && z < o.z1) || L.zones[0]).id];
  const D = Object.values(L.doors).map(d => { const m = new THREE.Mesh(new THREE.BoxGeometry(d.hx * 2, d.hy * 2, d.hz * 2), new THREE.MeshStandardMaterial({ color: 0x5b6670, roughness: .5, metalness: .6 })); m.position.set(d.x, d.y, d.z); at(d.z).add(m); return [d, m]; });
  G.scene.add(group); group.updateMatrixWorld(true);
  return { group, ground, materials, puddleMap: { texture: T.ao, worldRect: [L.bounds?.x0 ?? -22, L.bounds?.z0 ?? -222, L.bounds?.x1 ?? 22, L.bounds?.z1 ?? 41] }, update(dt) { clock.value = (clock.value + dt) % 3600; for (const [d, m] of D) m.position.y = d.y + (d.open || 0) * 2.5; for (const p of parts) p?.update?.(dt); } };
}
