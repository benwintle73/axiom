// CHAPTER 1, BLACKOUT: downtown, 17 September 2089, 03:17. One flat walking plane (y 0).
// Metres, +Y up. The player moves north (toward -Z): collapsed lobby -> avenue -> shopping arcade -> plaza -> metro hall -> platform.
// Three pairs of identical cabs (security airlock, flood gate, service lift) join places that are never seen together: see mission_blackout.js ride().
import { makeKit, coversOf } from './kit.js';
const { boxes, box } = makeKit();
const solid = (kind, x, z, hx, hz, h, o = {}) => box(kind, x, z, hx, hz, h, { nocover: true, surface: 'concrete', ...o });
// a wall along x (at z) or z (at x) with door gaps [[from, to], ...]; lintels fill the space over a door
const wallX = (kind, z, x0, x1, h, gaps = [], dh = 2.8, t = .2) => { let a = x0; for (const [p, q] of [...gaps, [x1, x1]]) { if (p > a) solid(kind, (a + p) / 2, z, (p - a) / 2, t, h); if (q > p && h > dh) solid(kind, (p + q) / 2, z, (q - p) / 2, t, h - dh, { y0: dh, part: 'lintel' }); a = q; } };
const wallZ = (kind, x, z0, z1, h, gaps = [], dh = 2.8, t = .2) => { let a = z0; for (const [p, q] of [...gaps, [z1, z1]]) { if (p > a) solid(kind, x, (a + p) / 2, t, (p - a) / 2, h); if (q > p && h > dh) solid(kind, x, (p + q) / 2, t, (q - p) / 2, h - dh, { y0: dh, part: 'lintel' }); a = q; } };
const roof = (kind, x, z, hx, hz, y) => solid(kind, x, z, hx, hz, .25, { y0: y, part: 'roof' });
// cab, inside 3.2 x 3.6. open: 1 = door on the south side (+z), -1 = north. Both cabs of a pair are identical inside, so a ride can move the player between them.
const doors = {}, cab = (id, x, z, open) => {
  for (const s of [1, -1]) { solid('cabWall', x + s * 1.75, z, .15, 2, 3, { surface: 'metal' }); solid('cabWall', x + s * 1.375, z + open * 1.9, .525, .1, 3, { part: 'jamb', surface: 'metal' }); }
  solid('cabWall', x, z + open * 1.9, .85, .1, .6, { y0: 2.4, part: 'lintel', surface: 'metal' }); solid('cabWall', x, z - open * 1.9, 1.9, .1, 3, { part: 'back', surface: 'metal' }); roof('cabRoof', x, z, 1.9, 2, 3);
  doors[id] = { kind: 'cabDoor', id, x, z: z + open * 1.9, y: 1.2, hx: .85, hz: .08, hy: 1.2, yaw: 0, surface: 'metal' };
};
const car = (x, z, yaw = 0, o = {}) => box('car', x, z, .95, 2.25, 1.35, { yaw, ...o }), barrier = (x, z, yaw = 0) => box('barrier', x, z, 1.5, .3, 1.05, { yaw, surface: 'concrete' }), planter = (x, z, hx = 1.6, hz = .7) => box('planter', x, z, hx, hz, 1.05, { surface: 'concrete' });
const rubble = (x, z, hx, hz, h, yaw = 0, o = {}) => box('rubble', x, z, hx, hz, h, { yaw, surface: 'concrete', ...o });

// ---- A. collapsed lobby z 28..41, 5 m high. A fallen slab forces an S past the reception desk, out through the broken front.
wallX('lobbyWall', 41, -11, 11, 5); wallZ('lobbyWall', -11, 28, 41, 5); wallZ('lobbyWall', 11, 28, 41, 5); roof('lobbyRoof', 0, 34.5, 11, 6.7, 5); wallX('lobbyFront', 28, -11, 11, 5, [[-5.2, -1.6]], 3.2, .3);
rubble(6.6, 33.6, 4.2, .9, 3.6, .12, { nocover: true }); box('desk', -3.4, 36.6, 2.4, .5, 1.1, { surface: 'wood' }); for (const x of [-7, 7]) for (const z of [31.6, 37.8]) solid('pillar', x, z, .4, .4, 5);
rubble(1.6, 31, 1.3, .8, 1.2, .5); rubble(-9.4, 30.4, 1.2, 1.2, 1.5, .2); box('sofa', 3.4, 38.6, 1.3, .5, .9, { surface: 'wood' });

// ---- B. avenue z -46..28, 36 m between the fronts. Wrecked traffic; a tower's top lies across the road at z -14 with two ways through.
wallX('front', 28, -22, -11, 26, [], 3, .3); wallX('front', 28, 11, 22, 26, [], 3, .3);
for (const s of [1, -1]) wallZ('front', s * 18.3, -46, 28, 26, [], 3, .3);
for (const [x, z, hx, hz] of [[-16.6, 14, 1.4, 5], [16.6, 4, 1.4, 6], [-16.6, -30, 1.4, 5], [16.6, -36, 1.4, 4]]) solid('frontBay', x, z, hx, hz, 9); // shop fronts and porches that step out from the line
car(-6.4, 21, .25); car(4.6, 22.6, -.5); car(9.8, 15.4, 1.35); car(-11.4, 10.6, .1); car(.6, 10.2, 1.9); car(5.4, 3.4, .2); car(-6.6, -.4, -.35); car(12, -5.4, .15); car(-2.4, -23.4, .6); car(8.6, -25, -.2); car(-9.4, -34, 1.2); car(4.2, -37.8, .3); car(13, -30.4, .05);
box('bus', -2, 16.4, 1.3, 5.4, 3.1, { yaw: 1.25 }); box('bus', 10.6, -16.6, 1.3, 5.4, 3.1, { yaw: .3, id: 'busB' }); box('truck', -12, -20.4, 1.3, 3.8, 3, { yaw: -.2 });
rubble(-13.4, -11.4, 4.6, 2.2, 5.4, .1, { nocover: true }); rubble(-1.4, -11.8, 3.6, 2, 4.6, -.08, { nocover: true }); rubble(5, -10.6, 1.2, 1.3, 1.3, .3); rubble(-7.4, -7.4, 1.3, .9, 1.2, .7);
barrier(-10.4, 3, .1); barrier(-2.4, 4.6, -.2); barrier(11.4, 9.6, .3); barrier(1.8, -19.4); barrier(6.4, -31.4, .2); barrier(-4.8, -30.6, -.15); barrier(-1, -41, .1); planter(-13.6, 24, .7, 1.6); planter(13.6, 22, .7, 1.6); planter(13.4, -40, .7, 1.6); planter(-13, -40.6, .7, 1.6);
solid('arcadeFront', -10, -46.2, 8.2, .3, 12); solid('arcadeFront', 10, -46.2, 8.2, .3, 12); solid('arcadeFront', 0, -46.2, 1.9, .3, 9, { y0: 3, part: 'lintel' }); cab('ave', 0, -48.2, 1);

// ---- C. shopping arcade z -56..-98, 6 m high, power off. Shops behind glass fronts on both sides, kiosks and a dead escalator down the middle.
const AH = 6; cab('arc', 0, -54.2, -1); wallX('arcWall', -56, -18, 18, AH, [[-1.9, 1.9]], 3); wallZ('arcWall', -18, -98, -56, AH); wallZ('arcWall', 18, -98, -56, AH); roof('arcRoof', 0, -77, 18, 21.2, AH);
for (const s of [1, -1]) { wallZ('shopFront', s * 9, -96, -58, AH, [[-93, -90.4], [-85, -82.4], [-76, -73.4], [-65, -62.4]], 2.7, .12); for (const z of [-67.5, -78, -88]) wallX('shopWall', z, s > 0 ? 9 : -18, s > 0 ? 18 : -9, AH, [[s > 0 ? 15 : -17, s > 0 ? 17 : -15]], 2.7, .12); }
for (const [x, z] of [[-13.4, -61.6], [13.2, -62], [-13, -72.4], [13.4, -73.4], [-13.6, -82.4], [13, -83], [-13.2, -93], [13.4, -93.4]]) box('shelf', x, z, 1.7, .45, 1.8, { surface: 'wood' });
box('escalator', 0, -72, 1.5, 4.6, 3.4); box('kiosk', -4.6, -64, 1.2, 1.2, 1.15); box('kiosk', 4.4, -80.4, 1.2, 1.2, 1.15); planter(4.6, -66.4, .7, 1.5); planter(-4.6, -74, .7, 1.5); planter(5, -88.6, .7, 1.5); planter(-4.4, -84.6); box('bench', -.4, -80.4, 1.1, .4, .95, { surface: 'wood' }); box('kiosk', -3.4, -90.4, 1.2, 1.2, 1.15); box('secdesk', -14.4, -58.4, 1.6, .5, 1.1);
wallX('arcWall', -98, -22, 22, 14, [[-2, 2]], 3, .3); doors.shutter = { kind: 'shutter', id: 'shutter', x: 0, z: -98, y: 1.5, hx: 2, hz: .12, hy: 1.5, yaw: 0, surface: 'metal' };

// ---- D. plaza z -98..-146, open sky. A dry fountain in the middle, a tram off its rails, market stalls.
for (const s of [1, -1]) wallZ('front', s * 22.2, -146, -98, 26, [], 3, .3);
box('fountain', 0, -121, 3.6, 3.6, 1.1, { surface: 'concrete' }); solid('statue', 0, -121, .9, .9, 6.5); box('tram', -12.4, -117, 1.35, 7.4, 3.2, { yaw: .16 }); box('tram', 11.6, -128.4, 1.35, 7.4, 3.2, { yaw: -.35, id: 'tramB' });
car(9.6, -106.4, .9); car(-9, -132.4, -.4); car(16.6, -116, .1); rubble(17, -138, 3, 2.4, 3.2, .3); rubble(-17.4, -104, 2.6, 2.4, 2.8, -.2);
for (const [x, z, y] of [[-6.4, -105.6, .3], [4.2, -112, 0], [-6, -112.4, -.2], [6.4, -119.6, 1.5], [-5.4, -128, .1], [4, -131.6, 0], [-1.6, -138.4, .15], [12, -140, .2]]) barrier(x, z, y); box('stall', 13.6, -111.4, 1.5, .8, 1.15, { surface: 'wood' }); box('stall', -16.6, -127.6, .8, 1.5, 1.15, { surface: 'wood' }); box('stall', -10.4, -139.6, 1.5, .8, 1.15, { surface: 'wood' }); planter(6.4, -142); planter(-5.6, -143); planter(18.6, -124, .7, 1.8); planter(-19.4, -114, .7, 1.8);
solid('metroFront', -12.1, -146.2, 10.2, .3, 12); solid('metroFront', 12.1, -146.2, 10.2, .3, 12); solid('metroFront', 0, -146.2, 1.9, .3, 9, { y0: 3, part: 'lintel' }); cab('pla', 0, -148.2, 1);

// ---- E. metro ticket hall z -156..-186, 5 m high. The Reaper's arena: pillars it breaks its shots on, gates, booths.
cab('hall', 0, -154.2, -1); wallX('metroWall', -156, -15, 15, 5, [[-1.9, 1.9]], 3); wallZ('metroWall', -15, -186, -156, 5); wallZ('metroWall', 15, -186, -156, 5); roof('metroRoof', 0, -171, 15, 15.2, 5); wallX('metroWall', -186, -15, 15, 5, [[-1.9, 1.9]], 3);
for (const x of [-9, -3.4, 3.4, 9]) for (const z of [-163, -178.6]) solid('metroPillar', x, z, .55, .55, 5, { nocover: false }); for (const x of [-10.4, -6.2, 6.2, 10.4]) box('gate', x, -170.6, 1.5, .5, 1.1); box('booth', -12.4, -166.6, 1.6, 1.5, 2.5); box('booth', 12.4, -174.8, 1.6, 1.5, 2.5); box('machine', 14, -161, .6, 2.2, 2); box('machine', -14, -178, .6, 2.2, 2); box('bench', 6.4, -166.4, 1.1, .4, .95); box('bench', -6.6, -175, 1.1, .4, .95);
cab('liftTop', 0, -188.2, 1);

// ---- F. platform z -196..-222, 4.5 m high. Track pit along the east side with a dead train; the driver's cab has a radio.
cab('liftLow', 0, -194.2, -1); wallX('metroWall', -196, -15, 15, 4.5, [[-1.9, 1.9]], 3); wallZ('metroWall', -8, -222, -196, 4.5); wallX('metroWall', -222, -15, 15, 4.5); roof('metroRoof', 0, -209, 15, 13.2, 4.5); solid('train', 6.4, -209, 1.5, 12.6, 3.6, { surface: 'metal' }); wallZ('metroWall', 15, -222, -196, 4.5);
for (const z of [-202.6, -210, -217.4]) solid('metroPillar', -2.6, z, .4, .4, 4.5); box('bench', -6.8, -206, .4, 1.1, .95); box('bench', -6.8, -214, .4, 1.1, .95); box('radio', -5.6, -220.8, 1, .5, 1.1);

export const layout = {
  id: 1, key: 'blackout', chapter: 1, name: 'Blackout', boxes, covers: coversOf(boxes), doors,
  bounds: { x0: -22, x1: 22, z0: -222, z1: 41 }, start: { p: [4.6, 0, 39.6], yaw: 60 }, navSeeds: [[0, 20], [-3, 34], [0, -60], [0, -101], [0, -160], [0, -200]],
  // cabs that are one place seen from two sides. t: how long the ride lasts
  rides: { security: { from: 'ave', to: 'arc', x: 0, z: -48.2, dz: -6, t: 3.2 }, flood: { from: 'pla', to: 'hall', x: 0, z: -148.2, dz: -6, t: 3.2 }, lift: { from: 'liftTop', to: 'liftLow', x: 0, z: -188.2, dz: -6, t: 9 } },
  zones: [{ id: 'lobby', x0: -11, x1: 11, z0: 28, z1: 42, indoor: true }, { id: 'avenue', x0: -22, x1: 22, z0: -51, z1: 28 }, { id: 'arcade', x0: -22, x1: 22, z0: -98, z1: -51, indoor: true }, { id: 'plaza', x0: -22, x1: 22, z0: -151, z1: -98 }, { id: 'metro', x0: -22, x1: 22, z0: -191, z1: -151, indoor: true }, { id: 'platform', x0: -22, x1: 22, z0: -223, z1: -191, indoor: true }],
  menuCam: [-1, 2.2, 25.5, 9],
  // The lighting module owns this list. Strength per id: src/render/lightdefs.js
  lights: [
    { id: 'lbDesk', zone: 'lobby', type: 'work', p: [-7.6, 3.4, 39.6], t: [-3, .5, 36], color: '#ffb066', key: true }, { id: 'lbHole', zone: 'lobby', type: 'flood', p: [3, 4.8, 36.6], t: [3.4, 0, 38], color: '#8fc4ff', key: true },
    { id: 'avFireN', zone: 'avenue', type: 'fire', p: [-3, 3, 15], t: [-3, 0, 10], color: '#ff6a1c' }, { id: 'avFireS', zone: 'avenue', type: 'fire', p: [10, 3.6, -16], t: [6, 0, -20], color: '#ff6a1c' }, { id: 'avLampW', zone: 'avenue', type: 'flood', p: [-14.6, 7.5, 6], t: [-6, 0, 4], color: '#ffb066', key: true }, { id: 'avLampE', zone: 'avenue', type: 'flood', p: [14.6, 7.5, -22], t: [5, 0, -26], color: '#ff4a30', key: true }, { id: 'avGate', zone: 'avenue', type: 'flood', p: [-5, 6.5, -45], t: [0, 0, -38], color: '#ff4a30', key: true }, { id: 'cabAve', zone: 'avenue', type: 'strip', p: [0, 2.92, -48.2], t: [0, 0, -48.2], color: '#e8f4ff', len: 1.2 },
    { id: 'cabArc', zone: 'arcade', type: 'strip', p: [0, 2.92, -54.2], t: [0, 0, -54.2], color: '#e8f4ff', len: 1.2 }, { id: 'arA', zone: 'arcade', type: 'strip', p: [-13, 5, -61], t: [-13, 0, -61], color: '#ff5a40', len: 1.8 }, { id: 'arB', zone: 'arcade', type: 'flood', p: [0, 5.8, -76], t: [0, 0, -80], color: '#9fd0ff', key: true }, { id: 'arC', zone: 'arcade', type: 'strip', p: [13, 5, -83], t: [13, 0, -83], color: '#58e0ff', len: 1.8 }, { id: 'arD', zone: 'arcade', type: 'wall', p: [3.4, 3.4, -97.4], t: [0, 0, -92], color: '#ff4a30' },
    { id: 'plA', zone: 'plaza', type: 'flood', p: [-20, 9, -108], t: [-6, 0, -116], color: '#ffb066', key: true }, { id: 'plB', zone: 'plaza', type: 'flood', p: [20, 9, -134], t: [6, 0, -128], color: '#8fc4ff', key: true }, { id: 'plC', zone: 'plaza', type: 'flood', p: [5, 7, -145], t: [0, 0, -136], color: '#ff4a30', key: true }, { id: 'cabPla', zone: 'plaza', type: 'strip', p: [0, 2.92, -148.2], t: [0, 0, -148.2], color: '#e8f4ff', len: 1.2 },
    { id: 'cabHall', zone: 'metro', type: 'strip', p: [0, 2.92, -154.2], t: [0, 0, -154.2], color: '#e8f4ff', len: 1.2 }, { id: 'mtA', zone: 'metro', type: 'flood', p: [-8, 4.8, -166], t: [-5, 0, -170], color: '#cfe6ff', key: true }, { id: 'mtB', zone: 'metro', type: 'flood', p: [8, 4.8, -176], t: [5, 0, -172], color: '#ff4a30', key: true }, { id: 'cabTop', zone: 'metro', type: 'strip', p: [0, 2.92, -188.2], t: [0, 0, -188.2], color: '#e8f4ff', len: 1.2 },
    { id: 'cabLow', zone: 'platform', type: 'strip', p: [0, 2.92, -194.2], t: [0, 0, -194.2], color: '#e8f4ff', len: 1.2 }, { id: 'pfA', zone: 'platform', type: 'strip', p: [-2.6, 4.2, -206], t: [-2.6, 0, -206], color: '#cfe6ff', axis: 'z', len: 1.8, flicker: true }, { id: 'pfRadio', zone: 'platform', type: 'work', p: [-7, 2.4, -219], t: [-5.4, .8, -220.6], color: '#ffb066', key: true },
  ],
  objectives: { carbine: { p: [-3.4, 0, 35.6], r: 1.6 }, security: { p: [0, 0, -48.2], r: 1.3 }, locker: { p: [-14.4, 0, -59.6], r: 1.6 }, shutter: { p: [0, 0, -96.6], r: 1.8 }, flood: { p: [0, 0, -148.2], r: 1.3 }, call: { p: [2.5, 0, -185], r: 1.5 }, lift: { p: [0, 0, -188.2], r: 1.3 }, radio: { p: [-5.6, 0, -219.6], r: 1.6 } },
  // [x, z, yawDeg, path?, kind?]. kinds: sentinel (default), scout, hunter, reaper
  squads: {
    first: { guard: [[-3.4, 24.5, 0, , 'broken']] },
    ave1: { patrol: [[-9, 6, 180, [[-9, 6], [-2, 7]]], [8, 7.4, 180, [[8, 7.4], [8, 1]]], [2, -3, 180, [[2, -3], [10, 1]], 'scout']] }, ave2: { alert: [[3.6, -21.6, 180], [-7.4, -24.6, 180], [10, -28.4, 180]] }, ave3: { alert: [[-1, -43, 180], [8, -42, 180], [-9, -43, 180, , 'scout'], [4, -40.4, 180, , 'scout']] },
    help1: { alert: [[-15, -5, 180], [15, -12, 180]] }, help2: { alert: [[-15, -43, 180], [15, -43, 180]] },
    pack1: { alert: [[-3, -78.6, 180, , 'hunter'], [3.4, -84, 180, , 'hunter'], [0, -88, 180, , 'hunter']] }, arc1: { guard: [[2.6, -92, 180], [-13, -86, 180]] }, pack2: { alert: [[-13, -60, 0, , 'hunter'], [13, -66, 0, , 'hunter'], [0, -60, 0, , 'hunter']] }, arc2: { alert: [[-13, -70, 0], [13, -80, 0]] },
    pla1: { guard: [[-5, -115, 180], [7, -117, 180], [0, -128, 180], [12, -104, 180, , 'scout']] }, pla2: { alert: [[-16, -142, 180], [-2, -141, 180], [14, -136, 180], [4, -136, 180, , 'hunter'], [-6, -136, 180, , 'hunter']] }, pla3: { alert: [[-14, -136, 180], [16, -132, 180], [0, -144, 180], [9, -144, 180], [-8, -144, 180, , 'scout']] },
    reaper: { alert: [[0, -159, 180, , 'reaper']] }, met1: { alert: [[-11, -183, 180], [11, -183, 180]] },
  },
};
