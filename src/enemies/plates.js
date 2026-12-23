// Parts that come off: shell plates, a crowd screen, a mast. On: they follow their parent and rattle when hit. Gone: hidden. Loose: they fly, land and stay on the floor.
import * as THREE from 'three';
const R = Math.random, rr = (a, b) => a + (b - a) * R(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), t1 = V(), t2 = V(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion();
export class Plates {
  constructor(rig, body, ph) {
    this.body = body; this.ph = ph; this.S = rig.s; this.r = rig.spec.r; this.list = Object.entries(rig.spec.plates).map(([name, [par, n, th]]) => { const bone = rig.idx[name], p = par === null ? -1 : rig.idx[par]; return { name, bone, par: p, o: p < 0 ? V() : V().subVectors(rig.at[bone], rig.at[p]), n: V(...n).normalize(), th, on: true, loose: false, p: V(), v: V(), q: new THREE.Quaternion(), w: V(), sh: V(), sv: V(), rest: 0 }; }); this.by = Object.fromEntries(this.list.map(p => [p.name, p]));
  }
  // off: names of the parts this one does not have
  reset(off = []) { for (const p of this.list) { p.on = !off.includes(p.name); p.loose = false; p.rest = 0; p.sh.set(0, 0, 0); p.sv.set(0, 0, 0); this.body.gone[p.bone] = p.on ? 0 : 1; } this.body.sphere.radius = this.r; }
  has(name) { return !!this.by[name]?.on; }
  rattle(name, k) { const p = this.by[name]; if (p?.on) p.sv.set(rr(-1, 1), rr(-1, 1), rr(-1, 1)).multiplyScalar(1.6 * k); }
  tear(name, dir, k = 1) {
    const p = this.by[name]; if (!p?.on) return false; const { P, Q } = this.body; p.on = false; p.loose = true; p.p.copy(P[p.bone]); p.q.copy(Q[p.bone]); t1.copy(p.n).applyQuaternion(Q[p.bone]); p.v.copy(t1).multiplyScalar(2.6 * k).addScaledVector(dir, .5); p.v.y = 1.5 * k + R() * .6; p.v.x += rr(-.5, .5); p.v.z += rr(-.5, .5); p.w.set(rr(-5, 5), rr(-3, 3), rr(-5, 5)); p.rest = 0; return true;
  }
  update(dt) {
    const { P, Q } = this.body, S = this.S; let far = 0; for (const p of this.list) {
      if (p.on) { if (p.par >= 0) { P[p.bone].copy(p.o).applyQuaternion(Q[p.par]).add(P[p.par]); Q[p.bone].copy(Q[p.par]); } if (p.sv.lengthSq() + p.sh.lengthSq() > 1e-6) { for (let n = Math.ceil(dt / .009), h = dt / n; n-- > 0;) { p.sv.addScaledVector(p.sh, -900 * h).multiplyScalar(1 - 16 * h); p.sh.addScaledVector(p.sv, h); } q1.set(p.sh.x, p.sh.y, p.sh.z, 1).normalize(); Q[p.bone].multiply(q1); } if (p.open) p.open(P[p.bone], Q[p.bone]); continue; }
      if (!p.loose) continue;
      if (p.rest < .5) {
        p.v.y -= 9.8 / S * dt; const ox = p.p.x, oz = p.p.z; p.p.addScaledVector(p.v, dt); const wx = p.p.x * S, wy = p.p.y * S, wz = p.p.z * S; let fl = p.th;
        for (const b of this.ph.near(wx, wz)) { const dx = wx - b.x, dz = wz - b.z, lx = Math.abs(dx * b.c - dz * b.s) - b.hx, lz = Math.abs(dx * b.s + dz * b.c) - b.hz; if (lx > .12 || lz > .12 || wy < b.y - b.hy) continue; if (wy > b.y + b.hy - .12 && lx < 0 && lz < 0) fl = Math.max(fl, (b.y + b.hy) / S + p.th); else if (wy < b.y + b.hy) { p.p.x = ox; p.p.z = oz; p.v.x *= -.3; p.v.z *= -.3; } }
        q1.set(p.w.x * dt * .5, p.w.y * dt * .5, p.w.z * dt * .5, 1).normalize(); p.q.premultiply(q1);
        if (p.p.y < fl) { p.p.y = fl; if (p.v.y < -1.2) { p.v.y *= -.28; p.w.multiplyScalar(.6); } else p.v.y = 0; const f = Math.exp(-9 * dt); p.v.x *= f; p.v.z *= f; p.w.multiplyScalar(f); t1.copy(p.n).applyQuaternion(p.q); t2.set(0, t1.y < -.2 ? -1 : 1, 0); q1.setFromUnitVectors(t1, t2); q2.identity().slerp(q1, 1 - Math.exp(-11 * dt)); p.q.premultiply(q2); p.rest = Math.abs(p.v.x) + Math.abs(p.v.z) < .05 && Math.abs(t1.y) > .995 ? p.rest + dt : 0; }
      }
      P[p.bone].copy(p.p); Q[p.bone].copy(p.q); far = Math.max(far, p.p.distanceTo(P[0]));
    } this.body.sphere.radius = Math.max(this.r, far + .4);
  }
}
