// Machines with work to do. Until one notices you it goes about its business: reads a car with a sheet of light, heaves at a shop's shutter, looks in. Its head is in its work, so you can watch, and choose your moment.
// A job is { do: 'scan' | 'heave' | 'look', at: [x, z], yaw (degrees), d: how far the thing is, w: how wide, t: seconds }. They are written in the layout beside the squad and done in order, round and round.
import * as THREE from 'three';
const { clamp, lerp } = THREE.MathUtils, V = () => new THREE.Vector3(), D = Math.PI / 180, ss = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const WALK = 1.35, HUNG = 1.08, GIVES = 4; // how high the shutter hangs, and the pull at which it lets go
function sheet() { // a fan of light standing on edge, one metre long, one high at the far end
  const P = [], C = [], I = [], n = 18; for (let i = 0; i <= n; i++) { const y = i / n - .5, k = Math.pow(Math.sin(Math.PI * (i + .15) / (n + .3)), .8) * (.35 + .65 * Math.abs(Math.sin(i * 2.4))); for (const [z, a] of [[.06, .55], [.45, .16], [1, .05]]) { P.push(0, y * z, -z); C.push(a * k * 1.8, a * k * .38, a * k * .12); } }
  for (let i = 0; i < n; i++) for (let j = 0; j < 2; j++) { const a = i * 3 + j; I.push(a, a + 1, a + 3, a + 1, a + 4, a + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
function line() { // where the sheet meets the thing: a thin line, gone at both ends
  const g = new THREE.BoxGeometry(.012, 1, .012, 1, 10, 1), p = g.attributes.position, c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) c.fill(Math.pow(Math.max(0, 1 - Math.abs(p.getY(i) * 2)), .55), i * 3, i * 3 + 3); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
}
function slats(w, h, end) { // a roller shutter: curved slats, a heavy bar along the bottom. Hangs down from its top edge
  const S = [], n = Math.round(h / .085); for (let i = 0; i < n; i++) for (const [t, z] of [[0, 0], [.18, .016], [.5, .024], [.82, .016], [.98, 0]]) S.push([-(i + t) * h / n, z]); if (end) S.push([-h, .0], [-h, .034], [-h - .07, .034], [-h - .07, -.02]); else S.push([-h, 0]); const P = [], I = []; for (const [y, z] of S) P.push(-w / 2, y, z, w / 2, y, z);
  for (let i = 0; i < S.length - 1; i++) { const a = i * 2; // (bottom of one piece is the top of the next)
    I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); const f = g.toNonIndexed(); f.computeVertexNormals(); return f;
}
export function createBusy(G) {
  const root = new THREE.Group(), E = G.events, v = V(), beams = []; root.name = 'busy'; G.scene.add(root); let gate = null;
  const LIGHT = new THREE.MeshBasicMaterial({ vertexColors: true, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false }), EDGE = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, .55, .18), vertexColors: true, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }); { const k = G.layout.busy.glow || 1; LIGHT.color.setScalar(k); EDGE.color.multiplyScalar(Math.sqrt(k)); } // less of it where it is dark
  LIGHT.name = 'busy_fan_light'; EDGE.name = 'busy_edge_light';
  const FAN = sheet(), BAR = line(), mk = (g, m) => { const o = new THREE.Mesh(g, m); o.name = m.name; o.visible = false; o.castShadow = o.receiveShadow = false; root.add(o); return o; };
  const beam = e => { let b = beams.find(q => q.e === e) || beams.find(q => !q.e); if (!b) { if (beams.length > 3) return null; beams.push(b = { fan: mk(FAN, LIGHT), bar: mk(BAR, EDGE) }); } b.e = e; return b; }, dark = e => { const b = beams.find(q => q.e === e); if (b) { b.e = null; b.fan.visible = b.bar.visible = false; } };
  for (let i = 0; i < 4; i++) beams.push({ fan: mk(FAN, LIGHT), bar: mk(BAR, EDGE) }); for (const b of beams) b.fan.visible = b.bar.visible = true; // drawn once while everything warms up
  const S = G.layout.heave; if (S) { const m = new THREE.MeshStandardMaterial({ color: 0x5c6468, roughness: .46, metalness: .72, side: THREE.DoubleSide }); m.name = 'busy_metal'; const o = new THREE.Group(), n = 12, h = (S.top - HUNG) / n, A = slats(S.w, h, false), Z = slats(S.w, h, true); for (let i = 0; i < n; i++) { const q = new THREE.Mesh(i ? A : Z, m); q.name = i ? 'busy_slat' : 'busy_slatend'; q.castShadow = q.receiveShadow = true; q.position.y = (i + 1) * h; o.add(q); } /* piece by piece, so what is rolled up can go */ o.position.set(S.at[0], HUNG, S.at[1]); o.rotation.y = S.yaw * D; root.add(o); gate = { o, y: HUNG, v: 0, held: false, free: false }; }
  const api = {
    root, gate,
    // one frame of work for a machine that has not seen you. Answers with how it should stand; the brain does the rest
    act(e, dt) {
      const J = e.jobs, j = J[e.ji % J.length], w = e.work ||= { t: 0, on: false, n: 0 }, far = Math.hypot(j.at[0] - e.pos.x, j.at[1] - e.pos.z), yaw = j.yaw * D, r = { sp: 0, face: yaw, turn: 3.2, crouch: 0, look: yaw, pitch: 0 };
      if (!w.on) { if (far > .22) { if (!e.goal || (!e.pathOk && !e.req.live)) e.go(j.at[0], j.at[1], WALK); if (!e.pathOk) { r.face = r.look = e.yaw; return r; } if (!e.follow(dt, .2)) { r.sp = WALK; if (e.want.lengthSq() > .01) r.face = Math.atan2(-e.want.x, -e.want.z); r.look = r.face + Math.sin(e.scan * .9) * .5; return r; } } e.goal = null; e.cancelPath(); if (Math.abs(wrap(yaw - e.yaw)) > .12) return r; w.on = true; w.t = 0; w.n = 0; w.side = 0; }
      w.t += dt; if (j.do === 'scan' || j.do === 'look') this.scan(e, j, w, r, dt); else this.heave(e, j, w, r, dt); if (w.t > j.t && !w.busy) { w.on = false; e.ji++; dark(e); if (e.inp.reach) e.inp.reach.w = 0; } return r;
    },
    scan(e, j, w, r) {
      const T = 2.7, k = w.t % (T * 2), s = k < T ? ss(k / T) : 1 - ss((k - T) / T), side = k < T ? 1 : -1, half = Math.atan2(j.w / 2, j.d), off = lerp(half, -half, s), b = beam(e), low = j.do === 'look'; r.crouch = low ? .34 + .1 * Math.sin(w.t * .5) : .12 + .16 * ss(Math.sin(w.t * .42)); r.look = r.face + off * .8; r.pitch = -.14 - r.crouch * .1; r.face += off * .25;
      if (side !== w.side) { w.side = side; E.emit('busy:scan', { enemy: e, pos: e.eye }); } if (!b) return; b.live = true; const lit = ss(w.t / .4) * ss((j.t - w.t) / .4) > .3, y = j.yaw * D + off, d = j.d / Math.cos(off), h = j.h || 1.5; b.fan.visible = b.bar.visible = lit; const p = e.eye, dy = (j.y ?? .75) - p.y;
      b.fan.position.copy(p); b.fan.rotation.set(Math.atan2(dy, d), y, 0, 'YXZ'); b.fan.scale.set(1, h, Math.hypot(d, dy)); b.bar.position.set(p.x - Math.sin(y) * (d - .02), j.y ?? .75, p.z - Math.cos(y) * (d - .02)); b.bar.scale.y = h; b.bar.rotation.y = y;
    },
    heave(e, j, w, r, dt) { // take hold, haul, lose it. The fourth pull has it
      const q = gate; if (!q) { w.t = j.t + 1; return; } if (q.free) { w.busy = false; w.t = Math.max(w.t, j.t + 1); return; } w.busy = true; const T = 3.1, n = Math.floor(w.t / T), k = w.t - n * T, I = e.inp, R = I.reach ||= { w: 0, p: V() }, last = n >= GIVES - 1; if (n !== w.n || w.t <= dt) { w.n = n; w.hit = 0; }
      const grip = ss(k / .5), pull = ss((k - .6) / (last ? 1.5 : .8)), slip = !last && k > 1.85; r.crouch = .62 - .52 * pull * (slip ? 0 : 1); r.look = r.face; r.pitch = -.3; R.w = slip ? Math.max(0, 1 - (k - 1.85) * 5) : grip;
      if (!slip) { q.held = k > .5; q.by = e; q.v = 0; if (k > .6) { if (!w.hit) { w.hit = 1; E.emit('busy:heave', { enemy: e, pos: q.o.position, last }); } q.y = HUNG + pull * (last ? 1.55 : .34 + .05 * n) + Math.sin(w.t * 37) * .006 * (1 - pull); } } else if (q.held) { q.held = false; E.emit('busy:slip', { enemy: e, pos: q.o.position }); }
      const c = Math.cos(j.yaw * D), s = Math.sin(j.yaw * D), hy = Math.min(q.y, 1.95); R.p.set(e.pos.x - s * .56 - c * .16, hy - .05, e.pos.z - c * .56 + s * .16); if (last && k > 2.3) { q.free = true; q.held = false; q.y = 2.62; w.busy = false; w.t = j.t + 1; R.w = 0; }
    },
    reset() { for (const b of beams) dark(b.e); if (gate) { gate.y = HUNG; gate.free = gate.held = false; gate.v = 0; } },
    update(dt) { for (const b of beams) { if (!b.live) { b.e = null; b.fan.visible = b.bar.visible = false; } b.live = false; } const q = gate; if (!q) return; if (q.held && !(q.by?.alive && q.by.jobs && !q.by.alerted && q.by.inp.reach?.w > 0)) { q.held = false; if (q.by?.inp.reach) q.by.inp.reach.w = 0; E.emit('busy:slip', { pos: q.o.position }); } if (!q.held && !q.free && q.y > HUNG) { q.v -= 9 * dt; q.y += q.v * dt; if (q.y < HUNG) { q.y = HUNG; q.v = q.v < -.8 ? -q.v * .22 : 0; } } q.o.position.y = q.y; for (const c of q.o.children) c.visible = q.y + c.position.y < S.top + .06; },
  };
  E.on('mission:stage', () => api.reset()); return api;
}
