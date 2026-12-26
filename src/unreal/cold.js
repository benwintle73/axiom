// The hospital, for Unreal: the parts of it that move by themselves, the two things that bend, and the few numbers its screens, steam and torch live on. Only the prologue uses this file.
import * as THREE from 'three'; import { U } from '../level/cold/materials.js';
const MOVES = /^(door_|porter\d|plug$|crank$|pumpbar$|tap$|scarf$|mitten$)/, clamp = x => Math.min(1, Math.max(0, x)), mc = m => (m.name || 'mesh').replace(/^mc_/, '');
export const chain = (o, f) => { for (let p = o; p; p = p.parent) if (f(p)) return p; return null; };
const top = o => /^zone_/.test(o.name) || o.name === 'level';
// the meshes under a moving group, with a name that says what they belong to
export function movers(G, bends) {
  const out = [], bent = new Set(bends.map(b => b.o)), P = G.level.life?.P || [];
  G.level.group.traverse(o => { if (!o.isMesh || bent.has(o)) return; const g = chain(o, p => MOVES.test(p.name)); if (!g) return; const part = chain(o, p => p.name && p !== o) || g, i = /^porter(\d)$/.exec(chain(o, p => /^porter\d$/.test(p.name))?.name || '')?.[1], eye = i !== undefined && part.name === 'porter_eye' && P[i]; out.push({ o, name: `${part.name}_${mc(o.material)}`, glow: eye ? () => eye.k.value : null }); }); return out;
}
// the torch in the right hand. Its glass is no gun sight, so its name must not end like one
export const held = o => chain(o, p => p.name === 'torch_hand') ? `${chain(o, p => p.name && p !== o).name.replace('torch_lens', 'torch_glass')}_${mc(o.material).replace('lens', 'lamp')}` : null;
// off by itself or by anything above it, but not because the browser has stopped drawing the room
export const shown = o => { for (let p = o; p && !top(p); p = p.parent) if (!p.visible) return false; return true; };

const m = new THREE.Matrix4(), q = new THREE.Quaternion(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3();
const seam = (P, k, n, to) => { b.set(0, 0, 0); for (let i = 0; i < n; i++) b.add(a.fromBufferAttribute(P, k * (n + 1) + i)); b.divideScalar(n); X.fromBufferAttribute(P, k * (n + 1)).sub(b).normalize(); Y.fromBufferAttribute(P, k * (n + 1) + 1).sub(b); Y.addScaledVector(X, -Y.dot(X)).normalize(); Z.crossVectors(X, Y); return to.makeBasis(X, Y, Z).setPosition(b); };
const weigh = (g, J, W) => { g.setAttribute('skinIndex', new THREE.BufferAttribute(J, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4)); return g; };
// A cable. Every ring of the tube is one joint: what is sent is how far the ring has gone from where it lay when the mesh was written out. The game makes a new tube each time it moves
class Tube {
  constructor(o, key, base, rings, sides) {
    const g = o.geometry.clone(), P = g.attributes.position, J = new Uint8Array(P.count * 4), W = new Float32Array(P.count * 4); for (let i = 0; i < P.count; i++) { J[i * 4] = Math.floor(i / (sides + 1)); W[i * 4] = 1; }
    this.base = new THREE.Vector3(...base); g.translate(-base[0], -base[1], -base[2]); Object.assign(this, { o, key, n: rings, sides, mat: o.material, lods: [weigh(g, J, W)], rest: [], now: [] }); for (let k = 0; k < rings; k++) { this.rest.push(seam(P, k, sides, new THREE.Matrix4()).invert()); this.now.push(new THREE.Matrix4()); }
  }
  lod() { return shown(this.o) ? 0 : -1; }
  root(t) { return t.makeTranslation(this.base); }
  joint(i, t) { const g = this.o.geometry; if (g !== this.seen) { this.seen = g; for (let k = 0; k < this.n; k++) { const e = seam(g.attributes.position, k, this.sides, this.now[k]).elements; e[12] -= this.base.x; e[13] -= this.base.y; e[14] -= this.base.z; this.now[k].multiply(this.rest[k]); } } return t.copy(this.now[i]); }
}
// The sleeve of the left arm. The game bends it along a curve from the wrist to the shoulder (life.js, sleeve); here the curve is cut into joints and the cloth between two of them follows both.
// The mitten is the right one turned inside out by a scale of -1. A joint cannot be mirrored, so the mesh is written out mirrored and every joint is turned the same way
const wrist = new THREE.Vector3(.063, -.096, .092), along = new THREE.Vector3(.38, -.72, .56).normalize(), p1 = wrist.clone().addScaledVector(along, .26), p2 = new THREE.Vector3(), S = new THREE.Vector3(), START = .05, SPAN = .37;
class Sleeve {
  constructor(o, src, key, joints) { // src: the same sleeve as it was modelled, on the other hand
    const g = src.geometry.clone(), P = g.attributes.position, N = g.attributes.normal, ix = g.index.array.slice(), n = P.count, J = new Uint8Array(n * 4), W = new Float32Array(n * 4), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { a.fromBufferAttribute(P, i); const k = a.clone().sub(wrist).dot(along), over = Math.max(0, k - START - SPAN), u = clamp((k - START) / SPAN) * (joints - 1), j = Math.min(joints - 2, Math.floor(u)); a.addScaledVector(along, -over); pos.set([-a.x, a.y, a.z], i * 3); a.fromBufferAttribute(N, i); nor.set([-a.x, a.y, a.z], i * 3); J[i * 4] = j; J[i * 4 + 1] = j + 1; W[i * 4] = 1 - (u - j); W[i * 4 + 1] = u - j; }
    for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]]; g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); if (o.geometry.attributes.uv) g.setAttribute('uv', o.geometry.attributes.uv.clone()); g.setIndex(new THREE.BufferAttribute(ix, 1));
    Object.assign(this, { o, key, n: joints, mat: o.material, lods: [weigh(g, J, W)], grip: o.parent });
  }
  lod() { return shown(this.o) ? 0 : -1; }
  root(t) { const g = this.grip; return t.compose(g.position, g.quaternion, c.set(1, 1, 1)); }
  joint(i, t) {
    if (!i) { const C = this.G.camera; this.grip.worldToLocal(S.set(-.20, -.40, .10).applyQuaternion(C.quaternion).add(C.position)); p2.copy(S); p2.y -= .22; p2.lerp(p1, .25); } const u = i / (this.n - 1), k = 1 - u; if (!i) return t.identity();
    c.copy(wrist).addScaledVector(along, START).multiplyScalar(k * k * k).addScaledVector(p1, 3 * k * k * u).addScaledVector(p2, 3 * k * u * u).addScaledVector(S, u * u * u); b.copy(p1).sub(wrist).multiplyScalar(k * k).addScaledVector(a.copy(p2).sub(p1), 2 * k * u).addScaledVector(a.copy(S).sub(p2), u * u).normalize(); q.setFromUnitVectors(along, b);
    a.copy(wrist).addScaledVector(along, START + SPAN * u).applyQuaternion(q); c.sub(a); c.x = -c.x; q.y = -q.y; q.z = -q.z; return t.compose(c, q, a.set(1, 1, 1));
  }
}
export function bends(G) {
  const out = [], plugs = G.level.life?.plugs || [], arm = r => { let f = null; r?.traverse(o => { if (o.isMesh && /gown/.test([].concat(o.material)[0].name)) f = o; }); return f; }; plugs.forEach((p, i) => out.push(new Tube(p.cable, 'cable' + i, [p.x, 1.02, p.z], 20, 6)));
  const left = arm(G.level.group.getObjectByName('mitten')), right = arm(G.viewScene.getObjectByName('mitten')); if (left && right) out.push(Object.assign(new Sleeve(left, right, 'sleeve', 24), { G })); return out;
}
// Numbers, by name, sent when they change. In Unreal each becomes a vector of the material collection MPC_State (more than four: name0, name1 ...); torch, beam and torchC also steer the lamp in his hand
export function state(G) {
  const L = G.level.life, steam = G.level.group.getObjectByName('steam'), v = u => () => u.value.toArray(), one = u => () => [u.value], R = G.lighting.U, e = () => G.lighting.zones.eye;
  return [['power', 4, v(U.mcPw)], ['hot', 6, () => U.mcHot.value], ['news', 4, v(U.mcNews)], ['order', 4, v(U.mcOrder)], ['clock', 1, one(U.mcClock)], ['dawn', 1, one(U.mcDawn)], ['tv', 1, one(U.mcTv)], ['time', 1, () => [G.time.t % 3600]], ['torchOn', 1, one(U.mcTorch)],
    ['torch', 4, v(R.uHeadP)], ['beam', 3, () => R.uHeadD.value.toArray().slice(0, 3)], ['torchC', 4, v(R.uHeadC)], ['back', 4, v(R.uHeadB)], ['backC', 3, () => R.uHeadBC.value.toArray().slice(0, 3)],
    ['steam', 3, () => steam?.visible ? steam.material.uniforms.mcA.value : [0, 0, 0]], ['snow', 4, () => { const c = L.snow.material.uniforms.mcC.value; return [c.x, c.y, c.z, L.snow.visible ? 1 : 0]; }], ['amb', 3, () => e().amb], ['room', 3, () => e().room], ['fog', 4, () => e().fog], ['exp', 1, () => [e().exp]]];
}
