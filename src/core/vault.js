// Over a low wall without breaking stride, or up onto something too deep to cross. Reaches nothing a jump could not already reach:
// this is the same height, made quick and certain. find() only looks; run() carries the body along the line it found.
export const REACH = 1.15; // metres above the feet (or above where a jump began)
const LOW = .42, STEP = .1, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = t => t * t * (3 - 2 * t);
const inDeck = (F, x, z) => !F.decks || F.decks.some(d => x >= d.x0 && x <= d.x1 && z >= d.z0 && z <= d.z1);

// F physics, p feet, (dx, dz) unit direction, look = how far ahead an edge may be, cap = highest top allowed, tall = body scale
export function find(F, p, dx, dz, look, cap, radius, tall = 1) {
  const at = (s, y) => F.groundHeight(p.x + dx * s, p.z + dz * s, y, .12); let s0 = -1, top = 0;
  for (let s = .2; s <= look + radius; s += STEP) { const g = at(s, cap); if (g - p.y > LOW) { s0 = s; top = g; break; } }
  if (s0 < 0) return null; for (let s = s0; s < s0 + .5; s += STEP) top = Math.max(top, at(s, cap)); // the highest lip of it
  const free = (s, y, h) => !F.blockedAt(p.x + dx * s, p.z + dz * s, y + .03, radius * .95, h * tall);
  for (let s = 0; s < s0 + radius; s += STEP) if (!free(s, top, 1.3)) return null; // room for a tucked body above the near edge
  const B = F.bounds, ok = s => { const x = p.x + dx * s, z = p.z + dz * s; return x > B.x0 + radius && x < B.x1 - radius && z > B.z0 + radius && z < B.z1 - radius && inDeck(F, x, z); };
  let far = -1; for (let s = s0 + STEP; s < s0 + 1.35; s += STEP) if (at(s, top + .05) < top - .3) { far = s; break; }
  if (far > 0) { // narrow enough to go over: is there ground to come down on, and nothing standing in the way
    const e = far + radius + .06, g = Math.max(at(e, top + .05), F.groundHeight(p.x + dx * e, p.z + dz * e, top + .05, radius * .7)); let clear = ok(e) && g > p.y - .75 && g < top - .3 && free(e, g, 1.78); for (let s = s0; clear && s <= e; s += STEP) clear = free(s, top, 1.3);
    if (clear) return { over: true, top, s0, far, end: e, y: g };
  }
  const e = s0 + radius + .12, g = at(e, top + .05); if (g > top - .08 && ok(e) && free(e, g, 1.78)) return { over: false, top, s0, far: 0, end: e, y: g };
  return null;
}
// speed: what you came in with. The line is walked at that pace, never slower than a quick step
export function start(F, p, v, dx, dz, speed) { const up = v.top - p.y; return { ...v, x: p.x, z: p.z, y0: p.y, dx, dz, t: 0, dur: clamp(v.end / Math.max(speed, 3.6) + up * .12, .24, .62), speed, surface: F.surfaceAt(p.x + dx * (v.s0 + .06), p.z + dz * (v.s0 + .06), v.top) }; }
export function run(m, pos, dt) {
  m.t = Math.min(1, m.t + dt / m.dur); const s = m.end * m.t, edge = Math.max(.12, m.s0 - .3), up = ease(clamp(s / edge)), hop = m.top + .04;
  pos.x = m.x + m.dx * s; pos.z = m.z + m.dz * s; let y = m.y0 + (hop - m.y0) * up; if (m.over) { const a = m.far - .02, k = clamp((s - a) / (m.end - a)); y -= (hop - m.y) * k * k; } else y -= (hop - m.y) * clamp((m.t - .7) / .3);
  pos.y = y; return m.t >= 1;
}
