// His right hand: a red mitten round his grandfather's torch, drawn like a gun would be. And the scarf over the foot of the bed until his mother gives it to him.
import * as THREE from 'three';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), ease = t => t * t * (3 - 2 * t);
export function createHand(G, { make, ward }) {
  const E = G.events, root = new THREE.Group(), tip = new THREE.Group(); root.name = 'torch_hand'; const lens = make('torch_lens'), torch = make('torch'), mitten = make('mitten'); tip.add(torch, lens, mitten); root.add(tip); G.viewScene.add(root); root.traverse(o => { o.castShadow = false; o.frustumCulled = false; }); tip.scale.setScalar(.92);
  const hold = new THREE.Vector3(.128, -.128, -.42), aim = new THREE.Euler(.10, .13, .02, 'YXZ'); let up = 0, step = 0, sx = 0, sy = 0, py = null, pp = 0, click = 0, busy = 0, land = 0, crouch = 0;
  E.on('torch:on', () => { click = 1; }); E.on('torch:off', () => { click = 1; }); for (const e of ['cold:plug', 'cold:fuel', 'cold:prime', 'cold:crank']) E.on(e, () => { busy = .55; });
  // ---- the scarf
  const scarf = make('scarf'), home = new THREE.Vector3(4.65, .90, 6.20), a = new THREE.Vector3(), b = new THREE.Vector3(), q = new THREE.Quaternion(), q0 = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2 + .05, 0)); scarf.name = 'scarf'; ward.add(scarf); let give = -1; E.on('cold:scarf', () => { give = 0; });
  return { root, update(dt) {
    const M = G.mission, P = G.player, C = G.camera, s = M?.stage ?? 0, have = !!M?.have && s < 4 && !M.done && !(M.takeT > 0) && !G.story?.busy, use = M?.holding || M?.useT > .02; if (busy > 0) busy -= dt; if (dt) up = damp(up, have ? use || busy > 0 ? .55 : 1 : 0, have ? 6 : 9, dt); root.visible = up > .02;
    if (root.visible && dt) {
      const v = clamp((P.speed || 0) / 3.2, 0, 1.3); step += dt * (4.2 + (P.speed || 0) * 2.5); if (py === null) { py = P.yaw; pp = P.pitch; } let dy = P.yaw - py; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); sx = damp(sx, clamp(dy / dt * .010, -.05, .05), 9, dt); sy = damp(sy, clamp((P.pitch - pp) / dt * .008, -.04, .04), 9, dt); py = P.yaw; pp = P.pitch; click = Math.max(0, click - dt * 6); crouch = damp(crouch, P.crouch ? 1 : 0, 7, dt); const t = G.time.t, k = 1 - ease(clamp(up));
      root.position.set(hold.x + sx + Math.sin(step) * .0065 * v + Math.sin(t * 1.1) * .0012, hold.y - k * .34 - sy * .5 - Math.abs(Math.cos(step)) * .009 * v + Math.sin(t * 1.7) * .0016 - click * .003, hold.z + k * .06 + crouch * .015);
      root.rotation.set(aim.x - k * .9 - sy * 1.6 + Math.sin(step * 2) * .008 * v, aim.y + sx * 2.2 + Math.sin(step) * .012 * v, aim.z + Math.sin(step) * .012 * v + sx * .8, 'YXZ');
    }
    // the light leaves the glass, not the eye
    const T = G.torch; if (T) T.muzzle = root.visible;
    if (s === 0 && !M?.have && give >= 0) give = -1; const gone = s > 0 || give > 1; scarf.visible = !gone; if (gone) return; if (give < 0) { scarf.position.copy(home); scarf.quaternion.copy(q0); return; }
    give += dt * 1.15; const e = ease(clamp(give)); b.set(0, -.30, -.16).applyQuaternion(C.quaternion).add(C.position); a.lerpVectors(home, b, e); a.y += Math.sin(e * Math.PI) * .22; scarf.position.copy(a); q.copy(C.quaternion); scarf.quaternion.copy(q0).slerp(q, e);
  } };
}
