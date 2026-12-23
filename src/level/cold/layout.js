// PROLOGUE, THE COLD WEEK: St Columb's Hospital, January 2051, seen from 1.15 m. One flat walking plane (y 0).
// South (+z) to north (-z): Ward 6 -> the long corridor and its waiting hall -> the kitchens -> [goods lift, a pair of identical cabs] -> the plant room.
import { makeKit, coversOf } from '../kit.js';
const { boxes, box } = makeKit();
const solid = (kind, x, z, hx, hz, h, o = {}) => box(kind, x, z, hx, hz, h, { nocover: true, surface: 'concrete', ...o });
const wallX = (kind, z, x0, x1, h, gaps = [], dh = 2.3, t = .15, o = {}) => { let a = x0; for (const [p, q] of [...gaps, [x1, x1]]) { if (p > a) solid(kind, (a + p) / 2, z, (p - a) / 2, t, h, o); if (q > p && h > dh) solid(kind, (p + q) / 2, z, (q - p) / 2, t, h - dh, { y0: dh, part: 'lintel', ...o }); a = q; } };
const wallZ = (kind, x, z0, z1, h, gaps = [], dh = 2.3, t = .15, o = {}) => { let a = z0; for (const [p, q] of [...gaps, [z1, z1]]) { if (p > a) solid(kind, x, (a + p) / 2, t, (p - a) / 2, h, o); if (q > p && h > dh) solid(kind, x, (p + q) / 2, t, (q - p) / 2, h - dh, { y0: dh, part: 'lintel', ...o }); a = q; } };
const roof = (kind, x, z, hx, hz, y, o = {}) => solid(kind, x, z, hx, hz, .4, { y0: y, part: 'roof', ...o });
const low = (kind, x, z, hx, hz, h, yaw = 0, o = {}) => box(kind, x, z, hx, hz, h, { yaw, ...o });
const doors = {}, leaf = (id, x, z, hx = .9) => { doors[id] = { kind: 'door', id, x, z, y: 1.15, hx, hz: .06, hy: 1.15, yaw: 0, surface: 'metal' }; };
const cab = (id, x, z, open) => { // inside 3.2 x 3.6. open: 1 = door on the south side (+z), -1 = north
  for (const s of [1, -1]) { solid('cabWall', x + s * 1.75, z, .15, 2, 3, { surface: 'metal' }); solid('cabWall', x + s * 1.375, z + open * 1.9, .525, .1, 3, { part: 'jamb', surface: 'metal' }); }
  solid('cabWall', x, z + open * 1.9, .85, .1, .6, { y0: 2.4, part: 'lintel', surface: 'metal' }); solid('cabWall', x, z - open * 1.9, 1.9, .1, 3, { part: 'back', surface: 'metal' }); roof('cabRoof', x, z, 1.9, 2, 3);
  doors[id] = { kind: 'cabDoor', id, x, z: z + open * 1.9, y: 1.2, hx: .85, hz: .08, hy: 1.2, yaw: 0, surface: 'metal' };
};

// ---- A. Ward 6 z 2..22. Eleven beds, one nurse. Tall windows south: a city with no lights, and snow
wallX('wardWall', 22, -7, 7, 3.4); wallZ('wardWall', -7, 2, 22, 3.4); wallZ('wardWall', 7, 2, 22, 3.4); wallX('wardWall', 2, -7, 7, 3.4, [[-.9, .9]]); roof('wardRoof', 0, 12, 7.2, 10.2, 3.4); leaf('ward', 0, 2);
[19.6, 16.2, 12.8, 9.4, 6].forEach((z, i) => { low('bed', -5.7, z, 1.1, .5, .8, 0, { id: 'L' + i, nocover: true }); low('bed', 5.7, z, 1.1, .5, .8, 0, { id: 'R' + i, nocover: true }); });
low('chair', 4, 4.7, .3, .3, .5, .4, { nocover: true, id: 'kade' }); low('pump', 6.4, 4.7, .28, .28, 1.25, 0, { nocover: true, id: 'mum' }); low('desk', 0, 13, 1.5, .5, 1.05, 0, { id: 'nurse' }); low('cupboard', 0, 21.5, .9, .3, 2, 0, { nocover: true });

// ---- B. the long corridor z -36..2, 4.4 m wide, with two side rooms and a waiting hall to hide in
const cw = 2.2; wallZ('hallWall', -cw, -13, 2, 3, [[-8.6, -7]]); wallZ('hallWall', cw, -13, 2, 3, [[-4.6, -3]]); wallZ('hallWall', -cw, -36, -22, 3, [[-30.6, -29]]); wallZ('hallWall', cw, -36, -22, 3, [[-26.6, -25]]);
wallX('hallWall', -13, -7, 7, 3, [[-cw, cw]], 3); wallX('hallWall', -22, -7, 7, 3, [[-cw, cw]], 3); wallZ('hallWall', -7, -22, -13, 3); wallZ('hallWall', 7, -22, -13, 3); roof('hallRoof', 0, -17, 7.2, 19.2, 3);
for (const [s, z] of [[-1, -7.8], [1, -3.8], [-1, -29.8], [1, -25.8]]) { wallX('hallWall', z - 2.4, s < 0 ? -5.6 : cw, s < 0 ? -cw : 5.6, 3); wallX('hallWall', z + 2.4, s < 0 ? -5.6 : cw, s < 0 ? -cw : 5.6, 3); wallZ('hallWall', s * 5.6, z - 2.4, z + 2.4, 3); low('cupboard', s * 5.1, z + 1.4, .3, .7, 1.9, 0, { nocover: true }); }
for (const [x, z] of [[-4.6, -15.6], [-4.6, -19.4], [4.6, -15.6], [4.6, -19.4]]) low('seats', x, z, 1.5, .35, .8); low('tree', 6.2, -17.5, .4, .4, 2, 0, { nocover: true }); // a Christmas tree nobody has taken down

// ---- C. the kitchens z -58..-36: fridges turned into ovens. Three counters across, a gap in each, and steam in every gap until its plug is out
wallX('kitWall', -36, -8, 8, 3.2, [[-.9, .9]]); wallX('kitWall', -58, -8, 8, 3.2, [[-.85, .85]], 2.4); wallZ('kitWall', -8, -58, -36, 3.2); wallZ('kitWall', 8, -58, -36, 3.2); roof('kitRoof', 0, -47, 8.2, 11.2, 3.2); leaf('kit', 0, -36);
const gap = (id, z, x) => { low('counter', (-8 + x - .8) / 2, z, (x - .8 + 8) / 2, .4, 1.5, 0, { surface: 'metal', nocover: true }); low('counter', (8 + x + .8) / 2, z, (8 - x - .8) / 2, .4, 1.5, 0, { surface: 'metal', nocover: true }); doors[id] = { kind: 'steam', id, x, z, y: 1.2, hx: .8, hz: .25, hy: 1.2, yaw: 0, see: true, surface: 'metal' }; };
gap('steam1', -42, 5.6); gap('steam2', -47, -5.6); gap('steam3', -52, 5.6);
for (const [x, z] of [[-7.4, -37.8], [7.4, -44.4], [-7.4, -49.6], [7.4, -55.4], [-7.4, -55.4], [7.4, -38.4]]) low('fridge', x, z, .5, .8, 2, 0, { surface: 'metal', nocover: true });
low('trolley', 1.4, -39.4, .4, .7, 1, .2, { surface: 'metal' }); low('trolley', -1.8, -49.6, .4, .7, 1, -.3, { surface: 'metal' });
cab('liftTop', 0, -60, 1);

// ---- D. the plant room z -104..-80: boilers, tanks, and a generator nobody ever connected to anything
cab('liftLow', 0, -78, -1);
wallX('plantWall', -80, -9, 9, 4, [[-.85, .85]], 2.4); wallX('plantWall', -104, -9, 9, 4); wallZ('plantWall', -9, -104, -80, 4); wallZ('plantWall', 9, -104, -80, 4); roof('plantRoof', 0, -92, 9.2, 12.2, 4);
low('generator', 0, -92, 1.3, 2.2, 1.7, 0, { surface: 'metal', id: 'gen' }); for (const x of [-5.4, 5.4]) { box('boiler', x, -96, 1.2, 1.2, 3, { surface: 'metal' }); box('column', x, -87, .3, .3, 4, { surface: 'concrete' }); } low('tank', -7.6, -90, .8, 1.6, 1.8, 0, { surface: 'metal' }); low('crates', 7.6, -91, .8, 1, 1.2); low('crates', 3.4, -82, .8, .5, 1.1);

const ceil = (x, z) => z > 2 ? 3.4 : z > -36 ? 3 : z > -57.9 ? 3.2 : z > -80 ? 3 : 4;
export const layout = {
  name: "St Columb's Hospital, 2051", boxes, doors, covers: coversOf(boxes), ceil, body: { h: .7, speed: .78 },
  bounds: { x0: -9.2, x1: 9.2, z0: -104.2, z1: 22.2 }, start: { p: [3.4, 0, 6.6], yaw: -60 }, navSeeds: [[0, 8], [0, -20], [0, -40], [0, -84]],
  rides: { lift: { x: 0, z: -60, dz: -18, from: 'liftTop', to: 'liftLow', t: 9 } },
  zones: [{ id: 'ward', x0: -9, x1: 9, z0: 2, z1: 23, indoor: true }, { id: 'corridor', x0: -9, x1: 9, z0: -36, z1: 2, indoor: true }, { id: 'kitchen', x0: -9, x1: 9, z0: -69, z1: -36, indoor: true }, { id: 'plant', x0: -10, x1: 10, z0: -105, z1: -69, indoor: true }],
  groups: [{ zones: ['ward', 'corridor'], split: 2, door: { id: 'ward', x: .9, h: 2.3 } }, { zones: ['kitchen'], split: -1e4 }, { zones: ['plant'], split: -1e4 }], env: { ward: [.2, 1.8, 9.4], corridor: [.2, 1.8, -17.4], kitchen: [.2, 1.8, -44.4], plant: [.2, 2, -84.4] },
  regions: [{ id: 'ward', x0: -9, x1: 9, z0: 2, z1: 23 }, { id: 'corridor', x0: -9, x1: 9, z0: -36, z1: 2 }, { id: 'kitchen', x0: -9, x1: 9, z0: -69, z1: -36 }, { id: 'plant', x0: -10, x1: 10, z0: -105, z1: -69 }],
  menuCam: [1.6, 1.3, 17, 6],
  lights: [
    ...[18, 11, 5].map((z, i) => ({ id: 'wd' + i, zone: 'ward', pw: 'ward', type: 'wall', p: [0, 3.2, z], t: [0, 0, z], color: '#fff0dc' })), { id: 'tv', zone: 'ward', pw: 'ward', type: 'screen', p: [0, 2.3, 2.4], t: [0, 1, 6], color: '#9cc4ff' }, { id: 'snow', zone: 'ward', type: 'wall', p: [0, 2.6, 21], t: [0, 0, 15], color: '#7f9cc8', I: 14 }, { id: 'pumpLed', zone: 'ward', type: 'wall', p: [6.2, 1.5, 4.8], t: [5, .5, 6], color: '#8dffb0', I: 5 },
    ...[-3, -10, -17.5, -25, -32].map((z, i) => ({ id: 'co' + i, zone: 'corridor', pw: 'corridor', type: 'wall', p: [0, 2.9, z], t: [0, 0, z], color: '#eef2ff' })), ...[-1, -20.6, -35].map((z, i) => ({ id: 'ex' + i, zone: 'corridor', type: 'wall', p: [0, 2.7, z], t: [0, 0, z - 1], color: '#62ff9e', I: 7 })),
    ...[-39.5, -46, -54].map((z, i) => ({ id: 'ki' + i, zone: 'kitchen', type: 'wall', p: [i % 2 ? 5 : -5, 2.6, z], t: [i % 2 ? 5 : -5, 0, z], color: '#ff7a3c', I: 16 })), ...[-83, -92, -101].map((z, i) => ({ id: 'pl' + i, zone: 'plant', pw: 'plant', type: 'wall', p: [0, 3.8, z], t: [0, 0, z], color: '#ffdcae' })), { id: 'plRed', zone: 'plant', type: 'wall', p: [0, 3.4, -103], t: [0, 0, -100], color: '#ff5a40', I: 12 },
  ],
  objectives: { torch: { p: [0, 0, 11.9], r: 1.4 }, bed: { p: [4.2, 0, 7], r: 1.5 }, door: { p: [0, 0, 2.8], r: 1.4 }, kitchen: { p: [0, 0, -35], r: 1.4 }, lift: { p: [0, 0, -60], r: 1.3 }, crank: { p: [0, 0, -89], r: 1.5 }, panel: { p: [0, 0, 11.9], r: 1.5 } },
  plugs: [{ id: 'steam1', p: [-6.5, 0, -37.8] }, { id: 'steam2', p: [6.5, 0, -44.4] }, { id: 'steam3', p: [-6.5, 0, -49.6] }], fuel: [{ id: 'fuel', p: [-6.4, 0, -90], text: 'Hold E to open the fuel' }, { id: 'prime', p: [6.3, 0, -99], text: 'Hold E to prime it' }],
  // self-driving hospital trolleys: a closed path each, [x, z] corners
  porters: { corridor: [{ path: [[-1, -9], [-1, -20], [1, -20], [1, -5.5], [-1, -5.5]] }, { path: [[-1, -26], [-1, -33], [1, -33], [1, -23], [-1, -23]] }], plant: [{ path: [[3, -90], [3, -101], [-3, -101], [-3, -84], [3, -84]] }] },
  rushPorters: [[-7.6, -102], [7.6, -102], [0, -102.6]], squads: {},
};
