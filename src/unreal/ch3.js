import { KIND as K } from './wire.js'; import { Clicker, Cord, mended } from './ch2.js'; import { U } from '../level/metro/materials.js'; import { UPGRADES } from '../core/craft.js';
// What only the chapter under the city sends: the station's moving parts, the power in each room, the coats of the machines that are hard to see, steam, sparks, and dust from the vault.
// Everything that a shader moves by a clock alone is left out here on purpose: tools/unreal/look/ch3.py has the same formulas in its materials.
const up = (o, f) => { for (let p = o; p; p = p.parent) if (f(p)) return p; return null; }, TOOLS = new Set(UPGRADES.map(u => u.id)), PARTS = new Set(['bell', 'lever', 'depA', 'slab']), always = () => true;
// The browser hides what is far away or behind the player, to save itself the work. Here every part is there as long as it exists in the story (`seen`), whoever looks at it
export function named(G, { movers, insts, skins, key }) {
  const took = mended(G, { movers, skins }), move = (o, e) => { took.add(o); movers.push({ o, key: key(o), at: 'part', seen: always, ...e }); };
  G.level.group.traverse(o => {
    if (!o.isMesh || o.isSkinnedMesh || [].concat(o.material)[0].isShaderMaterial) return; const own = o.isInstancedMesh, g = up(o, p => p !== o && /^(ml_boat\d|ml_live|mt_\w+)$/.test(p.name) && !p.isMesh); if (own) { took.add(o); return insts.push({ o, key: key(o), seen: () => o.visible, tint: !!o.instanceColor }); }
    if (!g) return; if (g.name.startsWith('ml_')) return move(o); const id = g.name.slice(3); if (PARTS.has(id)) return move(o); if (TOOLS.has(id)) move(o, { seen: () => !!G.craft?.has(id) });
  });
  // seven rifles, one mesh: the game swaps a coarser one in with distance, Nanite does that by itself. geo: what the exporter takes
  const R = []; G.scene.traverse(o => { if (o.isMesh && o.name === 'rifle') R.push(o); }); const n = o => o.geometry.index.count, best = R.reduce((a, o) => !a || n(o) > n(a) ? o : a, null); for (const o of R) move(o, { key: 'w_rifle', geo: best.geometry, seen: () => o.visible });
  return took;
}
// Numbers with a name (see cold.js): the materials and the lamp in the hand live on them
export function state(G) {
  const R = G.lighting.U, e = () => G.lighting.zones.eye, v = u => () => u.value.toArray(), one = u => () => [u.value], find = n => { const o = G.scene.getObjectByName(n); if (!o) throw new Error('ch3: no ' + n); return o.material.uniforms; }, line = find('ml_drips'), air = find('air_motes'), eyes = find('enemy_eyes'), seen = G.scene.getObjectByName('enemy_eyes');
  return [['torch', 4, v(R.uHeadP)], ['beam', 3, () => R.uHeadD.value.toArray().slice(0, 3)], ['torchC', 4, v(R.uHeadC)], ['back', 4, v(R.uHeadB)], ['backC', 3, () => R.uHeadBC.value.toArray().slice(0, 3)], ['amb', 3, () => e().amb], ['room', 3, () => e().room], ['fog', 4, () => e().fog], ['exp', 1, () => [e().exp]],
    ['time', 1, one(line.mlT)], ['on', 3, v(line.mlOn)], ['kick', 2, v(line.mlKick)], ['power', 4, v(U.mtPw)], ['home', 1, one(U.mtHome)], ['clock', 1, one(U.mtClock)], ['names', 1, one(U.mtNames)], ['skip', 1, one(U.mtSkip)],
    ['near', 12, () => air.uS.value.flatMap(q => q.toArray())], ['dust', 3, v(air.uAm)], ['torchOn', 1, () => [G.torch?.on || 0]],
    ['eyes', 3, () => [seen.visible ? eyes.uK.value : 0, eyes.uGo.value, eyes.uT.value]], ['eyesC', 3, v(eyes.uC)]];
}
export class Under {
  constructor(M) {
    const { G } = M, find = n => { let r = null; G.scene.traverse(o => { if (o.name === n) r = o; }); return r; }; this.G = G; this.cord = new Cord(G); this.clicker = new Clicker(G); this.steam = find('ml_steam'); if (!this.steam) throw new Error('steam');
    this.pools = [['aP aT aV', 8], ['aP aT aV', 9], ['aP aT', 10]].map(([a, i]) => M.watch(G.weapons.fx.pools[i], a, i)); this.dyed = M.cat.insts.filter(e => e.tint); this.coats = M.cat.skins.filter(e => !e.part && e.body.ghost); this.lamps = G.lighting.set.L;
  }
  reset() { this.cord.reset(); this.clicker.reset(); this.hadSteam = 1; for (const e of this.dyed) e.dye = new Float32Array(e.o.instanceMatrix.count * 3).fill(NaN); for (const e of this.coats) e.coat = ''; this.lampC = []; }
  write(w, inv) {
    this.cord.write(w); this.clicker.write(w, inv);
    // the colour of single instances: lamps over the levers, the outlines of what could be built
    w.open(K.dye); w.count(); for (const e of this.dyed) { const a = e.o.instanceColor.array, d = e.dye, n = e.o.visible ? e.o.count : 0; for (let i = 0; i < n; i++) { const k = i * 3; if (Math.abs(a[k] - d[k]) < 2e-3 && Math.abs(a[k + 1] - d[k + 1]) < 2e-3 && Math.abs(a[k + 2] - d[k + 2]) < 2e-3) continue; w.u16(e.id); w.u16(i); for (let j = 0; j < 3; j++) w.f(d[k + j] = a[k + j]); w.n++; } } w.n ? w.close() : w.drop();
    // a coat that lets the room through: how much of the machine is there, how strongly its edges show, how much of the torch meets it, its age
    w.open(K.coat); w.count(); for (const e of this.coats) { const B = e.body, on = B.lod >= 0, ghost = on && B.ghost.visible, u = B.u, v = [ghost ? 1 : 0, on ? B.uSolid.value : 0, ghost ? u.uShow.value : 0, ghost ? u.uOn.value : 0, ghost ? u.uT.value : 0], k = v.map(x => x.toFixed(3)).join(); if (k === e.coat) continue; e.coat = k; w.u16(e.id); w.u8(v[0]); for (let i = 1; i < 5; i++) w.f(v[i]); w.n++; } w.n ? w.close() : w.drop();
    // steam from the turbines and sparks from their brushes: all that live, every frame
    { const o = this.steam, n = o.visible ? Math.min(o.geometry.instanceCount, o.geometry.attributes.aP.count) : 0; /* it counts Infinity before its first step */ if (n || this.hadSteam) { const a = o.geometry.attributes.aP.array, b = o.geometry.attributes.aB.array; w.open(K.steam); w.count(); for (let i = 0; i < n; i++) { for (let j = 0; j < 4; j++) w.f(a[i * 4 + j]); for (let j = 0; j < 4; j++) w.f(b[i * 4 + j]); w.n++; } w.close(); } this.hadSteam = n; }
    // grit, curtains of dust, glints: written once when they are born
    w.open(K.dust); w.count(); this.pools.forEach((q, s) => { for (const i of q.new) { w.u8(s); w.u16(i); for (const a of q.a) for (let j = 0; j < 4; j++) w.f(a.array[i * 4 + j]); w.n++; } q.new.clear(); }); w.n ? w.close() : w.drop();
    // a lamp that warms up changes its colour, and so do the three over the breakers
    w.open(K.lampc); w.count(); this.lamps.forEach((l, i) => { const k = l.color.map(v => v.toFixed(3)).join(); if (k === (this.lampC[i] ?? l.c0?.map(v => v.toFixed(3)).join())) return; this.lampC[i] = k; w.u8(i); for (const v of l.color) w.f(v); w.n++; }); w.n ? w.close() : w.drop();
  }
}
