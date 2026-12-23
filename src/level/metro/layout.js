// CHAPTER 3, RESISTANCE: the metro under the city, March 2090. One flat walking plane (y 0); rails lie flush in the floor.
// South (+z) to north (-z): storm drain landing -> Line 4 (dead train) -> the power station -> [pressure lock, a pair of identical cabs] -> the Terminus, which becomes home.
import { makeKit, coversOf } from '../kit.js';
const { boxes, box } = makeKit();
const solid = (kind, x, z, hx, hz, h, o = {}) => box(kind, x, z, hx, hz, h, { nocover: true, surface: 'concrete', ...o });
const wallX = (kind, z, x0, x1, h, gaps = [], dh = 2.6, t = .2, o = {}) => { let a = x0; for (const [p, q] of [...gaps, [x1, x1]]) { if (p > a) solid(kind, (a + p) / 2, z, (p - a) / 2, t, h, o); if (q > p && h > dh) solid(kind, (p + q) / 2, z, (q - p) / 2, t, h - dh, { y0: dh, part: 'lintel', ...o }); a = q; } };
const wallZ = (kind, x, z0, z1, h, gaps = [], dh = 2.6, t = .2, o = {}) => { let a = z0; for (const [p, q] of [...gaps, [z1, z1]]) { if (p > a) solid(kind, x, (a + p) / 2, t, (p - a) / 2, h, o); if (q > p && h > dh) solid(kind, x, (p + q) / 2, t, (q - p) / 2, h - dh, { y0: dh, part: 'lintel', ...o }); a = q; } };
const roof = (kind, x, z, hx, hz, y, h = .4, o = {}) => solid(kind, x, z, hx, hz, h, { y0: y, part: 'roof', ...o });
const low = (kind, x, z, hx, hz, h, yaw = 0, o = {}) => box(kind, x, z, hx, hz, h, { yaw, ...o });
const doors = {}, cab = (id, x, z, open) => { // inside 3.2 x 3.6. open: 1 = door on the south side (+z), -1 = north
  for (const s of [1, -1]) { solid('cabWall', x + s * 1.75, z, .15, 2, 3, { surface: 'metal' }); solid('cabWall', x + s * 1.375, z + open * 1.9, .525, .1, 3, { part: 'jamb', surface: 'metal' }); }
  solid('cabWall', x, z + open * 1.9, .85, .1, .6, { y0: 2.4, part: 'lintel', surface: 'metal' }); solid('cabWall', x, z - open * 1.9, 1.9, .1, 3, { part: 'back', surface: 'metal' }); roof('cabRoof', x, z, 1.9, 2, 3);
  doors[id] = { kind: 'cabDoor', id, x, z: z + open * 1.9, y: 1.2, hx: .85, hz: .08, hy: 1.2, yaw: 0, surface: 'metal' };
};
const column = (x, z, h, r = .45) => box('column', x, z, r, r, h, { surface: 'concrete' });

// ---- A. the landing z 104..120: a storm drain hall. The boats lie in black water behind the kerb at the south end
wallX('drainWall', 120, -7.2, 7.2, 5, [], 3, .3); wallZ('drainWall', -7.2, 104, 120, 5, [], 3, .3); wallZ('drainWall', 7.2, 104, 120, 5, [], 3, .3); roof('drainRoof', 0, 112, 7.5, 8.3, 5);
low('kerb', 0, 114.2, 7, .3, .55, 0, { surface: 'concrete', see: true, nocover: true }); low('crates', -5.4, 107, .9, .7, 1.1); low('crates', 5.8, 110.4, .7, 1, .9);
wallX('lineWall', 104, -7.2, 7.2, 5, [[-5.2, 5.2]], 5, .3);

// ---- B. Line 4 z 44..104, 11 m wide, 5 m high. The left track is caved in at z 65..73, so the way through is the dead train on the right.
wallZ('lineWall', -5.6, 44, 104, 5, [[86.4, 88.2]], 2.4, .3); wallZ('lineWall', 5.6, 44, 104, 5, [], 3, .3); roof('lineRoof', 0, 74, 5.9, 30, 5);
for (const z of [100, 94, 54, 48.6]) column(0, z, 5, .32);
// dead train: a closed carriage and one you walk through (doors on its left side at z 77 and z 60). Nose to the south
solid('carriage', 3, 90, 1.5, 7.6, 3.1, { surface: 'metal', id: 'shut' });
wallZ('carWall', 1.5, 58.6, 79.6, 3.1, [[59.6, 61], [76, 77.6]], 2.1, .1, { surface: 'metal' }); wallZ('carWall', 4.5, 58.6, 79.6, 3.1, [], 2.1, .1, { surface: 'metal' }); wallX('carWall', 58.6, 1.4, 4.6, 3.1, [], 2, .1, { surface: 'metal' }); wallX('carWall', 79.6, 1.4, 4.6, 3.1, [], 2, .1, { surface: 'metal' }); roof('carRoof', 3, 69.1, 1.6, 10.6, 3.1, .15, { surface: 'metal' });
for (const [x, z] of [[4.05, 73.4], [4.05, 66.6], [1.95, 69.6], [1.95, 64]]) low('seats', x, z, .3, 1.2, .95, 0, { nocover: true });
solid('cavein', -2.1, 69, 3.4, 4, 5, { id: 'cavein' }); low('rubble', -3.2, 75, 1.4, .9, 1, .3, { surface: 'concrete' }); low('rubble', -3.4, 62.6, 1.3, 1, .9, -.2, { surface: 'concrete' });
low('crates', -4.6, 96.6, .6, .9, 1); low('barrow', -2.4, 82, .6, 1, .9, .1); low('crates', -4.4, 52.4, .8, .8, 1.2); low('cableDrum', 3.6, 51.6, .8, .8, 1.3); low('barrow', 3.4, 56, .6, .9, .9, .5);
// the lamp room off the left track: supplies
wallX('roomWall', 84.4, -10.2, -5.6, 3, [], 2, .15); wallX('roomWall', 90.4, -10.2, -5.6, 3, [], 2, .15); wallZ('roomWall', -10.2, 84.4, 90.4, 3, [], 2, .15); roof('roomRoof', -7.9, 87.4, 2.4, 3.2, 3, .3); low('lockers', -9.7, 87.4, .35, 1.8, 2, 0, { nocover: true });

// ---- C. the power station z 8..44, x -18..18, 9 m high
wallX('worksWall', 44, -18, 18, 9, [[-2.4, 2.4]], 3.4, .3); wallX('worksWall', 8, -18, 18, 9, [[-.85, .85]], 2.4, .2); wallZ('worksWall', -18, 8, 44, 9, [], 3, .3); wallZ('worksWall', 18, 8, 44, 9, [], 3, .3); roof('worksRoof', 0, 26, 18.3, 18.3, 9);
for (const x of [-7.4, 7.4]) box('turbine', x, 26.4, 2.6, 5.4, 3.4, { id: x < 0 ? 'west' : 'east', nocover: false }); low('desk', 0, 15.4, 2, .55, 1.05, 0, { id: 'control' });
for (const [x, z] of [[-13, 18.4], [13, 18.4], [-13, 34.6], [13, 34.6]]) column(x, z, 9, .5);
low('transformer', -14.6, 26.4, 1.5, 2, 2.3); low('transformer', 14.6, 23, 1.5, 2, 2.3); low('pipes', 0, 33.4, 2.2, .5, 1.1); low('pipes', 0, 21.4, 1.7, .4, 1.05); low('crates', -10, 40, 1.3, .8, 1.15, .1); low('crates', 11.6, 39.6, .9, 1.2, 1.2, -.15); low('crates', 10.6, 12.2, 1.2, .8, 1.1); low('cableDrum', -9, 13.4, .9, .9, 1.4);
cab('lockLow', 0, 6.1, 1); cab('lockTop', 0, -12.1, -1);

// ---- D. the Terminus z -76..-14, x -30..30, 8 m high. South of z -30: the concourse, which becomes home
const H = 8; wallX('hallWall', -14, -30, 30, H, [[-.85, .85]], 2.4, .2); wallZ('hallWall', -30, -76, -14, H, [], 3, .3); wallZ('hallWall', 30, -76, -14, H, [[-52, -45]], 4.4, .3); wallX('hallWall', -76, -30, 30, H, [[-20, -13], [3, 10]], 4.8, .3); roof('hallRoof', 0, -45, 30.3, 31.3, H);
// the two running tunnels north and the street stairs east: where they come from
for (const x of [-16.5, 6.5]) { wallZ('boreWall', x - 3.7, -96, -76, 4.8, [], 3, .2); wallZ('boreWall', x + 3.7, -96, -76, 4.8, [], 3, .2); wallX('boreWall', -96, x - 3.7, x + 3.7, 4.8, [], 3, .2); roof('boreRoof', x, -86.2, 3.9, 10, 4.8); }
wallX('stairWall', -52.2, 30, 45, 4.4, [], 3, .2); wallX('stairWall', -44.8, 30, 45, 4.4, [], 3, .2); wallZ('stairWall', 45, -52.2, -44.8, 4.4, [], 3, .2); roof('stairRoof', 37.6, -48.5, 7.5, 3.9, 4.4);
// home side: four open-fronted rooms along the south wall. west to east: clinic, workshop, [lock], school, kitchen
for (const x of [-20, -8, 8, 20]) wallZ('roomWall', x, -21.4, -14, 3.2, [], 2.4, .15); for (const [a, b] of [[-30, -20], [-20, -8], [8, 20], [20, 30]]) { wallX('roomWall', -21.4, a, b, 3.2, [[a + 2.4, b - 2.4]], 2.5, .15); roof('roomRoof', (a + b) / 2, -17.7, (b - a) / 2, 3.8, 3.2, .3); }
low('beds', -27.6, -17, 1, 1.4, .7, 0, { nocover: true }); low('beds', -23, -16.6, 1, 1.4, .7, 0, { nocover: true }); low('bench', -14, -15.2, 2.4, .5, 1, 0, { id: 'bench', nocover: true }); low('lockers', -9, -17.6, .5, 1.8, 2, 0, { nocover: true }); low('desks', 14, -17, 2.4, .7, .8, 0, { nocover: true }); low('counter', 25, -18, 2.6, .5, 1.05, 0, { nocover: true });
solid('clock', 0, -26.4, .6, .6, 4.6, { id: 'clock' }); low('planter', -5.6, -25, 1.6, .6, .8); low('planter', 5.6, -25, 1.6, .6, .8);
// buffers, trains, platform furniture. Tracks run at x -16.5 and x 6.5
for (const x of [-16.5, 6.5]) low('buffer', x, -31.4, 1.5, .5, 1.2, 0, { surface: 'metal' }); solid('train', -16.5, -43.4, 1.5, 9.4, 3.1, { surface: 'metal', id: 'home', nocover: false }); solid('train', 6.5, -46, 1.5, 9.4, 3.1, { surface: 'metal', id: 'old', nocover: false });
for (const z of [-36, -44, -52, -60, -68]) for (const x of [-5, -24.6, 15.4, 22.6]) if (!(x === -5 && z === -60) && !(x === 22.6 && z === -52)) column(x, z, H, .45);
low('kiosk', -5, -41, 1.5, 1.4, 2.6); low('kiosk', 19, -39.6, 1.5, 1.3, 2.6); box('signal', -5, -63.4, 2.6, 1.8, 3, { surface: 'concrete', id: 'signal' });
for (const [x, z] of [[-8.6, -48], [-1.6, -50], [-27.4, -41], [-27.4, -56], [12.4, -44], [19, -57], [26.4, -37]]) low('benchSeat', x, z, .45, 1.3, .95); for (const [x, z, w] of [[-22, -66, .2], [-9.6, -70.4, 0], [14.6, -72, 0], [25.4, -61, .3], [-.6, -36, .1]]) low('crates', x, z, 1.2, .7, 1.1, w);
for (const [x, z, y] of [[-20.6, -57.6, 0], [-11.4, -61.4, 0], [1, -60.4, 0], [12, -60.6, 0]]) low('sandbags', x, z, 1.3, .4, 1, y, { surface: 'concrete' }); for (const [x, z] of [[20.6, -52.6], [20.6, -43.6]]) low('sandbags', x, z, .4, 1.3, 1, 0, { surface: 'concrete' });

// ---- where you can build. kind 'bar': a barricade across a way in (a gap always stays open); 'post': a turret or somebody who can shoot, behind the sandbags
const pads = {
  barW: { kind: 'bar', way: 'west', name: 'West tunnel', x: -15.8, z: -71.4, hx: 2.4, hz: .4, face: 0 }, barN: { kind: 'bar', way: 'north', name: 'North tunnel', x: 7.2, z: -71.4, hx: 2.4, hz: .4, face: 0 }, barS: { kind: 'bar', way: 'stairs', name: 'Street stairs', x: 27, z: -47.7, hx: .4, hz: 2.4, face: -90 },
  w1: { kind: 'post', way: 'west', name: 'West tunnel, left', x: -20.6, z: -56.3, face: 0 }, w2: { kind: 'post', way: 'west', name: 'West tunnel, right', x: -11.4, z: -60.1, face: 0 }, n1: { kind: 'post', way: 'north', name: 'North tunnel, left', x: 1, z: -59.1, face: 0 }, n2: { kind: 'post', way: 'north', name: 'North tunnel, right', x: 12, z: -59.3, face: 0 },
  s1: { kind: 'post', way: 'stairs', name: 'Street stairs, left', x: 19.3, z: -52.6, face: -90 }, s2: { kind: 'post', way: 'stairs', name: 'Street stairs, right', x: 19.3, z: -43.6, face: -90 },
};
for (const k in pads) { const p = pads[k]; p.id = k; if (p.kind === 'bar') doors[k] = { kind: 'barricade', id: k, pad: true, x: p.x, z: p.z, y: .6, hx: p.hx, hz: p.hz, hy: .6, yaw: 0, surface: 'metal' }; else doors[k] = { kind: 'turret', id: k, pad: true, x: p.x, z: p.z, y: .6, hx: .3, hz: .3, hy: .6, yaw: 0, surface: 'metal' }; }
const E = 'hunter', K = 'stalker';
export const layout = {
  id: 3, folk: G => import('../../people/folk.js').then(m => m.createFolk(G)), key: 'resistance', chapter: 3, name: 'Resistance', place: 'Under the city', boxes, covers: coversOf(boxes), doors, pads,
  bounds: { x0: -31, x1: 46, z0: -97, z1: 121 }, start: { p: [1.6, 0, 111.6], yaw: 0 }, navSeeds: [[0, 30], [0, -28], [-8, 87]],
  rides: { lock: { from: 'lockLow', to: 'lockTop', x: 0, z: 6.1, dz: -18.2, t: 5 } },
  zones: [{ id: 'line', x0: -11, x1: 8, z0: 44, z1: 121, indoor: true }, { id: 'works', x0: -19, x1: 19, z0: -3, z1: 44, indoor: true }, { id: 'terminus', x0: -31, x1: 46, z0: -97, z1: -3, indoor: true }],
  groups: [{ zones: ['line', 'works'], split: 44, door: { x: 2.4, h: 3.4 } }, { zones: ['terminus'], split: -1e4 }], env: { line: [-2.13, 1.91, 80.5], works: [.23, 2.6, 24.4], terminus: [.23, 2.4, -34.4] },
  // rooms with their own power. G.power.v[id] 0 dark .. 1 lit. First match wins
  regions: [{ id: 'landing', x0: -8, x1: 8, z0: 104, z1: 121 }, { id: 'line', x0: -11, x1: 8, z0: 44, z1: 104 }, { id: 'works', x0: -19, x1: 19, z0: -3, z1: 44 }, { id: 'hall', x0: -31, x1: 31, z0: -30, z1: -3 }, { id: 'A', x0: -31, x1: -12.5, z0: -97, z1: -30 }, { id: 'B', x0: -12.5, x1: 9.9, z0: -97, z1: -30 }, { id: 'C', x0: 9.9, x1: 46, z0: -97, z1: -30 }],
  // height of what is overhead, for what crawls there
  ceil: (x, z) => z > 44 ? (x < -5.6 ? 3 : x > 1.4 && x < 4.6 && z > 58.5 && z < 79.7 ? 5 : 5) : z > 8 ? 9 : z < -76 ? 4.8 : x > 30 ? 4.4 : z > -21.5 ? 3.2 : H,
  menuCam: [-1.6, 1.7, 103, 7],
  // pw: the region whose switch turns this light on; without it a light always burns (lamps, emergency lights)
  lights: [
    { id: 'ldLamp', zone: 'line', type: 'work', p: [-4.6, 2.4, 108.4], t: [-2, 0, 110], color: '#ffb066', I: 70, key: true }, { id: 'lnEm1', zone: 'line', type: 'wall', flicker: 'alarm', p: [-5.1, 2.6, 88], t: [-3, 0, 88], color: '#ff3b26', I: 14 }, { id: 'lnEm2', zone: 'line', type: 'emergency', p: [2.2, 3, 46], t: [0, 0, 48], color: '#ff3b26', I: 16 },
    { id: 'wkEm', zone: 'works', type: 'wall', flicker: 'alarm', p: [0, 3.8, 9], t: [0, 0, 14], color: '#ff3b26', I: 26 }, { id: 'wkA', zone: 'works', pw: 'works', type: 'strip', p: [-9, 8.4, 26], t: [-9, 0, 26], color: '#ffe2b0', I: 190, r: 24, key: true }, { id: 'wkB', zone: 'works', pw: 'works', type: 'strip', p: [9, 8.4, 26], t: [9, 0, 26], color: '#ffe2b0', I: 190, r: 24, key: true },
    { id: 'cabLow', zone: 'works', type: 'strip', p: [0, 2.92, 6.1], t: [0, 0, 6.1], color: '#e8f4ff', len: 1.2 }, { id: 'cabTop', zone: 'terminus', type: 'strip', p: [0, 2.92, -12.1], t: [0, 0, -12.1], color: '#e8f4ff', len: 1.2 },
    { id: 'hlEm', zone: 'terminus', type: 'wall', flicker: 'alarm', p: [0, 5.4, -22], t: [0, 0, -30], color: '#ff3b26', I: 26 }, { id: 'hlA', zone: 'terminus', pw: 'hall', type: 'work', p: [-14, 5.6, -25], t: [-14, 0, -24], color: '#ffc27a', I: 130, key: true }, { id: 'hlB', zone: 'terminus', pw: 'hall', type: 'work', p: [14, 5.6, -25], t: [14, 0, -24], color: '#ffc27a', I: 130, key: true },
    { id: 'pfA1', zone: 'terminus', pw: 'A', type: 'strip', p: [-24.6, 7.2, -44], t: [-24.6, 0, -44], color: '#ffe0b0', I: 150, r: 20, key: true }, { id: 'pfA2', zone: 'terminus', pw: 'A', type: 'strip', p: [-20, 7.2, -64], t: [-20, 0, -64], color: '#ffe0b0', I: 150, r: 20, key: true },
    { id: 'pfB1', zone: 'terminus', pw: 'B', type: 'strip', p: [-5, 7.2, -46], t: [-5, 0, -46], color: '#ffe0b0', I: 150, r: 20, key: true }, { id: 'pfB2', zone: 'terminus', pw: 'B', type: 'strip', p: [2, 7.2, -66], t: [2, 0, -66], color: '#ffe0b0', I: 150, r: 20, key: true },
    { id: 'pfC1', zone: 'terminus', pw: 'C', type: 'strip', p: [19, 7.2, -44], t: [19, 0, -44], color: '#ffe0b0', I: 150, r: 20, key: true }, { id: 'pfC2', zone: 'terminus', pw: 'C', type: 'strip', p: [17, 7.2, -66], t: [17, 0, -66], color: '#ffe0b0', I: 150, r: 20, key: true },
  ],
  objectives: { train: { p: [.6, 0, 76.8], r: 1.6 }, works: { p: [0, 0, 41.6], r: 2.4 }, desk: { p: [0, 0, 16.8], r: 1.6 }, lock: { p: [0, 0, 6.1], r: 1.3 }, bench: { p: [-14, 0, -16.4], r: 2.6 }, wall: { p: [2.6, 0, -28.4], r: 2.2 }, bell: { p: [0, 0, -28], r: 1.8 } },
  breakers: [{ id: 'b1', p: [-16.6, 0, 38], label: 'Breaker 1' }, { id: 'b2', p: [16.6, 0, 29.6], label: 'Breaker 2' }, { id: 'b3', p: [-16.6, 0, 13], label: 'Breaker 3' }],
  switches: { A: { p: [-28.8, 0, -62], label: 'West platform' }, B: { p: [-5, 0, -60.6], label: 'Middle platform' }, C: { p: [28.8, 0, -66], label: 'East platform' } },
  // upgrades hang on the workshop wall above the bench, a metre apart: [x, z] where you stand
  tools: [[-16.8, -16.4], [-15.7, -16.4], [-14.6, -16.4], [-13.5, -16.4], [-12.4, -16.4], [-11.3, -16.4]],
  caches: [[-9, 85.4], [-9, 89.4], [-4.6, 54], [4.2, 57.4], [-16.4, 42], [16.4, 41.6], [16.4, 10], [-28.6, -72], [-28.4, -48], [-9.8, -36.4], [9.6, -57.6], [27.8, -57], [27.6, -33.4], [-10.6, -74]],
  ways: { west: { p: [-16.5, 0, -74], name: 'West tunnel' }, north: { p: [6.5, 0, -74], name: 'North tunnel' }, stairs: { p: [29.4, 0, -48.5], name: 'Street stairs' } },
  // [x, z, yawDeg, path?, kind?, how?]
  squads: {
    t0: { alert: [[-2.6, 90, 180, , K]] }, t1: { alert: [[-3.6, 57, 180, , K]] }, t2: { guard: [[-2.6, 48.4, 180], [2.6, 46.6, 180]] },
    w0: { patrol: [[-10.6, 36, 90, [[-10.6, 36], [-10.6, 14]]], [10.8, 15, 0, [[10.8, 15], [10.8, 36]]]] }, w1: { alert: [[-15.6, 11.4, 180, , K], [15.4, 12, 180]] }, w2: { alert: [[15.6, 40.6, 0, , E], [-15.6, 41, 0, , E]] }, w3: { alert: [[0, 42.6, 0, , K], [-15.6, 31, 0]] },
    h1: { alert: [[-14, 42.4, 0, , E], [14, 42.4, 0, , E], [0, 42.6, 0]] }, h2: { alert: [[-3, 42.8, 0], [3, 42.8, 0], [12, 42, 0, , 'scout']] }, h3: { alert: [[-12, 42, 0, , K], [12, 42, 0, , E], [0, 42.6, 0]] },
    a1: { alert: [[-26, -70, 180, , K], [-19.4, -72, 180, , K]] }, a2: { alert: [[-16, -92, 180], [-17.6, -90, 180], [-15, -88, 180, , E]] }, b1: { alert: [[-8, -72, 180, , K], [-.6, -70, 180, , K]] }, b2: { alert: [[6, -92, 180, , E], [7, -90, 180, , E], [6.5, -86, 180]] }, c1: { alert: [[17, -72, 180, , K], [26, -71, 180, , K]] }, c2: { alert: [[42, -48, 90], [40, -50, 90], [41, -46, 90, , 'scout']] },
    // the attack. One small group at each way, then whatever the mission asks for
    west: { alert: [[-17.6, -93, 180], [-15.4, -91, 180], [-16.5, -88, 180, , E], [-15, -94, 180, , E], [-18, -87, 180, , K]] }, north: { alert: [[5.6, -93, 180], [7.6, -91, 180], [6.5, -88, 180, , E], [7.8, -94, 180, , E], [5.2, -87, 180, , K]] }, stairs: { alert: [[43, -49.6, 90], [41, -47.4, 90], [39, -48.5, 90, , E], [43.4, -46.4, 90, , E], [38, -50.4, 90, , K]] },
  },
};
