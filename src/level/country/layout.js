// CHAPTER 4, MACHINE COUNTRY: one flat valley floor (y 0) between hills. South (+z) to north (-z):
// rail tunnel -> the meadow -> the light fence -> the wood -> the river and the yard -> the plain -> the survey mast and the road.
import { makeKit, coversOf } from '../kit.js';
const { boxes, box } = makeKit(), X = 46, solid = (kind, x, z, hx, hz, h, o = {}) => box(kind, x, z, hx, hz, h, { nocover: true, surface: 'concrete', ...o });
const rock = (x, z, r, h, yaw = 0, k = .8) => box('rock', x, z, r, r * k, h, { yaw, surface: 'concrete' }), log = (x, z, l, yaw) => box('log', x, z, l, .42, .95, { yaw, surface: 'wood' }), tree = (x, z, kind = 'pine', r = .3) => solid('trunk', x, z, r, r, 9, { surface: 'wood', tree: kind });
let seed = 71; const R = () => (seed = seed * 16807 % 2147483647) / 2147483647;

// ---- the hills: steep banks either side, drawn as ground that rises
for (const s of [1, -1]) for (let i = 0; i < 21; i++) solid('hill', s * (X + 1.5), 42 - i * 12, 2.5, 6.05, 12); solid('hill', 0, -205.5, 50, 1.5, 9);
// ---- A. the rail tunnel z 34..48
for (const s of [1, -1]) { solid('tunnelWall', s * 3.6, 41, .4, 7.4, 5); solid('portal', s * 25, 35.4, 21, 1.6, 11); } solid('tunnelWall', 0, 48.4, 4, .4, 5); solid('tunnelRoof', 0, 41, 4, 7.4, .6, { y0: 5 }); solid('portal', 0, 35.4, 4, 1.6, 5.4, { y0: 5.6 });
box('wagon', -1.9, 28, 1.35, 4.6, 2.2, { yaw: .05 }); box('trolley', 2.5, 40, .7, 1.1, .9);
// ---- B. the meadow z -36..33
for (const [x, z, r, h, y] of [[-14, 22, 1.7, 1.5, .4], [11, 17, 1.3, 1.1, 1.1], [27, 24, 2.4, 2.4, .2], [-32, 15, 2.6, 2.7, .9], [18, -3, 1.9, 1.7, .5], [-7, -8, 1.5, 1.2, 1.8], [36, -10, 2.8, 3, .3], [-26, -16, 1.8, 1.4, 2.2], [6, -22, 1.6, 1.25, .8], [-40, -8, 2, 1.8, .1], [31, -26, 1.7, 1.35, 1.3]]) rock(x, z, r, h, y);
log(-21, 4, 3.2, .5); log(22, 9, 2.8, -.7); log(-13, -25, 3, .15); for (const [x, z] of [[-36, 27], [-38, 6], [40, 14], [39, 2], [-41, -24], [41, -28], [24, -17], [-17, 13]]) tree(x, z, 'birch', .24);
for (const [x, z] of [[-20, -6], [-20, -11], [-26, -6], [-26, -11], [12, 2], [12, -3], [18, 6]]) box('solar', x, z, 1.9, .5, 1.45, { yaw: .12, nocover: true }); // sun collectors
// ---- the light fence z -36: rock, posts, light. Pylons are builds (see below)
solid('fenceRock', -44, -36, 2.4, 1.6, 4); solid('fenceRock', 44.4, -36, 2, 1.6, 4); for (const x of [-37.4, -27.5, -9, 9, 27.5, 41.6]) solid('post', x, -36, .22, .22, 2.8, { surface: 'metal' });
for (const [a, b] of [[-37.4, -27.5], [-27.5, -9], [9, 27.5], [27.5, 41.6]]) solid('beam', (a + b) / 2, -36, (b - a) / 2 - .22, .1, 2.6, { see: true });
// ---- C. the wood z -94..-40. A clearing round the old bus, a track that winds, thickets either side
const lane = z => Math.sin((z + 40) * .085) * 11, keep = (x, z) => Math.abs(x - lane(z)) < 2.6 || Math.hypot(x - 2, z + 66) < 8.5 || Math.hypot(x + 27, z + 79) < 5 || Math.hypot(x - 29, z + 56) < 5, wood = [];
for (let n = 0; n < 2600 && wood.length < 118; n++) { const x = -44 + R() * 88, z = -92 + R() * 51; if (keep(x, z) || z < -88 && Math.abs(x - 10) < 9 || wood.some(p => Math.hypot(p[0] - x, p[1] - z) < 3.5)) continue; wood.push([x, z]); tree(x, z, R() < .72 ? 'pine' : 'birch', .24 + R() * .16); }
box('bus', 3.4, -67, 1.3, 5.2, 2.9, { yaw: .5 }); for (const [x, z, l, y] of [[-12, -52, 3, .7], [16, -61, 2.8, -.4], [-17, -72, 3.2, 1.2], [12, -83, 2.6, .3], [-31, -60, 3, 2.1], [33, -76, 2.8, .9]]) log(x, z, l, y);
for (const [x, z, r, h, y] of [[-6, -58, 1.5, 1.2, .3], [24, -70, 2.2, 2.2, 1], [-24, -86, 1.9, 1.6, .2], [36, -49, 2.3, 2.4, .7], [-38, -50, 2, 2, .5]]) rock(x, z, r, h, y);
// ---- D. the river z -112..-103, deep and quick. The road bridge at x 10 has lost its middle. South bank: the Architects' yard
for (const [a, b] of [[-46, 6.6], [13.4, 46]]) solid('river', (a + b) / 2, -107.5, (b - a) / 2, 4.3, 3, { see: true }); for (const s of [1, -1]) solid('rail', 10 + s * 3.3, -107.5, .16, 6.4, 1.05);
box('stack', 0, -97, 2.2, .9, 1.3); box('stack', 20.5, -96.5, .9, 2, 1.3); box('stack', 6, -92.5, 1.8, .7, 1.2); box('silo', 27, -99, 1.7, 1.7, 5, { nocover: true }); box('silo', 31.4, -98.4, 1.7, 1.7, 5, { nocover: true }); rock(-14, -98, 2, 1.7, .6); rock(-30, -96, 2.4, 2, 1.4); box('mixer', 14.6, -98.4, 1, 1.4, 1.9);
// ---- E. the plain z -170..-113. Bare. Wrecks and boulders far apart
for (const [x, z, r, h, y] of [[-4, -119, 1.8, 1.5, .4], [22, -126, 2, 1.7, .9], [-24, -131, 2.1, 1.8, .2], [5, -139, 1.6, 1.2, 1.2], [-13, -150, 2, 1.6, .5], [27, -148, 2.2, 2, .1], [-34, -157, 2, 1.7, .8]]) rock(x, z, r, h, y); box('car', 13, -134, .95, 2.2, 1.35, { yaw: .6 }); box('car', -17, -139.6, .95, 2.2, 1.35, { yaw: 2.2 }); box('tram', 31, -135, 1.3, 6, 2.9, { yaw: .25 });
// ---- F. the survey mast z -200..-172 and the road along z -196
solid('mast', 0, -185, .9, .9, 24, { surface: 'metal' }); box('desk', 0, -181.6, 1.3, .5, 1.1, { surface: 'metal', nocover: true }); for (const [x, z] of [[-3.4, -188.4], [3.4, -188.4], [-3.4, -181.6], [3.4, -181.6]]) solid('stay', x, z, .3, .3, 3, { surface: 'metal' });
for (const [x, z, r, h, y] of [[-17, -177, 1.9, 1.5, .4], [18, -179, 1.8, 1.4, 1], [-30, -186, 2.4, 2.2, .2], [31, -187, 2.2, 2, .7], [-8, -173.5, 1.6, 1.2, .1], [9.6, -173, 1.6, 1.2, .9]]) rock(x, z, r, h, y);
for (const [a, b] of [[-46, 46]]) solid('guard', (a + b) / 2, -192, (b - a) / 2, .12, .8, { surface: 'metal', see: true });
for (const [x, z] of [[-36, -174], [-41, -181], [38, -175], [42, -183], [-24, -171.6], [26, -171.4], [-42, -121], [-38, -143], [42, -118], [40, -160], [-41, -166]]) tree(x, z, 'pine', .32);

// What machines build and you can break. kind: pylon (holds the fence up), fence, bridge, panel (cover). hp, sec = seconds an Architect needs. Yaw stays 0: the path grid counts on it
const builds = {}, B = (id, kind, x, z, hx, hz, h, hp, sec, o = {}) => builds[id] = { id, kind, x, z, y: h / 2, hx, hz, hy: h / 2, yaw: 0, hp, sec, up: true, surface: 'metal', ...o };
B('pylonW', 'pylon', -6.4, -34.4, .55, .55, 3.6, 120, 9, { of: 'fence' }); B('pylonE', 'pylon', 6.4, -34.4, .55, .55, 3.6, 120, 9, { of: 'fence' }); B('fence', 'fence', 0, -36, 8.7, .1, 2.6, 0, 0, { see: true, needs: ['pylonW', 'pylonE'] });
B('bridge', 'bridge', 10, -107.5, 3.1, 3.6, 3, 0, 24, { up: false, see: true, solidDown: true });
for (const [i, x, z, w] of [[0, -9, -178, 'x'], [1, 8.6, -178.6, 'x'], [2, -12, -184, 'z'], [3, 12.6, -184.6, 'z'], [4, -6, -190, 'x'], [5, 6.6, -190, 'x'], [6, -20, -181.6, 'z'], [7, 21, -183, 'z']]) B('panel' + i, 'panel', x, z, w === 'x' ? 1.5 : .22, w === 'x' ? .22 : 1.5, i & 1 ? 1.9 : 1.2, 150, 4.5, { up: i > 1 }); // the first two are yours: a turned Architect raises them
const day = '#fff0d2';
export const layout = {
  id: 4, folk: G => import('../../people/convoy.js').then(m => m.createConvoyFolk(G)), key: 'country', chapter: 4, name: 'Machine Country', place: 'The valley', boxes, builds, doors: { ...builds }, covers: coversOf([...boxes, ...Object.values(builds).filter(b => b.kind === 'panel')]), wood,
  bounds: { x0: -X, x1: X, z0: -204, z1: 48 }, start: { p: [0, 0, 45.6], yaw: 0 }, navSeeds: [[0, 0], [0, -66], [20, -90], [0, -140], [0, -176], [0, -198]],
  zones: [{ id: 'cutting', x0: -4, x1: 4, z0: 34, z1: 49, indoor: true }, { id: 'valley', x0: -48, x1: 48, z0: -206, z1: 34 }], dry: [], groups: [{ zones: ['cutting', 'valley'], split: 34, door: { x: 3.2, h: 5 } }],
  env: { cutting: [.13, 1.91, 41.5], valley: [.23, 2.6, 8.4] }, menuCam: [-1.2, 1.7, 33, 7],
  // tall grass, reeds and fern: [x, z, half width, half depth, yaw]. Crouched inside one you are hidden: see core/hide.js
  grass: [[-4, 24, 6, 4, .2], [-22, 19, 7, 5, -.2], [14, 26, 5, 5, .4], [30, 12, 7, 6, .1], [2, 7, 7, 4, -.15], [-33, 0, 8, 6, .2], [-11, -2, 5, 5, .1], [27, -5, 6, 6, -.3], [-2, -16, 7, 4, .1], [-36, -21, 7, 6, 0], [16, -23, 7, 5, .3], [38, -20, 5, 7, 0], [-21, -29, 6, 4, .2],
    [-8, -46, 6, 4, .3], [18, -47, 6, 5, -.2], [-26, -55, 6, 5, 0], [9, -57, 5, 4, .4], [-13, -64, 5, 5, .1], [26, -62, 5, 4, 0], [-34, -71, 6, 6, .2], [17, -74, 6, 5, -.1], [-8, -79, 6, 5, .2], [34, -84, 6, 6, 0], [-20, -91, 7, 4, -.1], [2, -88, 6, 3.4, .1], [21, -89.6, 5, 3.4, 0], [-37, -99, 6, 3.6, 0],
    [2, -116.4, 6, 2.6, 0], [22, -116.6, 7, 2.6, 0], [-22, -168.6, 8, 3.4, .1], [4, -168.4, 8, 3.4, -.1], [29, -168, 7, 3.6, 0], [-34, -178, 6, 5, 0], [35, -180, 5, 5, .1]],
  lights: [{ id: 'sun', zone: 'valley', type: 'moon', p: [190, 102, 18], t: [0, 0, -70], color: day, I: 210000, o: 32, i: 31, r: 1200, key: true }, { id: 'cutA', zone: 'cutting', type: 'work', p: [2.9, 2, 44.4], t: [1, 0, 42], color: '#ffb066', I: 40, key: true }],
  objectives: { fence: { p: [0, 0, -38], r: 4 }, river: { p: [10, 0, -100.6], r: 3 }, over: { p: [10, 0, -114.6], r: 2.4 }, plain: { p: [0, 0, -169], r: 5 }, desk: { p: [0, 0, -180.4], r: 1.7 }, road: { p: [0, 0, -190.6], r: 2 } },
  busy: { glow: .8 }, alive: { wind: [.9, .42], heard: true, shake: true, guns: { cutting: [{ a: [-90, 20, 330], b: [60, 20, 360] }], valley: [{ a: [-90, 20, 330], b: [60, 20, 360] }] }, mirror: { zone: 'valley', at: [-70, 13.9, -41], z: [-37, 22], every: [15, 4.5] },
    // band-tailed pigeons: they sit where the ground is bare, and go up when anything walks in on them
    pigeons: [{ at: [.6, 21], r: 1.8, n: 8, over: [26, 9, -6] }, { at: [-30.5, -30.6], r: 1.8, n: 6, over: [-46, 12, -52] }, { at: [1.5, -11.6], r: 1.6, n: 6, over: [-30, 10, -46] }, { at: [7, -61.5], r: 2, n: 7, over: [30, 10, -72] }, { at: [-7.4, -81], r: 1.6, n: 5, over: [-32, 10, -60] }, { at: [5, -98.6], r: 1.8, n: 7, over: [34, 11, -88] }, { at: [9, -131], r: 2.2, n: 8, over: [46, 14, -120] }, { at: [-6, -145], r: 2, n: 6, over: [-46, 14, -150] }, { at: [3.4, -175.4], r: 1.6, n: 6, over: [30, 12, -168] }] },
  titan: { path: [[10, -122], [-10, -128], [-16, -141], [2, -150], [12, -159], [-2, -170], [-34, -177], [-96, -180]], far: [[-150, -262], [150, -276]] },
  deer: [[-9, 12, 5], [22, -12, 4], [-24, -66, 4], [6, -128, 7]],
  // [x, z, yawDeg, path?, kind?]
  squads: {
    m0: { patrol: [[-9, 2, 0, [[-9, 2], [9, -10], [-3, -13]], , [{ do: 'scan', at: [5.4, -19.7], yaw: -15, d: 1.6, w: 2.4, t: 11 }, { do: 'scan', at: [-20, -8.2], yaw: 180, d: 1.6, w: 3.2, t: 9 }]], [22, -12, 90, [[22, -12], [30, 4], [16, 10]], , [{ do: 'scan', at: [12.2, -1.1], yaw: 0, d: 1.4, w: 3, t: 12 }, { do: 'scan', at: [18, 4], yaw: 180, d: 1.5, w: 2.8, t: 9 }]]] }, m1: { patrol: [[0, -27, 0, [[0, -27], [-24, -22], [20, -29]], 'scout']] }, arch0: { patrol: [[-20, -14, 90, [[-20, -14], [-27, -4]], 'architect']] }, arch1: { patrol: [[14, -8, 0, [[14, -8], [16, 8]], 'architect']] },
    fenceUp: { alert: [[-30, -30, 90], [30, -31, -90, , 'hunter'], [34, -24, -90, , 'hunter']] },
    w0: { patrol: [[-6, -60, 0, [[-6, -60], [-22, -68], [-10, -50]], 'hunter'], [20, -66, 180, [[20, -66], [28, -54], [12, -50]], 'hunter']] }, w1: { guard: [[6, -73, 200, , 'hunter'], [-28, -78, 60, , 'hunter']] }, w2: { patrol: [[-4, -86, 90, [[-4, -86], [-30, -84], [16, -84]], 'scout'], [12, -90, 180, [[12, -90], [-6, -90]]]] },
    y0: { patrol: [[18, -100, 0, [[18, -100], [2, -101]], 'architect'], [24, -94, 90, [[24, -94], [23.6, -101]], 'architect']] }, y1: { patrol: [[-6, -100, 90, [[-6, -100], [16, -95]], , [{ do: 'scan', at: [-.2, -94.7], yaw: 0, d: 1.5, w: 3.4, t: 10 }, { do: 'look', at: [14.6, -95.6], yaw: 0, d: 1.5, w: 1.6, t: 7 }]]] }, y2: { guard: [[24, -101, 90]] },
    y3: { alert: [[-24, -90, -90], [30, -88, 90, , 'hunter'], [-12, -84, 180, , 'hunter']] }, y4: { alert: [[34, -90, 90], [-34, -90, -90], [4, -80, 180, , 'hunter'], [18, -80, 180, , 'scout']] },
    p0: { patrol: [[-36, -128, -90, [[-36, -128], [-36, -152]]], [36, -140, 90, [[36, -140], [37, -156], [36, -124]]]] }, p1: { patrol: [[-28, -146, -90, [[-28, -146], [-30, -124]], 'scout'], [28, -156, 90, [[28, -156], [26, -130]], 'scout']] },
    t0: { patrol: [[-6, -194, 180, [[-6, -194], [14, -188]]], [16, -176, 0, [[16, -176], [-14, -175]], , [{ do: 'scan', at: [18, -176.2], yaw: 0, d: 1.6, w: 3, t: 11 }, { do: 'look', at: [-8, -175.9], yaw: 180, d: 1.2, w: 2, t: 6 }]]] }, t1: { patrol: [[10, -188, 180, [[10, -188], [-10, -188]], 'architect'], [-16, -186, 90, [[-16, -186], [-15, -174]], 'architect']] },
    t2: { alert: [[-35, -189, -90], [-38, -185, -90], [-40, -188, -90, , 'scout']] }, t3: { alert: [[36, -189.6, 90], [40, -188, 90], [38, -180, 90, , 'hunter']] }, t4: { alert: [[-26, -189, 180], [27, -189.6, 180], [-34, -173, 0, , 'hunter'], [34, -172, 0, , 'hunter']] },
  },
};
