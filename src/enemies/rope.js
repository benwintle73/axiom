// A cord: points in the world, drawn as short round pieces with round joints. Whoever owns it writes the points. hang(): one that swings; lay(): one that lies on the floor round corners.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), d = V(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = V(0, 1, 0), s = V(), c = V();
export class Rope {
  constructor(parent, n, r, color, rough = .72) {
    this.n = n; this.r = r; this.p = Array.from({ length: n }, () => V()); this.o = this.p.map(() => V()); this.live = false; const mat = new THREE.MeshStandardMaterial({ color, roughness: rough }); mat.name = 'cord'; mat.userData.noWet = true;
    this.a = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 8, 1, true), mat, n - 1); this.b = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), mat, n); for (const o of [this.a, this.b]) { o.frustumCulled = false; o.castShadow = o.receiveShadow = true; o.layers.enable(9); o.name = 'cord'; parent.add(o); } this.draw();
  }
  show(v) { this.live = v; this.a.visible = this.b.visible = v; }
  draw() { const { p, n, r } = this; for (let i = 0; i < n; i++) { m.makeScale(r, r, r).setPosition(p[i]); this.b.setMatrixAt(i, m); if (i === n - 1) break; d.subVectors(p[i + 1], p[i]); const l = d.length() || 1e-4; q.setFromUnitVectors(Y, d.divideScalar(l)); this.a.setMatrixAt(i, m.compose(c.addVectors(p[i], p[i + 1]).multiplyScalar(.5), q, s.set(r, l, r))); } this.a.instanceMatrix.needsUpdate = this.b.instanceMatrix.needsUpdate = true; }
  // from A to B (B null: it hangs free), len long, falling, resting on a floor
  start(A, B, len) { const E = B || c.copy(A).setY(Math.max(this.r, A.y - len)); for (let i = 0; i < this.n; i++) { this.p[i].lerpVectors(A, E, i / (this.n - 1)); this.o[i].copy(this.p[i]); } this.show(true); }
  hang(dt, A, B, len, floor = 0) {
    const { p, o, n, r } = this, h = 1 / 90, L = len / (n - 1); this.t = Math.min(.05, (this.t || 0) + dt); while (this.t >= h) {
      this.t -= h; for (let i = 0; i < n; i++) { const a = p[i], b = o[i], x = a.x - b.x, y = a.y - b.y, z = a.z - b.z, k = a.y <= floor + r * 1.2 ? .82 : .992; b.copy(a); a.x += x * k; a.y += y * k - 9.8 * h * h; a.z += z * k; }
      for (let it = 0; it < 14; it++) { p[0].copy(A); if (B) p[n - 1].copy(B); for (let i = 0; i < n - 1; i++) { const a = p[i], b = p[i + 1]; d.subVectors(b, a); const l = d.length() || 1e-4; if (l <= L) continue; d.multiplyScalar((l - L) / l * .5); if (i) a.add(d); else b.sub(d); if (i < n - 2 || !B) b.sub(d); else a.add(d); } for (let i = 1; i < n - 1 + !B; i++) if (p[i].y < floor + r) p[i].y = floor + r; }
    } p[0].copy(A); if (B) p[n - 1].copy(B); this.draw();
  }
  // along the floor through pins [[x, z]...], up at both ends to A and B; slack: how much is left over, laid in lazy bends
  lay(A, pins, B, slack, floor = 0) {
    const P = this.p, n = this.n, pts = [[A.x, A.y, A.z], ...pins.map(([x, z]) => [x, floor + this.r, z]), [B.x, B.y, B.z]], ds = [0]; for (let i = 1; i < pts.length; i++) ds.push(ds[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][2] - pts[i - 1][2])); const T = ds[ds.length - 1] || 1, w = Math.min(.55, Math.sqrt(Math.max(0, slack) / T) * .5);
    for (let k = 0; k < n; k++) { const u = k / (n - 1) * T; let i = 1; while (i < pts.length - 1 && ds[i] < u) i++; const f = (u - ds[i - 1]) / ((ds[i] - ds[i - 1]) || 1), a = pts[i - 1], b = pts[i], dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz) || 1, e = Math.min(1, u / 1.2, (T - u) / 1.2), side = Math.sin(u * 1.35 + ds.length) * w * e, up = (v, y) => { const g = 1 - v / .9; return v < .9 ? y * g * g * (slack > .3 ? 1 : .9) : 0; }; P[k].set(a[0] + dx * f - dz / l * side, Math.max(floor + this.r, floor + up(u, A.y - floor) + up(T - u, B.y - floor)), a[2] + dz * f + dx / l * side); if (slack < .2) P[k].y = Math.max(P[k].y, floor + this.r + (A.y + (B.y - A.y) * u / T - floor) * (1 - slack / .2)); }
    P[0].copy(A); P[n - 1].copy(B); this.draw();
  }
}
