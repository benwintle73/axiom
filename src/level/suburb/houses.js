// The closed houses and the outer skins of the three homes, and what each family left on its porch.
import * as THREE from 'three';
import { finish } from '../build.js';
const WATCH = { marrin: { yaw: Math.PI, who: 'woman', cloth: 0, room: 2 }, haddad: { yaw: -Math.PI / 2, who: 'man', cloth: 2, room: 1 } };
const YAW = { e: Math.PI / 2, w: -Math.PI / 2, s: 0, n: Math.PI };
//  id: [model, boards, roof, number]
const LOOK = { a1: ['A2', '#ece2cc', '#dfe3e8', 0], a2: ['B1', '#bcd2c4', '#e8dcd0', 1], a3: ['C1', '#ffffff', '#ffffff', 2], b1: ['B2', '#e4c3b4', '#dfe3e8', 10], b2: ['A1', '#e9d594', '#cfd6d4', 11], b3: ['C1', '#ffffff', '#ffffff', 12], c1: ['B1', '#b5c5cf', '#e4d8cc', 3], c2: ['A2', '#c3cfae', '#d6dce4', 4], d1: ['A1', '#f0ede4', '#e8c8b4', 13], d2: ['B2', '#cfc0d2', '#d6dce4', 14], e1: ['B1', '#e8d0a8', '#d8dce0', 5], g2: ['A2', '#e2b9a8', '#dfe3e8', 6], f1: ['W1', '#d3dccf', '#e4d8cc', 15], g1: ['W1', '#dccfb8', '#d6dce4', 7], h1: ['W1', '#b9c9d4', '#dfe3e8', 16] };
// one window of a model taken out, so that there is a room behind it: the lit one upstairs on the side that faces yaw
function unglaze(lib, yaw) {
  const g = lib.win, P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, I = g.index, keep = [], v = new THREE.Vector3(), quads = []; let best = null;
  for (let i = 0; i < I.count; i += 6) { const id = [...new Set(Array.from({ length: 6 }, (_, k) => I.getX(i + k)))], b = new THREE.Box3(); for (const k of id) b.expandByPoint(v.fromBufferAttribute(P, k)); const c = b.getCenter(new THREE.Vector3()), q = { i, b, c, n: N.getX(id[0]) * Math.sin(yaw) + N.getZ(id[0]) * Math.cos(yaw), lamp: C.getY(id[0]) }; quads.push(q); if (q.lamp > .5 && q.n > .7 && c.y > 3.2 && c.y < 5.4) best ||= q; }
  if (!best) return null; for (const q of quads) if (q !== best) for (let k = 0; k < 6; k++) keep.push(I.getX(q.i + k)); const o = new THREE.BufferGeometry(), pane = new THREE.BufferGeometry(), only = Array.from({ length: 6 }, (_, k) => I.getX(best.i + k)); for (const k in g.attributes) { o.setAttribute(k, g.attributes[k]); pane.setAttribute(k, g.attributes[k]); } o.setIndex(keep); pane.setIndex(only);
  return { lib: { ...lib, win: o }, pane, b: best.b, c: best.c };
}
export function buildHouses(K) {
  const { L, H, P, put, pin, lay, M, zone, ctx, HP, PI, lo } = K;
  for (const b of K.boxes('house')) { const [n, col, rf] = LOOK[b.id]; put(H[n], b.x, b.z, YAW[b.face], { tint: { board: col, shingle: rf } }); }
  // things on a porch: local x along the front, z out of it (0 = the front wall plane), y above the porch floor
  const by = Object.fromEntries(K.boxes('house').map(b => [b.id, b])), on = (id, n, x, z, yaw = 0, o = {}) => { const b = by[id], y = YAW[b.face], d = (b.face === 'e' || b.face === 'w' ? b.hx : b.hz) + z, c = Math.cos(y), s = Math.sin(y); put(P[n], b.x + x * c + d * s, b.z - x * s + d * c, y + yaw, { y: .5, ...o }); };
  const note = (id, rect, x, y, z, w, h, o) => { const b = by[id], a = YAW[b.face], d = (b.face === 'e' || b.face === 'w' ? b.hx : b.hz) + z, c = Math.cos(a), s = Math.sin(a); pin(rect, b.x + x * c + d * s, y, b.z - x * s + d * c, w, h, a, o); };
  for (const id in LOOK) { const a = LOOK[id][0][0], q = { A: [2.65, 1.75, -1.985], B: [.75, 1.8, -1.685], C: [-1.12, 1.9, -1.285], W: [.05, 1.8, -1.785] }[a]; note(id, 'n' + LOOK[id][3], q[0], q[1], q[2], .2, .2); }
  // a1: packed for a week, left within a minute.  b1: two cups and a kettle.  a2: a birthday.  b2: gone to the school.  c1: the dog.  d1: boots by size.  c2, d2, a3: smaller things
  on('a1', 'case', -.5, -.7, .3, { tint: { paint: '#8c4a3c' } }); on('a1', 'case', .35, -1.0, -.2, { tint: { paint: '#4f6672' } }); on('a1', 'case', 3.4, -.9, 1.2, { tint: { paint: '#c8a868' }, y: .5 }); on('a1', 'boots', 2.4, -.5, .4); note('a1', 'kid1', .9, 1.9, -1.98, .3, .39);
  on('b1', 'table', -3.4, -.95, HP, { sx: .5, sz: .7, sy: .8 }); on('b1', 'kettle', -3.4, -1.0, .6, { y: 1.15 }); on('b1', 'chair', -3.9, -.6, 1.3); on('b1', 'chair', -2.7, -.8, -1.3); note('b1', 'b_safe', -.5, 1.75, -1.68, .6, .3);
  on('a2', 'gift', -3.6, -.7, .3); on('a2', 'gift', -3.2, -1.0, -.4, { s: .75, y: .5 }); on('a2', 'gift', -3.62, -.72, 1.1, { s: .6, y: .72 }); on('a2', 'ball', -2.1, -.6); note('a2', 'kid3', -.6, 1.95, -1.68, .36, .47);
  on('b2', 'crate', -3.7, -.7, .2, { tint: { paint: '#8fa9b8' } }); on('b2', 'chair', 3.4, -.9, .4); note('b2', 'b_school', 1.7, .98, .015, 1.24, .44); on('b2', 'boots', -2.6, -.5);
  on('d1', 'boots', -3.6, -.4); on('d1', 'boots', -3.0, -.4, 0, { tint: { paint: '#c08a6a' } }); on('d1', 'boots', -2.4, -.4, 0, { s: .8, tint: { paint: '#a8b8d8' } }); on('d1', 'boots', -1.9, -.4, 0, { s: .62, tint: { paint: '#e0c0a0' } }); on('c1', 'kennel', -3.3, -.75, .1); on('c1', 'ball', -2.2, -.5, 0, { s: .5 }); on('c2', 'bikebig', 3.0, -.55, .1); on('c2', 'crate', -3.8, -.7, 0, { tint: { paint: '#c8b088' } }); on('d2', 'gnome', -3.9, -.35, .3); on('d2', 'gnome', -3.5, -.4, -.2, { s: .85 }); on('d2', 'gnome', -3.1, -.35, .1, { s: 1.1 }); on('d2', 'chair', -1.7, -.9, .5);
  on('e1', 'case', -3.6, -.8, .4, { tint: { paint: '#6a7d6c' } }); on('g1', 'chair', -4.2, -.9, .3); on('h1', 'crate', -3.6, -.7, .4, { tint: { paint: '#d8a89a' } }); on('f1', 'chair', -2.4, -.9, -.4); note('g2', 'notice', .7, 1.75, -1.98, .42, .59); note('h1', 'notice', .3, 1.3, -1.78, .36, .5);
  // homes
  // the two families who can see the street stand at the lit window upstairs until they have seen you. The nurse keeps the shutters down
  for (const h of Object.values(L.homes)) {
    const W = !K.lo && WATCH[h.id], u = W && unglaze(H[h.id], W.yaw); put(u ? u.lib : H[h.id], h.x, h.z, 0); if (!u) continue; put({ glass: u.pane }, h.x, h.z, 0);
    K.homes.push({ kind: 'watch', who: W.who, cloth: W.cloth, zone: 'suburb', once: h.id, room: W.room, at: new THREE.Matrix4().makeRotationY(W.yaw).setPosition(h.x + u.c.x, u.b.min.y, h.z + u.c.z), w: Math.max(u.b.max.x - u.b.min.x, u.b.max.z - u.b.min.z), h: u.b.max.y - u.b.min.y, floor: u.b.min.y - 2.75 });
  }
  const g = new THREE.Group(); g.name = 'door_brandt'; for (const k in H.brandtDoor) g.add(finish(new THREE.Mesh(H.brandtDoor[k], M[k]), 'door_brandt_' + k, 'door', k)); g.position.set(34, 1.15, -19.94); for (const c of g.children) c.matrixAutoUpdate = true; zone.add(g); const holder = new THREE.Group(); zone.remove(g); g.position.set(0, 0, .06); holder.add(g); zone.add(holder); ctx.doorMesh.brandt = holder;
}
