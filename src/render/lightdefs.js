// Turns layout.lights anchors into physical light definitions. No three.js here: the offline GI baker imports this file too.
export const NL = 96;      // light slots in the light table texture (index 255 = none in the light lists)
export const NDYN = 3;     // tiles 0..2 of the shadow atlas belong to moving bodies
export const NTAB = 96;    // width of the light table: lights in rows 0..3, shadow tiles in rows 4..8
const lin = c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
export const hexLin = h => [1, 3, 5].map(i => lin(parseInt(h.slice(i, i + 2), 16) / 255));
const D = Math.PI / 180;
// per type: intensity, half cone (deg), inner cone, range, static shadow (2 = full tile, 1 = quarter tile, 0 = none), radius of the visible source
const T = {
  flood: { I: 420, o: 58, i: 30, r: 46, sh: 2, rad: .34 }, work: { I: 95, o: 50, i: 18, r: 30, sh: 1, rad: .26 },
  strip: { I: 26, o: 74, i: 40, r: 16, sh: 1, rad: .1 }, wall: { I: 34, o: 80, i: 30, r: 17, sh: 0, rad: .14 },
  sign: { I: 16, o: 85, i: 10, r: 13, sh: 0, rad: .5 }, beacon: { I: 150, o: 24, i: 6, r: 28, sh: 0, rad: .13 }, fire: { I: 30, o: 89, i: 80, r: 14, sh: 0, rad: .2 },
  glow: { I: 6, o: 89, i: 40, r: 9, sh: 0, rad: .3 }, sun: { I: 70000, o: 11.5, i: 11, r: 260, sh: 2, rad: .3 },
};
// hand tuning per anchor
const CITY = {};
const tuning = () => CITY;
// Zones that can be seen from one another share one set of shadow maps and one pair of looks: see looks.js. split: z of the doorway between the two.
export function groupsOf() { return [{ zones: ['lobby', 'avenue'], split: 28, door: { x: -3.4, hx: 1.8, h: 3.2 } }, { zones: ['arcade', 'plaza'], split: -98, door: { id: 'shutter', x: 2, h: 3 } }, { zones: ['metro'], split: -1e4 }, { zones: ['platform'], split: -1e4 }]; }
export function buildLights(layout) {
  const out = [], O = tuning(layout), groups = groupsOf(layout); if (layout.lights.length > NL) console.warn('render: too many lights', layout.lights.length);
  for (const l of layout.lights.slice(0, NL)) {
    const d = { ...(T[l.type] || T.wall), ...(O[l.id] || {}) }, c = hexLin(d.color || l.color), p = d.p || l.p, t = l.t || [p[0] + 1, p[1], p[2]], zone = l.zone || layout.zones[0].id;
    // a little white in every lamp so painted surfaces keep their own hue under sodium light
    const m = Math.max(...c), w = l.type === 'sign' || l.emerg ? 0 : .10, col = c.map(v => (v / m) * (1 - w) + w);
    let v = [t[0] - p[0], t[1] - p[1], t[2] - p[2]]; const n = Math.hypot(...v) || 1; v = v.map(x => x / n);
    out.push({ id: l.id, type: l.type, zone, group: Math.max(0, groups.findIndex(g => g.zones.includes(zone))), key: !!l.key, flicker: !!l.flicker, power: !!l.power, dim: l.dim ?? .035, eng: !!l.eng, emerg: !!l.emerg, p: [...p], dir: v, color: col, I: d.I, cosO: Math.cos(d.o * D), cosI: Math.cos(d.i * D), half: d.o * D, range: d.r, rad: d.rad, vol: d.vol ?? 1, w: l.w, h: l.h, axis: l.axis || 'x', len: l.len || 1.15, sh: d.sh });
  }
  return out;
}
// Shadow atlas: 8 x 8 cells. Full tiles take 2 x 2 cells, quarter tiles one. Block 14 and 15 and one cell of block 13 are the dynamic tiles.
// Returns [{x, y, s}] in atlas units, dynamic first, and writes l.tile (index into that list, -1 = unshadowed) for the lights of one group.
export function packTiles(L, group) {
  const at = (b, q = -1) => { const x = b % 4 * 2, y = (b >> 2) * 2; return q < 0 ? { x: x / 8, y: y / 8, s: .25 } : { x: (x + (q & 1)) / 8, y: (y + (q >> 1)) / 8, s: .125 }; };
  const tiles = [at(14), at(15), at(13, 3)]; let big = 0, sb = 13, sq = 0;
  for (const l of L) l.tile = -1;
  for (const l of L) if (l.group === group && l.sh === 2 && big < 13) { l.tile = tiles.length; tiles.push(at(big++)); }
  for (const l of L) if (l.group === group && l.sh === 1) { if (sb === 13 && sq === 3 || sq === 4) { sb--; sq = 0; } if (sb < big) { console.warn('render: no shadow tile left for', l.id); break; } l.tile = tiles.length; tiles.push(at(sb, sq++)); }
  return tiles;
}
// irradiance factor at a point (before N.L), same formula as the shader
export function atten(l, x, y, z) {
  const dx = x - l.p[0], dy = y - l.p[1], dz = z - l.p[2], d2 = dx * dx + dy * dy + dz * dz, d = Math.sqrt(d2) || 1e-4; if (d > l.range) return 0;
  const c = (dx * l.dir[0] + dy * l.dir[1] + dz * l.dir[2]) / d; let s = (c - l.cosO) / (l.cosI - l.cosO); if (s <= 0) return 0; s = Math.min(1, s); s = s * s * (3 - 2 * s);
  const w = 1 - (d2 / (l.range * l.range)) ** 2; return l.I * s * w * w / (d2 + .3);
}
// Everything that is laid out over the map follows layout.bounds: probe volume, light lists, rain height map.
export function gridsOf(layout) {
  const b = layout.bounds, x0 = Math.floor(b.x0) - 1, z0 = Math.floor(b.z0) - 3, nx = Math.ceil(b.x1) + 1 - x0 + 1, nz = Math.ceil(b.z1) + 1 - z0 + 1;
  const gx = 2 * Math.floor((b.x0 - 4) / 2), gz = 2 * Math.floor((b.z0 - 6) / 2);
  return { GI: { o: [x0, .5, z0], s: [1, 1.4, 1], n: [nx, 8, Math.min(nz, 256)] }, GRID: { o: [gx, gz], cell: 2, w: Math.ceil((b.x1 + 4 - gx) / 2), h: Math.ceil((b.z1 + 4 - gz) / 2), k: 2 }, RAIN: { x0: Math.floor(b.x0) - 2, z0: Math.floor(b.z0) - 5, w: Math.ceil(b.x1 - b.x0) + 4, h: Math.ceil(b.z1 - b.z0) + 8 } };
}
// direction towards the bright part of the sky, and how wide it is (radians). Probes store how much of it they see.
export const KEY = { 1: { az: -.5, el: .2, wide: .7, high: .2 } };
export const keyDir = id => { const k = KEY[id], c = Math.cos(k.el); return [Math.sin(k.az) * c, Math.sin(k.el), -Math.cos(k.az) * c]; }; // azimuth from north (-Z), east positive
export const giFile = layout => `textures/render_gi${layout.id > 1 ? layout.id : ''}.bin`;
// hashes the inputs only (no trig results), so node and every browser agree
export function lightHash(layout) { let h = 2166136261; const s = JSON.stringify([layout.boxes.map(b => [b.kind, b.x, b.y, b.z, b.hx, b.hy, b.hz, b.yaw, !!b.see]), layout.lights, layout.doors ? Object.values(layout.doors).map(d => [d.id, d.x, d.z]) : 0, T, tuning(layout), gridsOf(layout), KEY[layout.id], 7]); for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; }
