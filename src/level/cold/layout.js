// PROLOGUE, THE COLD WEEK: St Columb's Hospital, January 2027, seen from 1.15 m. One flat walking plane (y 0).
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
const SOUTH = [[-6, -4.4], [-3.4, -1.8], [1.8, 3.4], [4.4, 6]], WEST = [[7.1, 8.3], [10.5, 11.7], [13.9, 15.1], [17.3, 18.5]], HALL = [[-20.9, -19.3], [-18.3, -16.7], [-15.7, -14.1]];
// tall windows: sill, glass (stops a body, lets light through), lintel. The art cuts the same holes
const win = (kind, side, at, list, y0, y1) => { for (const [a, b] of list) { const c = (a + b) / 2, h = (b - a) / 2, p = side === 'x' ? [c, at, h, .15] : [at, c, .15, h]; solid(kind, ...p, y0, { part: 'sill' }); solid('pane', ...p, y1 - y0, { y0, see: true, part: 'pane' }); } };
wallX('wardWall', 22, -7, 7, 3.4, SOUTH, 3.05); win('wardWall', 'x', 22, SOUTH, .95, 3.05); wallZ('wardWall', -7, 2, 22, 3.4, WEST, 3.05); win('wardWall', 'z', -7, WEST, 1.15, 3.05); wallZ('wardWall', 7, 2, 22, 3.4); wallX('wardWall', 2, -7, 7, 3.4, [[-.9, .9]]); roof('wardRoof', 0, 12, 7.2, 10.2, 3.4); leaf('ward', 0, 2);
[19.6, 16.2, 12.8, 9.4, 6].forEach((z, i) => { low('bed', -5.7, z, 1.1, .5, .8, 0, { id: 'L' + i, nocover: true }); low('bed', 5.7, z, 1.1, .5, .8, 0, { id: 'R' + i, nocover: true }); });
low('bed', -3.3, 21.25, 1.1, .5, .8, 0, { id: 'S', nocover: true }); // eleven
[17.9, 14.5, 11.1, 7.7].forEach(z => { for (const x of [-6.55, 6.55]) low('locker', x, z + .58, .26, .24, .78, 0, { nocover: true }); }); low('chair', 4, 4.7, .3, .3, .5, .4, { nocover: true, id: 'kade' }); low('pump', 6.4, 4.7, .28, .28, 1.25, 0, { nocover: true, id: 'mum' }); low('desk', 0, 13, 1.5, .5, 1.05, 0, { id: 'nurse' }); low('cupboard', 0, 21.5, .9, .3, 2, 0, { nocover: true });

// ---- B. the long corridor z -36..2, 4.4 m wide, with two side rooms and a waiting hall to hide in
const cw = 2.2; wallZ('hallWall', -cw, -13, 2, 3, [[-8.6, -7]]); wallZ('hallWall', cw, -13, 2, 3, [[-4.6, -3]]); wallZ('hallWall', -cw, -36, -22, 3, [[-30.6, -29]]); wallZ('hallWall', cw, -36, -22, 3, [[-26.6, -25]]);
wallX('hallWall', -13, -7, 7, 3, [[-cw, cw]], 3); wallX('hallWall', -22, -7, 7, 3, [[-cw, cw]], 3); wallZ('hallWall', -7, -22, -13, 3, HALL, 2.75); win('hallWall', 'z', -7, HALL, .8, 2.75); wallZ('hallWall', 7, -22, -13, 3); roof('hallRoof', 0, -17, 7.2, 19.2, 3);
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
  // two mice in the kitchens, under a wall of appliances that are no longer asleep
  alive: { wind: [.5, .3], ownWind: true, rats: [{ at: [6.2, -49.4], n: 1, k: .36, r: .5, hole: [7.75, -46.6] }, { at: [-5.6, -39.4], n: 1, k: .36, r: .5, hole: [-7.8, -40.6] }] },
  id: 0, folk: G => import('../../people/cold.js').then(m => m.createColdFolk(G)), name: "St Columb's Hospital, 2027", boxes, doors, covers: coversOf(boxes), ceil, body: { h: .7, speed: .78 },
  bounds: { x0: -9.2, x1: 9.2, z0: -104.2, z1: 22.2 }, start: { p: [3.4, 0, 6.6], yaw: -60 }, navSeeds: [[0, 8], [0, -20], [0, -40], [0, -84]],
  windows: { south: SOUTH, west: WEST, hall: HALL },
  rides: { lift: { x: 0, z: -60, dz: -18, from: 'liftTop', to: 'liftLow', t: 9 } },
  zones: [{ id: 'ward', x0: -9, x1: 9, z0: 2, z1: 23, indoor: true }, { id: 'corridor', x0: -9, x1: 9, z0: -36, z1: 2, indoor: true }, { id: 'kitchen', x0: -9, x1: 9, z0: -69, z1: -36, indoor: true }, { id: 'plant', x0: -10, x1: 10, z0: -105, z1: -69, indoor: true }],
  groups: [{ zones: ['ward', 'corridor'], split: 2, door: { id: 'ward', x: .9, h: 2.3 } }, { zones: ['kitchen'], split: -1e4 }, { zones: ['plant'], split: -1e4 }], envLit: ['ward', 'plant'], env: { ward: [.2, 1.8, 9.4], corridor: [.2, 1.8, -17.4], kitchen: [.2, 1.8, -44.4], plant: [.2, 2, -84.4] },
  regions: [{ id: 'ward', x0: -9, x1: 9, z0: 2, z1: 23 }, { id: 'corridor', x0: -9, x1: 9, z0: -36, z1: 2 }, { id: 'kitchen', x0: -9, x1: 9, z0: -69, z1: -36 }, { id: 'plant', x0: -10, x1: 10, z0: -105, z1: -69 }, { id: 'dawn', x0: -9, x1: 9, z0: 2, z1: 23 }],
  menuCam: [1.6, 1.3, 17, 6],
  // pw: burns only while that room has power. The rest burns always: snow light, exit signs, batteries, hot metal
  lights: [
    ...[17.6, 11.6, 5.6].flatMap((z, i) => [-3.1, 3.1].map((x, j) => ({ id: 'wd' + i + j, zone: 'ward', pw: 'ward', type: 'opal', I: [24, 17, 24][i], p: [x, 2.72, z], t: [x, 0, z], color: '#ffe0bf' }))), ...[17.6, 11.6, 5.6].flatMap((z, i) => [-3.1, 3.1].map((x, j) => ({ id: 'wu' + i + j, zone: 'ward', pw: 'ward', type: 'up', I: 3.4, p: [x, 2.66, z], t: [x, 4, z], color: '#ffe8d0' }))),
    { id: 'tv', zone: 'ward', pw: 'ward', type: 'glow', I: 9, r: 10, p: [3.4, 2.35, 2.55], t: [2.6, 1, 6], color: '#9cc4ff' }, { id: 'desk', zone: 'ward', pw: 'ward', type: 'opal', I: 20, r: 5, o: 60, i: 26, p: [.95, 1.52, 13], t: [.7, 0, 13], color: '#ffcf8a' }, { id: 'pump', zone: 'ward', type: 'exit', I: 2.2, r: 5, p: [6.05, 1.35, 4.75], t: [4.4, .6, 5.6], color: '#7dffa8' }, { id: 'exw', zone: 'ward', type: 'exit', I: 4, p: [0, 2.62, 2.35], t: [0, 0, 4.6], color: '#62ff9e' },
    { id: 'sun', zone: 'ward', pw: 'dawn', type: 'sun', p: [-98, 9.6, 19], t: [6, 1.15, 6.1], color: '#ffa866' }, { id: 'snowW', zone: 'ward', type: 'snow', key: true, p: [-41, 27.5, 49.5], t: [-.5, .8, 12.5], color: '#86aee6' }, { id: 'snowH', zone: 'corridor', type: 'snow', I: 6400, o: 8.6, i: 7.6, p: [-60, 27.5, 3], t: [-2.5, .8, -17.4], color: '#86aee6' },
    ...[-1.5, -6.6, -11.6, -17.5, -23.6, -28.6, -33.8].map((z, i) => ({ id: 'co' + i, zone: 'corridor', pw: 'corridor', type: 'opal', I: 40, p: [0, 2.6, z], t: [0, 0, z], color: '#ffe0b8' })), ...[-1, -12.6, -22.4, -35.4].map((z, i) => ({ id: 'ex' + i, zone: 'corridor', type: 'exit', p: [0, 2.5, z + (i === 0 ? -.4 : i === 3 ? .4 : 0)], t: [0, 0, z + [-2.5, 2.5, -2.5, 2.5][i]], color: '#62ff9e' })),
    ...[[-6.7, -37.8, 1], [6.7, -44.4, -1], [-6.7, -49.6, 1], [6.7, -55.4, -1], [-6.7, -55.4, 1], [6.7, -38.4, -1]].map(([x, z, s], i) => ({ id: 'ki' + i, zone: 'kitchen', type: 'oven', p: [x, 1.3, z], t: [x + s * 2.4, .7, z], color: '#ff6a24', flicker: i === 3 ? 'fire' : 'breathe' })), { id: 'kex', zone: 'kitchen', type: 'exit', p: [0, 2.75, -57.6], t: [0, 0, -55], color: '#62ff9e' }, { id: 'order', zone: 'kitchen', type: 'exit', I: 6, p: [-3.4, 1.9, -51.4], t: [-3.4, .8, -49], color: '#a8ffd0' }, { id: 'kin', zone: 'kitchen', type: 'exit', I: 3.5, p: [0, 2.75, -36.4], t: [0, 0, -39], color: '#62ff9e' },
    ...[-60, -78].map((z, i) => ({ id: 'cab' + i, zone: i ? 'plant' : 'kitchen', type: 'opal', I: 16, r: 5, sh: 0, p: [0, 2.8, z], t: [0, 0, z], color: '#ffd9a0' })),
    ...[-84, -92, -100].flatMap((z, i) => [-4.4, 4.4].map((x, j) => ({ id: 'pl' + i + j, zone: 'plant', pw: 'plant', type: 'opal', I: 90, r: 15, p: [x, 3.2, z], t: [x, 0, z], color: '#ffd59a' }))), { id: 'plRed', zone: 'plant', type: 'red', p: [0, 3.1, -103.5], t: [0, .4, -97], color: '#ff4a30' }, { id: 'plRed2', zone: 'plant', type: 'red', I: 9, p: [-8.5, 2.9, -84], t: [-4, .3, -86], color: '#ff4a30' }, { id: 'pilot', zone: 'plant', type: 'oven', I: 5, r: 6, p: [5.4, .75, -94.6], t: [5, .2, -92], color: '#ff8a30', flicker: 'fire' },
  ],
  objectives: { torch: { p: [0, 0, 11.9], r: 1.4 }, bed: { p: [4.2, 0, 7], r: 1.5 }, door: { p: [0, 0, 2.8], r: 1.4 }, kitchen: { p: [0, 0, -35], r: 1.4 }, lift: { p: [0, 0, -60], r: 1.3 }, crank: { p: [0, 0, -89], r: 1.5 }, panel: { p: [0, 0, 11.9], r: 1.5 } },
  plugs: [{ id: 'steam1', p: [-6.5, 0, -37.8] }, { id: 'steam2', p: [6.5, 0, -44.4] }, { id: 'steam3', p: [-6.5, 0, -49.6] }], fuel: [{ id: 'fuel', p: [-6.4, 0, -90], text: 'Hold E to open the fuel' }, { id: 'prime', p: [6.3, 0, -99], text: 'Hold E to prime it' }],
  // self-driving hospital trolleys: a closed path each, [x, z] corners
  porters: { corridor: [{ path: [[-1, -9], [-1, -20], [1, -20], [1, -5.5], [-1, -5.5]] }, { path: [[-1, -26], [-1, -33], [1, -33], [1, -23], [-1, -23]] }], kitchen: [{ path: [[-5, -55], [5, -55], [5, -56.5], [-5, -56.5]] }], plant: [{ path: [[3, -90], [3, -101], [-3, -101], [-3, -84], [3, -84]] }] },
  rushPorters: [[-7.6, -102], [7.6, -102], [0, -102.6]], squads: {},
};
