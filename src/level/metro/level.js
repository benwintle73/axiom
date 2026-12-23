// Chapter 3 scenery. Grey boxes until each part is built.
import * as THREE from 'three'; import { greybox } from '../greybox.js';
export async function createLevel(G) {
  const group = new THREE.Group(); group.name = 'level'; const L = G.layout, zones = {}, ground = []; for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); }
  greybox(G, { zones, ground }, L.zones.map(z => z.id)); const D = Object.values(L.doors).map(d => { const m = new THREE.Mesh(new THREE.BoxGeometry(d.hx * 2, d.hy * 2, d.hz * 2), new THREE.MeshStandardMaterial({ color: d.pad ? 0xc08a3a : 0x5b6670 })); m.position.set(d.x, d.y, d.z); zones[d.z < -3 ? 'terminus' : 'works'].add(m); return [d, m]; });
  G.scene.add(group); group.updateMatrixWorld(true); const b = L.bounds; return { group, ground, materials: {}, puddleMap: { texture: null, worldRect: [b.x0, b.z0, b.x1, b.z1] }, update() { for (const [d, m] of D) d.pad ? m.visible = !!d.solid : m.position.y = d.y + (d.open || 0) * 2.5; } };
}
