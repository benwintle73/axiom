// CHAPTER 6, THE FOUNDRY: a machine factory at night. One flat walking plane (y 0). North is -z.
// Two columns of places. x -35..35: the clearing, the yard, the line, the casting hall. x 100..142: the service drain, returns, the gallery, the street, the offices. Moving between the columns is a cut (ladder, hatch or stair).
import { makeKit, coversOf } from '../kit.js';
const { boxes, box, cont, cont20 } = makeKit();
const solid = (kind, x, z, hx, hz, h, o = {}) => box(kind, x, z, hx, hz, h, { nocover: true, surface: 'concrete', ...o });
const wallX = (kind, z, x0, x1, h, gaps = [], dh = 2.6, t = .2, o = {}) => { let a = x0; for (const [p, q] of [...gaps, [x1, x1]]) { if (p > a) solid(kind, (a + p) / 2, z, (p - a) / 2, t, h, o); if (q > p && h > dh) solid(kind, (p + q) / 2, z, (q - p) / 2, t, h - dh, { y0: dh, part: 'lintel', ...o }); a = q; } };
const wallZ = (kind, x, z0, z1, h, gaps = [], dh = 2.6, t = .2, o = {}) => { let a = z0; for (const [p, q] of [...gaps, [z1, z1]]) { if (p > a) solid(kind, x, (a + p) / 2, t, (p - a) / 2, h, o); if (q > p && h > dh) solid(kind, x, (p + q) / 2, t, (q - p) / 2, h - dh, { y0: dh, part: 'lintel', ...o }); a = q; } };
const roof = (kind, x, z, hx, hz, y, h = .4, o = {}) => solid(kind, x, z, hx, hz, h, { y0: y, part: 'roof', ...o });
const low = (kind, x, z, hx, hz, h, yaw = 0, o = {}) => box(kind, x, z, hx, hz, h, { yaw, ...o });
const rail = (x, z, hx, hz) => box('edge', x, z, hx, hz, 3, { see: true, nocover: true, surface: 'dirt' });
const doors = {}, door = (id, kind, x, z, hx, hz, h, o = {}) => { doors[id] = { kind, id, x, z, y: h / 2, hx, hz, hy: h / 2, yaw: 0, surface: 'metal', ...o }; };

// ---- WOOD z 118..146: the clearing above the plant
export const WOOD = { x0: -26, x1: 26, z0: 118, z1: 146 };
rail(0, 146, 26, .3); rail(-26, 132, .3, 14); rail(26, 132, .3, 14); rail(-19, 117.6, 7, .3); rail(9, 117.6, 17, .3);
box('truck', -9.6, 131, 1.35, 3.9, 2.9, { id: 'ram', nocover: true }); low('log', 3.4, 139.4, 2.4, .32, .62, .3, { surface: 'dirt' }); low('log', -2.8, 141, 1.9, .3, .58, -.5, { surface: 'dirt' }); low('crates', -4.8, 137.4, .9, .7, 1.05, .2); low('crates', 1.8, 135.2, .7, .6, .8, -.3); low('rock', 17, 138, 2.2, 1.7, 1.7, .5, { surface: 'concrete' }); low('rock', -20, 141, 2.6, 1.8, 2.1, -.3, { surface: 'concrete' });
low('trolley', 10.6, 130.6, 1, 2.1, 1.1, .12, { id: 'cargo' }); low('hatch', 1.4, 123.4, .75, .75, .3, 0, { id: 'drain', nocover: true });

// ---- YARD z 62..116: gate at the south, the hall's front at the north. The road runs down x -8
wallX('yardWall', 116, -34, 34, 4.4, [[-11.4, -4.6]], 4.4, .35); wallZ('yardWall', -34, 60, 116, 4.4, [], 3, .35); wallZ('yardWall', 34, 60, 116, 4.4, [], 3, .35);
solid('gatehouse', -1.6, 112.6, 2, 2.6, 3.1, { nocover: false }); solid('tower', 14, 111, 1.1, 1.1, 8.4); solid('tower', -27.6, 76, 1.1, 1.1, 8.4);
cont(-20, 106.6, 'x'); cont(-20, 106.6, 'x', 1); cont(-22.6, 97, 'z'); cont(9.4, 101, 'x'); cont20(19.6, 95.6, 'z'); cont(24.6, 101.4, 'z'); cont(24.6, 101.4, 'z', 1); cont(-14.6, 84, 'x', 0, { yaw: .06 }); cont20(-25.4, 86.6, 'z'); cont(20.6, 78.4, 'x', 0, { yaw: -.05 }); cont(20.6, 78.4, 'x', 1, { yaw: -.05 });
for (const [x, z] of [[.6, 97.6], [-11.6, 94], [3.4, 86.6], [11.4, 84.6], [-4.4, 79.6], [6.4, 74.4], [-13.4, 74.6], [-20.6, 71]]) low('billets', x, z, 1.7, .62, 1.12, x * .011);
for (const [x, z] of [[-1.4, 90.6], [13, 91.6], [-8.6, 70.6], [12.4, 69.6]]) low('cableDrum', x, z, .85, .85, 1.35, z);
for (const [x, z, r] of [[-28, 66.6, 2.4], [28, 66.6, 2.4], [28.4, 87.6, 2.1]]) solid('stack', x, z, r, r, 12);
// front of the hall: two leaves 8 m wide between buttresses
wallX('hallFront', 60.4, -34, 34, 24, [[-4, 4]], 6, .5); for (const x of [-24, -13, 13, 24]) solid('buttress', x, 61.6, .9, .9, 18);
door('main', 'mainDoor', 0, 60.4, 4, .22, 6);

// ---- HALL z -34..60, x -33..33, 24 m high: the line. Four belts run north to south; aisles between them, a way across at three places
export const BELTS = [-23, -8.6, 8.6, 23], CROSS = [36, 12, -14];
wallZ('hallWall', -33.4, -34, 60, 24, [], 3, .4); wallZ('hallWall', 33.4, -34, 60, 24, [[-25.4, -23]], 2.6, .4); wallX('hallWall', -34.4, -34, 34, 24, [[-13, 13], [23, 33]], 9, .4); roof('hallRoof', 0, 13, 34, 47.6, 24, .6);
for (const x of BELTS) { let a = 53; for (const c of [...CROSS, null]) { const b = c === null ? -27 : c + 1.7; box('belt', x, (a + b) / 2, 1.5, (a - b) / 2, 1.05, { id: 'belt' + x + '_' + Math.round(a), nocover: false }); a = c - 1.7; } }
for (const x of [-15.8, 15.8]) for (const z of [48, 28, 4, -6, -24]) solid('pier', x, z, .7, .7, 24, { nocover: false });
solid('press', -23, 22.6, 2.5, 2.6, 10.5, { id: 'press' }); solid('press', 8.6, 24.6, 2.3, 2.4, 9, { id: 'press2' }); solid('press', -8.6, -2, 2.3, 2.4, 9, { id: 'press3' }); solid('tundish', 23, -1.6, 2.7, 3, 6.4, { id: 'tundish' });
for (const [x, z, y] of [[0, 45.4, 0], [-1.6, 24.4, .1], [1.8, 3.2, -.1], [-1, -22, 0], [-29.4, 42, 1.57], [29.6, 30, 1.57], [-29.4, 4, 1.57], [29.4, -12.6, 1.57], [15.8, 38.2, 0], [-15.8, 16.6, 0], [15.8, 15.4, 0]]) low('bins', x, z, 1.25, .7, 1.15, y);
for (const [x, z] of [[-30.6, 28.6], [30.8, 46], [30.8, 8]]) low('cabinet', x, z, .5, 1.5, 2.1, 0);
solid('hatchIn', -30.4, 52.4, .8, .8, .3, { id: 'fromDrain' }); solid('ladder', -32.6, -28.4, .3, .5, 6, { id: 'toBus' });

// ---- CAST z -100..-35, x -34..34, 40 m high: the pit under its lid, the quench tank under its plate, and Bay Two down the east side
wallZ('castWall', -34.4, -101, -34, 40, [], 3, .4); wallZ('castWall', 34.4, -101, -34, 40, [], 3, .4); wallX('castWall', -100.8, -34, 34, 40, [[24, 33]], 7.4, .4); roof('castRoof', 0, -67.6, 34.6, 33.6, 40, .6);
export const PIT = { x0: -15, x1: 15, z0: -66, z1: -44 }, PLATE = { x0: -13, x1: 9, z0: -93, z1: -77 };
for (const z of [-42, -54, -66, -78, -90]) solid('arch', 21.6, z, .8, .8, 40, { nocover: false }); // the bay lies beyond these
// alcoves in both long walls, each with a shutter AXIOM can drop
export const ALCOVES = { left: [[-32.6, -50], [-32.6, -66], [-32.6, -82]], right: [[18.6, -48], [18.6, -60], [18.6, -84]] };
for (const [x, z] of ALCOVES.left) for (const s of [2.6, -2.6]) solid('alcove', -31.4, z + s, 2.6, .5, 4.6, { nocover: false });
ALCOVES.left.forEach(([x, z], i) => door('aL' + i, 'shutter', -29, z, .14, 2.1, 4.4)); ALCOVES.right.forEach(([x, z], i) => { solid('mold', 19.4, z - 2.5, 1.5, .5, 3, { nocover: false }); solid('mold', 19.4, z + 2.5, 1.5, .5, 3, { nocover: false }); door('aR' + i, 'shutter', 17.8, z, .14, 2, 3); });
for (const [x, z, y] of [[-21, -44, .2], [-20.6, -73, -.1], [4, -71.6, 0], [-20, -92, .1], [14, -96, 0], [-6, -39.4, 0], [14.6, -39, .1]]) low('ingots', x, z, 1.7, .8, 1.25, y); solid('coil', -24.4, -58, .8, .8, 3.4, { id: 'coilL', nocover: false }); solid('coil', 13.4, -73.4, .8, .8, 3.4, { id: 'coilR', nocover: false });
// Bay Two: rails at x 28.6. The train's wagons, and what was tipped out of them
export const TRAIN = { x: 28.6, loco: -93, wagons: [-86.6, -80, -73.4, -66.8, -60.2, -53.6] };
solid('loco', TRAIN.x, TRAIN.loco, 1.3, 2.9, 2.7, { id: 'loco' }); TRAIN.wagons.forEach((z, i) => solid('wagon', TRAIN.x, z, 1.35, 2.8, 1.5, { id: 'wagon' + i })); solid('legs', 27.4, -42, 3.2, 2.6, 2.6, { id: 'legs' });
door('bay', 'bayShutter', 28.5, -100.8, 4.5, .2, 7.4);

// ---- DRAIN x 108..142, z 66..146: water to the ankle. A bend, a chamber with three valves, a long run with gratings, the ladder
const dw = 'drainWall', DH = 3.6; wallX(dw, 146.2, 111, 119, DH, [], 3, .3); wallZ(dw, 111.2, 122, 146, DH, [], 3, .3); wallZ(dw, 118.8, 126, 146, DH, [], 3, .3); roof('drainRoof', 115, 136, 4.2, 10.4, DH);
wallX(dw, 126, 118.8, 122, DH, [], 3, .2); wallX(dw, 126, 122, 133, DH, [], 3, .2); wallX(dw, 104, 111, 137, DH + 1.4, [[130.4, 134.8]], DH, .3); wallZ(dw, 111.2, 104, 122, DH + 1.4, [], 3, .3); wallZ(dw, 137, 104, 126, DH + 1.4, [], 3, .3); wallX(dw, 126, 133, 137, DH + 1.4, [], 3, .3); roof('drainRoof', 124, 115, 13.4, 11.4, DH + 1.4);
for (const [x, z] of [[118.6, 118.8], [118.6, 110.6], [126, 118.8], [126, 110.6]]) solid('pier2', x, z, .55, .55, DH + 1.4, { nocover: false }); low('pipes', 122.2, 114.6, 1.6, .5, 1.15); low('pipes', 131.4, 116.4, .5, 1.8, 1.15); low('sludge', 114, 107.4, 1.2, .8, .95, .3, { surface: 'concrete' });
wallZ(dw, 130.2, 74, 104, DH, [[84.4, 87.4]], 2.2, .2); wallZ(dw, 135, 66, 104, DH, [], 3, .3); wallX(dw, 66, 122, 135, DH, [], 3, .3); wallX(dw, 74, 122, 130.2, DH, [], 3, .2); wallZ(dw, 122, 66, 74, DH, [], 3, .3); roof('drainRoof', 132.6, 88, 2.7, 16.4, DH); roof('drainRoof', 128.4, 70, 6.8, 4.3, DH);
wallX(dw, 83.6, 125.4, 130.2, 2.8, [], 3, .15); wallX(dw, 88.2, 125.4, 130.2, 2.8, [], 3, .15); wallZ(dw, 125.4, 83.6, 88.2, 2.8, [], 3, .15); roof('drainRoof', 127.8, 85.9, 2.5, 2.5, 2.8); // a pump room to hide in
low('pipes', 133.9, 97.4, .5, 1.6, 1.15); low('pipes', 131.3, 92, .5, 1.4, 1.15); low('pipes', 134, 80, .5, 1.6, 1.15); solid('ladder', 123, 70, .3, .5, DH, { id: 'drainUp' }); low('pump', 126.6, 85.9, .5, .9, 1.2, 0, { nocover: true });

// ---- RETURNS x 100..138, z 26..62: the belt from the yard, the scanner, racks of the dead with tickets on
const rw = 'retWall', RH = 6; wallX(rw, 62.2, 100, 138, RH, [[104, 107.6]], 3, .3); wallX(rw, 26, 100, 138, RH, [[128, 130.6]], 2.6, .3); wallZ(rw, 100, 26, 62, RH, [], 3, .3); wallZ(rw, 138, 26, 62, RH, [], 3, .3); roof('retRoof', 119, 44, 19.4, 18.6, RH);
box('belt', 105.8, 53, 1.1, 6.6, .95, { id: 'inBelt' }); solid('scanner', 105.8, 56.4, 1.9, .5, 1.2, { y0: 2.3, part: 'scanner' });
for (const z of [56.4, 49.6, 42.8, 36]) for (const [x, hx] of [[115, 4.2], [128.4, 4.6]]) box('rack', x, z, hx, .62, 3.2, { id: 'rack' }); low('bins', 108.4, 36.6, 1.2, .7, 1.15, .2); low('bins', 121.6, 31, 1.2, .7, 1.15, 0); low('bins', 134.6, 46.2, .7, 1.2, 1.15); solid('closet', 102.4, 32.6, 1.9, .15, 2.8, { part: 'wall' }); low('lockers', 100.8, 29, .4, 1.8, 2, 0, { nocover: true });
door('retDoor', 'steelDoor', 129.3, 26, 1.3, .1, 2.6);

// ---- STREET x 100..142, z -30..22: a corridor with a round window, the street indoors, the dormitories behind it
const SW = 'setWall', SH = 9; wallZ('corrWall', 100, -30, 22, 3, [], 3, .2); wallZ(SW, 104, -30, 22, SH, [[-1.1, 1.1]], 2.5, .2); wallX('corrWall', 22, 100, 104, 3, [], 3, .2); wallX('corrWall', -30, 100, 142, SH, [], 3, .25); roof('corrRoof', 102, -4, 2.1, 26, 3, .3);
wallX(SW, 22, 104, 142, SH, [], 3, .25); wallZ(SW, 142, -30, 22, SH, [], 3, .25); roof('setRoof', 123, -4, 19.2, 26.2, SH);
door('set', 'roundDoor', 104, 0, .08, 1.1, 2.5);
// two rows of fronts: [x0, x1, z of the face, side]. Nothing stands behind them
export const FRONTS = [[107, 114, 9.6, 1, 'house'], [115, 122, 9.6, 1, 'store'], [123, 130, 9.6, 1, 'house'], [131, 138, 9.6, 1, 'diner'], [109, 116, -9.6, -1, 'house'], [117, 124, -9.6, -1, 'house'], [125, 132, -9.6, -1, 'laundry']];
for (const [a, b, z, s] of FRONTS) solid('front', (a + b) / 2, z + s * .3, (b - a) / 2, .3, 5.6); for (const z of [9.9, -9.9]) solid('front', z > 0 ? 105.5 : 106.6, z, z > 0 ? 1.5 : 2.4, .15, 5, { part: 'side' }); solid('front', 140, 9.9, 2, .15, 5, { part: 'side' }); solid('front', 114.5, 10.2, .5, .1, 4, { part: 'gate' }); solid('front', 122.5, 10.2, .5, .1, 4, { part: 'gate' }); solid('front', 130.5, 10.2, .5, .1, 4, { part: 'gate' }); solid('front', 116.5, -10.2, .5, .1, 4, { part: 'gate' }); solid('front', 124.5, -10.2, .5, .1, 4, { part: 'gate' });
low('hedge', 110.5, 8, 2.8, .4, 1.1, 0, { surface: 'leaves' }); low('hedge', 126.5, 8, 2.8, .4, 1.1, 0, { surface: 'leaves' }); low('hedge', 120.5, -8, 2.8, .4, 1.1, 0, { surface: 'leaves' }); box('busStop', 118.6, 6.6, 1.7, .5, 2.4, { see: true, nocover: true }); box('car', 134.6, 3.6, 2.2, .95, 1.4, { id: 'setcar' }); solid('mailbox', 112.6, 5.6, .28, .28, 1.2); solid('hydrant', 128.8, -5.6, .2, .2, .75);
wallX('dormWall', -20, 104, 142, 3, [[134.4, 137.4]], 2.4, .2); roof('dormRoof', 123, -25, 19, 4.9, 3, .3); for (const x of [107, 112, 117, 122, 127]) { solid('bunk', x, -28.6, 1.9, 1, 1.9); }
door('dorm', 'steelDoor', 135.9, -20, 1.5, .08, 2.4);

// ---- BUS x 100..140, z -46..-36: the gallery where the power comes in. Copper down both sides, eight switches on the end wall
const bw = 'busWall'; wallX(bw, -36, 100, 140, 4.6, [], 3, .25); wallX(bw, -46, 100, 140, 4.6, [], 3, .25); wallZ(bw, 100, -46, -36, 4.6, [], 3, .25); wallZ(bw, 140, -46, -36, 4.6, [], 3, .25); roof('busRoof', 120, -41, 20.3, 5.3, 4.6, .3);
for (const s of [1, -1]) for (const [x, h] of [[109.5, 5.5], [122.5, 6]]) solid('busbar', x, -41 + s * 3.4, h, .75, 2.4, { id: 'bar' }); solid('switchgear', 138.9, -41, .8, 4.2, 3.2, { id: 'labels' }); solid('ladder', 100.8, -44, .5, .3, 3, { id: 'busDown' }); low('cabinet', 101.2, -38, .7, 1, 2);

// ---- SCREENS x 104..126, z -76..-58: what is left of the offices, in the morning. The east wall and part of the floor are gone
const ow = 'offWall'; wallX(ow, -76, 104, 122, 5.2, [], 3, .25); wallX(ow, -58, 104, 118, 5.2, [[106, 107.6]], 2.4, .25); wallZ(ow, 104, -76, -58, 5.2, [], 3, .25); rail(123.4, -67, .2, 9.2); rail(120, -58, 3, .2); roof('offRoof', 111, -67, 7.4, 9.4, 5.2, .35);
low('desks', 113.4, -70, 1.6, .7, .8, .1); low('desks', 114.6, -63.4, 1.6, .7, .8, -.25); low('rubble', 119.4, -73.4, 1.6, 1.2, .9, .4, { surface: 'concrete' }); low('rubble', 119, -60.6, 1.3, .9, .7, -.3, { surface: 'concrete' });

const S = 'stalker', H = 'hunter', C = 'scout', B = 'broken';
export const ceil = (x, z) => x < 60 ? z > 60 ? 30 : z > -34 ? 24 : 40 : z > 104 && z < 126 ? 5 : z > 66 ? 3.6 : z > 24 ? 6 : z > -20 ? 9 : z > -30 ? 3 : z > -50 ? 4.6 : 5.2;
const red = '#ff3a1c', hot = '#ff9a3c', sod = '#ffb45c', cold = '#cfe4ff', white = '#eef4ff';
const L = []; const lamp = (id, zone, type, p, t, color, o = {}) => L.push({ id, zone, type, p, t, color, ...o });
// clearing: one red-shaded hand lamp, the glow of the plant below
lamp('wdLamp', 'wood', 'glow', [-4.8, 1.35, 137.4], [-3, .3, 136], '#ffb066', { I: 46, r: 17 }); lamp('wdTruck', 'wood', 'glow', [-9.6, 1.5, 126.6], [-9.6, 0, 122], '#ffd9a0', { I: 24, r: 13 }); lamp('wdHatch', 'wood', 'glow', [1.4, .7, 123.4], [1.4, 0, 122.6], '#8fd0ff', { I: 5, r: 5 });
// yard: sodium on the walls, two searchlights, hot light from the door
for (const [i, x, z, tx, tz] of [[0, -33, 104, -24, 101], [1, -33, 80, -23, 78], [2, 33, 92, 23, 90], [3, 33, 72, 23, 72], [4, -13, 60.9, -11, 68], [5, 13, 60.9, 11, 68]]) lamp('yd' + i, 'yard', 'flood', [x, i > 3 ? 11 : 6.4, z + (i > 3 ? 1.4 : 0)], [tx, 0, tz], sod, { I: 360, r: 34, sh: i < 4 ? 2 : 1, key: i < 2 });
lamp('ydGate', 'yard', 'wall', [-1.6, 3.3, 109.8], [-3, 0, 107], cold, { I: 34, r: 13 }); lamp('ydS1', 'yard', 'search', [14, 9.2, 111], [2, 0, 92], white, { sweep: [13, 9, .21, .17] }); lamp('ydS2', 'yard', 'search', [-27.6, 9.2, 76], [-4, 0, 80], white, { sweep: [11, 12, .18, .23] }); lamp('ydDoor', 'yard', 'cove', [0, 5.4, 63.4], [0, 0, 70], hot, { I: 120, r: 22, o: 80 }); lamp('ydSt', 'yard', 'glow', [28, 12.4, 66.6], [26, 8, 72], red, { I: 60, r: 22 });
// the line: deep red work light over the belts, white where the arms weld, orange where the metal runs. pw 'line' burns until the stop; pw 'stop' is what is left then
for (const x of [-16, 0, 16]) for (const z of [46, 20, -8]) lamp(`hl${x}_${z}`, 'hall', 'bay', [x, 13.4, z], [x, 0, z], red, { pw: 'line', I: x ? 780 : 900, r: 32, o: 62, key: !x, vol: .62 });
for (const [i, x, z] of [[0, -30, 34], [1, 30, 20], [2, -30, -14], [3, 30, -18], [4, 0, 58]]) lamp('hw' + i, 'hall', 'wall', [x ? Math.sign(x) * 32.6 : 0, 4.6, z], [x * .84, 0, x ? z : 52], sod, { pw: 'line', I: 70, r: 18 });
lamp('hTun', 'hall', 'glow', [23, 5.4, 2.6], [20, 1, 6], hot, { pw: 'line', I: 170, r: 24 }); lamp('hPr1', 'hall', 'glow', [-23, 3, 19.4], [-19, 1, 16], hot, { pw: 'line', I: 80, r: 17 }); lamp('hPr2', 'hall', 'glow', [8.6, 3, 21.4], [5, 1, 18], hot, { pw: 'line', I: 60, r: 15 }); lamp('hPr3', 'hall', 'glow', [-8.6, 3, -5], [-4, 1, -8], hot, { pw: 'line', I: 60, r: 15 });
for (const [i, x, z] of [[0, -23, 44], [1, 8.6, 6], [2, 23, 26], [3, -8.6, 26]]) lamp('hArc' + i, 'hall', 'glow', [x, 2.3, z], [x + 2, 0, z], '#bfe0ff', { pw: 'line', I: 60, r: 14, flicker: 'fail' });
for (const [i, x, z] of [[0, -23, 30], [1, -8.6, 46.6], [2, 8.6, 31.6], [3, 23, 17.4], [4, -23, -6], [5, 8.6, -4], [6, -8.6, 6], [7, 23, -20.6]]) lamp('hT' + i, 'hall', 'cove', [x, 4.1, z], [x, 0, z], '#dcebff', { pw: 'line', I: 210, r: 11, o: 58, i: 20 });
for (const [i, x, z] of [[0, -16, 30], [1, 16, 30], [2, -16, -10], [3, 16, -10], [4, 0, -28]]) lamp('hStop' + i, 'hall', 'bay', [x, 12, z], [x, 0, z], '#ff1408', { pw: 'stop', I: 700, r: 32, o: 64 });
// casting hall
for (const [i, x, z] of [[0, -20, -48], [1, 4, -56], [2, -20, -84], [3, 4, -86]]) lamp('cs' + i, 'cast', 'bay', [x, 19, z], [x, 0, z], red, { pw: 'line', I: 1500, r: 42, o: 58, key: i === 1 });
lamp('csLad', 'cast', 'glow', [-2, 17, -84], [-2, 0, -84], hot, { I: 900, r: 46 }); lamp('csBayA', 'cast', 'wall', [33.4, 5, -56], [27, 0, -56], cold, { I: 110, r: 20 }); lamp('csBayB', 'cast', 'wall', [33.4, 5, -84], [27, 0, -84], cold, { I: 110, r: 20 }); lamp('csPit', 'cast', 'cove', [0, -6, -55], [0, 10, -55], '#6fb8ff', { pw: 'pit', I: 1300, r: 46, o: 70 }); for (const [i, x, z] of [[0, -28, -58], [1, 14, -46], [2, -10, -97]]) lamp('csStop' + i, 'cast', 'bay', [x, 15, z], [x * .8, 0, z], '#ff1408', { pw: 'stop', I: 800, r: 40, o: 62 });
// drain
lamp('drIn', 'drain', 'cove', [115, 3.5, 142.6], [115, 0, 142], '#9fc4e8', { I: 90, o: 36, i: 12, r: 11, vol: 1.6 }); lamp('drV', 'drain', 'wall', [111.8, 3.4, 113], [115, 0, 113], red, { I: 30, r: 13, flicker: 'breathe' }); lamp('drV2', 'drain', 'wall', [136.4, 3.4, 121], [132, 0, 119], hot, { I: 34, r: 12, flicker: 'fail' }); for (const [i, z] of [98, 90, 80, 72].entries()) lamp('drG' + i, 'drain', 'cove', [132.6, 3.5, z], [132.5, 0, z - .6], i % 2 ? hot : '#ff6a3a', { I: 80, o: 34, i: 12, r: 10, vol: 1.6 }); lamp('drPump', 'drain', 'glow', [126.4, 1.9, 87.6], [127.6, .3, 86], '#9dff9a', { I: 5, r: 5 }); lamp('drUp', 'drain', 'cove', [123.6, 3.5, 70], [124, 0, 70], hot, { I: 110, o: 40, i: 14, r: 10, vol: 1.4 });
// returns
lamp('rtScan', 'returns', 'glow', [105.8, 2.1, 56.4], [105.8, 0, 56.4], '#6fd0ff', { I: 22, r: 8 }); for (const [i, x, z] of [[0, 109.4, 46], [1, 121.6, 53], [2, 121.6, 39.4], [3, 134.4, 33]]) lamp('rt' + i, 'returns', 'bay', [x, 5.4, z], [x, 0, z], i === 2 ? red : '#ffd9a0', { I: 190, r: 18, o: 66, flicker: i === 1 ? 'fail' : '', key: !i }); lamp('rtExit', 'returns', 'wall', [129.3, 3.1, 26.5], [129.3, 0, 29], red, { I: 22, r: 9 });
// street: a grid of white lamps pretending to be noon
for (const [i, x, z] of [[0, 112, 0], [1, 123, 0], [2, 134, 0]]) lamp('st' + i, 'street', 'bay', [x, 8.4, z], [x, 0, z], '#fff4e2', { I: 620, r: 24, o: 74, key: i === 1 }); lamp('stCor', 'street', 'strip', [102, 2.9, 10], [102, 0, 10], '#dfe9ff', { I: 14, axis: 'z' }); lamp('stCor2', 'street', 'strip', [102, 2.9, -12], [102, 0, -12], '#dfe9ff', { I: 14, axis: 'z', flicker: 'fail' }); for (const x of [109.5, 119.5, 129.5]) lamp('stDm' + x, 'street', 'wall', [x, 2.7, -20.5], [x, 0, -25], '#ffcf94', { I: 24, r: 12 }); lamp('stStore', 'street', 'glow', [118.5, 2.4, 9], [118.5, 0, 6], '#ffd08a', { I: 14, r: 8 });
// gallery
for (const x of [106, 116, 126]) lamp('bs' + x, 'bus', 'strip', [x, 4.4, -41], [x, 0, -41], '#ffcf94', { I: 26, r: 12, len: 1.6 }); lamp('bsLab', 'bus', 'wall', [137.2, 3.9, -41], [138, 1.4, -41], '#ffe6c0', { I: 30, r: 9 }); lamp('bsCu', 'bus', 'glow', [122, 1.2, -41], [122, 0, -41], '#6fa8ff', { I: 8, r: 10, flicker: 'breathe' });
// morning
lamp('ofDawn', 'screens', 'cove', [126, 4, -67], [108, 1, -67], '#ffb98a', { I: 420, o: 60, i: 20, r: 26 }); lamp('ofScr', 'screens', 'cove', [105.2, 2.6, -67], [112, 1, -67], '#8fc4ff', { I: 60, o: 88, i: 40, r: 13 });

const Z = (id, x0, x1, z0, z1, indoor = true) => ({ id, x0, x1, z0, z1, indoor });
export const layout = {
  id: 6, busy: { glow: .7 }, alive: { wind: [.62, .78], haze: .45, lamps: ['bay', 'cove'], guns: { wood: [{ a: [-190, 42, 250], b: [-60, 46, 330] }, { a: [210, 44, 210], b: [120, 48, 320] }] }, papers: [[-31, 31, 63, 113]],
    cables: [{ p: [121.3, 5.9, 52.6], len: 1.7, live: 1 }, { p: [109, 5.9, 45], len: 1.2 }, { p: [116.4, 3.55, 131], len: 1.3 }, { p: [133.4, 3.55, 89], len: 1.1, live: 1 }, { p: [31.6, 4.2, 104.6], len: 1.5, live: 1 }],
    pigeons: [{ at: [-5.4, 99.6], r: 2.4, n: 10, over: [22, 17, 62] }, { at: [15.4, 88.4], r: 1.5, n: 6, over: [30, 17, 60] }], swim: .15, swimIn: [111, 137, 66, 146], rats: [{ at: [114, 107.4], n: 2, r: .6, y: .95, hole: [111.8, 112] }, { at: [126.6, 85.9], n: 2, r: .4, y: 1.2, hole: [129.6, 88] }, { at: [136.4, 57.6], n: 2, hole: [137.2, 47] }],
    flee: [{ path: [[131.4, 119.6], [128.6, 113.4], [120.6, 121.2], [115, 125], [114.4, 141]], n: 11, w: .9 }] }, folk: G => import('../../people/foundry.js').then(m => m.createCrowd(G)), key: 'foundry', chapter: 6, name: 'The Foundry', place: 'Regional Manufacturing', boxes, covers: coversOf(boxes), doors, ceil,
  bounds: { x0: -35, x1: 143, z0: -102, z1: 147 }, start: { p: [-1, 0, 137], yaw: 0 }, navSeeds: [[0, 132], [0, 105], [0, 30], [0, -40], [115, 140], [112, 46], [102, 0], [120, 0], [120, -41], [112, -67], [112, -24]], rides: {},
  zones: [Z('wood', -35, 35, 117, 148, false), Z('yard', -35, 35, 60, 117, false), Z('hall', -35, 35, -34.4, 60), Z('cast', -35, 35, -102, -34.4), Z('drain', 100, 143, 65, 148), Z('returns', 99, 143, 24, 65), Z('street', 99, 143, -31, 24), Z('bus', 99, 143, -48, -31), Z('screens', 99, 143, -102, -48)],
  groups: [{ zones: ['wood', 'yard'], split: 117 }, { zones: ['hall', 'cast'], split: -34.4 }, { zones: ['drain'], split: -1e4 }, { zones: ['returns'], split: -1e4 }, { zones: ['street'], split: -1e4 }, { zones: ['bus'], split: -1e4 }, { zones: ['screens'], split: -1e4 }],
  env: { wood: [0, 2, 130], yard: [2, 3, 88], hall: [0, 3, 20], cast: [2, 4, -60], drain: [123, 1.8, 112], returns: [111, 2, 46], street: [120, 2, 0], bus: [116, 1.8, -41], screens: [112, 1.8, -67] },
  regions: [{ id: 'line', x0: -35, x1: 35, z0: -102, z1: 60 }, { id: 'stop', x0: -900, x1: -899, z0: 0, z1: 1 }, { id: 'pit', x0: -902, x1: -901, z0: 0, z1: 1 }], lit: ['wood', 'yard', 'returns', 'street', 'bus', 'screens'], power: { hall: 'line', cast: 'line' }, envLit: ['hall', 'cast'], menuCam: [2, 2.1, 142, 5], lights: L,
  objectives: { gate: { p: [-6.8, 0, 131], r: 1.8 }, drain: { p: [1.4, 0, 124.8], r: 1.7 }, cargo: { p: [8.6, 0, 130.6], r: 1.8 }, main: { p: [0, 0, 61.6], r: 3 }, press: { p: [-19.6, 0, 22.6], r: 1.7 }, tundish: { p: [19.3, 0, -1.6], r: 1.7 }, up: { p: [-31.4, 0, -28.4], r: 1.6 }, labels: { p: [136.6, 0, -41], r: 2 }, bar: { p: [121, 0, -41], r: 1.7 }, stair: { p: [32.2, 0, -24.2], r: 1.6 }, window: { p: [102.6, 0, 0], r: 1.5 }, bay: { p: [25, 0, -70], r: 3 }, train: { p: [25.6, 0, -54], r: 2.2 }, wall: { p: [107.6, 0, -67], r: 2.6 } },
  // where a cut puts you down: [x, z, yawDeg]
  arrive: { yard: [-8, 103, 0], drain: [115, 142, 0], returns: [105, 40, 180], hallS: [0, 57.4, 0], hallD: [-28.6, 52, -90], hallR: [-31, 44, -90], bus: [102.6, -42, -90], hallB: [-30.6, -26.6, -110], street: [102, -20, 180], hallC: [31, -24.2, 90], screens: [112, -61, 60] },
  valves: [{ id: 'v1', p: [112.4, 0, 118.4] }, { id: 'v2', p: [135.8, 0, 110] }, { id: 'v3', p: [122, 0, 105.2] }],
  steam: [[118.8, 124.4, 'v1'], [132.6, 105.6, 'v2'], [132.6, 102.4, 'v3']],
  // [x, z, yawDeg, path?, kind?]
  squads: {
    y0: { alert: [[-4, 92, 180], [6, 95, 180], [-13, 90, 180]] }, y1: { alert: [[-20, 78, 180, , H], [14, 82, 180, , H], [2, 82, 180]] }, y2: { alert: [[0, 70, 180], [-10, 67, 180], [10, 66, 180], [0, 80, 180, , C]] }, y3: { alert: [[-2, 58, 180, , H], [2, 57, 180, , H], [0, 54, 180]] }, y4: { alert: [[-24, 68, 180], [24, 71, 180], [8, 63, 180, , H]] },
    d0: { alert: [[133.6, 122, 90, , S]] }, d1: { patrol: [[132.6, 78, 180, [[132.6, 78], [132.6, 98]], C]] },
    r0: { patrol: [[121.6, 58, 0, [[121.6, 58], [121.6, 34]], , [{ do: 'scan', at: [116.4, 53], yaw: 180, d: 2.8, w: 3.4, h: 2.4, y: 1.5, t: 11 }, { do: 'scan', at: [127, 46.2], yaw: 0, d: 2.8, w: 3.2, h: 2.4, y: 1.5, t: 9 }, { do: 'look', at: [116.6, 39.5], yaw: 180, d: 2.7, w: 2.6, t: 8 }]], [109, 33, -90, [[109, 33], [133, 33]]], [134.4, 56, 0, [[134.4, 56], [134.4, 33]], , [{ do: 'look', at: [131, 53], yaw: 180, d: 2.8, w: 2.4, t: 8 }, { do: 'scan', at: [130, 39.5], yaw: 0, d: 2.9, w: 3, h: 2.4, y: 1.5, t: 11 }]]] },
    l0: { patrol: [[0, 40, 0, [[0, 40], [0, 14]], , [{ do: 'scan', at: [-4.6, 40.6], yaw: 90, d: 2.7, w: 2.6, h: 1.1, y: 1.35, t: 9 }, { do: 'scan', at: [4.4, 18.6], yaw: -90, d: 2.8, w: 2.6, h: 1.1, y: 1.35, t: 11 }]], [-15.8, 42, 0, [[-17.6, 42], [-17.6, 10]]], [17.6, 30, 180, [[17.6, 6], [17.6, 34]], , [{ do: 'look', at: [18.9, 28.4], yaw: -90, d: 2.7, w: 2.4, y: 1.3, t: 9 }, { do: 'scan', at: [18.8, 8.4], yaw: -90, d: 2.8, w: 2.6, h: 1.1, y: 1.35, t: 10 }]], [-29, 10, 0, [[-28.4, 24], [-28.4, -10]], , [{ do: 'scan', at: [-27.2, 7.6], yaw: -90, d: 2.8, w: 2.6, h: 1.1, y: 1.35, t: 11 }, { do: 'look', at: [-27.2, -8.6], yaw: -90, d: 2.8, w: 2.4, y: 1.3, t: 8 }]], [2.6, -10, 180, [[3, -20], [3, 6]]]] },
    l1: { alert: [[-4, 10, 180, , H], [4, 10, 180, , H]] }, l2: { alert: [[-2, -26, 180], [2, -28, 180], [14, -26, 180, , C]] }, l3: { alert: [[28.6, 14, 0], [28.6, -20, 180, , H]] }, l4: { alert: [[-28, 38, 0], [-28, -4, 180, , H], [-14, -28, 180]] },
    u0: { alert: [[-4.8, 34, 180, , B], [4.8, 30, 180, , B], [-4.8, 14, 180, , B]] }, u1: { alert: [[4.8, -10, 180, , B], [-4.8, -16, 180, , B], [13, 10, 180, , B]] },
    s0: { guard: [[138, -4, 90], [138, -2, 90], [138, 0, 90], [138, 2, 90], [138, 4, 90]] },
  },
  caches: [[-24, 111], [24, 90], [-28.6, 72], [6.4, 65.6], [127.2, 84.6], [112.6, 106.4], [136.4, 60], [101.6, 28.4], [-31, 20], [31, 36], [31, -4], [-20, -30.6], [-31.6, -50], [-31.6, -82], [19.2, -97.4]],
};
