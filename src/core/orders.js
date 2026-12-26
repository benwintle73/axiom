// One button. A press: there. Held: to me. Whoever suits the place goes: machines to a machine or a piece of ground, people to a handle or a door. (On an enemy machine, holding turns it: hack.js.)
// G.orders: army [machines that stay yours], folk [ids of people who will go], jobs [{ id, p, r, f, on }] what a person can be sent to. add(e) keeps a turned machine; send(); recall(); drop(e)
// events: order:send{who,kind,pos,job} order:back{n} order:none{} order:join{enemy,n} order:lost{enemy,left} order:hint{job}
import * as THREE from 'three';
const TAP = .35, FAR = 46, MAX = 5, hyp = Math.hypot;
export class Orders {
  constructor(G) {
    this.G = G; this.on = false; this.army = []; this.folk = []; this.jobs = []; this.t = 0; this.did = false; this.stamp = 0; this.v = new THREE.Vector3(); this.d = new THREE.Vector3(); this.lost = 0; this.busy = {};
    const g = new THREE.RingGeometry(.42, .52, 28).rotateX(-Math.PI / 2); this.m = new THREE.MeshBasicMaterial({ color: 0xffa040, transparent: true, opacity: 0, depthWrite: false }); this.ring = new THREE.Mesh(g, this.m); this.ring.name = 'order'; this.ring.renderOrder = 7; this.ring.frustumCulled = false; G.scene.add(this.ring); this.k = 0;
    G.events.on('enemy:death', p => { const i = this.army.indexOf(p.enemy); if (i >= 0) { this.army.splice(i, 1); this.lost++; G.events.emit('order:lost', { enemy: p.enemy, left: this.army.length }); } });
  }
  add(e, quiet) { if (!e.alive || this.army.includes(e) || this.army.length >= MAX) return false; if (!e.turned) e.turn(9999); e.turned = e.turnDur = e.left = 9999; e.turnT = 0; e.army = 1; e.post = null; e.squad = 'ours'; this.army.push(e); if (!quiet) this.G.events.emit('order:join', { enemy: e, n: this.army.length }); return true; }
  clear() { this.army.length = 0; this.busy = {}; this.k = 0; }
  // what the middle of the view (or a thumb) rests on
  aim(o) {
    const G = this.G, P = G.player, from = P.eyePos, d = o || this.d.copy(P.forward); let foe = null, bs = .09; for (const e of G.enemies.list) { if (!e.alive || e.turned || e.asleep) continue; this.v.set(e.pos.x, e.pos.y + (e.aimY || 1.2) * (e.pool === 'scout' ? 0 : 1) + (e.pool === 'scout' ? e.alt : 0), e.pos.z).sub(from); const l = this.v.length(); if (l > FAR) continue; const a = Math.acos(Math.min(1, this.v.dot(d) / l)); if (a < bs) { bs = a; foe = e; } }
    let job = null; bs = .16; for (const j of this.jobs) { if (j.done || j.on && !j.on()) continue; this.v.set(j.p[0], j.p[3] ?? (j.p[1] + 1), j.p[2]).sub(from); const l = this.v.length(); if (l > FAR) continue; const a = Math.acos(Math.min(1, this.v.dot(d) / l)); if (a < Math.max(bs, 1.2 / l)) { bs = a; job = j; } }
    const h = G.physics.raycast(from, d, FAR), p = h ? h.point.clone() : from.clone().addScaledVector(d, FAR); if (h && h.normal.y < .6) p.addScaledVector(h.normal, .8); return { foe, job, p };
  }
  free(w) { return !this.busy[w] && this.G.folk?.cast?.[w]?.here && !this.G.folk.cast[w].down; }
  send(dir) {
    const G = this.G, E = G.events, A = this.aim(dir), far = (q, x, z) => hyp((q.pos?.x ?? q.x) - x, (q.pos?.z ?? q.z) - z);
    if (A.job) { const j = A.job, who = this.folk.filter(w => this.free(w)).sort((a, b) => far(G.folk.cast[a], j.p[0], j.p[2]) - far(G.folk.cast[b], j.p[0], j.p[2]))[0]; if (who) { this.busy[who] = j; G.folk.walk(who, this.path(G.folk.cast[who], j.p), 3.4, () => { j.done = true; this.busy[who] = null; j.f?.(who); if (this.on) G.folk.follow(who); }); this.show(j.p[0], j.p[1], j.p[2]); E.emit('order:send', { who, kind: 'person', job: j.id, pos: j.p }); return true; } }
    let x = A.p.x, z = A.p.z; if (A.foe) { x = A.foe.pos.x; z = A.foe.pos.z; } const N = G.enemies.nav; if (!N.ok(x, z)) { const n = N.near(x, z); if (n < 0) return this.none(); x = N.cx(n % N.w); z = N.cz((n / N.w) | 0); }
    const list = this.army.filter(e => e.alive && !(e.stunT > 0)); if (!list.length) return this.none(); list.sort((a, b) => (a.postN || 0) - (b.postN || 0) || far(a, x, z) - far(b, x, z)); const e = (A.foe && list.find(q => q.pool !== 'architect' && !q.assistant)) || list[0]; e.post = { x, z, foe: A.foe }; e.postN = ++this.stamp; if (A.foe) { e.foe = A.foe; e.foeT = 6; } this.show(x, G.layout.land?.at(x, z) || 0, z); E.emit('order:send', { who: e, kind: A.foe ? 'foe' : 'ground', pos: [x, 0, z] }); return true;
  }
  none() { this.G.events.emit('order:none', {}); return false; }
  recall() { const G = this.G; let n = 0; for (const e of this.army) { if (e.post) n++; e.post = null; } for (const w of this.folk) if (G.folk?.cast[w]?.here && !G.folk.cast[w].down) { this.busy[w] = null; G.folk.follow(w); } G.events.emit('order:back', { n }); }
  // straight if it can be, otherwise by the machines' own map
  path(f, p) { return [[p[0], p[2]]].map(q => { f.by = null; return q; }); }
  show(x, y, z) { this.ring.position.set(x, y + .05, z); this.k = 1.6; }
  update(dt) {
    const G = this.G, P = G.player; if (this.k > 0) { this.k -= dt; this.m.opacity = Math.min(1, this.k) * .8; this.ring.scale.setScalar(1 + .5 * Math.max(0, this.k - 1.2) / .4); this.ring.visible = true; } else this.ring.visible = false; if (!this.on || !P.alive || P.frozen) { this.t = 0; return; }
    const down = G.input.hack; if (down) { this.t += dt; if (G.hack.target || G.hack.charge < 1 && G.hack.lock > 0) this.lockd = true; if (this.t > TAP && !this.did && !this.lockd && !G.hack.aim()) { this.did = true; this.recall(); } } else { if (this.t > 0 && this.t <= TAP) this.send(G.touch?.point?.()); this.t = 0; this.did = this.lockd = false; }
  }
}
