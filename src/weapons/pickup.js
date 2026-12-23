import * as THREE from 'three';
import { rnd } from './util.js';
// The weapons as they lie in the world: the carbine on the reception desk, the shotgun and three pulse grenades at the security locker. They vanish when taken and are back on a restart.
export function createPickups(G, assets, fx, view) {
  const { scene, events: E, layout: L, camera } = G, { nodes, world, mats } = assets, O = L.objectives || {}, R = new THREE.Raycaster(), box = new THREE.Box3(), P = new THREE.Vector3(), DOWN = new THREE.Vector3(0, -1, 0);
  const top = (x, z, y) => { const g = G.level?.group; if (!g) return y; g.updateWorldMatrix(true, true); R.set(P.set(x, y + .35, z), DOWN); R.far = .6; const h = R.intersectObject(g, true).find(q => q.object.visible && q.face && q.face.normal.y > .5); return h ? h.point.y : y; }; // what the level really draws there, else the collision box
  const lay = (o, x, z, y, yaw, roll, pitch = 0) => { const g = new THREE.Group(); g.add(o); o.position.set(0, 0, 0); o.rotation.set(pitch, 0, roll); g.rotation.y = yaw; g.updateMatrixWorld(true); box.setFromObject(g); g.position.set(x, y - box.min.y + .002, z); g.updateMatrixWorld(true); scene.add(g); return g; };
  const gun = (k, glow) => { const g = new THREE.Group(), m = nodes[k + '_world']; m.removeFromParent(); m.position.set(0, 0, 0); m.quaternion.identity(); m.material = world[k]; m.castShadow = m.receiveShadow = true; g.add(m); const l = nodes[k + '_glow']; if (glow && l) { const q = l.clone(); q.material = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.2, 2.6, 3.6), fog: false }); q.material.userData.noWet = true; g.add(q); } return g; };
  const items = [];
  if (O.carbine) { const [x, , z] = O.carbine.p, tx = x + .1, tz = z + .82, y = top(tx, tz, 1.1); items.push({ id: 'carbine', g: lay(gun('vk', true), tx, tz, y, 1.95, 1.5), p: new THREE.Vector3(tx, y + .08, tz), hide: false }); }
  if (O.locker) { const [x, , z] = O.locker.p, tx = x - .15, tz = z + .98, y = top(tx, tz, 1.1), g = lay(gun('bk'), tx, tz + .06, y, 1.42, -1.5); items.push({ id: 'shotgun', g, p: new THREE.Vector3(tx, y + .08, tz), hide: false });
    const n = new THREE.Group(); for (let i = 0; i < 3; i++) { const b = new THREE.Group(), m = nodes.pg_body.clone(), l = nodes.pg_light.clone(); m.material = world.pg; m.castShadow = true; l.material = mats.pulse; b.add(m, l); const q = lay(b, tx + .62 + i * .085, tz - .20 + (i % 2) * .05, y, rnd(-1, 1), 0, i === 1 ? 1.57 : 0); n.attach(q); } scene.add(n); items.push({ id: 'emp', g: n, p: new THREE.Vector3(tx + .7, y + .06, tz - .18), hide: false }); }
  const sync = () => { const own = { carbine: G.weapons?.armed !== false && (G.mission?.stage > 0 || G.mission?.armed), shotgun: G.weapons?.has?.('shotgun'), emp: G.emp?.have }; for (const i of items) i.g.visible = !(i.hide || own[i.id]); };
  E.on('mission:pickup', e => { for (const i of items) if (i.id === e.id || e.id === 'emp' && i.id === 'shotgun') { i.hide = true; i.g.visible = false; } });
  E.on('mission:stage', e => { for (const i of items) i.hide = i.id === 'carbine' ? e.stage > 0 : e.stage > 2; sync(); });
  let t = 0; // a soft glint now and then, so a dark thing on a dark desk still finds your eye
  return { items, sync, update(dt) { t -= dt; if (t > 0) return; t = 1.5; sync(); for (const i of items) if (i.g.visible && i.p.distanceToSquared(camera.position) < 90) fx.glow(P.copy(i.p).add(R.ray.origin.set(rnd(.15), .02, rnd(.05))), .16, .55, 1.5, 2.2, 2.8, 1.3, .06); } };
}
