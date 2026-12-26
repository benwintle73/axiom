// Names everything in the running game that Unreal has to move or draw itself. The exporter and the live link both use it, so a name always means the same mesh.
import * as cold from './cold.js';
import { named } from './ch2.js';
import { clock, gust, outage } from '../level/materials.js';
const clean = s => String(s || '').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
const DOORS = /^(door_|back_flyer$|armdoor)/, up = (o, f) => { for (let p = o; p; p = p.parent) if (f(p)) return p; return null; };
export function catalog(G) {
  const movers = [], skins = [], insts = [], hands = [], level = G.level.group, geo = new Map(), names = new Map();
  // one mesh file per geometry and material; two objects that share both share the file
  const key = (pre, o, own) => { const m = [].concat(o.material)[0], id = o.geometry.uuid + (m.name || ''); if (geo.has(id)) return geo.get(id); let k = pre + clean(own || o.name || m.name || 'mesh'), n = names.get(k) || 0; names.set(k, n + 1); if (n) k += '_' + n; geo.set(id, k); return k; };
  const took = G.chapter === 2 ? named(G, { movers, skins, key: o => key(up(o, p => p === level) ? 'd_' : 'w_', o) }) : new Set();
  // the shutter's stand-in on the plaza side is only for the browser: here the arcade is never switched off
  const joints = people(G), hospital = G.chapter === 0;
  if (hospital) { const B = cold.bends(G); for (const e of cold.movers(G, B)) movers.push({ o: e.o, key: key('d_', e.o, e.name), at: 'level', far: true, glow: e.glow }); joints.push(...B); }
  else level.traverse(o => { if (o.isMesh && !o.isSkinnedMesh && !o.isInstancedMesh && up(o, p => DOORS.test(p.name)) && !up(o, p => p.name === 'door_shutter_plaza')) movers.push({ o, key: key('d_', o), at: 'level' }); });
  const seen = new Set(), bodies = [...(G.enemies.pool || [])].filter(e => e.body && !seen.has(e.body) && seen.add(e.body));
  for (const e of bodies) { const B = e.body, kind = B.rig.kind; B.lods[0].forEach((o, i) => skins.push({ o, body: B, kind, part: i, key: `bot_${kind}_${['shell', 'glow', 'heat'][i]}`, mat: o.material })); }
  const skip = o => up(o, p => p === level || p.name === 'fixtures' || p.name === 'enemy' || p === G.camera);
  G.scene.traverse(o => { if (!o.isMesh || skip(o) || o.name === 'folk' || took.has(o)) return; const m = [].concat(o.material)[0]; if (o.isInstancedMesh) insts.push({ o, key: key('i_', o), data: o.geometry.attributes.aG || o.geometry.attributes.aL }); else if (!m.isShaderMaterial) movers.push({ o, key: key('w_', o), at: 'world' }); });
  G.viewScene.traverse(o => { if (!o.isMesh) return; const m = [].concat(o.material)[0]; if (o.isSkinnedMesh && o.name === 'folk') return joints.push(carried(G, o)); if (o.isSkinnedMesh) return hands.push({ o, right: hands.length === 1, key: 'hand' }); if (/_lens$/.test(o.name)) return movers.push({ o, key: key('v_', o), at: 'view', lens: true }); if (!m.isShaderMaterial) movers.push({ o, key: key('v_', o, hospital && cold.held(o)), at: 'view' }); });
  return { movers, skins, insts, hands, joints, state: hospital ? cold.state(G) : G.chapter === 1 ? street() : G.chapter === 2 ? flood(G) : [] };
}
// the wind, the clock that cables and awnings swing by, and the block that has lost its power: the numbers level/materials.js hands to its shaders (look/kit.py: numbers)
const street = () => [['time', 1, () => [clock.value % 3600]], ['gust', 4, () => gust.value.toArray()], ['outBox', 4, () => outage.box.value.toArray()], ['outCut', 1, () => [outage.cut.value]]];
// chapter 2: the same wind, and how far it has carried the petals so far
const flood = G => [['gust', 4, () => gust.value.toArray()], ['gone', 4, () => { const g = G.wind?.gone; return g ? [g.x, g.y, g.z, 0] : [0, 0, 0, 0]; }]];
// somebody carried is drawn with the gun: the finest of their own meshes, before the camera
function carried(G, o) { const id = Object.keys(G.folk.all).find(k => G.folk.all[k].b.view === o); return { o, view: true, key: 'folk_' + clean(id), n: o.skeleton.bones.length, lods: [o.geometry], mat: o.material, lod: () => up(o, p => !p.visible) ? -1 : 0, root: t => t.copy(o.matrixWorld), joint: (j, t) => t.fromArray(o.skeleton.boneMatrices, j * 16) }; }
// people: one skinned mesh per level of detail, all on the same bones, one of them shown
function people(G) {
  const by = new Map(), names = new Map(Object.entries(G.folk?.all || {}).map(([id, f]) => [f.b?.skel, id])); G.scene.traverse(o => { if (o.name === 'folk' && o.isSkinnedMesh) by.has(o.skeleton) ? by.get(o.skeleton).push(o) : by.set(o.skeleton, [o]); });
  return [...by].map(([sk, L], i) => ({ o: L[0], key: 'folk_' + clean(names.get(sk) || i), n: sk.bones.length, lods: L.map(o => o.geometry), mat: L[0].material, lod: () => L.findIndex(o => o.visible), root: t => t.copy(L[0].matrixWorld), joint: (j, t) => t.fromArray(sk.boneMatrices, j * 16) }));
}
