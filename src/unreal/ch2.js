import * as THREE from 'three';
import { KIND as K } from './wire.js';
import { clock } from '../level/materials.js';
// What only the flooded chapter sends: the water, what it throws up, the string of the mended machine, the clicker's line and rings. No other chapter loads a word of this into its messages.
const LIFE = /^life_(seat|chime|gate|voice)$/, up = (o, f) => { for (let p = o; p; p = p.parent) if (f(p)) return p; return null; };
// things of the scenery that move without being doors, and one machine that is not in the enemies' pool. Returns what it took, so that the general lists leave it alone
export function named(G, { movers, skins, key }) {
  const took = new Set(), add = (o, e) => { took.add(o); movers.push({ o, key: key(o), at: 'part', ...e }); };
  G.level.group.traverse(o => { if (!o.isMesh || o.isSkinnedMesh) return; if (LIFE.test(o.name)) return add(o, { top: o.name === 'life_voice' ? o : o.parent, lit: o.name === 'life_voice' }); const boat = up(o, p => p.parent?.name === 'si_boats'); if (boat) add(o, { top: boat }); });
  for (const o of mended(G, { movers, skins })) took.add(o);
  return took;
}
// the mended machine: chapters 2 and 3
export function mended(G, { movers, skins }) {
  const took = new Set(), b = G.folk?.button; if (b) { b.body.lods[0].forEach((o, i) => { skins.push({ o, body: b.body, kind: 'button', part: i, key: 'bot_button_' + ['shell', 'glow', 'heat'][i], mat: o.material }); }); for (const L of b.body.lods) for (const o of L) took.add(o); took.add(b.string); took.add(b.face); movers.push({ o: b.face, key: 'w_button_face', at: 'part', top: b.face }); }
  return took;
}
export const shown = e => { for (let p = e.o; p; p = p.parent) { if (!p.visible) return false; if (p === e.top) return true; } return true; }; // switched off further up only means that the browser saved itself the work
export class Flood {
  constructor(M) {
    const { G } = M; this.G = G; this.water = G.lighting.water; this.steps = []; this.pool = M.watch(G.weapons.fx.flood.pool, 'aP aV aT aC aK', 8);
    this.water.tap = (x, z, n, d) => { const s = [x, z]; for (let i = 0; i < n; i++) s.push(d[i].x, d[i].y, d[i].z, d[i].w); this.steps.push(s); };
    this.cord = new Cord(G); this.clicker = new Clicker(G); this.hack = this.clicker.hack;
  }
  reset() { this.cord.reset(); this.clicker.reset(); }
  before(dt) { this.G.lighting.U.lamps(dt); } // the lamp of a home goes out with its people: the lights' own update reads this number
  write(w, dt, inv) {
    const { G, water: W } = this, L = G.lighting; W.update(dt, L.zones.zone.id, L.beacons);
    // the clock of all that drifts, which sheet is seen, both levels, the grid of the waves; then every step the waves took, each with the grid's middle and what fell in
    w.open(K.water); w.f(clock.value); w.u8(W.low.visible ? 1 : 0); w.f(G.layout.water); w.f(W.LOW); w.u16(W.grid.N); w.f(W.grid.size); w.f(W.grid.c); w.count(); for (const s of this.steps) { w.f(s[0]); w.f(s[1]); w.u8((s.length - 2) / 4); for (let i = 2; i < s.length; i++) w.f(s[i]); w.n++; } this.steps.length = 0; w.close();
    const q = this.pool; if (q.new.size) { w.open(K.splash); w.count(); for (const i of q.new) { w.u16(i); for (const a of q.a) for (let j = 0; j < 4; j++) w.f(a.array[i * 4 + j]); w.n++; } q.new.clear(); w.close(); }
    this.cord.write(w);
    this.clicker.write(w, inv);
  }
}
// the string under the mended machine: nine points
export class Cord {
  constructor(G) { this.b = G.folk?.button; }
  reset() { this.had = true; }
  write(w) { const b = this.b, on = !!b?.string.visible; if (on || this.had) { w.open(K.cord); w.count(); if (on) for (const p of b.pt) { w.f(p.x); w.f(p.y); w.f(p.z); w.n++; } w.close(); } this.had = on; }
}
// the clicker's line to a machine, its two rings and the bead over the hand: chapters 2 and 3
export class Clicker {
  constructor(G) {
    let wire, rings = []; G.scene.traverse(o => { const u = o.material?.uniforms; if (u?.uA && u.uB && u.uK) wire = o; if (u?.uP && u.uR) rings.push(o); }); let bead; G.viewScene.traverse(o => { if (o.material?.uniforms?.uG) bead = o; }); if (!wire || rings.length !== 2 || !bead) throw new Error('clicker'); this.hack = { wire, rings, bead }; this.v = new THREE.Vector3();
  }
  reset() { this.hadHack = true; }
  write(w, inv) {
    const { wire, rings: [r1, r2], bead } = this.hack, lit = bead.material.uniforms.uG.value > 0 && up(bead, p => !p.visible) === null, f = (wire.visible ? 1 : 0) | (r1.visible ? 2 : 0) | (r2.visible ? 4 : 0) | (lit ? 8 : 0); if (f || this.hadHack) { const u = wire.material.uniforms; w.open(K.hack); w.u8(f); for (const v of [u.uA, u.uB, u.uK, r1.material.uniforms.uP, r1.material.uniforms.uR, r2.material.uniforms.uP, r2.material.uniforms.uR]) for (const x of v.value.toArray()) w.f(x); this.v.setFromMatrixPosition(bead.matrixWorld).applyMatrix4(inv); w.f(this.v.x); w.f(this.v.y); w.f(this.v.z); w.f(bead.material.uniforms.uG.value); w.close(); } this.hadHack = f;
  }
}
