// Chapter 2, things the machines carry that are not part of their bodies: the white collar of a hardened unit, the line they are lowered on, the load they carry off.
// Instanced and pooled: two draw calls for every collar, one for every line.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Qn = () => new THREE.Quaternion(), R = Math.random, rr = (a, b) => a + (b - a) * R(), hyp = Math.hypot;
const t1 = V(), t2 = V(), t3 = V(), sc = V(), q1 = Qn(), q2 = Qn(), m4 = new THREE.Matrix4(), col = new THREE.Color(), UP = V(0, 1, 0), HALF = Qn().setFromAxisAngle(UP, Math.PI);
const COLLARS = 14, LINES = 7, HALOS = 26;
// where it sits. a -> b: the two bones the ring slides on; k how far along; r radius; lift along the axis (model space)
const SEAT = { sentinel: { a: 'neck', b: 'head', k: .22, r: .108 }, hunter: { a: 'body', b: 'head', k: .62, r: .120 }, scout: { a: 'body', b: null, k: 0, r: .272 } };
export class Gear {
  constructor(G) {
    this.G = G; const n = COLLARS * 2, half = pts => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), 14, .05, Math.PI - .1); // unit radius, 1 = the ring's own radius
    const shell = half([[1.00, -.52], [1.12, -.52], [1.16, -.46], [1.16, -.46], [1.10, .46], [1.10, .46], [1.06, .52], [.96, .52], [.96, .52], [1.00, -.52]]), band = half([[1.13, -.24], [1.185, -.22], [1.165, .14], [1.11, .16]]);
    const ms = new THREE.MeshStandardMaterial({ name: 'collar', color: 0xe9eef2, roughness: .38, metalness: .1, side: THREE.DoubleSide }), mb = new THREE.MeshBasicMaterial({ name: 'collar_light', color: 0xffffff, fog: false, toneMapped: false, side: THREE.DoubleSide }); ms.userData.noWet = mb.userData.noWet = true;
    this.mesh = [new THREE.InstancedMesh(shell, ms, n), new THREE.InstancedMesh(band, mb, n)]; for (let i = 0; i < n; i++) this.mesh[1].setColorAt(i, col.setRGB(3, 3, 3)); this.mesh[1].instanceColor.setUsage(THREE.DynamicDrawUsage);
    this.rope = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 6, 1, true).translate(0, .5, 0), new THREE.MeshStandardMaterial({ name: 'drop_line', color: 0x14181b, roughness: .6, metalness: .4 }), LINES);
    // what a light does in fog: a soft disc round it that outlives the shape behind it. Red eyes first, then a machine. Amber when it is yours, white when it wears the collar
    const hg = new THREE.RingGeometry(0, 1, 20, 6), hp = hg.attributes.position, hc = new Float32Array(hp.count * 3); for (let i = 0; i < hp.count; i++) { const l = hyp(hp.getX(i), hp.getY(i)), k = Math.max(0, 1 - l) ** 2.6 + .9 * Math.max(0, 1 - l * 5); hc[i * 3] = hc[i * 3 + 1] = hc[i * 3 + 2] = k; } hg.setAttribute('color', new THREE.BufferAttribute(hc, 3));
    this.halo = new THREE.InstancedMesh(hg, new THREE.MeshBasicMaterial({ name: 'fog_light', vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false }), HALOS); this.halo.setColorAt(0, col.setRGB(1, 1, 1)); this.halo.instanceColor.setUsage(THREE.DynamicDrawUsage); this.halo.renderOrder = 7; this.nh = 0;
    for (const o of [...this.mesh, this.rope, this.halo]) { o.frustumCulled = false; o.castShadow = false; o.name = 'enemy_gear'; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); G.scene.add(o); }
    this.cols = Array.from({ length: COLLARS }, (_, i) => ({ i, e: null, live: false, t: 0, broke: false, lit: 1, h: [0, 1].map(() => ({ p: V(), v: V(), q: Qn(), w: V() })) }));
    this.lines = Array.from({ length: LINES }, (_, i) => ({ i, live: false, e: null, p: V(), v: 0, t: 0 }));
    // somebody being carried away, for as long as the people module does not draw them itself
    const g = this.load = new THREE.Group(), cloak = new THREE.MeshStandardMaterial({ name: 'carried', color: 0x59656a, roughness: .9 }), put = (geo, x, y, z, rz = 0, rx = 0, m = cloak) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, 0, rz); o.castShadow = true; g.add(o); return o; };
    put(new THREE.CapsuleGeometry(.17, .42, 4, 10), .02, .02, 0, Math.PI / 2 - .12); put(new THREE.SphereGeometry(.125, 12, 9), -.50, .02, .02); for (const s of [1, -1]) { put(new THREE.CapsuleGeometry(.075, .36, 3, 8), .50, -.02, s * .085, Math.PI / 2 + .25); put(new THREE.CapsuleGeometry(.062, .34, 3, 8), .74, -.27, s * .09, .12); } put(new THREE.CapsuleGeometry(.05, .46, 3, 8), -.22, -.24, -.14, .1);
    this.lamp = new THREE.Mesh(new THREE.SphereGeometry(.055, 10, 8), new THREE.MeshBasicMaterial({ name: 'carried_lamp', color: new THREE.Color(9, 5.6, 2.6), fog: false, toneMapped: false })); G.scene.add(g, this.lamp); this.lamp.name = 'enemy_gear';
  }
  warmDone() { this.clear(); }
  clear() { for (const c of this.cols) { c.live = false; c.e = null; } for (const l of this.lines) l.live = false; for (const o of [...this.mesh, this.rope, this.halo, this.load, this.lamp]) o.visible = false; }
  drop(e) { for (const c of this.cols) if (c.e === e) { c.e = null; if (!c.broke) c.live = false; } for (const l of this.lines) if (l.e === e) this.slack(l); }
  fit(e) { if (!SEAT[e.pool]) return null; let c = this.cols.find(c => !c.live) || this.cols.find(c => c.broke); if (!c) return null; Object.assign(c, { live: true, e, broke: false, t: 0, lit: 1 }); return c; }
  seat(e, o, q) { const S = SEAT[e.pool], I = e.body.rig.idx, A = e.body.P[I[S.a]]; if (!S.b) { o.copy(A); q.copy(e.body.Q[I[S.a]]); return S.r; } const Z = e.body.P[I[S.b]]; o.lerpVectors(A, Z, S.k); t3.subVectors(Z, A).normalize(); q.copy(e.body.Q[I[S.a]]); t2.copy(UP).applyQuaternion(q); q.premultiply(q2.setFromUnitVectors(t2, t3)); return S.r; }
  // it springs open: two halves, one each way
  snap(e) {
    const c = this.cols.find(c => c.live && c.e === e && !c.broke); if (!c) return false; c.broke = true; c.t = 0; const S = e.body.s, r = this.seat(e, t1, q1); c.r = r * S; t1.multiplyScalar(S); for (let k = 0; k < 2; k++) { const h = c.h[k]; h.p.copy(t1); h.q.copy(q1); if (k) h.q.multiply(HALF); t2.set(0, 0, 1).applyQuaternion(h.q); t2.set(1, 0, 0).applyQuaternion(h.q); h.v.copy(t2).multiplyScalar(rr(1.8, 2.8)); h.v.y += rr(2, 3); h.w.set(rr(-9, 9), rr(-6, 6), rr(-9, 9)); }
    c.at = t1.clone(); return c.at;
  }
  line(e) { const l = this.lines.find(l => !l.live); if (l) { l.live = true; l.e = e; l.v = 0; l.t = 0; } return l; }
  slack(l) { l.e = null; } // let go: it runs back up into the fog
  begin() { this.nh = 0; }
  // p: world position. size in metres; it never gets thinner than a few pixels
  light(p, size, r, g, b, cam, q, near = .12) { if (this.nh >= HALOS) return; const d = p.distanceTo(cam); m4.compose(t1.copy(p).addScaledVector(t2.copy(cam).sub(p).divideScalar(d || 1), Math.min(near, d * .3)), q, sc.setScalar(size * (.6 + d * .035))); this.halo.setMatrixAt(this.nh, m4); this.halo.setColorAt(this.nh++, col.setRGB(r, g, b)); }
  draw(dt, cam, boost) {
    this.halo.visible = this.nh > 0; this.halo.count = Math.max(1, this.nh); if (this.nh) { this.halo.instanceMatrix.needsUpdate = true; this.halo.instanceColor.needsUpdate = true; }
    let any = false; const [A, B_] = this.mesh; for (const c of this.cols) for (let k = 0; k < 2; k++) {
      const n = c.i * 2 + k; if (!c.live) { m4.makeScale(0, 0, 0); A.setMatrixAt(n, m4); B_.setMatrixAt(n, m4); continue; } any = true; let L;
      if (!c.broke) { const e = c.e, S = e.body.s, r = this.seat(e, t1, q1) * S; t1.multiplyScalar(S); if (e.sink) t1.y -= e.sink; if (k) q1.multiply(HALF); m4.compose(t1, q1, sc.setScalar(r)); if (!k) c.lit += ((e.alive ? 1 : 0) - c.lit) * Math.min(1, dt * 5); L = (3.4 + 1.1 * Math.sin(this.G.time.t * 3.1 + c.i)) * boost(e) * c.lit; }
      else { const h = c.h[k]; if (!k) c.t += dt; h.v.y -= 9.8 * dt; h.p.addScaledVector(h.v, dt); q1.set(h.w.x * dt * .5, h.w.y * dt * .5, h.w.z * dt * .5, 1).normalize(); h.q.premultiply(q1).normalize(); if (h.p.y < .05) { h.p.y = .05; h.v.y *= -.3; h.v.x *= .6; h.v.z *= .6; h.w.multiplyScalar(.5); } m4.compose(h.p, h.q, sc.setScalar(c.r)); L = c.t < .8 ? (R() < .5 ? 9 : .4) * (1 - c.t) : .02; if (k && c.t > 7) { c.live = false; c.e = null; } }
      A.setMatrixAt(n, m4); B_.setMatrixAt(n, m4); B_.setColorAt(n, col.setRGB(L, L * 1.02, L * 1.08));
    }
    A.visible = B_.visible = any; if (any) { A.instanceMatrix.needsUpdate = B_.instanceMatrix.needsUpdate = true; B_.instanceColor.needsUpdate = true; }
    any = false; for (const l of this.lines) { if (!l.live) { m4.makeScale(0, 0, 0); this.rope.setMatrixAt(l.i, m4); continue; } any = true; if (!l.e) { l.v += 26 * dt; l.p.y += l.v * dt; if (l.p.y > 16) l.live = false; } m4.compose(l.p, q1.identity(), sc.set(.019, Math.max(.1, 20 - l.p.y), .019)); this.rope.setMatrixAt(l.i, m4); } this.rope.visible = any; if (any) this.rope.instanceMatrix.needsUpdate = true;
  }
}
