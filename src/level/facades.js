// Stacks the bays of city_facade.glb into buildings. A wall runs along local +x and looks to local +z; yaw 90 deg looks east.
import { mat4 } from './build.js';
const HP = Math.PI / 2, F = 3.4, GF = 5;
export function createFacades({ S, B, rand, fires }) {
  let seed = 48271; const pick = a => a[Math.floor(rand() * a.length)];
  // lot: {at: [x, z] start corner, yaw, n bays, w bay width, floors above the shops, style, stone tint, ground: [names], win: [fire, lit, broken], torn: {'bay,floor': kind}, y0, top, skip(bay, floor), chunk}
  function lot(o) {
    const { at: [x0, z0], yaw, n, w, floors, style, chunk } = o, cs = Math.cos(yaw), sn = Math.sin(yaw), sx = w / 4, y0 = o.y0 || 0, ground = o.ground, gf = ground ? GF : 0, tint = o.stone ? { stone: o.stone, ...o.tint } : o.tint;
    const P = (lx, y, lz = 0) => [x0 + lx * cs + lz * sn, y0 + y, z0 - lx * sn + lz * cs], M = (lx, y, lz = 0, kx = sx) => { const p = P(lx, y, lz); return mat4(p[0], p[1], p[2], yaw, kx, 1, 1); };
    for (let b = 0; b < n; b++) {
      const cx = (b + .5) * w; if (ground) { const g = ground[b % ground.length]; if (g && !o.skip?.(b, -1)) S.put(B[g], M(cx, 0), chunk, { tint, win: o.gwin || [.12, .3, .8] }); }
      for (let f = 0; f < floors; f++) {
        if (o.skip?.(b, f)) continue; const y = gf + f * F, t = o.torn?.[b + ',' + f], h = o.heat?.(b, f) || 0; if (t !== undefined) { S.put(B['f_torn' + t % 3], M(cx, y), chunk, { tint, win: [1, 0, 1] }); fires.push({ p: P(cx, y + .4, -.6), s: 1.5 + rand() * .8, yaw, n: [sn, cs] }); continue; }
        const k = o.win || [.06, .1, .2]; S.put(B[style], M(cx, y), chunk, { tint, win: [Math.min(1, k[0] + h), k[1], Math.min(1, k[2] + h * .5)] });
      }
      const y = gf + floors * F; if (o.top && !o.skip?.(b, floors)) S.put(B[o.top === 'mix' ? pick(['p_stone', 'p_green']) : o.top], M(cx, y), chunk, { tint });
    }
    if (o.piers !== false) for (const lx of [.02, n * w - .02]) { if (ground) S.put(B.c_ground, M(lx, 0, 0, 1), chunk, { tint }); for (let f = 0; f < floors; f++) if (!o.torn?.[(lx > 1 ? n - 1 : 0) + ',' + f] && !o.skip?.(lx > 1 ? n - 1 : 0, f)) S.put(B.c_upper, M(lx, gf + f * F, 0, 1), chunk, { tint }); }
    if (B.x_ac) { // pipes, coolers, vents and lamps on the piers: own dice, so that the rest of the street stays as it is
      const keep = S.n, PZ = { f_fin: .46, f_arch: .16, f_bal: .30 }[style], die = () => (seed = (seed * 16807) % 2147483647) / 2147483647, ok = (b, f) => f >= 0 && f < floors && [b - 1, b].every(k => k < 0 || k >= n || (!o.torn?.[k + ',' + f] && !o.skip?.(k, f)));
      const put = (k, lx, y, lz) => S.put(B[k], M(lx, y, lz, 1), chunk), pipe = PZ && floors > 2 && !o.skip ? 1 + Math.floor(die() * (n - 1)) : -1;
      for (let b = 1; b < n; b++) {
        const lx = b * w; if (ground && die() < .62) put(die() < .7 ? 'x_lamp' : 'x_box', lx, 2.75, .0); if (!PZ) continue; let y1 = -1;
        for (let f = 0; f < floors; f++) { if (!ok(b, f)) break; const y = gf + f * F; if (b === pipe) { put('x_pipe', lx - .12, y, PZ); y1 = y + F; } else if (die() < .24) put('x_ac', lx, y + 1.2, PZ); else if (die() < .2) put('x_vent', lx, y + 2.5, PZ); }
        if (y1 > 0 && y1 < gf + floors * F - .1) put('x_hop', lx - .12, y1, PZ);
      }
      S.n = keep; // every window keeps the room it had
    }
    return { P, M };
  }
  return { lot, HP };
}
