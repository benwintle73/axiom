import * as THREE from 'three';
import { dawnOf } from './lightdefs.js';
import { LOOKS, LOWFOG, SKIES, POOL, mixLook } from './looks.js';
// Decides, every frame, which zones are drawn and how they look. Reads the camera, not G.zone, so menus and test poses work too.
// Zones joined by a doorway are loaded together (side A / side B in the shader), so walking through changes nothing but a gentle exposure drift.
// Moving to another group happens in a closed cab: shadow maps are redrawn over the next frames and the looks blend while it hums.
const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function createZones(G, U, { set, sky, metro }) {
  const { layout } = G, dawn = dawnOf(layout), wv = x => .5 + .5 * Math.sin(x), puff = [0, 0, 0, 0], inside = p => layout.dry.some(d => p.x > d.x0 && p.x < d.x1 && p.z > d.z0 && p.z < d.z1), groups = set.groups, objs = {}, outdoor = id => !layout.zones.find(z => z.id === id).indoor;
  G.level.group.traverse(o => { const m = /^zone_([a-z]+)/.exec(o.name); if (m) (objs[m[1]] ||= []).push(o); });
  const two = ['uSkyC', 'uAmbC', 'uMixC', 'uRoomC', 'uFogC'].map(k => U[k].value), fr = new THREE.Frustum(), m4 = new THREE.Matrix4(), box = new THREE.Box3(), clone = l => mixLook(l, l, 0);
  // a chain: more than two places in one group. The pair that counts is picked by the eye: [near, far, line between them (z), the pair holds down to this z, doorway { x, hx, h, id }]
  const linkOf = (g, p) => g.chain ? g.chain.find(c => p.z > c[3]) || g.chain.at(-1) : null, seen = (x, hx, h, z) => { box.min.set(x - hx - .1, -.1, z - .4); box.max.set(x + hx + .1, h + .1, z + .4); return fr.intersectsBox(box); };
  let cur = -1, soft = false, fade = 1; const old = [clone(LOOKS[layout.zones[0].id]), clone(LOOKS[layout.zones[0].id])], eye = clone(LOOKS[layout.zones[0].id]), tA = {}, tB = {}, key = [0, 0, 0];
  G.events.on('ride:move', () => { soft = true; });
  const zoneOf = p => layout.zoneAt ? layout.zones.find(q => q.id === layout.zoneAt(p.x, p.z)) : layout.zones.find(q => p.x >= q.x0 - 30 && p.x <= q.x1 + 30 && p.z >= q.z0 && p.z < q.z1) || layout.zones[0];
  const write = (l, i) => { const o = i * 4, [S, M, X, F, D] = two; for (let k = 0; k < 3; k++) { S[o + k] = l.sky[k]; M[o + k] = l.amb[k]; F[o + k] = l.room[k]; } M[o + 3] = l.env; F[o + 3] = l.vol; X[o] = l.out; X[o + 1] = l.gloss; if (dawn) { const t = U.uTime.value, k = wv(t * .047) * .6 + wv(t * .019 + 2) * .4; puff[0] = l.fog[0] * (.90 + .20 * k); puff[1] = l.fog[1] * (.70 + .60 * k); puff[2] = l.fog[2]; puff[3] = l.fog[3]; D.set(puff, o); } else D.set(l.fog, o); };
  function palette(g) {
    const p = SKIES[g.zones[1]] || SKIES[g.zones[0]] || SKIES.avenue, H = U.uHz.value; H.set(p.z, 0); H.set(p.h, 3); H.set(p.g, 6); H.set(p.r, 9); U.uHzK.value.z = p.k[0]; U.uHzK.value.w = p.k[1];
    sky.own.uDark.value.fromArray(p.dark); sky.own.uLit.value.fromArray(p.lit);
  }
  const show = (id, v) => { for (const o of objs[id] || []) o.visible = v; };
  const api = {
    eye, lock: false, mirror: false, get zone() { return api._z; },
    // all zones of a group on, everything else off; returns the undo
    showGroup(g) { const was = []; for (const id in objs) for (const o of objs[id]) { was.push([o, o.visible]); o.visible = groups[g].zones.includes(id); } return () => { for (const [o, v] of was) o.visible = v; }; },
    // returns true when the view was cut to another place
    update(dt, first) {
      const cam = G.camera, p = cam.position, z = api._z = zoneOf(p), gi = Math.max(0, groups.findIndex(g => g.zones.includes(z.id))), g = groups[gi], K = linkOf(g, p), A = K ? K[0] : g.zones[0], B = K ? K[1] : g.zones[1], line = K ? K[2] : g.split; let cut = false; if (K) U.uSplit.value = line;
      if (gi !== cur) { cut = !soft || first; if (!cut) { mixLook(eye, eye, 0, old[0]); mixLook(eye, eye, 0, old[1]); } fade = cut ? 1 : 0; cur = gi; U.uSplit.value = g.split; const w = POOL[A]; if (w) U.uPool.value.fromArray(w); else U.uPool.value.w = 0; set.setGroup(gi, cut, p); }
      soft = false; fade = Math.min(1, fade + dt / 2.4);
      const a = metro ? metro.look(A) : LOOKS[A], b = B ? metro ? metro.look(B) : LOOKS[B] : a, f = fade * fade * (3 - 2 * fade), la = f < 1 ? mixLook(old[0], a, f, tA) : a, lb = f < 1 ? mixLook(old[1], b, f, tB) : b; write(la, 0); write(lb, 1);
      mixLook(la, lb, B ? g.inner ? g.inner(p) : smooth(2.2, -2.2, p.z - line) : 0, eye);
      const src = B && outdoor(B) ? lb : la, live = set.glow; for (let k = 0; k < 3; k++) key[k] = src.key[k] * live; U.uKeyC.value.set(key[0], key[1], key[2], eye.far); palette(K ? { zones: K } : g); set.setBase(z.indoor ? .32 : .4);
      // the other side of the doorway is drawn only when the door is open and its frame is in view
      if (!api.lock) {
        let other = !!B; if (g.door) { const D = g.door, d = D.id && layout.doors[D.id]; if (Math.abs(p.z - g.split) > 1.2) { fr.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const hx = D.hx || D.x, cx = D.hx ? D.x : 0; box.min.set(cx - hx - .1, -.1, g.split - .4); box.max.set(cx + hx + .1, D.h + .1, g.split + .4); other = (!d || (d.open ?? 0) > 0) && fr.intersectsBox(box); } }
        if (g.chain) { fr.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (const id in objs) show(id, id === z.id || g.chain.some(c => { if (!(c[0] === id && c[1] === z.id || c[1] === id && c[0] === z.id)) return false; const o = c[4]; return Math.abs(p.z - c[2]) < 1.2 || (!o.id || (layout.doors[o.id].open ?? 0) > 0) && seen(o.x, o.hx, o.h, c[2]); })); }
        else for (const id in objs) show(id, id === z.id || (other && g.zones.includes(id)));
        sky.mesh.visible = !z.indoor || (other && g.zones.some(outdoor)); api.mirror = dawn ? true : (eye.gloss > .02 && !!z.indoor) || (U.uWetK.value > 0 && !z.indoor);
      }
      if (dawn) { // height of the water and of the fog here, is the camera under cover, are there puddles on the ground
        const S = U.uSea.value, roof = z.id === 'roof', ins = !z.indoor && inside(p) ? 1 : 0; S.x = roof ? -99 : layout.water; S.y = first ? ins : S.y + (ins - S.y) * (1 - Math.exp(-4 * dt)); S.z = z.id === 'suburb' ? 0 : 1; U.uFogY.value = roof ? LOWFOG : 0;
        const F = G.scene.fog, H = eye.out; F.color.setRGB(eye.room[0] * (1 - H) + SKIES.suburb.h[0] * H, eye.room[1] * (1 - H) + SKIES.suburb.h[1] * H, eye.room[2] * (1 - H) + SKIES.suburb.h[2] * H); F.density = .012 + .026 * H; }
      return cut;
    },
  };
  return api;
}
