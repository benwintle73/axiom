import * as THREE from 'three'; import { greybox } from '../greybox.js'; import { standIn } from '../../enemies/titan.js'; import { CONVOY } from '../../core/mission_country.js';
export async function createLevel(G) {
  const group = new THREE.Group(), L = G.layout, zones = {}, materials = {}, ground = []; for (const z of L.zones) { zones[z.id] = new THREE.Group(); zones[z.id].name = 'zone_' + z.id; group.add(zones[z.id]); } greybox(G, { zones, ground }, L.zones.map(z => z.id));
  const g = zones.valley, gm = new THREE.MeshStandardMaterial({ color: 0x6f8a3c, roughness: 1 }), geo = new THREE.ConeGeometry(.1, 1.2, 3), spots = []; for (const [x, z, a, b, y] of L.grass) for (let i = 0; i < a * b * 9; i++) { const r = Math.sqrt(Math.random()), t = Math.random() * 6.28, u = Math.cos(t) * r * a, v = Math.sin(t) * r * b; spots.push([x + u * Math.cos(y) + v * Math.sin(y), z - u * Math.sin(y) + v * Math.cos(y)]); }
  const I = new THREE.InstancedMesh(geo, gm, spots.length), m = new THREE.Matrix4(); spots.forEach(([x, z], i) => I.setMatrixAt(i, m.makeTranslation(x, .6, z))); I.name = 'grass'; g.add(I);
  const bm = new THREE.MeshStandardMaterial({ color: 0xd9dcdf, roughness: .5 }), lm = new THREE.MeshStandardMaterial({ color: 0x331008, emissive: 0xff5522, emissiveIntensity: 2 }), B = Object.values(L.builds).map(b => { const o = new THREE.Mesh(new THREE.BoxGeometry(b.hx * 2, 1, b.hz * 2), b.kind === 'fence' ? lm : bm); g.add(o); return [b, o]; });
  const cars = Array.from({ length: CONVOY.n }, () => { const o = new THREE.Mesh(new THREE.BoxGeometry(10, 3, 2.6), bm); g.add(o); return o; }); let titan = null; G.scene.add(group); group.updateMatrixWorld(true); const b = L.bounds;
  return { group, ground, materials, puddleMap: { texture: null, worldRect: [b.x0, b.z0, b.x1, b.z1] }, update() {
    for (const [b, o] of B) { const h = b.kind === 'bridge' ? .3 : b.hy * 2; o.visible = b.k > .01; o.scale.set(1, b.kind === 'bridge' ? h : h * b.k, b.kind === 'bridge' ? b.k : 1); o.position.set(b.x, b.kind === 'bridge' ? -.15 : h * b.k / 2, b.z); }
    if (G.titan) (titan ||= standIn(G)).update(G.titan); const C = G.convoy; cars.forEach((o, i) => { o.visible = !!C?.on; if (C) o.position.set(C.x + i * CONVOY.gap, 1.7, CONVOY.z); });
  } };
}
