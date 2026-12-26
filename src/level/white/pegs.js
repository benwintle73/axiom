// The floor of the white room: half-metre pegs inside a circle, each with a height of its own. It can be asked for a place it has seen (floors.js), and for a hole in it.
// What you walk into is what you see: the same heights as boxes, joined where they are equal. What the machines walk round is the same again (nav.redo).
import * as THREE from 'three'; import { FLOORS } from './floors.js'; import { PEG } from './layout.js';
export const N = 104, S = .5, FLAT = new Float32Array(N * N); const ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, hyp = Math.hypot, X = i => (i + .5) * S - PEG;
export const inside = (i, k) => X(i) * X(i) + X(k) * X(k) < PEG * PEG, cellAt = (x, z) => { const i = Math.floor((x + PEG) / S), k = Math.floor((z + PEG) / S); return i < 0 || k < 0 || i >= N || k >= N || !inside(i, k) ? -1 : k * N + i; };
export function decode(s) { const o = new Float32Array(N * N), L = []; for (const q of s.split(',')) { if (!q) continue; const [v, n] = q.split('*'), h = parseInt(v, 36) / 8; for (let i = 0; i < (+n || 1); i++) L.push(h); } let j = 0; for (let k = 0; k < N; k++) for (let i = 0; i < N; i++) if (inside(i, k)) o[k * N + i] = L[j++]; return o; }
// equal neighbours become one box: rows first, then rows on rows
export function boxesOf(H) { const used = new Uint8Array(N * N), out = []; for (let k = 0; k < N; k++) for (let i = 0; i < N; i++) { const c = k * N + i, h = H[c]; if (used[c] || h < .06) continue; let w = 1, d = 1; while (i + w < N && !used[c + w] && H[c + w] === h) w++; for (; k + d < N; d++) { let ok = true; for (let q = 0; q < w; q++) if (used[c + d * N + q] || H[c + d * N + q] !== h) { ok = false; break; } if (!ok) break; } const cells = []; for (let b = 0; b < d; b++) for (let a = 0; a < w; a++) { used[c + b * N + a] = 1; cells.push(c + b * N + a); } out.push({ kind: 'peg', x: X(i) + (w - 1) * S / 2, z: X(k) + (d - 1) * S / 2, hx: w * S / 2, hz: d * S / 2, y: -1, hy: .5, h, cells, surface: 'concrete', nocover: true }); } return out; }
export function createPegs(G, group, material, geometry) {
  const ph = G.physics, cells = []; for (let c = 0; c < N * N; c++) if (inside(c % N, (c / N) | 0)) cells.push(c);
  const from = new Float32Array(N * N), to = new Float32Array(N * N), now = new Float32Array(N * N), K = new Float32Array(N * N).fill(1), wait = new Float32Array(N * N), slot = new Int32Array(N * N), J = new Float32Array(N * N); cells.forEach((c, i) => { slot[c] = i; J[c] = Math.abs(Math.sin(c * 12.9898) * 43758.5453) % 1; });
  const m = new THREE.InstancedMesh(geometry, material, cells.length), A = m.instanceMatrix.array; m.name = 'pegs'; m.frustumCulled = false; m.receiveShadow = true; m.castShadow = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); cells.forEach((c, i) => { const o = i * 16; A[o] = A[o + 5] = A[o + 10] = A[o + 15] = 1; A[o + 12] = X(c % N); A[o + 14] = X((c / N) | 0); }); group.add(m);
  // their shadows are cast by the joined boxes: two hundred instead of eight thousand
  const MAX = 420, sh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: 0xffffff }), MAX), SA = sh.instanceMatrix.array; sh.name = 'pegs_shadow'; sh.frustumCulled = false; sh.castShadow = true; sh.count = 1; sh.layers.set(9); for (let i = 0; i < MAX; i++) SA[i * 16 + 15] = 1; sh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); group.add(sh);
  let old = [], cur = [], t = 1, dur = 1, moving = false, name = 'flat', stay = [], hole = null, base = FLAT; const maps = { flat: FLAT }; for (const k in FLOORS) maps[k] = decode(FLOORS[k]);
  const E = G.events, place = b => { let k = 1; for (const c of b.cells) k = Math.min(k, K[c]); const h = Math.max(.001, b.h * (b.up ? ss(k) : 1 - ss(k))); b.y = h - 2; b.hy = 2; b.now = h; return h; };
  function shadows() { let n = 0; for (const L of [cur, old]) for (const b of L) { if (b.now < .05 || n >= MAX) continue; const o = n++ * 16; SA[o] = b.hx * 2 - .02; SA[o + 5] = b.now; SA[o + 10] = b.hz * 2 - .02; SA[o + 12] = b.x; SA[o + 13] = b.now / 2; SA[o + 14] = b.z; } sh.count = Math.max(1, n); if (!n) SA[13] = -9; sh.instanceMatrix.needsUpdate = true; G.shadowDirty?.(); }
  function go(H, time, at, quiet) { // at: where it begins; it spreads from there
    for (const b of old) ph.remove(b); old = cur; for (const b of old) b.up = false; from.set(now); to.set(H); cur = boxesOf(H); for (const b of cur) { b.up = true; ph.add(b); } let far = .001; for (const c of cells) { const d = at ? hyp(X(c % N) - at[0], X((c / N) | 0) - at[1]) : 0; far = Math.max(far, d); wait[c] = d; } for (const c of cells) { wait[c] = wait[c] / far * time * .55 + J[c] * time * .08; K[c] = 0; } t = 0; dur = time; moving = true; for (const b of cur) place(b); for (const b of old) place(b); ph.build(); G.enemies?.nav.redo?.(cur, -PEG - 1, PEG + 1, -PEG - 1, PEG + 1); if (!quiet) E.emit('floor:go', { name, time, pos: at ? [at[0], 0, at[1]] : [0, 0, 0] });
  }
  const lifts = [];
  const api = {
    // somebody comes up out of the floor, standing on it
    lift(x, z, sec = 1.6) { const L = []; for (const c of cells) if (hyp(X(c % N) - x, X((c / N) | 0) - z) < .85) L.push(c); lifts.push({ L, t: 0, sec }); E.emit('floor:lift', { pos: [x, 0, z] }); },
    mesh: m, cells, now, get moving() { return moving; }, get name() { return name; }, get boxes() { return cur; }, maps,
    // hold: [[x, z, r]] stays down whatever it is told
    rise(n, time = 5, at = null) { if (n === name && !hole) return; name = n; base = maps[n] || FLAT; hole = null; go(base, time, at); },
    set(H, time = 2, at = null) { name = 'own'; base = H; hole = null; go(H, time, at); },
    snap(n) { name = n; base = maps[n] || FLAT; hole = null; go(base, .01, null, true); K.fill(1); t = 9; api.update(.001); },
    drop(x, z, r, sec) { const H = base.slice(); let n = 0; for (const c of cells) if (hyp(X(c % N) - x, X((c / N) | 0) - z) < r && H[c] > 0) { H[c] = 0; n++; } if (!n) return false; hole = sec; go(H, .7, [x, z], true); E.emit('floor:drop', { pos: [x, 0, z], r }); return true; },
    at(x, z) { const c = cellAt(x, z); return c < 0 ? 0 : now[c]; },
    // the nearest place to stand that will still be one
    out(x, z) { let b = null, bd = 1e9; for (const c of cells) { if (to[c] > .3) continue; const q = X(c % N), w = X((c / N) | 0), d = hyp(q - x, w - z); if (d < bd) { bd = d; b = [q, w]; } } return b; },
    update(dt) {
      for (let i = lifts.length - 1; i >= 0; i--) { const l = lifts[i]; l.t += dt; const k = ss(l.t / l.sec); for (const c of l.L) A[slot[c] * 16 + 13] = now[c] - 2.15 * (1 - k); m.instanceMatrix.needsUpdate = true; if (l.t >= l.sec) lifts.splice(i, 1); }
      if (hole > 0 && !moving && (hole -= dt) <= 0) { hole = null; go(base, 1.6, null, true); }
      if (!moving) return; t += dt; const run = dur * .37 + .01; let busy = false; stay.length = 0; const P = G.player.pos; stay.push(P); if (G.enemies) for (const e of G.enemies.list) if (e.alive && !e.caught) stay.push(e.pos);
      // nothing comes up under anybody: a peg waits, and whoever stands on it is moved along
      for (const c of cells) { if (K[c] >= 1) continue; const w = t - wait[c]; if (w < 0) { busy = true; continue; } if (to[c] > .3 && K[c] < .15) { const x = X(c % N), z = X((c / N) | 0); let on = false; for (const p of stay) if (Math.abs(p.x - x) < .72 && Math.abs(p.z - z) < .72) { on = true; break; } if (on) { K[c] = Math.min(.12, K[c] + dt * .1); busy = true; continue; } } K[c] = Math.min(1, K[c] + dt / run); if (K[c] < 1) busy = true; }
      for (const p of stay) { const c = cellAt(p.x, p.z); if (c < 0 || to[c] <= .3 || K[c] > .2) continue; const o = api.out(p.x, p.z); if (!o) continue; const d = hyp(o[0] - p.x, o[1] - p.z) || 1, s = Math.min(d, dt * 2.1); p.x += (o[0] - p.x) / d * s; p.z += (o[1] - p.z) / d * s; }
      for (const c of cells) { const k = ss(K[c]), h = Math.max(from[c] * (1 - k), to[c] * k); now[c] = h; A[slot[c] * 16 + 13] = h; } m.instanceMatrix.needsUpdate = true; for (const b of cur) place(b); for (const b of old) place(b); shadows();
      if (!busy) { moving = false; for (const b of old) ph.remove(b); old = []; ph.build(); E.emit('floor:still', { name }); }
    },
  }; return api;
}
