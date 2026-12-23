// Flushing charges: small pucks that beep faster and faster next to someone who will not move. Pooled, two instanced draw calls. They can be shot.
import * as THREE from 'three';
export const CHARGE = { fuse: [2.6, 2.3, 2.0], r: 3.2, dmg: 36, near: 1.1, max: 6 };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), t1 = V(), t2 = V(), one = V(1, 1, 1), sc = V(), m4 = new THREE.Matrix4(), q0 = new THREE.Quaternion(), eu = new THREE.Euler(), R = Math.random;
export class Charges {
  constructor(G, rig) {
    this.G = G; const n = CHARGE.max; this.list = Array.from({ length: n }, (_, i) => { const c = { id: i, live: false, alive: true, kind: 'charge', charge: true, pos: V(), vel: V(), t: 0, fuse: 2, rest: false, beep: 0, spin: 0, stunT: 0, role0: 'charge' }; c.damage = (a, o) => { if (c.live) this.burst(c, true); return false; }; return c; });
    const body = new THREE.LatheGeometry([[0, 0], [.105, 0], [.125, .018], [.125, .036], [.095, .058], [.045, .062], [.045, .078], [0, .080]].map(p => new THREE.Vector2(...p)), 20), ring = new THREE.TorusGeometry(.105, .013, 6, 24); ring.rotateX(Math.PI / 2); ring.translate(0, .050, 0); const cap = new THREE.SphereGeometry(.034, 10, 6); cap.translate(0, .082, 0); const pos = [ring, cap].map(g => g.toNonIndexed()), glow = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'uv']) { const a = pos.map(g => g.attributes[k].array), f = new Float32Array(a[0].length + a[1].length); f.set(a[0]); f.set(a[1], a[0].length); glow.setAttribute(k, new THREE.BufferAttribute(f, k === 'uv' ? 2 : 3)); }
    const mb = new THREE.MeshStandardMaterial({ name: 'charge', color: 0x8a2a14, roughness: .45, metalness: .3 }), mg = new THREE.MeshStandardMaterial({ name: 'charge_glow', color: 0x100404, emissive: new THREE.Color(1, .12, .02), emissiveIntensity: 9 }); mg.userData.noWet = true;
    this.mesh = [new THREE.InstancedMesh(body, mb, n), new THREE.InstancedMesh(glow, mg, n)]; for (const o of this.mesh) { o.frustumCulled = false; o.castShadow = false; o.name = 'enemy_charge'; o.visible = false; m4.makeScale(0, 0, 0); for (let i = 0; i < n; i++) o.setMatrixAt(i, m4); o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); G.scene.add(o); }
  }
  clear() { for (const c of this.list) c.live = false; for (const o of this.mesh) o.visible = false; }
  launch(from, x, z, by) {
    const c = this.list.find(q => !q.live); if (!c) return false; const N = this.G.enemies.nav; if (!N.ok(x, z)) { const n = N.near(x, z); if (n < 0) return false; x = N.cx(n % N.w); z = N.cz((n / N.w) | 0); }
    const d = Math.hypot(x - from.x, z - from.z), T = Math.min(1.5, .55 + d * .045), g = 11; c.pos.copy(from); c.vel.set((x - from.x) / T, (.05 - from.y + .5 * g * T * T) / T, (z - from.z) / T); c.live = true; c.rest = false; c.air = 0; c.t = 0; c.fuse = CHARGE.fuse[Math.max(0, (by?.mods.flush || 1) - 1)]; c.beep = 0; c.by = by; this.G.events.emit('flush:launch', { charge: c, pos: c.pos, enemy: by }); return true;
  }
  update(dt) {
    let any = false; const G = this.G, ph = G.physics; for (const c of this.list) {
      if (!c.live) { m4.makeScale(0, 0, 0); for (const o of this.mesh) o.setMatrixAt(c.id, m4); continue; } any = true; let k = 1;
      if (!c.rest) {
        c.air += dt; c.vel.y -= 11 * dt; const L = c.vel.length() * dt; t1.copy(c.vel).normalize(); const h = ph.raycast(c.pos, t1, L + .1); if (h) { c.pos.addScaledVector(t1, Math.max(0, h.dist - .1)); const n = h.normal, v = c.vel.dot(n); c.vel.addScaledVector(n, -1.35 * v).multiplyScalar(.45); if (n.y > .7 && Math.abs(v) < 3) { c.rest = true; } } else c.pos.addScaledVector(t1, L); if (c.pos.y < .02) { c.pos.y = .015; c.vel.y *= -.3; c.vel.x *= .35; c.vel.z *= .35; if (Math.abs(c.vel.y) < 1.2) c.rest = true; } if (c.air > 4) c.rest = true; if (c.rest) { c.vel.set(0, 0, 0); G.events.emit('flush:drop', { charge: c, pos: c.pos, dur: c.fuse }); }
      } else {
        c.t += dt; c.beep -= dt; const u = c.t / c.fuse; if (c.beep <= 0) { c.beep = .42 * (1 - u) + .07; c.lit = .055; G.events.emit('flush:beep', { charge: c, pos: c.pos, u }); } c.lit -= dt; k = c.lit > 0 ? 1.9 : .55; if (c.t >= c.fuse) { this.burst(c, false); continue; }
      }
      q0.setFromEuler(eu.set(c.rest ? 0 : c.air * 9, c.id, 0)); m4.compose(c.pos, q0, one); this.mesh[0].setMatrixAt(c.id, m4); m4.compose(c.pos, q0, sc.setScalar(k > 1 ? 1.25 : .96)); this.mesh[1].setMatrixAt(c.id, m4); if (c.lit > .04 && c.pos.distanceToSquared(G.player.pos) < 400) G.lighting.flash?.({ pos: t2.copy(c.pos).setY(c.pos.y + .3), color: '#ff3a18', intensity: 5, dur: .05 });
    }
    for (const o of this.mesh) { o.visible = any; if (any) o.instanceMatrix.needsUpdate = true; }
  }
  // shot: it goes off early, but a little weaker: worth doing from a distance
  burst(c, shot) {
    c.live = false; const G = this.G, P = G.player, p = t2.copy(c.pos).setY(c.pos.y + .25), d = Math.hypot(P.pos.x - p.x, P.pos.z - p.z), r = CHARGE.r * (shot ? .8 : 1), seen = d < r && Math.abs(P.pos.y - c.pos.y) < 2 && G.physics.clear(p, t1.copy(P.pos).setY(P.pos.y + .8));
    G.events.emit('flush:burst', { pos: p.clone(), r, shot }); if (seen && P.alive) P.damage((G.enemies?.dir.soft() ?? 1) * CHARGE.dmg * (1 - THREE.MathUtils.smoothstep(d, CHARGE.near, r)) * (shot ? .7 : 1) + 3, p.clone()); if (d < 12) P.addTrauma?.(.5 * (1 - d / 12));
    for (const e of G.enemies.list) if (e.alive && e.kind !== 'reaper' && e.kind !== 'scout') { const q = Math.hypot(e.pos.x - p.x, e.pos.z - p.z); if (q < r) e.damage(60 * (1 - q / r), { part: 'torso', dir: t1.subVectors(e.pos, p).setY(.2).normalize().clone(), point: e.pos.clone().setY(1), force: 1.3 }); }
    const F = G.weapons?.fx; G.lighting.flash?.({ pos: p, color: '#ffa050', intensity: 60, dur: .14 }); if (!F?.spark) return; const v = V(); for (let i = 0; i < 34; i++) { const a = R() * 6.28, u = R(), s = 4 + R() * 9; F.spark(p, v.set(Math.cos(a) * s * (1 - u * .6), u * 8, Math.sin(a) * s * (1 - u * .6)), .3 + R() * .5, .006, .03, 14, 5, 1); } for (let i = 0; i < 9; i++) F.puff(p, v.set((R() - .5) * 4, R() * 2.4, (R() - .5) * 4), .9 + R() * .8, .25, 1.5, .10, .09, .085, .55);
  }
  raycast(o, d, best) { let hit = null; for (const c of this.list) { if (!c.live) continue; const x = c.pos.x - o.x, y = c.pos.y + .06 - o.y, z = c.pos.z - o.z, t = x * d.x + y * d.y + z * d.z; if (t < 0 || t > best) continue; if (x * x + y * y + z * z - t * t < .035) { best = t; hit = c; } } return hit ? { hit, dist: best } : null; }
}
