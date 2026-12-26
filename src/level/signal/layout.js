// CHAPTER 7: a snow field, a house, a hut on a hill, and what is under the house. North is -z. The ground of the field is not flat: height.js.
// x -60..64: the field (z -4..160) and the house (z -42..-4). x 104..136: the archive. Moving between the two is a cut on the stairs.
import { makeKit, coversOf } from '../kit.js'; import { Field } from '../field.js'; import { land, POLES, POLES2, PATH, HILL, STONES, CREEK, along } from './height.js';
const { boxes, box } = makeKit();
const solid = (kind, x, z, hx, hz, h, o = {}) => box(kind, x, z, hx, hz, h, { nocover: true, surface: 'wood', ...o });
const wallX = (kind, z, x0, x1, h, gaps = [], dh = 2.1, t = .12, o = {}) => { let a = x0; for (const [p, q] of [...gaps].sort((m, n) => m[0] - n[0]).concat([[x1, x1]])) { if (p > a) solid(kind, (a + p) / 2, z, (p - a) / 2, t, h, o); if (q > p && h > dh) solid(kind, (p + q) / 2, z, (q - p) / 2, t, h - dh, { ...o, y0: (o.y0 || 0) + dh, part: 'lintel' }); a = q; } };
const wallZ = (kind, x, z0, z1, h, gaps = [], dh = 2.1, t = .12, o = {}) => { let a = z0; for (const [p, q] of [...gaps].sort((m, n) => m[0] - n[0]).concat([[z1, z1]])) { if (p > a) solid(kind, x, (a + p) / 2, t, (p - a) / 2, h, o); if (q > p && h > dh) solid(kind, x, (p + q) / 2, t, (q - p) / 2, h - dh, { ...o, y0: (o.y0 || 0) + dh, part: 'lintel' }); a = q; } };
const roof = (kind, x, z, hx, hz, y, h = .3, o = {}) => solid(kind, x, z, hx, hz, h, { y0: y, part: 'roof', ...o });
const low = (kind, x, z, hx, hz, h, yaw = 0, o = {}) => box(kind, x, z, hx, hz, h, { yaw, nocover: true, surface: 'wood', y0: o.on ?? land(x, z) - .1, ...o });
const rail = (x, z, hx, hz) => box('edge', x, z, hx, hz, 14, { y0: -3, see: true, nocover: true, surface: 'snow' });
const doors = {}, leaf = (id, x, z, hx, hz, o = {}) => { doors[id] = { kind: 'leaf', id, x, z, y: 1.05 + (o.y0 || 0), hx, hz, hy: 1.05, yaw: 0, surface: 'wood', ...o }; };
// a window: a sill below, a pane that stops a body and lets light through. The gap itself is cut by the wall call
export const WINDOWS = []; const win = (kind, side, at, a, b, y0 = .95, y1 = 2.1, o = {}) => { const c = (a + b) / 2, h = (b - a) / 2, p = side === 'x' ? [c, at, h, .12] : [at, c, .12, h], q = o.y0 || 0; solid(kind, ...p, y0, { ...o, y0: q, part: 'sill' }); solid('pane', ...p, y1 - y0, { y0: q + y0, see: true, part: 'pane' }); WINDOWS.push({ side, at, a, b, y0: q + y0, y1: q + y1, kind }); };

// ---- the edge of what can be walked
rail(-58.4, 78, .4, 84); rail(62.6, 78, .4, 84); rail(0, 161, 62, .4); rail(-34.8, -4.2, 23.6, .4); rail(37, -4.2, 26, .4);

// ---- A. the chapel, x -5..5, z 143..157. Stone. The south end has no roof any more
export const CHAPEL = { x0: -5, x1: 5, z0: 143, z1: 157, h: 5.2, y: .3 }; const cy = { y0: 0, surface: 'concrete' };
wallX('chapWall', 143, -5.4, 5.4, 5.5, [[-1, 1]], 2.7, .4, cy); wallX('chapWall', 157, -5.4, 5.4, 5.5, [], 2, .4, cy);
for (const s of [-1, 1]) { const w = [[146, 146.9], [149.4, 150.3], [152.8, 153.7]]; wallZ('chapWall', s * 5, 143, 157, 5.5, w, 3.7, .4, cy); for (const [a, b] of w) win('chapWall', 'z', s * 5, a, b, 1.5, 3.7, { surface: 'concrete' }); } roof('chapRoof', 0, 147.6, 5.4, 4.8, 5.5);
for (const [x, z, y] of [[-2.7, 146.6, 0], [-2.7, 148.3, .06], [2.7, 146.7, 0], [2.7, 148.5, -.08], [2.9, 150.6, .5]]) low('pew', x, z, 1.25, .3, 1.02, y); low('altar', 0, 155.4, 1.1, .5, 1.25); low('beams', -2.9, 153, 1.5, .8, .8, .5);

// ---- B. the field: posts, stones, the yard in front of the house
for (const [x, z] of POLES) low('pole', x, z, .07, .07, 2.9, 0, { surface: 'wood' }); for (const [x, z] of POLES2) if (z > -4) low('pole', x, z, .07, .07, 2.9);
for (const [x, z, a, b, h, y] of [[-14, 118, 2.4, 1.7, 1.9, .4], [16, 126, 1.8, 2.6, 1.7, -.3], [-22, 92, 3.2, 2.2, 2.6, .8], [19, 96, 2.2, 1.6, 1.5, .2], [-11, 70, 1.6, 1.2, 1.2, 1.1], [18, 66, 2.7, 2, 2.2, -.6], [-38, 66, 3, 2.4, 2.8, .1], [-46, 104, 3.4, 2.6, 3, .6], [40, 108, 2.8, 2.2, 2.3, 1.3], [48, 74, 3, 2.2, 2.7, .3]]) low('rock', x, z, a, b, h, y, { surface: 'concrete', nocover: false });
export const DEAD = [[-9.4, 103, .6], [11.6, 112, 2.2], [13.4, 84, 4.1], [-4.4, 78.4, 1.4], [-17, 57, 3.3], [15.4, 38, 5.2]]; // machines the snow has had for years
export const GRAVES = [[-29.6, 41.8, -.05], [-28.3, 41.2, .04], [-27, 41, 0], [-25.7, 41.2, -.06], [-24.4, 41.9, .07]].map(([x, z, y]) => ({ x, z, yaw: y })); for (const g of GRAVES) low('stone', g.x, g.z - 1.05, .3, .12, .95, g.yaw, { surface: 'concrete' });
low('flag', -22.4, 36.2, .09, .09, 8);
// the shed with the two snowcats, open to the east
{ const o = { y0: .1 }; wallX('shedWall', 2.6, -40, -28, 3.6, [], 3, .1, o); wallX('shedWall', 13.4, -40, -28, 3.6, [], 3, .1, o); wallZ('shedWall', -40, 2.6, 13.4, 3.6, [], 3, .1, o); roof('shedRoof', -34, 8, 6.4, 5.8, 3.7, .2); solid('shedPost', -28, 8, .14, .14, 3.6, o); } low('cat', -34.4, 5.4, 2.3, 1.35, 2.5, 0); low('cat', -34.4, 10.7, 2.3, 1.35, 2.5, .03);
low('woodpile', 8.2, -2.4, 2, .45, 1.3, 0, { on: 0 }); low('tankbox', -8.8, -2.2, 1.1, .6, 1.2, 0, { on: 0, surface: 'metal' }); low('sledge', 10.8, 5.6, .5, 1.1, .5, .4); low('drum', -14.4, 2.2, .32, .32, .9, 0, { surface: 'metal' }); low('drum', -13.6, 1.8, .32, .32, .9, 0, { surface: 'metal' });

// ---- C. the turbine house by the creek, x 17.6..23, z 42..48. Door to the west
export const TURB = { x0: 17.6, x1: 23, z0: 42, z1: 48.4 }; { const o = { surface: 'concrete' }; wallX('turbWall', 42, 17.4, 23.2, 2.7, [], 2, .2, o); wallX('turbWall', 48.4, 17.4, 23.2, 2.7, [], 2, .2, o); wallZ('turbWall', 17.6, 42, 48.4, 2.7, [[44.6, 45.7]], 2.1, .2, o); wallZ('turbWall', 23, 42, 48.4, 2.7, [[45.4, 47]], 2.1, .2, o); win('turbWall', 'z', 23, 45.4, 47, 1, 2.1, o); roof('turbRoof', 20.3, 45.2, 3.1, 3.6, 2.7); }
solid('turbine', 21.2, 44.2, .9, 1.1, 1.5, { surface: 'metal' }); solid('board', 19.8, 42.4, .8, .18, 2, { surface: 'metal' }); leaf('turb', 17.6, 45.15, .06, .55);
solid('deck', 30.4, 24, 3.6, .85, .3, { y0: .25 }); for (const s of [-1, 1]) solid('hand', 30.4, 24 + s * .9, 3.6, .05, 1.1, { y0: .55, see: true });

// ---- D. the hut on the hill, x 47..53, z 12.4..17.6, y 8. Door on the south side
export const HUT = { x0: 47.2, x1: 52.8, z0: 12.6, z1: 17.6, y: HILL.y }; { const o = { y0: 8 }; wallX('hutWall', 12.6, 47.1, 52.9, 2.5, [], 2, .1, o); wallX('hutWall', 17.6, 47.1, 52.9, 2.5, [[50.6, 51.6]], 2.1, .1, o); wallZ('hutWall', 47.2, 12.6, 17.6, 2.5, [[14.4, 15.6]], 2.0, .1, o); win('hutWall', 'z', 47.2, 14.4, 15.6, 1, 2, o); wallZ('hutWall', 52.8, 12.6, 17.6, 2.5, [], 2, .1, o); roof('hutRoof', 50, 15.1, 3.2, 2.9, 10.5, .25); solid('hutFloor', 50, 15.1, 2.8, 2.5, .06, { y0: 8 }); leaf('hut', 51.1, 17.6, .5, .05, { y0: 8.05 }); }
solid('rig', 49.6, 13.3, 1.5, .5, 1.0, { y0: 8 }); solid('rackset', 52.2, 14.2, .5, .7, 1.9, { y0: 8, surface: 'metal' }); solid('seat', 49.6, 14.6, .26, .26, .5, { y0: 8, see: true }); solid('mast', 45.2, 11.4, .35, .35, 26, { y0: 7.8, surface: 'metal' }); solid('gen', 53.9, 14.2, .5, .8, 1.1, { y0: 7.8, surface: 'metal' });

// ---- E. the house. Passage down the middle; west: office, her room, bunks; east: lounge, bath, boiler, the stairs; the kitchen at the north end
export const WELL = { x0: 4.2, x1: 8.6, z: -28.9, hz: .62, k: .68 };
export const HOUSE = { x0: -11, x1: 11, z0: -34, z1: -4, h: 2.8 }, KITCHEN = { x0: -4.6, x1: 4.6, z0: -42.2, z1: -34, h: 2.8 }; const H = 2.8, W = 'houseWall', I = 'innerWall';
wallX(W, -4, -11.2, 11.2, H, [[-8.6, -7], [-.55, .55], [3.6, 5.2], [7.2, 8.8]], 2.1, .2); for (const [a, b] of [[-8.6, -7], [3.6, 5.2], [7.2, 8.8]]) win(W, 'x', -4, a, b); leaf('front', 0, -4, .55, .06);
wallZ(W, -11, -34, -4, H, [[-12.4, -10.8], [-19.4, -17.8], [-26, -24.8], [-31, -29.8]], 2.1, .2); for (const [a, b] of [[-12.4, -10.8], [-19.4, -17.8], [-26, -24.8], [-31, -29.8]]) win(W, 'z', -11, a, b); wallZ(W, 11, -34, -4, H, [[-13.4, -11.8], [-20.4, -19.8]], 2.1, .2); win(W, 'z', 11, -13.4, -11.8); win(W, 'z', 11, -20.4, -19.8, 1.4);
wallX(W, -34, -11.2, -4.6, H, [], 2, .2); wallX(W, -34, 4.6, 11.2, H, [], 2, .2); wallZ(W, -4.6, -42.2, -34, H, [[-39.4, -37.4]], 2.1, .2); win(W, 'z', -4.6, -39.4, -37.4); wallZ(W, 4.6, -42.2, -34, H, [[-40, -37.6]], 2.1, .2); win(W, 'z', 4.6, -40, -37.6); wallX(W, -42.2, -4.8, 4.8, H, [[-1.1, 1.1]], 2.1, .2); win(W, 'x', -42.2, -1.1, 1.1, 1.15);
roof('houseRoof', 0, -19, 11.2, 15.2, H, .3); roof('houseRoof', 0, -38.1, 4.8, 4.1, H, .3);
wallZ(I, -1.1, -34, -4, H, [[-11.4, -10.4], [-18.2, -17.2], [-26.6, -25.6]]); wallZ(I, 1.1, -34, -4, H, [[-12.6, -11.2], [-20.4, -19.4], [-24.6, -23.6], [-29.4, -28.4]]); wallX(I, -34, -4.6, 4.6, H, [[-.55, .55]]);
wallX(I, -15, -11, -1.1, H); wallX(I, -22, -11, -1.1, H); wallX(I, -18, 1.1, 11, H); wallX(I, -22.4, 1.1, 11, H); wallX(I, -26, 1.1, 11, H); wallX(I, -4 - 3.4, -1.1, 1.1, H, [[-.55, .55]]);
leaf('kitchen', 0, -34, .55, .05); leaf('stairs', 1.1, -28.9, .05, .5); leaf('juno', -1.1, -17.7, .05, .5);
{ const f = (k, x, z, hx, hz, h, y = 0, o = {}) => low(k, x, z, hx, hz, h, y, { on: 0, ...o });
  f('desk', -9, -9.4, .8, .4, .78); f('safe', -10.4, -14, .4, .45, 1.2, 0, { surface: 'metal' }); f('files', -4, -14.6, 1.6, .3, 1.5, 0, { surface: 'metal' }); f('shelf', -5, -7.6, 1.7, .22, 2); f('table', -5.4, -11, 1.15, .7, .8, 0, { id: 'maps' }); f('desk', -3.2, -4.75, .8, .4, .78);
  f('bed', -9.8, -16.6, .55, 1.05, .6); f('table', -9.2, -21, .75, .4, .76); f('wardrobe', -4, -21.6, .9, .3, 2); f('case', -1.45, -20.6, .2, .9, 1.9); f('arm', -6.7, -19.9, .42, .42, .85, .5); f('drawers', -5.9, -15.4, .55, .25, .85);
  for (const z of [-23.6, -26.4, -29.2, -32.2]) f('bunk', -9.6, z, 1.05, .48, 1.75); f('table', -5.2, -28.6, .45, 1.1, .76); f('bench', -6, -28.6, .17, 1, .45); f('bench', -4.4, -28.6, .17, 1, .45); f('locker', -1.75, -30.4, .3, 1.6, 1.9, 0, { surface: 'metal' });
  f('sofa', 6.4, -16.6, 1.15, .45, .8); f('sofa', 9.4, -13.6, .45, 1, .8); f('stove', 2, -16.4, .4, .42, .95, 0, { surface: 'metal' }); f('table', 6.4, -14.2, .7, .4, .45); f('case', 8.2, -17.6, 1.2, .22, 1.9); f('table', 4.3, -8, .55, .55, .74, .2, { id: 'cards' }); f('arm', 4.1, -13, .42, .42, .85, .9); f('case', 1.45, -7.6, .2, 1.1, 1.9); f('piano', 9.6, -8.6, .75, .35, 1.2);
  f('bath', 9.9, -20.2, .45, .9, .6, 0, { surface: 'concrete' }); f('drawers', 3, -22.05, .55, .25, .85); f('boiler', 9.6, -24.2, .65, .65, 1.9, 0, { surface: 'metal' }); f('tankw', 6, -23.2, .5, .5, 1.7, 0, { surface: 'metal' });
  f('counter', 0, -41.7, 4.35, .32, .92); f('table', 0, -38, .46, 1.25, .76, 0, { id: 'table' }); f('range', 4.1, -35.4, .38, .55, .92, 0, { surface: 'metal' }); f('fridge', -4.1, -35, .36, .38, 1.8, 0, { surface: 'metal' });
  // the stair well: a landing, then down to the east. The ground really goes down here (field.at below); the cut happens when the head is under the floor
  for (const s of [-1, 1]) solid('wellWall', (WELL.x0 + WELL.x1) / 2, WELL.z + s * (WELL.hz + .06), (WELL.x1 - WELL.x0) / 2, .06, 4.2, { y0: -3.3, see: true }); solid('wellWall', WELL.x1 + .06, WELL.z, .06, WELL.hz + .12, 5.9, { y0: -3.3 }); }

// ---- F. the archive: a stair foot, rows of shelves that roll, the fans, and her desk at the far end
const AH = 3.5, A = 'archWall', ao = { surface: 'concrete' }; wallZ(A, 104, -40, 14, AH, [], 2, .3, ao); wallZ(A, 136, -40, 14, AH, [], 2, .3, ao); wallX(A, 14, 103.7, 136.3, AH, [[119, 121]], 2.3, .3, ao); wallX(A, -40, 103.7, 136.3, AH, [], 2, .3, ao); wallZ(A, 118, 14, 20, AH, [], 2, .3, ao); wallZ(A, 122, 14, 20, AH, [], 2, .3, ao); wallX(A, 20, 117.7, 122.3, AH, [], 2, .3, ao); wallX(A, -27.6, 104, 136, AH, [[107, 109], [131, 133]], 2.3, .2, ao); roof('archRoof', 120, -10, 16.3, 30.3, AH, .4, ao);
// rows: z of each row and the stretches of x it covers. The way through goes from side to side
export const ROWS = [[10.6, [[105, 117.4], [122.6, 135]]], [7.8, [[105, 117.4], [122.6, 135]]], [5, [[105, 130.6]]], [2.2, [[105, 117.4], [122.6, 130.6]]], [-.6, [[105, 117.4], [122.6, 135]]], [-3.4, [[109.4, 135]]], [-6.2, [[109.4, 117.4], [122.6, 135]]], [-9, [[105, 117.4], [122.6, 135]]], [-11.8, [[105, 130.6]]], [-14.6, [[105, 117.4], [122.6, 130.6]]], [-17.4, [[105, 117.4], [122.6, 135]]], [-20.2, [[109.4, 135]]], [-23, [[109.4, 117.4], [122.6, 135]]]];
for (const [z, S] of ROWS) for (const [a, b] of S) solid('shelves', (a + b) / 2, z, (b - a) / 2, .46, 2.75, { surface: 'metal' });
export const ROLL = { x: 120, z: 2.2, hx: 2.6, hz: .46, h: 2.75 }; // the one that closes behind you
for (const x of [111, 120, 129]) solid('fan', x, -39, 2.2, .7, 2.9, { surface: 'metal' }); for (const x of [113.4, 126.6]) solid('tapes', x, -30, 2.6, .5, 2.1, { surface: 'metal' }); solid('desk', 120, -33.4, 1.1, .5, .78); solid('cot', 116.6, -36.4, .5, 1, .5); solid('seat', 120, -34.5, .26, .26, .5, { see: true });

export const ceil = (x, z) => x > 90 ? AH : z < -3.9 && z > -34 && Math.abs(x) < 11 || z <= -34 && z > -42.2 && Math.abs(x) < 4.6 ? H : 60;
export const inHouse = (x, z, m = 0) => x > -11 - m && x < 11 + m && z > -34 - m && z < -4 + m || x > -4.6 - m && x < 4.6 + m && z > -42.2 - m && z < -33;
// small dark houses out in the field, for the light: x0, x1, y1, z0, z1
export const ROOMS = [[-4.9, 4.9, 5.5, 143.1, 152.3], [17.7, 22.9, 2.7, 42.1, 48.3], [47.25, 52.75, 10.5, 12.7, 17.5], [-39.9, -28.6, 3.7, 2.7, 13.3]];

const L = []; const lamp = (id, zone, type, p, t, color, o = {}) => L.push({ id, zone, type, p, t, color, ...o }); const down = (x, y, z) => [x, y - 1, z + .001], warm = '#ffc27a', dim = { pw: 'house' };
// the house: one bulb in three. They all hang on the little turbine
lamp('hPorch', 'moor', 'wall', [0, 2.55, -3.3], [0, .4, -1.6], warm, { pw: 'house', I: 30, r: 13 }); lamp('hDoor', 'house', 'room', [0, 2.55, -5.7], down(0, 2.55, -5.7), warm, { ...dim, I: 17, r: 7, sh: 0 }); lamp('hHall1', 'house', 'room', [0, 2.55, -14], down(0, 2.55, -14), warm, dim); lamp('hHall2', 'house', 'room', [0, 2.55, -27], down(0, 2.55, -27), warm, dim); lamp('hOffice', 'house', 'room', [-8.6, 1.3, -9.4], [-8, .3, -9.6], '#ffd090', { ...dim, I: 26, r: 8 }); lamp('hJuno', 'house', 'room', [-8.9, 1.35, -21], [-8, .3, -20], '#ffc890', { ...dim, I: 20, r: 7 });
lamp('hLounge', 'house', 'room', [6.4, 2.5, -13], down(6.4, 2.5, -13), warm, { ...dim, I: 34 }); lamp('hStove', 'house', 'glow', [2.5, .5, -16.3], [4, .3, -15.4], '#ff7a2a', { I: 7, r: 6 }); lamp('hStair', 'house', 'room', [4.4, 2.5, -28.9], down(4.4, 2.5, -28.9), '#ffe0b8', { ...dim, I: 22, r: 8 });
lamp('kTable', 'house', 'room', [0, 1.95, -38], down(0, 1.95, -38), '#ffbe72', { pw: 'kitchen', I: 58, r: 10, sh: 2, o: 78, i: 44 }); lamp('kHob', 'house', 'room', [3.6, 2.2, -41.2], [3.4, 0, -41], '#ffd8a0', { pw: 'kitchen', I: 14, r: 5, sh: 0 }); lamp('kRed', 'house', 'glow', [-3.42, 1.06, -41.3], [-3.4, 1, -40], '#ff2a10', { I: .5, r: 1.6 });
lamp('hShed', 'moor', 'wall', [-28.2, 3.1, 8], [-26, 0, 8], warm, { pw: 'house', I: 26, r: 12 }); lamp('turbL', 'moor', 'room', [20.2, 2.4, 45.6], down(20.2, 2.4, 45.6), warm, { ...dim, I: 24, r: 8 }); lamp('dawnK', 'house', 'shaft', [22.6, 6.4, -34.4], [1.2, .6, -38.4], '#ffd6a0', { pw: 'morning', I: 5200, r: 40, o: 10, i: 9.4, near: 14, vol: .9 }); lamp('dawnW', 'house', 'cove', [3.9, 1.6, -38.8], [0, 1.2, -38.6], '#bcd4ff', { pw: 'morning', I: 22, r: 9 });
// the archive: tubes, row by row; a green sign over the stairs; her lamp
[[8.2, 'a0'], [1, 'a1'], [-6.4, 'a2'], [-13.4, 'a3'], [-21, 'a4']].forEach(([z, pw], i) => { for (const x of [111, 120, 129]) lamp(`a${i}${x}`, 'archive', 'strip', [x, 3.38, z], down(x, 3.38, z), '#dbe8e2', { pw, I: 46, r: 13, sh: x === 120 ? 1 : 0, axis: 'z' }); });
lamp('aFoot', 'archive', 'room', [120, 3.2, 17.4], down(120, 3.2, 17.4), '#e8e4d0', { I: 26, r: 9 }); lamp('aExit', 'archive', 'glow', [120, 2.75, 13.5], [120, 1.6, 10], '#3dff8a', { I: 2.6, r: 8 }); lamp('aDesk', 'archive', 'room', [120.6, 1.35, -33.5], [120, .4, -33.4], '#ffc27a', { I: 13, r: 8, sh: 1 }); lamp('aFans', 'archive', 'glow', [120, 2.7, -37.6], [120, .5, -35], '#8fb8ff', { I: 5, r: 12 });

const Z = (id, x0, x1, z0, z1, indoor = true) => ({ id, x0, x1, z0, z1, indoor });
// what the feet are told. The step of the grid is the step of the mesh: the same triangles are drawn (snow.js)
const PHONE = typeof location !== 'undefined' && (new URLSearchParams(location.search).has('touch') || navigator.maxTouchPoints > 0 && matchMedia('(pointer: coarse)').matches); // as isTouch() in core/touch.js
export const within = (R, x, z) => x > R.x0 && x < R.x1 && z > R.z0 && z < R.z1;
const surf = (x, z) => x > 90 || within(CHAPEL, x, z) || within(TURB, x, z) ? 'concrete' : inHouse(x, z) || within(HUT, x, z) ? 'wood' : along(CREEK, x, z)[0] < 2 ? 'ice' : 'snow';
export const field = new Field(land, -64, 68, -8, 164, PHONE ? 1 : .5, surf); { const at = field.at.bind(field); field.at = (x, z) => x > 98 ? 0 : z < -7 ? x > WELL.x0 && x < WELL.x1 && Math.abs(z - WELL.z) < WELL.hz ? (WELL.x0 - x) * WELL.k : 0 : at(x, z); }

// Heights come from sines, and no two engines agree on the last digits: snapped, so that every browser finds the baked light it was made for.
const snap = v => Math.round(v * 1e4) / 1e4; for (const b of boxes) for (const k of ['x', 'y', 'z', 'hx', 'hy', 'hz', 'yaw']) b[k] = snap(b[k]);
export const layout = {
  id: 7, folk: null, poles: POLES, key: 'signal', chapter: 7, name: 'Ghost Signal', place: 'Tarn Head', boxes, covers: coversOf(boxes), doors, ceil, inHouse, land: field,
  bounds: { x0: -59, x1: 137, z0: -43, z1: 162 }, start: { p: [0, 0, 149.6], yaw: 0 }, navSeeds: [[0, 130], [0, 0], [0, -20], [0, -36], [-6, -12], [-6, -19], [-6, -28], [5, -11], [5, -20], [5, -24], [5, -29], [120, 17], [120, 12], [108, -30], [20, 46], [50, 16]], rides: {},
  zones: [Z('moor', -60, 64, -4, 163, false), Z('house', -60, 64, -140, -4), Z('archive', 104, 137, -41, 21)], groups: [{ zones: ['moor', 'house'], split: -4, inner: p => { const a = Math.min(11 - Math.abs(p.x), 15 - Math.abs(p.z + 19)), b = Math.min(4.6 - Math.abs(p.x), 4.3 - Math.abs(p.z + 37.9)), k = Math.min(1, Math.max(0, (Math.max(a, b) + 1.4) / 2.8)); return k * k * (3 - 2 * k); } }, { zones: ['archive'], split: -1e4 }],
  env: { moor: [0, 2.4, 20], house: [0, 1.6, -36.6], archive: [120, 1.8, -8] },
  roofs: ROOMS, eyes(x, z, G) { const t = G.snow?.tod ?? 0; if (x > 90) return z < -27.6 ? Math.hypot(x - 120.4, z + 33) < 3.6 ? 1 : 0 : G.power.v[G.power.region(x, z)?.id || 'a0'] ?? 1; if (inHouse(x, z)) return undefined; if (within(HUT, x, z) || within(TURB, x, z)) return t > 2.6 ? 1 : 0; return t > 1.25 && t < 2.6 && !(z > -6 && z < 6 && Math.abs(x) < 9 && G.power.v.house > .5) ? 0 : 1; }, // when a man puts his headlamp on
  regions: [{ id: 'kitchen', x0: -4.7, x1: 4.7, z0: -42.4, z1: -34 }, { id: 'house', x0: -11.2, x1: 11.2, z0: -34, z1: -3 }, ...[[14, 4.6], [4.6, -2.4], [-2.4, -9.6], [-9.6, -17], [-17, -27.6]].map(([b, a], i) => ({ id: 'a' + i, x0: 104, x1: 136, z0: a, z1: b })), { id: 'morning', x0: -900, x1: -899, z0: 0, z1: 1 }], lit: ['moor', 'archive'], power: { house: 'house', moor: 'house' }, envLit: ['house', 'archive'], menuCam: [2.6, 2.3, 22, 4], lights: L,
  // up here nothing is left of the city but the wind. Ravens on the dead machines: they let you walk by, and go up behind you. A mouse at night, on the table
  alive: { wind: [.8, .6], ownWind: true, lamps: ['room'], heavy: { stalker: [6.5, .6, 'strip'] }, ravens: [...DEAD.map((d, dead) => ({ dead, bold: .8, far: 2.6, over: [d[0] - 46, 26, d[1] - 60] })), { bold: .75, far: 2.6, over: [-70, 24, 10], on: [2, 4].map(i => [GRAVES[i].x, land(GRAVES[i].x, GRAVES[i].z) + .80, GRAVES[i].z]) }],
    rats: [{ id: 'mouse', wait: true, at: [.13, -37.35], r: .16, n: 1, k: .40, y: .765, top: [-.46, .46, -39.25, -36.75], way: [[.30, -36.6], [1.9, -35.2]], hole: [3.5, -34.75] }] },
  objectives: { stones: { p: [-27, 0, 42.4], r: 3 }, front: { p: [0, 0, -2.6], r: 1.8 }, letter: { p: [-8.6, 0, -10.6], r: 1.6 }, sweater: { p: [-2, 0, -17.7], r: 1.5 }, coffee: { p: [-3.2, 0, -40.8], r: 1.5 }, ice: { p: [24.4, 0, 45.6], r: 1.8 }, wheel: { p: [20.2, 0, 45.6], r: 1.6 }, stairs: { p: [1.6, 0, -28.9], r: 1.5 }, desk: { p: [120, 0, -34.2], r: 1.7 }, hut: { p: [51.1, 0, 18.6], r: 1.8 }, set: { p: [49.6, 0, 14.4], r: 1.7 }, chair: { p: [0, 0, -40.1], r: 1.2 }, mugs: { p: [-2.6, 0, -40.9], r: 1.3 }, bed: { p: [-8.8, 0, -17], r: 1.6 } },
  arrive: { archive: [120, 17.6, 0], back: [2.2, -28.9, 90], hut: [51.1, 16.6, 0] }, speakers: { yard: [0, 2.7, -3.6], shed: [-28, 3.2, 12.6], passage: [0, 2.5, -20], stair: [4.4, 2.4, -26.4], foot: [121.6, 2.8, 15.4], row1: [104.6, 2.9, 3.6], row2: [135.4, 2.9, -5], row3: [104.6, 2.9, -13.2], desk: [123, 2.7, -28], hut: [47.6, 10, 16.6], hill: [54.6, 11, 26.4] },
  squads: {}, caches: [],
};
