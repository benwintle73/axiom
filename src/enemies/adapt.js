// What a machine wears for the later answers: guards on the shins (LEG GUARDS), a band on each arm in the color of the gun it is proof against (TUNED ARMOR).
// Instanced: five draw calls for everybody, and none when nobody wears any. You can always see what a machine carries before it matters.
import * as THREE from 'three';
import { B } from './rig.js';
const V = () => new THREE.Vector3(), Qn = () => new THREE.Quaternion(), t1 = V(), t2 = V(), t3 = V(), sc = V(), q1 = Qn(), q2 = Qn(), m4 = new THREE.Matrix4(), UP = new THREE.Vector3(0, 1, 0), MAX = 12;
export const GUN_LIGHT = { carbine: [3.2, 1.15, .06], shotgun: [1.5, .12, 3.4] }; // amber for the rifle, violet for the shotgun
const SHINS = [[B.shinL, B.footL], [B.shinR, B.footR]], ARMS = [[B.uarmL, B.farmL], [B.uarmR, B.farmR]];
export class Adapt {
  constructor(G) {
    this.G = G; const lathe = (pts, a, w, n = 14) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), n, a - w / 2, w), n = MAX * 2;
    // a shell round the front of the shin, one long: 0 at the knee, -1 at the ankle, with a cap over the knee, a lip at the bottom and one lit slot down the front
    const shell = lathe([[.058, -.88], [.069, -.88], [.074, -.84], [.074, -.73], [.074, -.73], [.068, -.68], [.068, -.68], [.076, -.42], [.086, -.12], [.086, -.12], [.094, -.04], [.095, .08], [.088, .16], [.074, .18]], Math.PI, 3.0, 20);
    const strip = lathe([[.0695, -.63], [.0735, -.62], [.0855, -.19], [.0835, -.17]], Math.PI, .30, 4), band = lathe([[.076, -.5], [.088, -.5], [.092, -.36], [.092, .36], [.088, .5], [.076, .5]], 0, Math.PI * 2, 18), lamp = lathe([[.093, -.17], [.0965, -.15], [.0965, .15], [.093, .17]], 0, Math.PI * 2, 18);
    const steel = (name, color, roughness) => { const m = new THREE.MeshStandardMaterial({ name, color, roughness, metalness: .55, side: THREE.DoubleSide }); m.userData.noWet = true; return m; }, light = (name, c) => { const m = new THREE.MeshBasicMaterial({ name, color: new THREE.Color(...c), fog: false, toneMapped: false, side: THREE.DoubleSide }); m.userData.noWet = true; return m; };
    this.mesh = [new THREE.InstancedMesh(shell, steel('greave', 0x4a5057, .4), n), new THREE.InstancedMesh(strip, light('greave_light', [2.6, 2.7, 2.9]), n), new THREE.InstancedMesh(band, steel('tuned', 0x2a2e33, .36), n), new THREE.InstancedMesh(lamp, light('tuned_rifle_light', GUN_LIGHT.carbine), n), new THREE.InstancedMesh(lamp, light('tuned_shotgun_light', GUN_LIGHT.shotgun), n)];
    for (const o of this.mesh) { o.frustumCulled = false; o.castShadow = /greave$|tuned$/.test(o.material.name); o.receiveShadow = o.castShadow; o.name = o.material.name; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < n; i++) o.setMatrixAt(i, m4.makeScale(0, 0, 0)); G.scene.add(o); }
  }
  // along: how far down the bone it sits; len: how long it is (0: as long as the bone)
  seat(e, a, b, along, len) { const { P, Q, s } = e.body, A = P[a], Z = P[b]; t3.subVectors(Z, A); const L = t3.length() || 1; t3.divideScalar(L); t1.copy(A).addScaledVector(t3, along * L).multiplyScalar(s); t1.y += (e.base || 0) - (e.sink || 0); q1.copy(Q[a]); t2.copy(UP).applyQuaternion(q1); t3.negate(); q1.premultiply(q2.setFromUnitVectors(t2, t3)); // limbs hang: the bone runs down, the part is drawn from the top down
    m4.compose(t1, q1, sc.set(s, (len || L) * s, s)); }
  draw(list) {
    const [G1, G2, T1, A, S] = this.mesh; let g = 0, gl = 0, t = 0, a = 0, v = 0;
    for (const e of list) {
      if (e.off || e.body.lod < 0 || !e.body.rig.spec.plates?.cuisL) continue; const lit = e.alive ? !(e.stunT > 0) || Math.random() < .4 : Math.random() > e.bodyT * 1.2; // the lights stutter under an EMP and die with the machine
      if (e.greaved && g < MAX * 2) for (const [p, q] of SHINS) { this.seat(e, p, q, 0, 0); G1.setMatrixAt(g++, m4); if (lit) G2.setMatrixAt(gl++, m4); }
      if (e.tuned && t < MAX * 2) for (const [p, q] of ARMS) { this.seat(e, p, q, .52, .115); T1.setMatrixAt(t++, m4); if (lit) e.tuned === 'shotgun' ? S.setMatrixAt(v++, m4) : A.setMatrixAt(a++, m4); }
    }
    for (const [o, n] of [[G1, g], [G2, gl], [T1, t], [A, a], [S, v]]) { o.count = n; o.visible = n > 0; if (n) o.instanceMatrix.needsUpdate = true; }
  }
}
