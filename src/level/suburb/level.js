// Chapter 2 scenery: one group per zone. Outside: ./street, houses, gardens, trees, life. Inside: ./inside/inside.js (tunnel, homes, hall, cabs, roof, boat). Moves the doors.
import * as THREE from 'three'; import { greybox } from '../greybox.js'; import { createMaterials, clock } from '../materials.js'; import { createSuburb } from './materials.js'; import { buildOutside } from './outside.js';
export async function createLevel(G, progress = () => {}) {
  const group = new THREE.Group(); group.name = 'level'; const L = G.layout, zones = {}, materials = {}, ground = []; for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); }
  const { T } = await createMaterials(G, materials), sub = await createSuburb(G, materials, T), ctx = { zones, materials, suburb: sub, textures: T, clock, ground, progress, doorMesh: {} }, parts = []; for (const k in sub.S) sub.S[k].isMaterial && (materials['sb_' + k] = sub.S[k]);
  const inside = await import('./inside/inside.js').then(m => m.buildInside).catch(e => (console.log('inside is not there yet:', e.message), null)); parts.push(await buildOutside(G, ctx)); if (inside) parts.push(await inside(G, ctx)); else stand(G, ctx);
  // a door that neither side has drawn is a plain steel leaf
  const D = Object.values(L.doors).map(d => { let m = ctx.doorMesh[d.id]; if (!m) { m = new THREE.Mesh(new THREE.BoxGeometry(d.hx * 2, d.hy * 2, d.hz * 2), materials.plainDoor ||= new THREE.MeshStandardMaterial({ color: 0x5b6670, roughness: .5, metalness: .6 })); zones[d.z < -65.2 ? 'roof' : 'suburb'].add(m); } m.position.set(d.x, d.y, d.z); return [d, m]; }); delete materials.plainDoor;
  G.scene.add(group); group.updateMatrixWorld(true); const b = L.bounds;
  return { group, ground, materials, puddleMap: { texture: null, worldRect: [b.x0, b.z0, b.x1, b.z1] }, update(dt) { clock.value = (clock.value + dt) % 3600; for (const [d, m] of D) m.position.y = d.y + (d.open || 0) * d.hy * 2.04; for (const p of parts) p?.update?.(dt); } };
}
// grey boxes for the inside agent's part until it is there
function stand(G, ctx) {
  const L = G.layout, OWN = /^(tunnel|homeInner|homeWall|sofa|table|bed|counter|piano|shelf|cab|cot|schoolPillar|schoolWall|desk|barrow|camp)/, keep = L.boxes, dry = (x, z) => L.dry.some(d => x > d.x0 && x < d.x1 && z > d.z0 && z < d.z1); greybox({ ...G, layout: { ...L, boxes: keep } }, ctx, ['tunnel', 'roof']);
  const m = new THREE.MeshStandardMaterial({ color: 0x8a8a86, roughness: .8 }); for (const b of keep) if (b.z < 60 && b.z > -65.2 && OWN.test(b.kind) && (dry(b.x, b.z) || /^cab/.test(b.kind)) && !/Wall$/.test(b.kind)) { const o = new THREE.Mesh(new THREE.BoxGeometry(b.hx * 2, b.hy * 2, b.hz * 2), m); o.position.set(b.x, b.y, b.z); o.rotation.y = b.yaw || 0; ctx.zones.suburb.add(o); }
  for (const d of L.dry) { const g = new THREE.Mesh(new THREE.PlaneGeometry(d.x1 - d.x0, d.z1 - d.z0).rotateX(-Math.PI / 2).translate((d.x0 + d.x1) / 2, .01, (d.z0 + d.z1) / 2), new THREE.MeshStandardMaterial({ color: 0x5a4a3a, roughness: .7 })); g.name = 'floor_' + d.id; ctx.zones.suburb.add(g); }
}
