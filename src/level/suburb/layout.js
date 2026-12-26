// CHAPTER 2, THE FALLEN: Alder Reach, a drowned suburb, March 2066, first light, thick fog. One flat walking plane (y 0) under 25 cm of still water (outside only).
// South (+z) to north (-z): road tunnel -> the suburb (open, any order) -> the school hall -> [stairwell, a pair of identical cabs] -> the school roof (same plane, drawn 8 m up).
import { makeKit, coversOf } from '../kit.js';
const { boxes, box } = makeKit();
const solid = (kind, x, z, hx, hz, h, o = {}) => box(kind, x, z, hx, hz, h, { nocover: true, surface: 'concrete', ...o });
// a wall along x (at z) or z (at x) with door gaps [[from, to], ...]; lintels fill the space over a door
const wallX = (kind, z, x0, x1, h, gaps = [], dh = 2.3, t = .12, o = {}) => { let a = x0; for (const [p, q] of [...gaps, [x1, x1]]) { if (p > a) solid(kind, (a + p) / 2, z, (p - a) / 2, t, h, o); if (q > p && h > dh) solid(kind, (p + q) / 2, z, (q - p) / 2, t, h - dh, { y0: dh, part: 'lintel', ...o }); a = q; } };
const wallZ = (kind, x, z0, z1, h, gaps = [], dh = 2.3, t = .12, o = {}) => { let a = z0; for (const [p, q] of [...gaps, [z1, z1]]) { if (p > a) solid(kind, x, (a + p) / 2, t, (p - a) / 2, h, o); if (q > p && h > dh) solid(kind, x, (p + q) / 2, t, (q - p) / 2, h - dh, { y0: dh, part: 'lintel', ...o }); a = q; } };
const roof = (kind, x, z, hx, hz, y, h = .25, o = {}) => solid(kind, x, z, hx, hz, h, { y0: y, part: 'roof', ...o });
const doors = {}, cab = (id, x, z, open) => { // inside 3.2 x 3.6. open: 1 = door on the south side (+z), -1 = north
  for (const s of [1, -1]) { solid('cabWall', x + s * 1.75, z, .15, 2, 3, { surface: 'metal' }); solid('cabWall', x + s * 1.375, z + open * 1.9, .525, .1, 3, { part: 'jamb', surface: 'metal' }); }
  solid('cabWall', x, z + open * 1.9, .85, .1, .6, { y0: 2.4, part: 'lintel', surface: 'metal' }); solid('cabWall', x, z - open * 1.9, 1.9, .1, 3, { part: 'back', surface: 'metal' }); roof('cabRoof', x, z, 1.9, 2, 3);
  doors[id] = { kind: 'cabDoor', id, x, z: z + open * 1.9, y: 1.2, hx: .85, hz: .08, hy: 1.2, yaw: 0, surface: 'metal' };
};
const car = (x, z, yaw = 0, o = {}) => box('car', x, z, .95, 2.25, 1.35, { yaw, ...o }), tree = (x, z, id) => solid('tree', x, z, .28, .28, 6, { surface: 'wood', id });
const fenceX = (z, a, b) => box('fence', (a + b) / 2, z, (b - a) / 2, .07, 1.8, { surface: 'wood', axis: 'x' }), fenceZ = (x, a, b) => box('fence', x, (a + b) / 2, .07, (b - a) / 2, 1.8, { surface: 'wood', axis: 'z' });
const hedge = (x, z, hx, hz, h = 1.25) => box('hedge', x, z, hx, hz, h, { surface: 'wood' }), shed = (x, z, yaw = 0) => box('shed', x, z, 1.5, 1.2, 2.3, { yaw, surface: 'wood' }), bin = (x, z) => box('bins', x, z, .8, .4, 1.15), low = (kind, x, z, hx, hz, h, yaw = 0, o = {}) => box(kind, x, z, hx, hz, h, { yaw, surface: 'wood', ...o });
const house = (id, x, z, face, hx = 5.5, hz = 4.5) => box('house', x, z, hx, hz, 6.6, { id, face, surface: 'concrete' }); // closed house; face = side of the front door: n s e w
// a house you can walk into: shell 3 m high, the upper floor lies on it as one block
const HOMES = {}, home = (id, x, z, hx, hz, gaps) => {
  const w = { surface: 'concrete', home: id }; wallX('homeWall', z - hz, x - hx, x + hx, 3, gaps.n, 2.3, .12, w); wallX('homeWall', z + hz, x - hx, x + hx, 3, gaps.s, 2.3, .12, w); wallZ('homeWall', x - hx, z - hz, z + hz, 3, gaps.w, 2.3, .12, w); wallZ('homeWall', x + hx, z - hz, z + hz, 3, gaps.e, 2.3, .12, w);
  roof('homeUpper', x, z, hx, hz, 3, 3.6, { id, home: id }); HOMES[id] = { id, x, z, hx, hz };
};

// ---- A. road tunnel z 60..86, 9 m wide, 5 m high. A dead queue of cars; daylight and fog at the north end.
wallX('tunnelWall', 86, -4.8, 4.8, 5, [], 3, .3); wallZ('tunnelWall', -4.8, 60, 86, 5, [], 3, .3); wallZ('tunnelWall', 4.8, 60, 86, 5, [], 3, .3); roof('tunnelRoof', 0, 73, 5.1, 13.3, 5);
car(-2.6, 78, .06); car(2.4, 71.6, -.1); car(-2.4, 65.4, .3); low('camp', 3.3, 83.6, .8, .5, .5); low('barrow', 3.6, 77.4, .5, .9, .8);

// ---- B. Alder Reach z -44..60, x -44..44. Alder Lane runs north to the school; Mill Road crosses it at z 8.
for (const s of [1, -1]) { solid('bank', s * 24.7, 60.6, 19.7, .8, 7); solid('edge', s * 44.8, 8, .6, 53, 5); solid('edge', s * 33.4, -44.6, 11, .6, 5); }
for (const [id, x, z, f] of [['a1', -14.5, 50, 'e'], ['a2', -14.5, 36, 'e'], ['a3', -14.5, 22, 'e'], ['b1', 14.5, 50, 'w'], ['b2', 14.5, 36, 'w'], ['b3', 14.5, 22, 'w'], ['c1', -14.5, -6, 'e'], ['c2', -14.5, -21, 'e'], ['d1', 14.5, -6, 'w'], ['d2', 14.5, -21, 'w'], ['e1', -36, 47, 'e'], ['f1', 36, 22.4, 'n'], ['g1', -36, -7, 's'], ['h1', 36, -6, 's'], ['g2', -35.5, -34, 'e']]) house(id, x, z, f);
// the blue house: Teo and Lena Marrin. Front door to Mill Road (north), kitchen door to the garden (south)
home('marrin', -34, 24, 6, 5, { n: [[-35.2, -34]], s: [[-31, -29.8]], w: [], e: [] }); wallZ('homeInner', -32.4, 19, 29, 3, [[22.6, 23.8]], 2.3, .08); low('sofa', -36.6, 26.6, 1.2, .5, .85); low('table', -30.4, 21.6, .8, .5, .8); low('bed', -38.6, 21.4, .7, 1.1, .7); low('counter', -29, 25, .4, 1.7, .95);
// the Haddads: Rana and Idris. Front door west to the back lane, glass garden room to the north
home('haddad', 34, 43, 6, 5, { n: [[36, 37.2]], s: [], w: [[43.2, 44.8]], e: [] }); wallX('homeInner', 41.6, 28, 40, 3, [[32.6, 33.8]], 2.3, .08); low('sofa', 31.2, 46.4, 1.2, .5, .85); low('table', 36.6, 44.6, .9, .6, .8); low('piano', 39, 46, .4, .9, 1.2); low('campMattress', 38.95, 40.55, .85, .92, .15); low('shelf', 30, 39.4, 1.3, .3, 1.9);
for (const [x, z] of [[33.4, 35.6], [38.8, 35.6]]) solid('glassPost', x, z, .12, .12, 2.6, { surface: 'metal' }); low('plants', 34.6, 33.4, 1.5, .5, .9); low('plants', 38.4, 32.4, 1.5, .5, .9);
// the nurse: Ilse Brandt and Mr. Oyelaran. Both doors are shut by the house itself
home('brandt', 34, -25, 6, 5, { n: [], s: [[33.2, 34.8]], w: [], e: [] }); wallZ('homeInner', 36.4, -30, -20, 3, [[-26.4, -25.2]], 2.3, .08); low('bed', 38.8, -28.2, .7, 1.1, .7); low('table', 30.6, -27.6, .9, .6, .8); low('counter', 30.6, -21, 1.6, .35, .95); low('sofa', 29.2, -24.6, .5, 1.1, .85);
doors.brandt = { kind: 'homeDoor', id: 'brandt', x: 34, z: -20, y: 1.15, hx: .8, hz: .1, hy: 1.15, yaw: 0, surface: 'metal' };
solid('cabinet', 27, -17.6, .45, .3, 1.5, { surface: 'metal' });
// gardens: fences and hedges with ways through, so a pack can come from anywhere and so can you
for (const s of [1, -1]) {
  fenceX(43, ...(s > 0 ? [9.4, 19] : [-19, -9.4])); fenceX(29, ...(s > 0 ? [9.4, 19] : [-19, -9.4])); fenceX(-13.5, ...(s > 0 ? [9.4, 19] : [-19, -9.4]));
  fenceZ(s * 22.6, 38.6, 47.6); fenceZ(s * 22.6, 18, 25.4); fenceZ(s * 22.6, 30.4, 35); fenceZ(s * 22.6, -11.6, -2); fenceZ(s * 22.6, -28.6, -17); fenceX(-29.6, ...(s > 0 ? [12, 22.6] : [-22.6, -12]));
  for (const z of [55, 42.8, 29, -14, -28]) hedge(s * 8, z, .45, 2.2); hedge(s * 26, 15.6, 2.6, .45); hedge(s * 26, .6, 2.6, .45);
}
fenceX(35.4, -42, -33); fenceX(35.4, -30.4, -26.4); fenceZ(-26.4, 19.6, 28); fenceX(31.4, 26.6, 31); fenceX(30.4, 40, 44); fenceZ(26.6, 34.6, 40.4); fenceX(-15.4, 29.4, 32); fenceX(-15.4, 36, 44); fenceX(-16, -44, -34); fenceX(-16, -31, -26.8); fenceX(-26, -44, -30);
for (const [x, z, y] of [[-3.4, 52, .12], [3.2, 42.6, -.2], [-3, 31, .5], [2.6, 21, .1], [-9.4, 10.6, 1.5], [11.6, 5.2, 1.72], [-24.6, 6, 1.4], [27.4, 11, 1.66], [3.4, -9.6, .15], [-3.2, -22, -.25], [-40, 14, .4], [39.4, 5.4, 1.2]]) car(x, z, y);
low('van', -1.4, 12.4, 1.1, 2.9, 2.4, 1.15, { surface: 'metal' }); low('rowboat', 6.2, 34.6, .8, 2, 1, .4); low('rowboat', -24.8, 40, .8, 2, 1, 1.2); low('rowboat', 25.6, -34, .8, 2, 1, -.5); low('skip', -6.4, -33, 1.1, 2, 1.4, 1.4, { surface: 'metal' });
for (const [x, z, y] of [[-20.4, 53.4, 0], [20.6, 27, 0], [-41.4, 31.8, 1.57], [41.6, 28, 0], [-20.6, -26, 0], [20.6, -9.6, 1.57], [42, -14, 1.57], [-42, -20, 1.57]]) shed(x, z, y);
low('trampoline', -28.4, 32, 1.7, 1.7, .95); low('swing', 28.6, 24.4, 1.5, .3, 2.2); low('slide', -31, -30, .5, 1.9, 1.9, .4); low('climb', -37.4, -21.4, 1.4, 1.4, 2.2); low('shelter', 7, 13.6, 1.6, .7, 2.5, 0, { surface: 'metal' }); low('table', -21, 33, .9, .5, .8, .3); low('table', 26.6, -10, .9, .5, .8, .2); low('bench', -9.6, -36.4, 1, .35, .9); low('bench', 9.6, -36.4, 1, .35, .9);
for (const [x, z] of [[-8.8, 45.6], [8.8, 31.6], [-8.8, 17.4], [8.8, -1.4], [-8.8, -16.8], [8.8, -25]]) bin(x, z);
for (const [x, z] of [[-6.2, 48], [6.2, 47], [-6.2, 26.6], [6.2, 25], [-6.2, -4], [6.2, -4.6], [-6.2, -26], [6.2, -18], [-24.6, 52], [24.8, 54], [-29, 40.6], [42, 36], [-41, 38.6], [27.6, 18.4], [-24.4, -12], [24.8, -24.6], [-28, -20.6], [41, -38], [-16, -37], [17, -38], [30, -38.4]]) tree(x, z);
for (const [x, z] of [[-12.4, -40.8], [12.4, -40.8], [-3.8, -39.6], [4.2, -39.2]]) box('sandbags', x, z, 1.5, .45, 1.1, { surface: 'concrete' });

// ---- C. the school z -44..-60. The front hall is dry: cots, lanterns, the people you bring.
solid('schoolWing', -18.2, -52, 4.2, 8, 7.4); solid('schoolWing', 18.2, -52, 4.2, 8, 7.4); wallX('schoolWall', -44, -14, 14, 3.6, [[-2, 2]], 2.8, .2); wallX('schoolWall', -60, -14, 14, 3.6, [[-1.9, 1.9]], 3, .2); wallZ('schoolWall', -14, -60, -44, 3.6, [], 3, .2); wallZ('schoolWall', 14, -60, -44, 3.6, [], 3, .2); roof('schoolUpper', 0, -52, 14, 8.2, 3.6, 3.8);
for (const [x, z] of [[-9.6, -48], [-9.6, -52], [-9.6, -56], [9.6, -52], [9.6, -56]]) low('cot', x, z, 1, .45, .5); for (const [x, z] of [[-5, -50], [5, -50], [-5, -56], [5, -56]]) solid('schoolPillar', x, z, .3, .3, 3.6); low('desk', 8.4, -47, 1.6, .5, 1.05);
cab('stairLow', 0, -62.2, 1);

// ---- D. the school roof z -70..-104, x -20..20. South: the taller gym. Other sides: a low parapet and eight metres of fog.
cab('stairTop', 0, -68.2, -1); wallX('roofWall', -70, -20, 20, 5, [[-1.9, 1.9]], 3, .3);
for (const s of [1, -1]) solid('void', s * 20.9, -87, .5, 17.5, 5, { see: true }); solid('void', 0, -104.9, 21, .5, 5, { see: true });
box('parapet', -20, -87, .25, 17, 1.1, { surface: 'concrete' }); box('parapet', 0, -104, 20, .25, 1.1, { surface: 'concrete' }); box('parapet', 20, -76.7, .25, 6.7, 1.1, { surface: 'concrete' }); box('parapet', 20, -95.3, .25, 8.7, 1.1, { surface: 'concrete' });
box('airUnit', -9, -78, 1.6, 1.1, 1.5); box('airUnit', 8.4, -80, 1.1, 1.6, 1.5, { id: 'air2' }); box('skylight', -2.6, -87, 2.4, 1.4, 1.05, { surface: 'glass' }); box('skylight', 7, -92, 2.4, 1.4, 1.05, { surface: 'glass', id: 'sky2' }); box('tank', -14, -97, 1.8, 1.8, 3.4); low('beds', -13.6, -85.6, 1, 2.6, .95); low('beds', -9.6, -91.6, 2.4, .8, .95); low('beds', 14, -88.6, .8, 2.2, .95); low('solar', 1.6, -98, 2.6, .8, 1.3, .1, { surface: 'metal' }); low('solar', 13.4, -99, 2.2, .8, 1.3, -.1, { surface: 'metal' }); low('coop', 14.6, -75, 1.3, .9, 1.4); box('sandbags', 14.6, -83.2, .45, 1.5, 1.1, { surface: 'concrete' }); box('sandbags', .6, -80.6, 1.5, .45, 1.1, { surface: 'concrete' });

const day = '#dfe9f2';
export const layout = {
  id: 2, folk: G => import('../../people/folk.js').then(m => m.createFolk(G)), key: 'fallen', chapter: 2, name: 'The Fallen', place: 'Alder Reach', boxes, covers: coversOf(boxes), doors, homes: HOMES, water: .25,
  bounds: { x0: -44, x1: 44, z0: -105, z1: 86 }, start: { p: [1.4, 0, 83.4], yaw: 10 }, navSeeds: [[0, 40], [0, -52], [0, -75], [-37, 24], [-30.6, 24], [34, 44], [31, -25]],
  rides: { stair: { from: 'stairLow', to: 'stairTop', x: 0, z: -62.2, dz: -6, t: 5 } },
  zones: [{ id: 'tunnel', x0: -5, x1: 5, z0: 60, z1: 87, indoor: true }, { id: 'suburb', x0: -45, x1: 45, z0: -65.2, z1: 60 }, { id: 'roof', x0: -22, x1: 22, z0: -106, z1: -65.2 }],
  // places under cover inside an open zone (x0, x1, z0, z1): AXIOM counts them as indoors, the floor there is dry
  dry: [...Object.values(HOMES).map(h => ({ id: h.id, x0: h.x - h.hx, x1: h.x + h.hx, z0: h.z - h.hz, z1: h.z + h.hz })), { id: 'school', x0: -14, x1: 14, z0: -65, z1: -44 }],
  groups: [{ zones: ['tunnel', 'suburb'], split: 60, door: { x: 4.8, h: 5 } }, { zones: ['roof'], split: -1e4 }], env: { tunnel: [.13, 1.91, 73.5], suburb: [.23, 2.6, 8.4], roof: [.23, 2.4, -88.4] },
  menuCam: [-1.2, 2, 57.5, 8],
  // sun: a pale disc low in the east, through fog. The render module owns this list
  lights: [
    { id: 'sbSun', zone: 'suburb', type: 'moon', p: [181, 76, 44], t: [0, 0, 6], color: '#ffdcac', I: 128000, o: 24, i: 23, r: 900, key: true }, { id: 'rfSun', zone: 'roof', type: 'moon', p: [181, 76, -49], t: [0, 0, -87], color: '#ffdcac', I: 128000, o: 15, i: 14, r: 900, key: true },
    { id: 'tnCamp', zone: 'tunnel', type: 'work', p: [3.4, 1.6, 82.6], t: [1.4, 0, 80], color: '#ffb066', I: 40, key: true }, { id: 'tnTube', zone: 'tunnel', type: 'strip', p: [0, 4.8, 74], t: [0, 0, 74], color: '#cfe6ff', I: 60, r: 18, flicker: 'fail' },
    { id: 'lmMarrin', zone: 'suburb', type: 'work', p: [-36.4, 2.2, 21.4], t: [-35, .6, 24], color: '#ffb066', I: 60, key: true }, { id: 'lmHaddad', zone: 'suburb', type: 'work', p: [32, 2.2, 45.6], t: [34, .6, 44], color: '#ffb066', I: 60, key: true }, { id: 'lmBrandt', zone: 'suburb', type: 'work', p: [32, 2.2, -26], t: [34, .6, -24], color: '#ffb066', I: 60, key: true },
    { id: 'lmHaddadGarden', zone: 'suburb', type: 'work', p: [36.2, 2.4, 35.5], t: [35.8, .4, 34.6], color: '#ffb066', I: 60, o: 62, key: true },
    // the lamp in the window of each home, as it falls outside on fog and water. dawn.js draws the glow that is seen from across the map
    { id: 'wnMarrin', zone: 'suburb', type: 'glow', p: [-37.6, 1.6, 18.7], t: [-37.4, 1.1, 15], color: '#ffa552', I: 22, r: 13, vol: 1.6, key: true }, { id: 'wnHaddad', zone: 'suburb', type: 'glow', p: [27.7, 1.6, 46.3], t: [24, 1.1, 46], color: '#ffa552', I: 22, r: 13, vol: 1.6, key: true }, { id: 'wnBrandt', zone: 'suburb', type: 'glow', p: [30.6, 1.6, -19.7], t: [30.6, 1.1, -16], color: '#ffa552', I: 16, r: 13, vol: 1.6, key: true },
    { id: 'scA', zone: 'suburb', type: 'work', p: [-6, 3.2, -48], t: [-6.8, 0, -49.6], color: '#ffb877', I: 95, o: 52, key: true }, { id: 'scB', zone: 'suburb', type: 'work', p: [6, 3.2, -54], t: [6.8, 0, -53], color: '#ffb877', I: 95, o: 52, key: true }, { id: 'scDoor', zone: 'suburb', type: 'glow', p: [0, 3.2, -43.5], t: [0, 0, -40], color: '#ffc27a', I: 40, r: 16 },
    // morning from the windows: a wide cool light just inside the glass. The bake carries it on through the room
    { id: 'dyHallW', zone: 'suburb', type: 'glow', p: [-7.9, 2.7, -44.5], t: [-7, .6, -50], color: '#d3e6ea', I: 26, o: 84, i: 30, r: 15, sh: 1, vol: .5 }, { id: 'dyHallE', zone: 'suburb', type: 'glow', p: [7.9, 2.7, -44.5], t: [7, .6, -50], color: '#e6e6da', I: 26, o: 84, i: 30, r: 15, sh: 1, vol: .5 },
    { id: 'dyMarrin', zone: 'suburb', type: 'glow', p: [-36.6, 1.9, 28.6], t: [-36, .7, 25], color: '#cfe4ea', I: 9, o: 84, i: 30, r: 8, vol: .4 }, { id: 'dyHaddad', zone: 'suburb', type: 'glow', p: [34.5, 1.9, 47.6], t: [35, .7, 44], color: '#cfe4ea', I: 9, o: 84, i: 30, r: 8, vol: .4 }, { id: 'dyBrandt', zone: 'suburb', type: 'glow', p: [34, 2, -20.5], t: [34, .6, -24], color: '#cfe4ea', I: 8, o: 84, i: 30, r: 8, vol: .4 },
    { id: 'cabLow', zone: 'suburb', type: 'strip', p: [0, 2.92, -62.2], t: [0, 0, -62.2], color: '#e8f4ff', len: 1.2 }, { id: 'cabTop', zone: 'roof', type: 'strip', p: [0, 2.92, -68.2], t: [0, 0, -68.2], color: '#e8f4ff', len: 1.2 },
    { id: 'rfLamp', zone: 'roof', type: 'work', p: [17.4, 3, -85.5], t: [18, 0, -85.5], color: '#ffb066', I: 60, key: true },
  ],
  objectives: { pip: { p: [0, 0, 50], r: 7 }, school: { p: [0, 0, -46.4], r: 2.4 }, cabinet: { p: [27, 0, -16.6], r: 1.5 }, jetty: { p: [18.6, 0, -85.3], r: 2 }, stair: { p: [0, 0, -62.2], r: 1.3 } },
  // the three homes. door: where the marker sits; wait: where they are; watch: where the player has to stand to have found them
  households: {
    marrin: { name: 'The blue house', door: [-34.6, 0, 18], people: ['teo', 'lena'], at: [[-37.6, 23.4, 200], [-36.2, 24.4, 150]], taken: 'lena', off: [-41, 0, 33.4] },
    haddad: { name: 'The greenhouse', door: [27.2, 0, 44], people: ['rana', 'idris'], at: [[34.8, 46.2, 90], [33.4, 47, 90]], taken: 'idris', off: [43, 0, 33] },
    brandt: { name: 'The nurse', door: [34, 0, -18.6], people: ['ilse', 'oyelaran'], at: [[33, -26.4, 180], [32.2, -28.4, 180]], taken: 'oyelaran', off: [42.6, 0, -33] },
  },
  // a suburb that goes on without you (level/alive.js), as much as fog lets through: gusts in the petals and the washing, a war that is only a glow, a searchlight feeling its way down the lane, rats that take to the water. No birds: see audio/suburb.js
  beam: .16, busy: true, alive: { wind: [.3, -.95], haze: .16, swim: .25, rattle: [[-30.4, 1, 35.4], [28.6, 2, 24.4], [-9, 3, 38.6], [27.7, 2.6, 45.6], [22.6, 2.7, -11.2]],
    guns: { suburb: [{ a: [-74, 14, -96], b: [58, 18, -112] }, { a: [96, 16, 10], b: [82, 14, -64] }], roof: [{ a: [-84, 6, -176], b: [66, 10, -186] }] }, drone: { suburb: { x: 10, y: 21, z0: -34, z1: 46, fog: 40 }, roof: { x: 13, y: 26, z0: -101, z1: -76, fog: 44 } },
    rats: [{ at: [3.2, 42.6], y: 1.42, r: .5, n: 3, hole: [9.6, 45.4] }, { at: [-21, 33], y: .8, r: .5, n: 3, hole: [-22.2, 37.6] }, { at: [3.4, -9.6], y: 1.42, r: .5, n: 3, hole: [9.4, -12.6] }, { at: [26.6, -10], y: .9, r: .5, n: 2, hole: [23, -14.6] }, { at: [-24.6, 6], y: 1.42, r: .5, n: 2, hole: [-20, 1.4] }],
    flee: [{ path: [[1, -28], [-1.4, -14], [-7.6, -3]], n: 11, w: 1.8 }, { path: [[-25, 31], [-25.4, 15], [-22, -3]], n: 9, w: 1.2 }, { path: [[25, 15], [25.6, 28], [26, 41]], n: 9, w: 1.2 }] },
  // [x, z, yawDeg, path?, kind?, how?, jobs?]. how: 'climb' over the parapet, 'drop' from a carrier
  squads: {
    first: { guard: [[2.4, 28, 180]] },
    m1: { guard: [[-30.6, 17.2, 180, , , , [{ do: 'look', at: [-30.6, 17.2], yaw: 180, d: 1.7, w: 3, h: 2, y: 1.6, t: 10 }, { do: 'scan', at: [-25.4, 8.2], yaw: 0, d: 1.25, w: 4.4, t: 11 }]], [-37.4, 17.2, 180, , , , [{ do: 'look', at: [-37.4, 17.2], yaw: 180, d: 1.7, w: 3, h: 2, y: 1.6, t: 12 }, { do: 'scan', at: [-37.9, 13.7], yaw: 100, d: 1.1, w: 4, t: 11 }]]] }, m2: { alert: [[-42, 34, 180, , 'hunter'], [-24.6, 34, 0, , 'hunter'], [-28, 40, 0, , 'hunter']] }, m3: { alert: [[-24.6, -3, 180], [-20, 4, 180], [-24, 14, 180, , 'scout']] },
    h1: { patrol: [[30, 35.6, 180, [[30, 35.6], [27, 50]], 'hunter'], [38, 34, 180, [[38, 34], [41.6, 40]], 'hunter'], [25, 52, 180, [[25, 52], [26, 36]], 'hunter']] }, h2: { alert: [[24.6, 20, 180], [28, 14, 180], [24, 30, 180, , 'scout']] }, h3: { alert: [[5, 6, 90, , 'hunter'], [-4, 2, 90, , 'hunter'], [12, -1, 90]] },
    b1: { guard: [[37.4, -18.2, 0, , , , [{ do: 'look', at: [37.4, -18.2], yaw: 0, d: 1.7, w: 3, h: 2, y: 1.6, t: 11 }, { do: 'look', at: [31, -18.2], yaw: 0, d: 1.7, w: 3, h: 2, y: 1.6, t: 11 }]], [39, -13, 180, , 'scout']] }, b2: { alert: [[25, -31, 0, , 'hunter'], [41.6, -33, 0, , 'hunter'], [24.6, -4, 180]] }, b3: { alert: [[26, 3, 180], [32, 4, 180], [20, -34, 90, , 'hunter']] },
    s1: { alert: [[-5, -30, 180], [6, -29, 180], [0, -24, 180, , 'scout']] }, lane: { patrol: [[-2, 6, 180, [[-2, 6], [4, 30]]], [6, 0, 180, [[6, 0], [-4, -26]]], [0, 17, 180, [[0, 17], [0, -20]], 'scout']] },
    r1b: { alert: [[-18.6, -84, 90, , 'hunter', 'climb'], [-7, -98, 0, , , 'drop'], [12, -99, 0, , , 'drop']] }, r3b: { alert: [[-15, -82, 90, , , 'drop'], [9, -96, 0, , , 'drop'], [2, -100, 0, , , 'drop'], [16, -101, 0, , 'scout']] },
    r1: { alert: [[-18.6, -80, 90, , 'hunter', 'climb'], [-18.6, -92, 90, , 'hunter', 'climb'], [4, -102.6, 0, , 'hunter', 'climb']] }, r2: { alert: [[-6, -100, 0, , , 'drop'], [8, -101, 0, , , 'drop'], [-16, -88, 0, , 'scout']] }, r3: { alert: [[-17, -90, 90, , , 'drop'], [-4, -96, 0, , , 'drop'], [10, -102.6, 0, , 'hunter', 'climb'], [-18.6, -76, 90, , 'hunter', 'climb']] },
    r4: { alert: [[-10, -100, 0, , , 'drop'], [4, -94, 0, , , 'drop'], [16, -101, 0, , , 'drop'], [0, -101, 0, , 'scout']] }, r5: { alert: [[-18.6, -84, 90, , 'hunter', 'climb'], [-10, -102.6, 0, , 'hunter', 'climb'], [12, -102.6, 0, , 'hunter', 'climb'], [-16, -100, 45, , , 'drop']] },
  },
};
