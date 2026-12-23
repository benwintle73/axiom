// STAND-IN: capsules, until the people are made.
import * as THREE from 'three';
export async function createFolk(G) {
  const g = new THREE.CapsuleGeometry(.24, 1.1, 4, 10), s = new THREE.SphereGeometry(.24, 12, 8), M = c => new THREE.MeshStandardMaterial({ color: c }), pool = {}, col = { pip: 0xffc933, button: 0xffd34d, okoro: 0x35506b };
  return { update() { for (const p of G.people.list) { const m = pool[p.id] ||= (() => { const q = new THREE.Mesh(p.kind === 'scout' ? s : g, M(col[p.id] || 0x8aa27c)); G.scene.add(q); return q; })(); m.visible = p.state !== 'gone'; const k = p.size * (1 - .45 * p.low); m.scale.setScalar(p.size); m.scale.y = k; p.held ? m.position.set(p.pos.x + Math.cos(p.yaw) * .35, 1.5, p.pos.z - Math.sin(p.yaw) * .35) : m.position.set(p.pos.x, p.kind === 'scout' ? p.alt : .8 * k, p.pos.z); m.rotation.y = p.yaw; } for (const k in pool) if (!G.people.by[k]) pool[k].visible = false; } };
}
