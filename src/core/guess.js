// Where you will be in a moment. Pure logic: no rendering, no clock of its own. It counts which way you go after which, and how long you keep at it; what you always do comes true, what you have never done is not in it.
//   const g = new Guess({ clear(x0,z0,x1,z1) -> bool, side: 'left'|'right'|null })     g.update(dt, { x, z, vx, vz, tx, tz })   t: what you are fighting
//   g.trails [[ [x,z,yaw], ... ], ...]  footsteps ahead, one row for each thing it thinks you may do; g.point(i) where you will be in AHEAD seconds
export const AHEAD = 1.2, STEP = .72; const BEAT = .1, STILL = 0, N = 5, hyp = Math.hypot; // 0 still 1 left 2 right 3 nearer 4 back
const DIR = [[0, 0], [-1, 0], [1, 0], [0, 1], [0, -1]]; // across, towards
export class Guess {
  constructor({ clear = () => true, side = null, roam = true } = {}) { this.clear = clear; this.side = side; this.roam = roam; this.reset(); }
  reset() { this.count = {}; this.now = STILL; this.last = STILL; this.held = 0; this.t = 0; this.len = [1.4, .9, .9, 1.0, .8]; this.v = 4; this.trails = [[]]; this.fork = 1; this.broke = 0; this.opp = 0; this.blind = 0; this.smooth = [null, null, null]; this.said = []; }
  // which of the five this movement is, seen from what you are fighting
  sort(o) { const v = hyp(o.vx, o.vz); if (v < .7) return STILL; const dx = o.tx - o.x, dz = o.tz - o.z, l = hyp(dx, dz) || 1, f = (o.vx * dx + o.vz * dz) / l / v, s = (-o.vx * dz + o.vz * dx) / l / v; return Math.abs(s) > Math.abs(f) ? s < 0 ? 1 : 2 : f > 0 ? 3 : 4; }
  add(a, b, w = 1) { const k = a * N + b; for (const q in this.count) this.count[q] *= .985; this.count[k] = (this.count[k] || 0) + w; }
  // what comes after a. ways: how many different answers are wanted
  after(a, ways = 1) { const S = DIR.map((_, b) => b === a ? -1 : (this.count[a * N + b] || 0)); if (this.side) S[this.side === 'left' ? 1 : 2] += .6; S[a === 1 ? 2 : a === 2 ? 1 : a === 3 ? 4 : 3] += .3; if (a === STILL) S[STILL] = -1; return S.map((s, b) => [s, b]).sort((p, q) => q[0] - p[0]).slice(0, ways).map(p => p[1]); }
  go(k, rx, rz, fx, fz) { const d = DIR[k]; return [(rx * d[0] + fx * d[1]) * this.v, (rz * d[0] + fz * d[1]) * this.v]; }
  // the other thing you might do: turn round; and after that, none of these
  other(a, w) { return w === 1 ? [this.after(STILL)[0], 2, 1, 4, 3][a] : a < 3 ? (a === STILL ? 4 : STILL) : STILL; }
  update(dt, o) {
    if (!(dt > 0)) return; if (this.blind > 0) this.blind -= dt; const v = hyp(o.vx, o.vz); if (v > 1) this.v += (v - this.v) * Math.min(1, dt * 2); const k = this.sort(o); this.held += dt;
    if (k !== this.now) { this.want = this.want === k ? k : (this.wt = 0, k); this.wt += dt; if (this.wt > .1) { this.add(this.now, k); this.len[this.now] += (Math.min(4, this.held) - this.len[this.now]) * .3; this.last = this.now; this.now = k; this.held = 0; this.want = null; } } else this.want = null;
    // longer than ever before: then that is how long you keep at it
    if (this.held > this.len[this.now] * 1.5) this.len[this.now] = this.held / 1.5;
    // the way ahead, in beats: go on as you are for as long as you usually do, then what usually comes next, and so on
    const dx = o.tx - o.x, dz = o.tz - o.z, l = hyp(dx, dz) || 1, fx = dx / l, fz = dz / l, rx = -fz, rz = fx, out = [], late = this.held > this.len[this.now] * 1.35;
    for (let w = 0; w < this.fork; w++) { const P = [[o.x, o.z]]; let x = o.x, z = o.z, cur = this.now, held = this.held, vx = o.vx, vz = o.vz; if (w) { cur = this.other(cur, w); held = 0; [vx, vz] = this.go(cur, rx, rz, fx, fz); }
      for (let t = 0; t < AHEAD - .01; t += BEAT) { held += BEAT; if (held > this.len[cur] && !(late && cur === this.now && !w)) { cur = this.after(cur)[0]; held = 0; [vx, vz] = this.go(cur, rx, rz, fx, fz); } const nx = x + vx * BEAT, nz = z + vz * BEAT; if (this.clear(x, z, nx, nz)) { x = nx; z = nz; } else if (this.clear(x, z, nx, z)) x = nx; else if (this.clear(x, z, x, nz)) z = nz; P.push([x, z]); } out.push(P); }
    this.trails = out.map((P, w) => { const e = P[P.length - 1], s = this.smooth[w] ||= [e[0], e[1]], a = 1 - Math.exp(-dt * 9); if (hyp(s[0] - e[0], s[1] - e[1]) > 5) { s[0] = e[0]; s[1] = e[1]; } s[0] += (e[0] - s[0]) * a; s[1] += (e[1] - s[1]) * a; return this.steps(P, s, o); });
  }
  steps(P, e, o) { const Q = P.map(p => p.slice()), L = Q.length - 1, ex = e[0] - Q[L][0], ez = e[1] - Q[L][1]; for (let i = 1; i <= L; i++) { Q[i][0] += ex * i / L; Q[i][1] += ez * i / L; } const R = []; let d = 0, need = STEP, yaw = Math.atan2(-(o.vx || .001), -(o.vz || -.001)); for (let i = 1; i <= L; i++) { const ax = Q[i - 1][0], az = Q[i - 1][1], bx = Q[i][0] - ax, bz = Q[i][1] - az, l = hyp(bx, bz); if (l < .01) continue; yaw = Math.atan2(-bx, -bz); while (d + l >= need && R.length < 9) { const u = (need - d) / l; R.push([ax + bx * u, az + bz * u, yaw]); need += STEP; } d += l; } R.end = [Q[L][0], Q[L][1], yaw]; if (!R.length) R.push([Q[L][0], Q[L][1], o.yaw ?? yaw], [Q[L][0] + .22, Q[L][1], o.yaw ?? yaw]); return R; }
  point(i = 0) { const T = this.trails[i % this.trails.length]; return T?.end || null; }
  // you were not there. at: where it said, x z: where you were. Going the other way is learned like everything else
  missed(at, x, z, from) { this.broke++; const ax = at[0] - from[0], az = at[1] - from[1], bx = x - from[0], bz = z - from[1], a = hyp(ax, az), b = hyp(bx, bz); const opp = a > .8 && b > .8 && (ax * bx + az * bz) / a / b < -.4; if (opp) this.opp++; return opp; }
}
