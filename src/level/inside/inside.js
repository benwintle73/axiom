// Lobby, arcade, metro hall, platform and the six cabs. Models: tools/blender/in_*.py. Zones listed in GREY are still plain blocks.
import * as THREE from 'three';
import { greybox } from '../greybox.js';
import { Merger, loadModels, mat4, finish } from '../build.js';
import { insideMaterials } from './materials.js';
const HP = Math.PI / 2, CEIL = { lobby: 5, arcade: 6, metro: 5, platform: 4.5 }, GREY = [], ZONES = ['lobby', 'arcade', 'metro', 'platform'].filter(z => !GREY.includes(z));
const ARM = [-.41, 0, .45]; // hinge of the armoury door, in the desk's own space
const PAIR = { security: ['cabSec', 'outSec', 'leafSec'], flood: ['cabFlood', 'outFlood', 'leafFlood'], lift: ['cabLift', 'outLift', 'leafLift'] };
// layout kind -> prop, per zone. 'w' = already part of the zone's own model
const DRESS = { sofa: ['sofa'], bench: ['bench'], gate: ['gates'], secdesk: ['secdesk'], planter: ['planter'], kiosk: ['kioskA', 'kioskB', 'kioskC'], booth: ['boothA', 'boothB'], machine: ['ticket'], shelf: ['shelfBox', 'shelfToy', 'shelfCloth', 'shelfCloth', 'shelfPlant', 'shelfBox', 'shelfShoe', 'shelfBook'] }; // in layout order
export async function buildInside(G, ctx) {
  const L = G.layout, { zones } = ctx, grey = { ...ctx }; if (GREY.length) greybox(G, grey, GREY);
  const json = n => fetch(`${G.assetBase}models/in_${n}.json`).then(r => r.json());
  const [{ M, A }, P, C, ...W] = await Promise.all([insideMaterials(G, ctx), loadModels(G, 'in_props'), loadModels(G, 'in_cabs'), ...ZONES.map(z => loadModels(G, 'in_' + z)), ...ZONES.map(json)]);
  const S = new Merger(), zoneAt = z => (L.zones.find(o => z >= o.z0 && z < o.z1) || L.zones[0]).id, put = (lib, m, chunk) => lib ? S.put(lib, m, chunk) : console.warn('inside: missing model', chunk), I = mat4(0, 0, 0);
  ZONES.forEach((z, i) => { for (const n in W[i]) put(W[i][n], I, z); const pl = W[ZONES.length + i]; for (const c in pl) for (const [n, x, y, zz, yaw, sx, sy, sz] of pl[c]) put(P[n], mat4(x, y, zz, yaw, sx, sy, sz), c); });
  // ---- cabs: twins stand the same way round, so the ride never shows; the dead end carries a shut leaf
  const leaf = {};
  for (const id in L.rides) { const r = L.rides[id], [cab, out, lf] = PAIR[id]; for (const [d, z] of [[r.from, r.z], [r.to, r.z + r.dz]]) { const c = zoneAt(z), s = Math.sign(L.doors[d].z - z); put(C[cab], mat4(r.x, 0, z), c); put(C[lf], mat4(r.x, 0, z - s * 1.9), c); put(C[out], mat4(r.x, 0, z, s > 0 ? 0 : Math.PI), c); leaf[d] = lf; } } leaf.shutter = 'leafShutter';
  // ---- props that stand on a collision box
  const nth = {};
  for (const b of L.boxes) { const z = zoneAt(b.z), list = DRESS[b.kind]; if (!list || !ZONES.includes(z)) continue; const i = nth[b.kind] = (nth[b.kind] ?? -1) + 1, k = b.kind, n = list[i % list.length], y0 = b.y - b.hy;
    if (n === 'robotbox') { for (const [dx, dy] of [[-1.15, 0], [-.38, 0], [.38, 0], [1.15, 0], [-.75, 1], [.1, 1]]) put(P[n], mat4(b.x + dx, y0 + dy * .9, b.z, dx * .13), z); continue; }
    const long = k === 'planter' || k === 'bench', turn = long && b.hz > b.hx, wall = k === 'machine' || k === 'booth' ? (b.x > 0 ? -HP : HP) : k === 'secdesk' ? Math.PI : k === 'shelf' && i % 2 ? Math.PI : 0; // machines and booths face the hall
    put(P[n], mat4(b.x, y0, b.z, (b.yaw || 0) + (turn ? HP : 0) + wall, long ? Math.max(b.hx, b.hz) / (n === 'planter' ? 1.6 : 1.1) : 1, 1, 1), z); }
  // ---- lamp heads at the lighting module's anchors
  const D = new THREE.Object3D(), V = new THREE.Vector3();
  for (const l of L.lights) { if (!ZONES.includes(l.zone) || l.id.startsWith('cab') || l.id === 'lbHole') continue; const [x, y, z] = l.p, top = CEIL[l.zone], t = l.t || [x, 0, z];
    if (l.type === 'flood' || l.type === 'work') { D.position.set(x, y, z); D.lookAt(V.set(...t)); D.translateZ(-.04); D.updateMatrix(); put(P[l.type === 'work' ? 'spot' : 'flood'], D.matrix.clone(), l.zone); if (l.type === 'flood' && top - y > .2) put(P.stem, mat4(x, y + .1, z, 0, 1.6, top - y - .1, 1.6), l.zone); }
    if (l.type === 'wall') put(P.walllamp, mat4(x, y, z, Math.round(Math.atan2(t[0] - x, t[2] - z) / HP) * HP), l.zone);
    if (l.type === 'strip') { put(P.strip, mat4(x, y, z, l.axis === 'z' ? HP : 0, l.len ? l.len / 1.2 : 1), l.zone); for (const s of [-.45, .45]) put(P.stem, mat4(x + (l.axis === 'z' ? 0 : s), y + .06, z + (l.axis === 'z' ? s : 0), 0, .7, top - y - .06, .7), l.zone); } }
  S.build(M, c => zones[c]);
  // ---- floors, uv = (x, -z) metres / 2.4
  const FL = { lobby: ['floorLobby', -11, 11, 27.9, 41], arcade: ['floorArcade', -18, 18, -98.3, -52.2], metro: ['floorMetro', -15, 15, -190.2, -152.2], platform: ['floorPlatform', -8, 15, -222, -192.2] };
  for (const z of ZONES) { const [m, x0, x1, z0, z1] = FL[z], g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, Math.round((x1 - x0) / 7), Math.round((z1 - z0) / 7)).rotateX(-HP).translate((x0 + x1) / 2, 0, (z0 + z1) / 2), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / 2.4, -p.getZ(i) / 2.4); const o = finish(new THREE.Mesh(g, M[m]), 'ground_' + z, z, 'ground'); o.castShadow = false; zones[z].add(o); ctx.ground.push(o); }
  // ---- door leaves: level.js moves one plain box per door; it gets the leaf's own geometry on the first frame
  let twin = null, shut = null; // the shutter closes behind you: the arcade is switched off then, and it still has to be seen from the plaza
  const dress = () => { for (const id in leaf) { const d = L.doors[id], g = C[leaf[id]]; let m = null; for (const k in zones) for (const o of zones[k].children) if (o.isMesh && o.geometry.type === 'BoxGeometry' && Math.abs(o.position.x - d.x) + Math.abs(o.position.z - d.z) < .02) m = o; if (!m || !g) { console.warn('inside: no door mesh', id); continue; }
    m.name = 'door_' + id; let first = true; for (const k in g) { const q = g[k].clone().translate(0, -d.hy, 0); if (first) { m.geometry = q; m.material = M[k]; m.castShadow = m.receiveShadow = true; first = false; } else m.add(finish(new THREE.Mesh(q, M[k]), `door_${id}_${k}`, 'door', k)); } if (id === 'shutter' || L.doors[id].z < L.rides[Object.keys(L.rides).find(r => L.rides[r].from === id || L.rides[r].to === id)]?.z) m.rotation.y = Math.PI; m.updateMatrixWorld(true);
    if (id === 'shutter') { twin = m.clone(true); twin.name = 'door_shutter_plaza'; twin.traverse(o => { if (o.isMesh) o.castShadow = false; }); zones.plaza.add(twin); shut = m; } } };
  // ---- things that move: the armoury door, the departure boards
  const flip = M.board.userData.flip, arm = new THREE.Group(), ev = G.events; let red = false, open = 0, want = 0; { const b = L.boxes.find(o => o.kind === 'secdesk'); arm.position.set(b.x, 0, b.z); arm.rotation.y = Math.PI; arm.matrixAutoUpdate = true; const h = new THREE.Group(); h.position.set(...ARM); for (const k in P.armdoor) { const m = new THREE.Mesh(P.armdoor[k], M[k]); m.castShadow = k !== 'decal' && k !== 'sign' && k !== 'lamp'; m.receiveShadow = true; m.name = 'armdoor_' + k; h.add(m); } arm.add(h); arm.userData.h = h; zones.arcade.add(arm); }
  ev.on('mission:reaper', () => { red = true; });
  let dressed = false;
  return { materials: M, update(dt) { if (!dressed) { dressed = true; dress(); } if (twin) { twin.position.y = shut.position.y; twin.visible = !zones.arcade.visible; }
    if (G.emp?.have) want = 1; else want = 0; if (open !== want) { open += Math.sign(want - open) * Math.min(Math.abs(want - open), dt * 1.4); arm.userData.h.rotation.y = -1.9 * open * open * (3 - 2 * open); }
    const p = G.player?.pos; if (p && p.z > -150) { red = false; flip.value = 0; } if (red && flip.value < 1) flip.value = Math.min(1, flip.value + dt / 7);
  } };
}
