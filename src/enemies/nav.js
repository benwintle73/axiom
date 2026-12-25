// 0.5 m nav grid baked from the layout boxes, resumable A* with string pulling, a rolling "what can the player see" field,
// and an allocation-free line of sight test.
let S = .5; const SQ = Math.SQRT2;
export class Nav {
  constructor(G) {
    this.G = G; const fine = !!G.layout.decks; S = fine ? .125 : .5; this.S = S; const b = fine ? { ...G.layout.bounds, x0: -1.75, x1: 1.75 } : G.layout.bounds; /* a train is all corners: a finer grid, and nothing beside it */ this.x0 = b.x0; this.z0 = Math.ceil(b.z0 / S) * S; this.w = Math.ceil((b.x1 - b.x0) / S); this.h = Math.ceil((b.z1 - this.z0) / S); const n = this.n = this.w * this.h;
    this.walk = new Uint8Array(n); this.clear = new Float32Array(n); this.seen = new Uint8Array(n); this.occ = new Uint8Array(n);
    const T = this.tall = G.layout.tall ? G.layout.land : null, R = fine ? .33 : .40; for (let k = 0; k < this.h; k++) for (let i = 0; i < this.w; i++) { const x = this.cx(i), z = this.cz(k); this.clear[k * this.w + i] = Math.min(9, x - b.x0, b.x1 - x, z - b.z0, b.z1 - z); if (G.layout.decks) this.clear[k * this.w + i] = Math.min(this.clear[k * this.w + i], edge(G.layout.decks, x, z)); }
    for (const q of G.physics.boxes) { // each box writes its distance into the cells it can matter to
      if (!T && (q.y - q.hy > 1.95 || q.y + q.hy < .3) || q.sweep) continue; const r = Math.hypot(q.hx, q.hz) + 9, i0 = Math.max(0, Math.floor((q.x - r - this.x0) / S)), i1 = Math.min(this.w - 1, Math.ceil((q.x + r - this.x0) / S)), k0 = Math.max(0, Math.floor((q.z - r - this.z0) / S)), k1 = Math.min(this.h - 1, Math.ceil((q.z + r - this.z0) / S));
      for (let k = k0; k <= k1; k++) for (let i = i0; i <= i1; i++) { const c = k * this.w + i, d = this.dist(q, this.cx(i), this.cz(k)); if (d < this.clear[c]) { if (T) { const f = T.at(this.cx(i), this.cz(k)); if (q.y - q.hy - f > 1.95 || q.y + q.hy - f < .3) continue; } this.clear[c] = d; } }
    } if (T) for (let k = 0; k < this.h; k++) for (let i = 0; i < this.w; i++) { const x = this.cx(i), z = this.cz(k), f = T.at(x, z); for (const [a, b] of [[.45, 0], [-.45, 0], [0, .45], [0, -.45]]) if (Math.abs(T.at(x + a, z + b) - f) > 1.2) this.clear[k * this.w + i] = 0; } // floors at several heights: nobody walks off an edge
    for (let c = 0; c < n; c++) this.walk[c] = this.clear[c] >= R ? 1 : 0;
    // keep only what is connected to the player's start (or to a seed on another deck). big: the same map for the Reaper, which needs .92 m either side
    const seeds = [[G.layout.start.p[0], G.layout.start.p[2]], ...(G.layout.navSeeds || [])];
    const flood = W => { const st = seeds.map(p => this.near(p[0], p[1], W)).filter(c => c >= 0), ok = new Uint8Array(n); for (const s of st) ok[s] = 1; while (st.length) { const c = st.pop(); for (const d of [1, -1, this.w, -this.w]) { const m = c + d; if (m >= 0 && m < n && W[m] && !ok[m] && Math.abs(m % this.w - c % this.w) < 2) { ok[m] = 1; st.push(m); } } } return ok; };
    this.walkB = flood(this.walk.map((v, i) => this.clear[i] >= .92 ? 1 : 0)); this.walk = flood(this.walk); this.region = new Int16Array(n); this.stack = new Int32Array(n);
    // doors: baked open, shut again while physics says they are solid. A region number per cell tells at once whether two places are joined.
    this.doors = Object.values(G.layout.doors || {}).map(d => { const cells = []; for (let k = 0; k < this.h; k++) for (let i = 0; i < this.w; i++) { const c = k * this.w + i; if (this.walk[c] && Math.abs(this.cx(i) - d.x) < d.hx + .3 && Math.abs(this.cz(k) - d.z) < d.hz + .45) cells.push([c, this.walkB?.[c] || 0]); } return { d, cells, shut: false }; }); this.label();
    this.g = new Float32Array(n); this.f = new Float32Array(n); this.from = new Int32Array(n); this.stamp = new Uint32Array(n); this.done = new Uint32Array(n); this.id = 0; this.heap = new Int32Array(n * 2); this.hn = 0; this.queue = []; this.job = null; this.raw = new Int32Array(4096); this.vis = { i: 0, x: 0, z: 0, y: 1.6 };
  }
  cx(i) { return this.x0 + (i + .5) * S; } cz(k) { return this.z0 + (k + .5) * S; }
  dist(q, x, z) { const dx = x - q.x, dz = z - q.z, lx = Math.abs(dx * q.c - dz * q.s) - q.hx, lz = Math.abs(dx * q.s + dz * q.c) - q.hz; return lx > 0 || lz > 0 ? Math.hypot(Math.max(0, lx), Math.max(0, lz)) : Math.max(lx, lz); }
  cell(x, z) { const i = Math.floor((x - this.x0) / S), k = Math.floor((z - this.z0) / S); return i < 0 || k < 0 || i >= this.w || k >= this.h ? -1 : k * this.w + i; }
  ok(x, z, big) { const c = this.cell(x, z); return c >= 0 && (big && this.walkB ? this.walkB : this.walk)[c] === 1; }
  clearAt(x, z) { const c = this.cell(x, z); return c < 0 ? 0 : this.clear[c]; }
  label() { const { region: g, walk, w, n, stack: q } = this; g.fill(0); let id = 0; for (let s = 0; s < n; s++) { if (!walk[s] || g[s]) continue; g[s] = ++id; let h = 0; q[h++] = s; while (h) { const c = q[--h], x = c % w; if (x > 0 && walk[c - 1] && !g[c - 1]) { g[c - 1] = id; q[h++] = c - 1; } if (x < w - 1 && walk[c + 1] && !g[c + 1]) { g[c + 1] = id; q[h++] = c + 1; } if (c >= w && walk[c - w] && !g[c - w]) { g[c - w] = id; q[h++] = c - w; } if (c + w < n && walk[c + w] && !g[c + w]) { g[c + w] = id; q[h++] = c + w; } } } }
  gates() { let ch = false; for (const D of this.doors) if (!!D.d.solid !== D.shut) { D.shut = !!D.d.solid; ch = true; for (const [c, b] of D.cells) { this.walk[c] = D.shut ? 0 : 1; if (this.walkB) this.walkB[c] = D.shut ? 0 : b; } } if (ch) this.label(); }
  // a floor that has changed inside a rectangle: the boxes that stand there now, over what was baked
  redo(boxes, x0, x1, z0, z1) { const { w, h, clear } = this; this.clear0 ||= clear.slice(); const i0 = Math.max(0, Math.floor((x0 - this.x0) / S)), i1 = Math.min(w - 1, Math.ceil((x1 - this.x0) / S)), k0 = Math.max(0, Math.floor((z0 - this.z0) / S)), k1 = Math.min(h - 1, Math.ceil((z1 - this.z0) / S)); for (let k = k0; k <= k1; k++) for (let i = i0; i <= i1; i++) clear[k * w + i] = this.clear0[k * w + i]; for (const q of boxes) { if (q.h < .3) continue; const r = 2.2, a0 = Math.max(i0, Math.floor((q.x - q.hx - r - this.x0) / S)), a1 = Math.min(i1, Math.ceil((q.x + q.hx + r - this.x0) / S)), b0 = Math.max(k0, Math.floor((q.z - q.hz - r - this.z0) / S)), b1 = Math.min(k1, Math.ceil((q.z + q.hz + r - this.z0) / S)); for (let k = b0; k <= b1; k++) for (let i = a0; i <= a1; i++) { const c = k * w + i, d = this.dist(q, this.cx(i), this.cz(k)); if (d < clear[c]) clear[c] = d; } } for (let k = k0; k <= k1; k++) for (let i = i0; i <= i1; i++) { const c = k * w + i; this.walk[c] = clear[c] >= .40 ? 1 : 0; if (this.walkB) this.walkB[c] = clear[c] >= .92 ? 1 : 0; } for (const D of this.doors) { D.shut = false; for (const [c, b] of D.cells) { this.walk[c] = 1; if (this.walkB) this.walkB[c] = b; } } this.label(); this.gates(); }
  regionAt(x, z) { const c = this.near(x, z); return c < 0 ? 0 : this.region[c]; }
  near(x, z, W = this.walk) { const i0 = Math.floor((x - this.x0) / S), k0 = Math.floor((z - this.z0) / S); const far = Math.round(4 / S); for (let r = 0; r < far; r++) { let b = -1, bd = 1e9; for (let k = k0 - r; k <= k0 + r; k++) for (let i = i0 - r; i <= i0 + r; i++) { if (Math.max(Math.abs(i - i0), Math.abs(k - k0)) !== r || i < 0 || k < 0 || i >= this.w || k >= this.h || !W[k * this.w + i]) continue; const d = Math.hypot(this.cx(i) - x, this.cz(k) - z); if (d < bd) { bd = d; b = k * this.w + i; } } if (b >= 0) return b; } return -1; }
  // straight walkable line (used for string pulling and steering)
  line(ax, az, bx, bz, big) { const d = Math.hypot(bx - ax, bz - az), n = Math.ceil(d / Math.min(.22, S * .7)); for (let i = 1; i < n; i++) { const t = i / n; if (!this.ok(ax + (bx - ax) * t, az + (bz - az) * t, big)) return false; } return true; }
  // req: {x0,z0,x1,z1, danger: cost for cells the player sees, cb(points Float32Array-like [x,z,...] | null)}
  request(r) { if (r.live) return r; r.live = true; r.dead = false; this.queue.push(r); return r; }
  update(budget) {
    if (this.S < .5) budget *= 3;
    if (this.doors.length) this.gates();
    while (budget > 0) {
      if (!this.job) { let r; while ((r = this.queue.shift()) && r.dead) r.live = false; if (!r) return; this.begin(r); }
      budget = this.run(budget);
    }
  }
  begin(r) { this.job = r; this.id++; this.hn = 0; const W = this.W = r.big && this.walkB ? this.walkB : this.walk; this.a = this.near(r.x0, r.z0, W); this.b = this.near(r.x1, r.z1, W); if (this.a < 0 || this.b < 0 || this.region[this.a] !== this.region[this.b]) { this.finish(false); return; } this.bi = this.b % this.w; this.bk = (this.b / this.w) | 0; this.g[this.a] = 0; this.f[this.a] = this.heur(this.a); this.stamp[this.a] = this.id; this.from[this.a] = -1; this.push(this.a); }
  heur(c) { const dx = Math.abs(c % this.w - this.bi), dz = Math.abs(((c / this.w) | 0) - this.bk); return (Math.max(dx, dz) + (SQ - 1) * Math.min(dx, dz)) * 1.001; }
  push(c) { const h = this.heap, f = this.f; let i = this.hn++; if (this.hn >= h.length) { this.hn--; return; } while (i > 0) { const p = (i - 1) >> 1; if (f[h[p]] <= f[c]) break; h[i] = h[p]; i = p; } h[i] = c; }
  pop() { const h = this.heap, f = this.f, r = h[0], c = h[--this.hn]; let i = 0; for (; ;) { let k = i * 2 + 1; if (k >= this.hn) break; if (k + 1 < this.hn && f[h[k + 1]] < f[h[k]]) k++; if (f[h[k]] >= f[c]) break; h[i] = h[k]; i = k; } h[i] = c; return r; }
  run(budget) {
    if (!this.job) return budget; const { w, W: walk, g, f, from, stamp, done, id, clear, seen, occ } = this, dg = this.job.danger || 0, end = this.b;
    while (this.hn > 0) {
      if (budget-- <= 0) return 0; const c = this.pop(); if (done[c] === id) continue; done[c] = id; if (c === end) { this.finish(true); return budget; }
      const ci = c % w; for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) {
        if (!dx && !dz) continue; const ni = ci + dx, m = c + dx + dz * w; if (ni < 0 || ni >= w || m < 0 || m >= this.n || !walk[m] || done[m] === id) continue; if (dx && dz && (!walk[c + dx] || !walk[c + dz * w])) continue;
        const cost = (dx && dz ? SQ : 1) * (1 + (clear[m] < .75 ? .55 : 0) + (seen[m] ? dg : 0) + occ[m] * 1.5), ng = g[c] + cost; if (stamp[m] !== id || ng < g[m]) { stamp[m] = id; g[m] = ng; f[m] = ng + this.heur(m); from[m] = c; this.push(m); }
      }
    }
    this.finish(false); return budget;
  }
  finish(ok) {
    const r = this.job; this.job = null; r.live = false; if (r.dead) return; if (!ok) { r.cb(null, 0); return; }
    let n = 0, danger = 0; for (let c = this.b; c >= 0 && n < 4096; c = this.from[c]) { this.raw[n++] = c; danger += this.seen[c]; } const out = r.out || (r.out = []); out.length = 0; let ax = r.x0, az = r.z0, i = n - 1; const at = j => this.raw[j];
    while (i > 0) { let j = i - 1, best = j; const lim = r.danger ? 14 : 60; for (let k = 1; k <= lim && i - k >= 0; k += k < 6 ? 1 : 3) { const c = at(i - k); if (this.line(ax, az, this.cx(c % this.w), this.cz((c / this.w) | 0), r.big)) best = i - k; else if (k > 8) break; } i = best; const c = at(i); ax = this.cx(c % this.w); az = this.cz((c / this.w) | 0); out.push(ax, az); }
    if (this.ok(r.x1, r.z1, r.big)) { if (out.length >= 2) { out[out.length - 2] = r.x1; out[out.length - 1] = r.z1; } else out.push(r.x1, r.z1); } r.danger01 = danger / Math.max(1, n); r.cb(out, n * S);
  }
  // refresh part of the visibility field around the player each frame
  see(px, py, pz, count) { const V = this.vis, R = Math.round(30 / S), Q = Math.min(R, this.w), D = Q * 2 + 1, N = D * (R * 2 + 1); if (V.i === 0) { V.x = px; V.y = py; V.z = pz; V.ci = Math.floor((px - this.x0) / S); V.ck = Math.floor((pz - this.z0) / S); } for (let q = 0; q < count; q++) { const i = V.ci - Q + V.i % D, k = V.ck - R + ((V.i / D) | 0); if (++V.i >= N) V.i = 0; if (i < 0 || k < 0 || i >= this.w || k >= this.h) continue; const c = k * this.w + i; if (this.walk[c]) this.seen[c] = this.los(V.x, V.y, V.z, this.cx(i), 1.35, this.cz(k)) ? 1 : 0; if (V.i === 0) break; } }
  // true when nothing solid (that blocks sight) is between the points
  // the same with heights measured from the ground at each end, for levels on a slope
  over(ax, ay, az, bx, by, bz) { const T = this.tall; return T ? this.los(ax, ay + T.at(ax, az), az, bx, by + T.at(bx, bz), bz) : this.los(ax, ay, az, bx, by, bz); } lift(x, z) { return this.tall ? this.tall.at(x, z) : 0; }
  los(ax, ay, az, bx, by, bz) {
    const ph = this.G.physics, grid = ph.grid; if (!grid) return true; const dx = bx - ax, dy = by - ay, dz = bz - az, id = ++ph.stamp; let i = Math.floor(ax / 4), k = Math.floor(az / 4); const si = dx > 0 ? 1 : -1, sk = dz > 0 ? 1 : -1, ix = 1 / (dx || 1e-9), iz = 1 / (dz || 1e-9), iy = 1 / (dy || 1e-9), sx = 4 * Math.abs(ix), sz = 4 * Math.abs(iz); let tx = ((i + (si > 0)) * 4 - ax) * ix, tz = ((k + (sk > 0)) * 4 - az) * iz, tc = 0;
    while (tc <= 1) {
      const a = grid.get((i + 512) * 1024 + k + 512); if (a) for (let q = 0; q < a.length; q++) {
        const b = a[q]; if (b.mark === id || b.see) continue; b.mark = id; const px = ax - b.x, pz = az - b.z, lx = px * b.c - pz * b.s, lz = px * b.s + pz * b.c, ex = dx * b.c - dz * b.s, ez = dx * b.s + dz * b.c, jx = 1 / (ex || 1e-9), jz = 1 / (ez || 1e-9), cx = -lx * jx, hx = b.hx * Math.abs(jx), cz = -lz * jz, hz = b.hz * Math.abs(jz), cy = (b.y - ay) * iy, hy = b.hy * Math.abs(iy);
        const n = Math.max(cx - hx, cy - hy, cz - hz), f = Math.min(cx + hx, cy + hy, cz + hz); if (n <= f && f > 0 && n < 1) return false;
      }
      if (tx < tz) { tc = tx; i += si; tx += sx; } else { tc = tz; k += sk; tz += sz; }
    } return true;
  }
}
// push a vertical cylinder out of the boxes. Returns true if it touched something.
// how far inside a deck a point is (negative: over the edge). Where decks touch, the way across counts by its width alone
const edge = (D, x, z) => { let m = -9; for (const d of D) { const a = Math.min(x - d.x0, d.x1 - x), c = Math.min(z - d.z0, d.z1 - z); m = Math.max(m, d.narrow && c > 0 ? a + .0 : Math.min(a, c)); } return m; };
function aboard(D, p, r) { let b = null, bd = 1e9; for (const d of D) { const q = d.narrow ? Math.min(r, .3) : r, x = Math.min(d.x1 - q, Math.max(d.x0 + q, p.x)), z = Math.min(d.z1 - (d.narrow ? 0 : q * .3), Math.max(d.z0 + (d.narrow ? 0 : q * .3), p.z)), l = Math.hypot(x - p.x, z - p.z); if (l < bd) { bd = l; b = [x, z]; } } if (bd > 0) { p.x = b[0]; p.z = b[1]; } return bd > .001; }
export function collide(ph, p, r, free = false, base = 0) {
  let hit = false; for (let it = 0; it < 3; it++) {
    let mv = false; for (let gx = -1; gx <= 1; gx += 2) for (let gz = -1; gz <= 1; gz += 2) { const a = ph.near(p.x + gx * r, p.z + gz * r); for (let i = 0; i < a.length; i++) { const b = a[i]; if (b.y - b.hy - base > 1.9 || b.y + b.hy - base < .1) continue; const dx = p.x - b.x, dz = p.z - b.z, lx = dx * b.c - dz * b.s, lz = dx * b.s + dz * b.c, qx = Math.max(-b.hx, Math.min(b.hx, lx)), qz = Math.max(-b.hz, Math.min(b.hz, lz)); let ex = lx - qx, ez = lz - qz; const d2 = ex * ex + ez * ez; if (d2 >= r * r) continue; let nx, nz, pen; if (d2 > 1e-9) { const l = Math.sqrt(d2); nx = ex / l; nz = ez / l; pen = r - l; } else if (b.hx - Math.abs(lx) < b.hz - Math.abs(lz)) { nx = Math.sign(lx) || 1; nz = 0; pen = b.hx - Math.abs(lx) + r; } else { nx = 0; nz = Math.sign(lz) || 1; pen = b.hz - Math.abs(lz) + r; } p.x += (nx * b.c + nz * b.s) * pen; p.z += (-nx * b.s + nz * b.c) * pen; mv = hit = true; } }
    if (!mv) break;
  } const B = ph.bounds; p.x = Math.min(B.x1 - r, Math.max(B.x0 + r, p.x)); p.z = Math.min(B.z1 - r, Math.max(B.z0 + r, p.z)); if (ph.decks && !free) hit = aboard(ph.decks, p, r) || hit; return hit;
}
