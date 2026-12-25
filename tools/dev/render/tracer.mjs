// Rays against the boxes of a layout, for the light bakes. B = [{x, y, z, hx, hy, hz, c, s (cos, sin of yaw), kind, r}]. ray() returns one shared hit {t, n, b} (b = 'g' for the ground) or null; any = true: only whether something is hit.
export function tracer(B, b0, y0 = 0, land = null) { // y0: where the ground is; land(x, z): its height where it is not flat
// 2 m xz acceleration grid
const C = 2, OX = -Math.floor((b0.x0 - 50) / C), OZ = -Math.floor((b0.z0 - 60) / C), GX = Math.ceil((b0.x1 + 50) / C) + OX, GZ = Math.ceil((b0.z1 + 50) / C) + OZ, cells = Array.from({ length: GX * GZ }, () => []); const cx = v => Math.floor(v / C) + OX, cz = v => Math.floor(v / C) + OZ;
B.forEach((b, i) => { for (let a = cx(b.x - b.r); a <= cx(b.x + b.r); a++) for (let k = cz(b.z - b.r); k <= cz(b.z + b.r); k++) if (a >= 0 && k >= 0 && a < GX && k < GZ) cells[a + k * GX].push(i); });
const stamp = new Int32Array(B.length); let tick = 0; const H = { t: 0, n: [0, 0, 0], b: null };
function ray(ox, oy, oz, dx, dy, dz, max, any) {
  tick++; let best = max, bb = null, nx = 0, ny = 0, nz = 0; if (land) { let t = 0; for (let q = 0; q < 90; q++) { const x = ox + dx * t, y = oy + dy * t, z = oz + dz * t, h = y - land(x, z); if (h < .012) { if (t < 1e-3 && any) break; if (any) return true; best = Math.max(t, 2e-4); bb = 'g'; const a = land(x - .4, z) - land(x + .4, z), b = land(x, z - .4) - land(x, z + .4), l = Math.hypot(a, .8, b); nx = a / l; ny = .8 / l; nz = b / l; break; } if (dy > 0 && h > 14) break; t += Math.max(.02, h / (.62 - Math.min(0, dy) * 1)); if (t > best) break; } }
  else if (dy < 0 && !any) { const t = (y0 - oy) / dy; if (t < best && t > 1e-4) { best = t; bb = 'g'; ny = 1; } }
  let i = cx(ox), k = cz(oz); const sx = dx > 0 ? 1 : -1, sz = dz > 0 ? 1 : -1, ix = 1 / (Math.abs(dx) < 1e-9 ? 1e-9 : dx), iz = 1 / (Math.abs(dz) < 1e-9 ? 1e-9 : dz), iy = 1 / (Math.abs(dy) < 1e-9 ? 1e-9 : dy);
  let tx = ((i - OX + (dx > 0)) * C - ox) * ix, tz = ((k - OZ + (dz > 0)) * C - oz) * iz, tc = 0; const ex = Math.abs(ix) * C, ez = Math.abs(iz) * C;
  while (tc <= best) {
    if (i >= 0 && k >= 0 && i < GX && k < GZ) for (const q of cells[i + k * GX]) {
      if (stamp[q] === tick) continue; stamp[q] = tick; const b = B[q], px = ox - b.x, pz = oz - b.z, lx = px * b.c - pz * b.s, lz = px * b.s + pz * b.c, ax = dx * b.c - dz * b.s, az = dx * b.s + dz * b.c, jx = 1 / (ax || 1e-9), jz = 1 / (az || 1e-9);
      const mx = -lx * jx, wx = b.hx * Math.abs(jx), mz = -lz * jz, wz = b.hz * Math.abs(jz), my = (b.y - oy) * iy, wy = b.hy * Math.abs(iy), n = Math.max(mx - wx, my - wy, mz - wz), f = Math.min(mx + wx, my + wy, mz + wz);
      if (n > f || n < 1e-4 || n >= best) continue; if (any) return true; best = n; bb = b; if (n === my - wy) { nx = nz = 0; ny = -Math.sign(dy); } else if (n === mx - wx) { const s = -Math.sign(ax); nx = s * b.c; nz = -s * b.s; ny = 0; } else { const s = -Math.sign(az); nx = s * b.s; nz = s * b.c; ny = 0; }
    }
    if ((i < 0 && sx < 0) || (i >= GX && sx > 0) || (k < 0 && sz < 0) || (k >= GZ && sz > 0)) break;
    if (tx < tz) { tc = tx; i += sx; tx += ex; } else { tc = tz; k += sz; tz += ez; }
  }
  if (any) return false; if (!bb) return null; H.t = best; H.b = bb; H.n[0] = nx; H.n[1] = ny; H.n[2] = nz; return H;
}
const inside = (x, y, z, m = .03) => land && y < land(x, z) + .05 || B.some(b => { const px = x - b.x, pz = z - b.z; return Math.abs(px * b.c - pz * b.s) < b.hx + m && Math.abs(px * b.s + pz * b.c) < b.hz + m && Math.abs(y - b.y) < b.hy + m; });
return { ray, inside };
}
