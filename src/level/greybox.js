// STAND-IN scenery: plain blocks straight from the layout, for zones whose art is not there yet.
import * as THREE from 'three';
export function greybox(G, { zones, ground }, ids) {
  const L = G.layout, mats = {}, hue = { car: .6, bus: .08, truck: .1, rubble: .07, barrier: .12, cabWall: .55, tram: .33, shelf: .09, fountain: .5 }, M = k => mats[k] ||= new THREE.MeshStandardMaterial({ color: new THREE.Color().setHSL(hue[k] ?? .6, hue[k] ? .4 : .05, .32), roughness: .75, metalness: .1 });
  for (const z of L.zones) if (ids.includes(z.id)) {
    for (const b of L.boxes) if (!b.see && b.z >= z.z0 && b.z < z.z1 && b.x >= z.x0 - 1 && b.x <= z.x1 + 1) { const m = new THREE.Mesh(new THREE.BoxGeometry(b.hx * 2, b.hy * 2, b.hz * 2), M(b.kind)); m.position.set(b.x, b.y, b.z); m.rotation.y = b.yaw || 0; zones[z.id].add(m); }
    const g = new THREE.Mesh(new THREE.PlaneGeometry(z.x1 - z.x0, z.z1 - z.z0).rotateX(-Math.PI / 2).translate((z.x0 + z.x1) / 2, 0, (z.z0 + z.z1) / 2), new THREE.MeshStandardMaterial({ color: 0x3a3c40, roughness: .7 })); g.name = 'ground_' + z.id; zones[z.id].add(g); ground.push(g);
  }
}
