import * as THREE from 'three';
import { rnd, clamp } from './util.js';
// Ammunition from fallen machines: it is thrown clear as they go down, lies there glinting, and is yours when you walk over it. What you have no room for stays on the floor.
const DROP = { sentinel: [15, 2], hunter: [18, 2], stalker: [14, 2], scout: [8, 1], reaper: [60, 8], mercer: [45, 6] }; // [rifle rounds, shells]
const N = 14, REACH = 1.9, FLY = .55, CYAN = [.5, 1.7, 2.4];
export function createAmmo(G, assets, fx, add) {
  const { scene, events: E, physics, camera } = G, { nodes, world } = assets, items = [], M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), T = new THREE.Vector3(), one = new THREE.Vector3(1.5, 1.5, 1.5);
  // centred on itself and laid on its broadest side
  const flat = n => { const g = nodes[n].geometry.clone(); g.computeBoundingBox(); const s = g.boundingBox.getSize(new THREE.Vector3()), c = g.boundingBox.getCenter(new THREE.Vector3()); g.translate(-c.x, -c.y, -c.z); if (s.x <= s.y && s.x <= s.z) g.rotateZ(Math.PI / 2); else if (s.z <= s.y) g.rotateX(Math.PI / 2); g.computeBoundingBox(); g.computeBoundingSphere(); return g; };
  const inst = (n, m, k) => { const g = flat(n), o = new THREE.InstancedMesh(g, m, k); o.name = 'ammo_' + n; o.frustumCulled = false; o.receiveShadow = true; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.count = 0; o.userData.h = -g.boundingBox.min.y * 1.5; o.userData.noMirror = true; scene.add(o); return o; };
  // a little larger than in the gun and with a faint light of their own, so a dark thing on a dark street can be read as what it is
  const seen = (m, r, g, b) => { const c = m.clone(); c.name += '_ammo'; c.userData.noWet = true; c.emissive = new THREE.Color(r, g, b); c.emissiveMap = m.map; return c; };
  const mags = inst('vk_mag', seen(world.vk, .30, .52, .64), N), shells = inst('bk_shell', seen(world.bk, .5, .36, .3), N * 2);
  const floor = (x, z, y) => { const g = physics.groundHeight(x, z, y, .1), f = fx.flood; return f && g < f.W && f.wet(x, z) ? [f.W + .004, true] : [g, false]; };
  const open = (x, z, y) => !physics.near(x, z).some(b => y + .3 < b.y + b.hy && y + 1 > b.y - b.hy && physics.overlap(b, x, z, .15));
  function drop(e, pos) {
    const d = DROP[e?.role0 || e?.kind] || DROP.sentinel, more = left() < 60 ? 1.8 : 1, y = pos.y || 0, pl = G.player.pos; let x = pos.x, z = pos.z; // towards you if there is room, else round the body, else where it stood
    const a0 = Math.atan2(pl.x - x, pl.z - z); for (const a of [0, .9, -.9, 1.8, -1.8, 3.1]) { const u = x + Math.sin(a0 + a) * .85, v = z + Math.cos(a0 + a) * .85; if (open(u, v, y) && Math.abs(floor(u, v, y + .4)[0] - floor(x, z, y + .4)[0]) < .5) { x = u; z = v; break; } }
    const [f, wet] = floor(x, z, y + .4); if (items.length >= N) items.shift(); items.push({ r: Math.round(d[0] * more), s: Math.round(d[1] * more), x, z, y: f, wet, x0: pos.x, y0: Math.max(f, y) + 1.05, z0: pos.z, t: 0, g: 0, yaw: rnd(3.1), two: Math.random() * 6 });
  }
  // nobody is ever left with nothing: when every gun has been empty for a while and none lies near, there is one more magazine at the bottom of the bag
  const left = () => (G.weapons?.slots || []).reduce((n, w) => n + (w.own ? w.mag + w.reserve : 0), 0); let dry = 0;
  function last(dt) { if (!G.weapons?.armed || !G.player.alive || left() > 0) { dry = 0; return; } const near = items.some(i => i.t < 99 && Math.abs(i.y - G.player.pos.y) < 1.4 && (i.x - G.player.pos.x) ** 2 + (i.z - G.player.pos.z) ** 2 < 400); if ((dry += dt) > (near ? 14 : 5)) { // what lies on another floor, or behind something, is no use to you
    dry = 0; const got = add(30, 4); if (got[0] || got[1]) E.emit('ammo:get', { r: got[0], s: got[1], p: { x: G.player.pos.x, z: G.player.pos.z } }); } }
  E.on('enemy:death', p => { if (G.weapons?.armed !== undefined && p.enemy) drop(p.enemy, p.pos || p.enemy.pos); });
  E.on('boss', p => { if (p.pos && (p.k === 'part' || p.k === 'open' && left() < 70)) drop({ kind: 'mercer' }, p.pos); }); // what it tears off itself, chapter 9
  const clear = () => { items.length = 0; draw(); }; E.on('mission:respawn', clear);
  function draw() {
    let k = 0, s = 0; const own = G.weapons?.has?.('shotgun'); items.forEach(i => {
      const u = clamp(i.t / FLY), h = mags.userData.h, bob = i.wet && u >= 1 ? Math.sin(G.time.t * 1.7 + i.two) * .012 : 0; P.set(i.x0 + (i.x - i.x0) * u, i.y0 + (i.y - i.y0) * u + Math.sin(u * Math.PI) * .5 + bob, i.z0 + (i.z - i.z0) * u);
      if (i.r > 0) { Q.setFromAxisAngle(Y, i.yaw + (1 - u) * 5); if (u < 1) Q.multiply(new THREE.Quaternion().setFromAxisAngle(T.set(1, 0, .3).normalize(), (1 - u) * 9)); mags.setMatrixAt(k++, M.compose(T.copy(P).setY(P.y + h), Q, one)); }
      if (i.s > 0 && own) for (const e of [0, 1]) { Q.setFromAxisAngle(Y, i.yaw + 1.1 + e * .7); shells.setMatrixAt(s++, M.compose(T.set(P.x + Math.sin(i.two + e * .5) * .24, P.y + shells.userData.h, P.z + Math.cos(i.two + e * .5) * .24), Q, one)); }
    }); mags.count = k; shells.count = s; /* never hidden: that keeps their programs in the warm-up; nothing is drawn at count 0 */ mags.instanceMatrix.needsUpdate = shells.instanceMatrix.needsUpdate = true;
  }
  let live = false;
  function update(dt) {
    last(dt);
    if (!items.length) { if (live) { draw(); live = false; } return; } live = true; const p = G.player, alive = p.alive;
    for (let k = items.length - 1; k >= 0; k--) {
      const i = items[k], was = i.t; i.t += dt; if (was < FLY && i.t >= FLY) E.emit('ammo:land', { pos: T.set(i.x, i.y, i.z).clone(), wet: i.wet });
      const dx = p.pos.x - i.x, dz = p.pos.z - i.z, q = dx * dx + dz * dz;
      const low = p.slideT > 0; if (i.t >= FLY && alive && G.weapons.armed && q < (low ? 2.6 * 2.6 : REACH * REACH) && Math.abs(p.pos.y - i.y) < 1.4) {
        const got = add(i.r, i.s); if (low && !i.slid) { i.slid = true; if (G.weapons.scoop()) fx.glow(P.set(i.x, i.y + .3, i.z), .8, .35, ...CYAN); } if (got[0] || got[1]) { i.r -= got[0]; i.s -= got[1]; E.emit('ammo:get', { r: got[0], s: got[1], p: { x: i.x, z: i.z } }); fx.glow(P.set(i.x, i.y + .2, i.z), .4, .3, ...CYAN); if (i.r <= 0 && (i.s <= 0 || !G.weapons.has('shotgun'))) { items.splice(k, 1); continue; } }
      }
      if (i.t >= FLY && (i.g -= dt) <= 0) { i.g = 1.1; if ((camera.position.x - i.x) ** 2 + (camera.position.z - i.z) ** 2 < 700) fx.glow(P.set(i.x, i.y + .03, i.z), .62, 1.6, CYAN[0] * .055, CYAN[1] * .055, CYAN[2] * .055, 0, 0); }
    }
    draw();
  }
  draw(); return { items, update, clear, drop };
}
