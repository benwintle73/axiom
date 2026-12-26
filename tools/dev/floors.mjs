// The places a floor of pegs can copy, sampled from the maps they come from, 0.5 m at a time. node tools/dev/floors.mjs [show NAME]  -> src/level/white/floors.js
import fs from 'fs'; globalThis.location = { search: '' }; globalThis.matchMedia = () => ({ matches: false });
const R = 26, N = 104, src = '/home/user/axiom-cold/src/level/', get = async p => (await import(src + p)).layout, inside = (x, z) => x * x + z * z < R * R, cl = (v, a, b) => Math.min(b, Math.max(a, v));
const skip = /edge|roof|lintel|lampp|picket/i, dist = (b, x, z) => { const c = Math.cos(b.yaw || 0), q = Math.sin(b.yaw || 0), dx = x - b.x, dz = z - b.z, lx = Math.abs(dx * c - dz * q) - b.hx, lz = Math.abs(dx * q + dz * c) - b.hz; return Math.max(lx, lz); };
// height of a map's boxes at a point, as a floor would copy it: whatever begins low, at most 4 m
const from = (L, o = {}) => { const at = L.land ? (x, z) => L.land.at(x, z) : () => 0, B = L.boxes.filter(b => !skip.test(b.kind + (b.part || '')) && !(o.not?.test(b.kind))); return (x, z) => { const g = o.g ?? at(x, z); let h = 0; for (const b of B) if (dist(b, x, z) < (Math.min(b.hx, b.hz) < .25 ? .25 : .02) && b.y - b.hy - g < 1.2) h = Math.max(h, b.y + b.hy - g); return cl(h, 0, 4); }; };
const made = list => (x, z) => { let h = 0; for (const [bx, bz, hx, hz, t, yaw = 0] of list) if (dist({ x: bx, z: bz, hx, hz, yaw }, x, z) < .01) h = Math.max(h, t); return h; };
const town = await get('layout.js'), road = await get('road/layout.js'), moor = await get('signal/layout.js'), garden = await get('garden/layout.js');
const A = from(town, { not: /bench9/ }), T = from(road, { g: 0, not: /gang/ }), H = from(moor), G = from(garden, { not: /hedge|trunk/ }), S = {}, C = [], ring = i => { const a = (i * 60 - 30) * Math.PI / 180; return [Math.sin(a) * 15.5, -Math.cos(a) * 15.5]; };
S.fountain = (x, z) => A(x, z - 122);
// a train is as long as the room; its trailers stand in one row, and then they do not
const CUT = [-14, -3, 8, 18], part = z => CUT.filter(c => z > c).length, train = (x, z, o) => { const p = part(z), dx = x - o[p]; return Math.abs(dx) > 2.2 ? 0 : T(dx, z - 14); };
S.train = (x, z) => train(x, z, [0, 0, 0, 0, 0]); S.apart = (x, z) => train(x, z, [-6, 5, -5.5, 6, -4]);
// six small ones: what they leave round them is flat, so that you walk between
const place = (i, f, r = 5.4) => (x, z) => { const [cx, cz] = ring(i), dx = x - cx, dz = z - cz; return dx * dx + dz * dz > r * r ? 0 : f(dx, dz); }; for (let i = 0; i < 6; i++) C.push(ring(i).map(v => +v.toFixed(2)));
const small = [
  (x, z) => T(x, z - 13), // the stock trailer
  made([[0, -3.4, 4, .25, 3.5], [-4.2, 0, .25, 3.6, 3.5], [4.2, 0, .25, 3.6, 3.5], [-2.6, -1.8, .75, 1.1, 1.5], [2.6, -1.8, .75, 1.1, 1.5], [-2.6, 1.6, .75, 1.1, .8], [2.6, 1.6, .75, 1.1, .8]]), // bunks behind a door
  made([[0, -1, .3, .3, 4], [-1.9, -1, .25, 1.9, 2.2], [1.9, -1, .25, 1.9, 2.2], [0, -2.9, 1.9, .25, 2.2], [-1.2, 1, .5, .25, 2.2], [3.4, 1.5, .5, .75, 1.1]]), // something held in a frame
  (x, z) => H(x, z - 38), // a kitchen on a moor
  (x, z) => G(x, z - 47), // a bandstand
  made([[0, -3.6, 4.4, .25, 2.4], [-3, -1, .5, .5, 1.1], [3.2, -.4, .6, .6, .8], [0, -2.2, 1.6, .25, .8], [-4.4, -1.4, .25, 2, 1.2], [4.4, -1.4, .25, 2, 1.2]]), // a wall in a ward, with names on it
];
S.shown = (x, z) => { let h = 0; small.forEach((f, i) => { h = Math.max(h, place(i, f)(x, z)); }); return h; };
// one kitchen: 5 m by 4, a counter under the window, a table, two chairs, a door in the south
S.kitchen = (x, z) => made([[-3, -9.5, .25, 3, 3.5], [3, -9.5, .25, 3, 3.5], [0, -12.6, 3.2, .25, 3.5], [-2, -6.5, 1.2, .25, 3.5], [2, -6.5, 1.2, .25, 3.5], [0, -12, 2.8, .4, .875], [-2.5, -10.6, .3, 1, .875], [1, -9.4, .75, .5, .75], [1, -8.5, .25, .25, .5], [2.2, -9.4, .25, .25, .5]])(x, z);
const code = f => { let s = '', n = 0, last = null; const put = () => { if (last === null) return; s += last.toString(36).padStart(1) + (n > 1 ? '*' + n + ',' : ','); }; for (let k = 0; k < N; k++) for (let i = 0; i < N; i++) { const x = (i + .5) / 2 - R, z = (k + .5) / 2 - R; if (!inside(x, z)) continue; const h = Math.round(f(x, z) * 8); if (h === last) n++; else { put(); last = h; n = 1; } } put(); return s; };
if (process.argv[2] === 'show') { const f = S[process.argv[3]]; for (let k = 0; k < N; k += 1) { let r = ''; for (let i = 0; i < N; i++) { const x = (i + .5) / 2 - R, z = (k + .5) / 2 - R; r += !inside(x, z) ? ' ' : (h => h < .1 ? '.' : Math.min(9, Math.max(1, Math.round(h * 2))))(f(x, z)); } console.log(r); } }
else { fs.writeFileSync('src/level/white/floors.js', '// written by tools/dev/floors.mjs: heights in eighths of a meter, base 36, value*count, row by row inside the circle\nexport const CENTERS = ' + JSON.stringify(C) + ';\nexport const FLOORS = {\n' + Object.keys(S).map(k => `  ${k}: '${code(S[k])}',`).join('\n') + '\n};\n'); console.log(fs.statSync('src/level/white/floors.js').size); }
