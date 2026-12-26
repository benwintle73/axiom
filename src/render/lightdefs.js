// Turns layout.lights anchors into physical light definitions. No three.js here: the offline GI baker imports this file too.
export const NL = 96;      // light slots in the light table texture (index 255 = none in the light lists)
export const NDYN = 3;     // tiles 0..2 of the shadow atlas belong to moving bodies
export const NTAB = 96;    // width of the light table: lights in rows 0..3, shadow tiles in rows 4..8
const lin = c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
export const hexLin = h => [1, 3, 5].map(i => lin(parseInt(h.slice(i, i + 2), 16) / 255));
const D = Math.PI / 180;
// per type: intensity, half cone (deg), inner cone, range, static shadow (2 = full tile, 1 = quarter tile, 0 = none), radius of the visible source
// moon: far away and sharp | shaft: daylight-hard beam through a hole, no lamp to see | search: sweeps, no shadow | fire: flickers, `size` 0 = no flames; with `at` (foot of the flames) the flames are drawn here, without it by the weapon effects on the wreck next to it
// screen: big red public screen, the art draws the screen | glow: small screens and signs | strip: tube | flood, work, wall: lamps with a lens
const T = {
  moon: { I: 40000, o: 21, i: 20, r: 300, sh: 2, rad: 0, near: 88 }, shaft: { I: 260, o: 17, i: 14.5, r: 20, sh: 2, rad: 0, near: .15, vol: 2.2 }, search: { I: 9000, o: 5.2, i: 3.6, r: 95, sh: 0, rad: .5, vol: 9 },
  fire: { I: 60, o: 88, i: 60, r: 24, sh: 0, rad: 0, vol: .8 }, screen: { I: 120, o: 78, i: 20, r: 34, sh: 1, rad: 0, near: .6, vol: .9 }, glow: { I: 6, o: 89, i: 40, r: 9, sh: 0, rad: 0, vol: .6 },
  flood: { I: 420, o: 58, i: 30, r: 46, sh: 2, rad: .34, near: .6 }, work: { I: 95, o: 50, i: 18, r: 30, sh: 1, rad: .26 }, strip: { I: 26, o: 74, i: 40, r: 16, sh: 1, rad: .1 }, wall: { I: 34, o: 80, i: 30, r: 17, sh: 0, rad: .14 },
};
// chapter 3 only (kept apart, because T is part of the bake hash of the other two). moon2: large hanging globe | globe: small one on a column | cove: light on a ceiling, no lamp to see | ring: chandelier | room: a lamp in a small room | bay: sodium lamp high up
const T3 = { moon2: { I: 440, o: 79, i: 38, r: 27, sh: 2, rad: .42, near: .7, vol: .35 }, globe: { I: 62, o: 89, i: 50, r: 11, sh: 0, rad: .15 }, cove: { I: 170, o: 87, i: 30, r: 19, sh: 0, rad: 0, vol: .15 }, ring: { I: 370, o: 79, i: 38, r: 25, sh: 2, rad: 0, near: .5, vol: .45 }, room: { I: 46, o: 79, i: 40, r: 11, sh: 1, rad: .11, near: .3 }, bay: { I: 380, o: 66, i: 30, r: 24, sh: 1, rad: .3, near: .3 } };
// the prologue only. opal: glass globe on a ceiling | snow: the pale sky over a white city, far away, so that windows throw long patches | exit: green sign | oven: hot metal behind glass | red: battery lamp
const T0 = { sun: { I: 118000, o: 8.4, i: 7.6, r: 330, sh: 2, rad: 0, near: 88, vol: 1.1 }, up: { I: 3.4, o: 89, i: 8, r: 6, sh: 0, rad: .15, vol: 0 }, opal: { I: 64, o: 88, i: 52, r: 13, sh: 1, rad: .15, near: .3, vol: .5 }, cove: T3.cove, snow: { I: 5200, o: 14, i: 12.5, r: 190, sh: 2, rad: 0, near: 38, vol: 1.6 }, exit: { I: 3.4, o: 89, i: 50, r: 9, sh: 0, rad: 0, vol: .8 }, oven: { I: 15, o: 86, i: 40, r: 9, sh: 1, rad: 0, near: .15, vol: .8 }, red: { I: 14, o: 86, i: 40, r: 14, sh: 1, rad: .06, near: .15, vol: .8 } };
export const metroOf = L => L.id === 3 || L.id === 0 || L.id > 5; // rooms with their own power, a lamp that is carried: see metro.js
export const HEAD = 95; // shadow tile of the headlamp: last column of the light table, block 12 of the atlas
// Zones that can be seen from one another share one set of shadow maps and one pair of looks: see looks.js. split: z of the doorway between the two.
export function groupsOf(layout) { return layout?.groups || [{ zones: ['lobby', 'avenue'], split: 28, door: { x: -3.4, hx: 1.8, h: 3.2 } }, { zones: ['arcade', 'plaza'], split: -98, door: { id: 'shutter', x: 2, h: 3 } }, { zones: ['metro'], split: -1e4 }, { zones: ['platform'], split: -1e4 }]; }
// where a searchlight points at time t (seconds). `sweep` = [x half width, z half width, x speed, z speed] around the anchor's target
export function sweepAt(l, t, o) { const s = l.sweep, x = l.t[0] + Math.sin(t * s[2] + s[0]) * s[0] - l.p[0], y = l.t[1] - l.p[1], z = l.t[2] + Math.sin(t * s[3] + 1.3) * s[1] - l.p[2], n = Math.hypot(x, y, z); o[0] = x / n; o[1] = y / n; o[2] = z / n; return o; }
export function buildLights(layout) {
  const out = [], groups = groupsOf(layout), TT = layout.id === 0 ? { ...T, ...T0 } : layout.id >= 7 ? { ...T, ...T3, opal: T0.opal, snow: T0.snow, exit: T0.exit } : metroOf(layout) ? { ...T, ...T3 } : T; if (layout.lights.length > NL) console.warn('render: too many lights', layout.lights.length);
  for (const l of layout.lights.slice(0, NL)) {
    const d = { ...(TT[l.type] || T.wall) }; for (const k of ['I', 'o', 'i', 'r', 'sh', 'vol']) if (l[k] !== undefined) d[k] = l[k]; /* any anchor may tune its type */ const c = hexLin(l.color), p = l.p, t = l.t || [p[0] + 1, p[1], p[2]], zone = l.zone || layout.zones[0].id;
    // a little white in every lamp so painted surfaces keep their own hue under coloured light
    const m = Math.max(...c), w = l.type === 'screen' || l.type === 'glow' ? .02 : l.type === 'fire' ? .04 : .10, col = c.map(v => (v / m) * (1 - w) + w);
    let v = [t[0] - p[0], t[1] - p[1], t[2] - p[2]]; const n = Math.hypot(...v) || 1; v = v.map(x => x / n);
    out.push({ id: l.id, type: l.type, zone, group: Math.max(0, groups.findIndex(g => g.zones.includes(zone))), key: !!l.key, flicker: l.flicker || (l.type === 'fire' ? 'fire' : ''), sweep: l.sweep, p: [...p], t: [...t], dir: v, color: col, I: d.I, cosO: Math.cos(d.o * D), cosI: Math.cos(d.i * D), half: d.o * D, range: d.r, rad: d.rad, near: d.near || .2, vol: d.vol ?? 1, flat: l.flat, bare: l.bare, size: l.size ?? (l.type === 'fire' ? 1.6 : 0), cut: l.cut, own: !!l.at, at: l.at || [p[0], p[1] - 1, p[2]], axis: l.axis || 'x', len: l.len || 1.15, sh: d.sh, pw: l.pw, dk: l.dk, ord: l.ord, twin: l.twin });
  }
  return out;
}
// Shadow atlas: 8 x 8 cells. Full tiles take 2 x 2 cells, quarter tiles one. Block 14 and 15 and one cell of block 13 are the dynamic tiles.
// Returns [{x, y, s}] in atlas units, dynamic first, and writes l.tile (index into that list, -1 = unshadowed) for the lights of one group.
export function packTiles(L, group, hold = false) { // hold: block 12 belongs to the headlamp (chapter 3)
  const at = (b, q = -1) => { const x = b % 4 * 2, y = (b >> 2) * 2; return q < 0 ? { x: x / 8, y: y / 8, s: .25 } : { x: (x + (q & 1)) / 8, y: (y + (q >> 1)) / 8, s: .125 }; };
  const tiles = [at(14), at(15), at(13, 3)]; let big = 0, sb = 13, sq = 0;
  for (const l of L) l.tile = -1;
  for (const l of L) if (l.group === group && l.sh === 2 && big < (hold ? 12 : 13)) { l.tile = tiles.length; tiles.push(at(big++)); }
  for (const l of L) if (l.group === group && l.sh === 1) { if (sb === 13 && sq === 3 || sq === 4) { sb--; if (hold && sb === 12) sb--; sq = 0; } if (sb < big) { console.warn('render: no shadow tile left for', l.id); break; } l.tile = tiles.length; tiles.push(at(sb, sq++)); }
  return tiles;
}
// Lamps that stand outside and shine in through a hole (`cut` = height of that ceiling): how much of the way from a point to the lamp has to be free of boxes. The hole itself is cut by the art's shadow
export const free = (l, y) => l.cut !== undefined && y < l.cut ? (l.cut - y) / (l.p[1] - y) : 1;
// irradiance factor at a point (before N.L), same formula as the shader
export function atten(l, x, y, z) {
  const dx = x - l.p[0], dy = y - l.p[1], dz = z - l.p[2], d2 = dx * dx + dy * dy + dz * dz, d = Math.sqrt(d2) || 1e-4; if (d > l.range) return 0;
  const c = (dx * l.dir[0] + dy * l.dir[1] + dz * l.dir[2]) / d; let s = (c - l.cosO) / (l.cosI - l.cosO); if (s <= 0) return 0; s = Math.min(1, s); s = s * s * (3 - 2 * s);
  const w = 1 - (d2 / (l.range * l.range)) ** 2; return l.I * s * w * w / (d2 + .3);
}
// Everything that is laid out over the map follows layout.bounds: probe volume, light lists.
export function gridsOf(layout) {
  const b = layout.bounds, x0 = Math.floor(b.x0) - 1, z0 = Math.floor(b.z0) - 3, nx = Math.ceil(b.x1) + 1 - x0 + 1, nz = Math.ceil(b.z1) + 1 - z0 + 1;
  const gx = 2 * Math.floor((b.x0 - 4) / 2), gz = 2 * Math.floor((b.z0 - 6) / 2);
  return { GI: { o: [x0, .5, z0], s: [1, 1.4, 1], n: [nx, layout.probesUp || 8, Math.min(nz, layout.id > 9 ? 512 : 256)] }, GRID: { o: [gx, gz], cell: 2, w: Math.ceil((b.x1 + 4 - gx) / 2), h: Math.ceil((b.z1 + 4 - gz) / 2), k: layout.lampRows || 2 }, cabs: Object.values(layout.rides || {}).flatMap(r => [[r.x, r.z], [r.x + (r.dx || 0), r.z + (r.dz || 0)]]), lift: layout.lift };
}
// Places at very different heights share one flat probe volume: lift = [[x0, x1, z0, z1, height at z0, height at z1], …], the first that fits; the volume starts there
export const liftAt = (L, x, z) => { for (const q of L.lift || []) if (x >= q[0] && x < q[1] && z >= q[2] && z < q[3]) return q[4] + (q[5] - q[4]) * (z - q[2]) / (q[3] - q[2]); return 0; };
const f1 = v => Number.isInteger(v) ? v + '.' : String(v); export const liftGLSL = lift => lift ? `float swLift(vec3 p){ ${lift.map(q => `if (p.x >= ${f1(q[0])} && p.x < ${f1(q[1])} && p.z >= ${f1(q[2])} && p.z < ${f1(q[3])}) return ${q[4] === q[5] ? f1(q[4]) : `mix(${f1(q[4])}, ${f1(q[5])}, (p.z - ${f1(q[2])}) / ${f1(+(q[3] - q[2]).toFixed(4))})`};`).join(' ')} return 0.; }\n` : '';
// direction towards the burning end of the city, and how wide it is (radians). Probes store how much of it they see.
export const KEY = { az: 0, el: .2, wide: .75, high: .2 };
export const keyDir = (K = KEY) => { const c = Math.cos(K.el); return [Math.sin(K.az) * c, Math.sin(K.el), -Math.cos(K.az) * c]; }; // azimuth from north (-Z), east positive
// Chapter 2 is a pale dawn in fog: its bright side is the sun, low in the east. dawnOf(layout) is null for the night of chapter 1
const DAWN = { key: { az: 1.78, el: .38, wide: .7, high: .25 }, bake: 1 };
export const dawnOf = L => L.id === 2 ? DAWN : null;
// chapter 4: probes store how much of the sun itself they see; the sun is drawn by day.js and not from the light table
export const DAY = { key: { az: 2.007, el: .44, wide: .05, high: .05 } };
export const dayOf = L => L.id === 4 ? DAY : null;
export const snowOf = L => L.id === 7; // chapter 7: snow.js on top of metro.js
export const gardenOf = L => L.id > 7; // from chapter 8 on: garden.js, snow and summer
export const stormOf = L => L.id === 5; // chapter 5: rain and lightning, see storm.js
export const keyOf = L => dayOf(L)?.key || dawnOf(L)?.key || KEY;
export const MOON = [.456, .743, -.489]; // towards the moon: north-east, high enough to reach half of the road
export const giFile = L => `textures/render_gi${L.id === 1 ? '' : L.id}.bin`;
// hashes the inputs only (no trig results), so node and every browser agree
export function lightHash(layout) { let h = 2166136261; const s = JSON.stringify([layout.boxes.map(b => [b.kind, b.x, b.y, b.z, b.hx, b.hy, b.hz, b.yaw, !!b.see]), layout.lights, layout.doors ? Object.values(layout.doors).map(d => [d.id, d.x, d.z]) : 0, T, gridsOf(layout), keyOf(layout), 8, ...(layout.id === 0 ? [T0] : layout.id === 7 ? [T3, T0, 'snow 1'] : layout.id === 8 ? [T3, T0, 'garden 1'] : layout.id === 9 ? [T3, T0, 'evolution 1'] : layout.id > 9 ? [T3, T0, 'room ' + layout.id] : metroOf(layout) ? [T3, 'metro 1'] : [])]); for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; }
