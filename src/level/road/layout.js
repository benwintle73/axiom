// CHAPTER 5: five trailers behind one truck. The train stands still at the origin and the world runs past it, towards +z.
// Decks are y 0, 3.4 wide; the road is y -1.35. Models: tools/blender/rd_props.py. Everything here is measured from them.
import { makeKit, coversOf } from '../kit.js';
const { boxes, box } = makeKit(), W = 'wood', C = 'concrete';
export const ROADY = -1.35, HALF = 1.7;
export const DECKS = [['a', -29], ['b', -13.5], ['c', 2], ['d', 17.5], ['e', 33]], GAPS = [-21.25, -5.75, 9.75, 25.25];
const solid = (kind, x, z, hx, hz, h, o) => box(kind, x, z, hx, hz, h, { nocover: true, ...o });
// ---- what carries everything
solid('tractor', 0, -40.6, 1.6, 5.05, 5.3, { y0: ROADY }); for (const [id, z] of DECKS) solid('deck', 0, z, HALF, 7, 1, { y0: -1, surface: W, id: 'deck' + id });
for (const z of GAPS) { solid('gang', 0, z, .73, .82, .1, { y0: -.1 }); for (const s of [1, -1]) solid('grail', s * .72, z, .03, .76, 1.0, { see: true }); }
// ---- A: what the Foundry is going to get
box('tarp', -.5, -33, 1.2, 1.66, 1.28, { surface: C, m: 'tarp0' }); box('tarp', .85, -34.8, .82, 1.2, 1.08, { surface: C, m: 'tarp1' }); box('tarp', .5, -28.6, 1.17, 1.66, 1.28, { surface: C, m: 'tarp0' });
box('crate', 1.05, -31, .61, .61, 1.21, { surface: W, m: 'crate0' }); box('crate', -.62, -25.7, 1.05, .56, 1.03, { surface: W, m: 'crate1' }); box('crate', 1.02, -23.2, .61, .61, 1.21, { surface: W, m: 'crate0' });
// ---- B: stock trailer, forty people
for (const s of [1, -1]) { solid('slat', s * 1.66, -13.5, .05, 6.95, 1.1, { surface: W }); solid('slat', s * 1.66, -13.5, .05, 6.95, 1.52, { y0: 1.1, see: true, surface: W }); solid('bench', s * 1.31, -13.5, .23, 6.1, .45, { surface: W }); for (const e of [1, -1]) solid('slat', s * 1.19, -13.5 + e * 6.93, .47, .05, 2.62, { surface: 'metal' }); }
for (const e of [1, -1]) solid('slat', 0, -13.5 + e * 6.93, .72, .05, .36, { y0: 2.26 }); solid('roof', 0, -13.5, 1.72, 7, .27, { y0: 2.62 });
// ---- C: two pickups, the clamp
const pick = (x, z, m) => { box('pickup', x, z, .97, 2.68, 1.16, { m }); solid('pickup', x, z - .19, .84, .83, .59, { y0: 1.16, see: true }); }; pick(-.6, -1.45, 'pick0'); pick(.66, 5.5, 'pick1'); // between any two corners there is .8 m: a person fits, and so does a machine
solid('clamp', .85, 2.1, .75, .62, .09); solid('clamp', .85, 2.44, .70, .12, 2.0); solid('clamp', 1.72, 2.6, .14, .18, 1.0); box('sacks', -1.45, 1.75, .2, 1.25, .82, { surface: 'dirt', m: 'sacks' });
// ---- D: tanker
solid('tank', 0, 17.5, .82, 6.16, 1.98); solid('walk', 0, 17.5, .46, 5.55, .07, { y0: 1.98 });
// ---- E: the school bus. The last one
solid('bus', -.45, 32.06, 1.14, 3.86, 1.32); solid('bus', -.45, 32.06, 1.14, 3.86, .95, { y0: 1.32, see: true }); solid('bus', -.45, 32.06, 1.14, 3.86, .35, { y0: 2.27 }); solid('bus', -.45, 27.6, .86, .62, 1.46); box('winch', .85, 38.9, .62, .38, .92, { m: 'winch' });
export const HATCH = [13.49, 17.5, 21.51], LADDERS = [[0, 11.14, 1], [0, 23.86, -1]], BRAKES = [[1.5, 26.9], [1.5, 31.6], [1.5, 36.4]], PIN = [0, 24.9];
const amber = '#ff9a2e', warm = '#ffb468', L = [];
// ---- lamps. They are the train's own, so they stand still. dark: the ones that go out when the driver says so
const lamp = (id, zone, type, p, t, color, o = {}) => L.push({ id, zone, type, p, t, color, dark: true, ...(type === 'work' ? { hs: .55, rad: .07 } : {}), ...o }); // hs: small halos, you walk right under these
for (const s of [1, -1]) lamp('head' + (s > 0 ? 'R' : 'L'), 'flat', 'flood', [s * .82, -.1, -45.4], [s * 2.2, ROADY, -72], '#fff0d8', { I: 2600, o: 27, i: 9, r: 95, sh: 0, vol: .5, key: true });
lamp('bar', 'flat', 'flood', [0, 2.75, -45.0], [0, ROADY, -66], '#fff3df', { I: 1500, o: 44, i: 16, r: 80, sh: 0, vol: .25 });
lamp('cabW', 'flat', 'flood', [0, 2.75, -35.2], [0, 0, -27.5], '#ffe2b4', { I: 150, o: 62, i: 26, r: 24, sh: 2, vol: .7, key: true });
lamp('aEnd', 'flat', 'work', [1.55, 2.35, -20.75], [-.3, 0, -25.5], '#ffcf94', { I: 62, o: 64, i: 24, r: 15, vol: .7 });
for (const [i, z] of [-18.1, -13.5, -8.9].entries()) lamp('lan' + i, 'stock', 'strip', [0, 2.33, z], [0, 0, z], warm, { I: 13, o: 86, i: 50, r: 9, sh: 1, vol: .7, flicker: 'breathe', dark: false });
lamp('bEnd', 'cars', 'work', [-1.5, 2.45, -6.35], [.3, 0, -1], '#ffcf94', { I: 62, o: 64, i: 24, r: 15, vol: .7 }); lamp('clampW', 'cars', 'work', [1.55, 2.6, 2.75], [.6, .4, .8], '#dfeaff', { I: 40, o: 62, i: 24, r: 11, vol: .7 });
lamp('dFront', 'tank', 'work', [-.5, 2.8, 11.0], [.1, 0, 6.2], '#ffcf94', { I: 70, o: 62, i: 24, r: 16, vol: .7, key: true }); for (const s of [1, -1]) for (const z of [13.2, 21.8]) lamp('dS' + (s > 0 ? 'R' : 'L') + z, 'tank', 'wall', [s * .93, 1.72, z], [s * 1.55, 0, z], amber, { I: 9, o: 80, i: 30, r: 7, sh: 0, vol: .5 });
lamp('dBack', 'tank', 'work', [.45, 2.8, 24.0], [.2, 0, 27.8], '#ffcf94', { I: 55, o: 62, i: 24, r: 13, vol: .7 });
for (const [i, z] of [29.6, 32.2, 34.4].entries()) lamp('bus' + i, 'tail', 'strip', [-.45, 2.44, z], [-.45, 0, z], '#ffdca6', { I: 24, o: 87, i: 55, r: 9, sh: 1, vol: .6, dark: false, near: .12 });
lamp('eEnd', 'tail', 'work', [1.0, 2.5, 35.95], [.2, 0, 39.4], '#ffcf94', { I: 58, o: 66, i: 24, r: 14, vol: .7, key: true });
for (const s of [1, -1]) { lamp('tail' + (s > 0 ? 'R' : 'L'), 'tail', 'glow', [s * 1.45, -.35, 40.15], [s * 1.5, -1.1, 46], '#ff1c0c', { I: 26, r: 15, vol: 1.4 }); lamp('stopB' + (s > 0 ? 'R' : 'L'), 'stock', 'glow', [s * 1.72, 2.5, -6.6], [s * 3, .5, -4], '#ff1c0c', { I: 5, r: 8 }); for (const z of [-29, 2, 17.5, 33]) lamp('mk' + (s > 0 ? 'R' : 'L') + z, z < -20 ? 'flat' : z < 9 ? 'cars' : z < 25 ? 'tank' : 'tail', 'glow', [s * 1.82, -.4, z], [s * 4, ROADY, z], amber, { I: 9, r: 8, vol: .8 }); }
const Z = (id, z0, z1, indoor) => ({ id, x0: -HALF - .4, x1: HALF + .4, z0, z1, indoor });
export const layout = {
  id: 5, alive: { wind: [.18, 1], haze: .5, guns: Object.fromEntries(['flat', 'cars', 'tank', 'tail'].map(z => [z, [{ a: [-190, 26, -250], b: [-70, 30, -290] }, { a: [230, 34, -120], b: [260, 38, 60] }]])) }, folk: G => import('../../people/riders.js').then(m => m.createRiders(G)), key: 'road', chapter: 'Chapter 5', name: 'The Long Road', place: 'The interstate', boxes, doors: {}, covers: coversOf(boxes),
  bounds: { x0: -14, x1: 14, z0: -48, z1: 50 }, floorY: ROADY, decks: [...DECKS.map(([, z]) => ({ x0: -HALF, x1: HALF, z0: z - 7, z1: z + 7 })), ...GAPS.map(z => ({ x0: -.70, x1: .70, z0: z - 1.2, z1: z + 1.2, narrow: true }))], start: { p: [-.1, 0, -24.0], yaw: 180 }, navSeeds: [],
  zones: [Z('flat', -60, -20.45), Z('stock', -20.45, -6.55, true), Z('cars', -6.55, 9.75), Z('tank', 9.75, 25.25), Z('tail', 25.25, 60)], dry: [], groups: [{ zones: ['flat', 'stock', 'cars', 'tank', 'tail'], split: -1e4 }],
  roofs: [[-1.72, -20.5, 1.72, -6.5, 2.62], [-1.6, 28.2, .69, 35.92, 2.3]], env: { flat: [0, 1.8, -25], stock: [0, 1.6, -13.5], cars: [-.6, 1.8, 2.4], tank: [1.4, 1.7, 17.5], tail: [1.3, 1.7, 33] }, menuCam: [-1.15, 1.75, 9.0, 3.2], lights: L,
  objectives: { ilse: { p: [.1, 0, -9.6], r: 1.8 }, clamp: { p: [.6, 0, 1.2], r: 2 }, tail: { p: [1.2, 0, 34], r: 2 }, front: { p: [-.1, 0, -24], r: 2.4 }, pin: { p: [PIN[0], 0, PIN[1] - .9], r: 1.5 }, hitch: { p: [0, 0, 24.6], r: 2.2 } },
  // [x, z, yawDeg, path?, kind?]. Outriders and riders say in mission_road.js how they come aboard
  squads: { over: { alert: [[-.9, -23.0, 0], [1.1, -.6, 0]] }, fly: { alert: [[-6, -30, 90, , 'scout'], [6, 6, -90, , 'scout']] } },
};
