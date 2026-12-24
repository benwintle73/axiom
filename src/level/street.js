// The avenue, the plaza and everything beyond them. Models: tools/blender/city_*.py.
import * as THREE from 'three';
import { Merger, loadModels, mat4, finish, rnd, isLight } from './build.js';
import { createFacades } from './facades.js'; import { createBackdrop } from './backdrop.js';
const FEW = new Set(['sign', 'lamp', 'blink', 'screen', 'cglass', 'glass', 'chrome', 'dglass', 'tile', 'cpaint']), SOME = new Set(['stone', 'leaf', 'concrete', 'rubber', 'decal', 'paint', 'metal']);
const HP = Math.PI / 2, PI = Math.PI;
export async function buildStreet(G, ctx) {
  const { zones, materials: M, textures: T, ground } = ctx, L = G.layout, lo = isLight(G), rand = rnd(2089), S = new Merger((c, m) => c.startsWith('back') ? c : FEW.has(m) ? (/plaza|Plz/.test(c) ? 'plazaFew' : 'aveFew') : /Prop/.test(c) && SOME.has(m) ? (c[0] === 'p' ? 'plazaProp' : 'aveProp') : m === 'wood' || m === 'fabric' || m === 'char' ? (/plaza/.test(c) ? 'plazaProp' : 'aveProp') : c), fires = [];
  const [B, V, P, X, K, at] = await Promise.all([...['city_facade', 'city_vehicles', 'city_props', 'city_big', 'city_back'].map(n => loadModels(G, n)), fetch(G.assetBase + 'textures/city_atlas.json').then(r => r.json())]);
  const groupOf = c => zones[/plaza|Plz/.test(c) ? 'plaza' : 'avenue'], FC = createFacades({ S, B, rand, fires }), lot = FC.lot;
  // ---- avenue, west side: from the lobby (z 28) north. A side street opens at z 3..-5, closed by a barrier
  const W = z => [-18, z], E = z => [18, z], WY = HP, EY = -HP;
  lot({ chunk: 'aveS', at: W(28), yaw: WY, n: 2, w: 4.5, floors: 7, style: 'f_arch', stone: '#f2e6d2', ground: ['g_shut', 'g_awnG'], win: [.05, .3, .15], top: 'p_green' });
  lot({ chunk: 'aveS', at: W(19), yaw: WY, n: 4, w: 4, floors: 6, style: 'f_bal', ground: ['g_shop', 'g_door', 'g_bday', 'g_shop'], win: [.10, .26, .25], heat: (b, f) => b === 3 && f > 3 ? .8 : 0, top: 'p_green' });
  lot({ chunk: 'aveM', at: W(-5), yaw: WY, n: 4, w: 4, floors: 8, style: 'f_glass', ground: ['g_shop', null, null, 'g_shut'], win: [.12, .12, .6], heat: (b, f) => f === 2 || f === 3 ? .5 : 0, torn: { '1,0': 0, '2,0': 1, '1,1': 2, '2,1': 0, '0,1': 1, '1,2': 1, '3,2': 2 }, top: 'p_stone' });
  lot({ chunk: 'aveN', at: W(-21), yaw: WY, n: 4, w: 4, floors: 7, style: 'f_fin', ground: ['g_awnR', 'g_door', 'g_shop', 'g_flor'], win: [.07, .22, .2], torn: { '3,4': 0, '3,5': 1 }, top: 'p_green' });
  lot({ chunk: 'aveN', at: W(-37), yaw: WY, n: 2, w: 4.5, floors: 6, style: 'f_arch', stone: '#e9e4dc', ground: ['g_shut', 'g_shop'], win: [.05, .3, .2], top: 'p_stone' });
  // east side, from the arcade (z -46) south. Side street at z -32..-24
  lot({ chunk: 'aveN', at: E(-46), yaw: EY, n: 3, w: 14 / 3, floors: 7, style: 'f_bal', ground: ['g_shop', 'g_shop', 'g_door'], win: [.06, .24, .2], top: 'p_green' });
  lot({ chunk: 'aveM', at: E(-24), yaw: EY, n: 4, w: 4.5, floors: 6, style: 'f_arch', stone: '#f6ead8', ground: ['g_awnR', 'g_shop', 'g_door', 'g_awnR'], win: [.12, .2, .4], heat: (b, f) => b < 2 && f > 1 ? .7 : 0, torn: { '0,3': 0, '1,4': 1 }, top: 'mix' });
  lot({ chunk: 'aveM', at: E(-6), yaw: EY, n: 4, w: 4, floors: 9, style: 'f_glass', ground: ['g_shop', 'g_shop', 'g_door', 'g_flor'], win: [.05, .16, .45], top: 'p_stone' });
  lot({ chunk: 'aveS', at: E(10), yaw: EY, n: 4, w: 4.5, floors: 7, style: 'f_fin', stone: '#efe9dd', ground: ['g_shut', 'g_awnG', 'g_door', 'g_shop'], win: [.08, .22, .25], heat: (b, f) => b === 2 && f > 2 ? .6 : 0, torn: { '2,5': 2, '2,6': 1 }, top: 'p_green' });
  for (const s of [1, -1]) lot({ chunk: 'aveS', at: [s > 0 ? 18.4 : -11, 27.7], yaw: Math.PI, n: 2, w: 3.7, floors: 7, style: 'f_fin', ground: ['g_shut', 'g_door'], win: [.1, .1, .4], top: 'p_stone' });
  // ---- plaza
  const PW = z => [-21.9, z], PE = z => [21.9, z];
  lot({ chunk: 'plazaS', at: PW(-98), yaw: WY, n: 4, w: 4.5, floors: 6, style: 'f_arch', stone: '#f2e6d2', ground: ['g_shut', 'g_awnG', 'g_door', 'g_shop'], win: [.08, .24, .3], torn: { '0,0': 1, '0,1': 2 }, top: 'p_green' });
  lot({ chunk: 'plazaN', at: PW(-116), yaw: WY, n: 4, w: 4, floors: 7, style: 'f_bal', ground: ['g_shop', 'g_flor', 'g_door', 'g_awnR'], win: [.08, .28, .2], top: 'p_green' });
  lot({ chunk: 'plazaN', at: PW(-132), yaw: WY, n: 3, w: 14 / 3, floors: 8, style: 'f_glass', ground: ['g_shop', 'g_door', 'g_shop'], win: [.14, .12, .5], heat: (b, f) => f > 4 ? .5 : 0, top: 'p_stone' });
  lot({ chunk: 'plazaN', at: PE(-146), yaw: EY, n: 4, w: 4.5, floors: 6, style: 'f_fin', ground: ['g_shut', 'g_shop', 'g_door', 'g_awnR'], win: [.12, .2, .35], torn: { '1,3': 0, '1,4': 2, '2,4': 1 }, top: 'mix' });
  lot({ chunk: 'plazaN', at: PE(-128), yaw: EY, n: 3, w: 4, floors: 8, style: 'f_bal', stone: '#efe9dd', ground: ['g_shop', 'g_bday', 'g_door'], win: [.05, .26, .2], top: 'p_green' });
  lot({ chunk: 'plazaS', at: PE(-116), yaw: EY, n: 4, w: 4.5, floors: 7, style: 'f_arch', stone: '#f6ead8', ground: ['g_awnG', 'g_door', 'g_shop', 'g_shut'], win: [.07, .26, .25], top: 'p_green' });
  // ---- corner pavilions in front of the walls (frontBay), with a garden on the roof
  const pav = (chunk, x, z0, n, w, yaw, ground, style, win, stone) => { const s = Math.sign(-x), len = n * w, zc = yaw > 0 ? z0 - len / 2 : z0 + len / 2; lot({ chunk, at: [x, z0], yaw, n, w, floors: 1, style, stone, ground, win, gwin: [.1, .6, .6], top: 'p_green' });
    for (const e of [1, -1]) { const yw = e > 0 ? 0 : PI, x0 = e > 0 ? (s > 0 ? x - 2.8 : x) : (s > 0 ? x : x + 2.8); lot({ chunk, at: [x0, zc + e * len / 2], yaw: yw, n: 1, w: 2.8, floors: 1, style, stone, ground: ['g_shut'], win, top: 'p_stone', piers: false }); } };
  pav('aveS', -15.2, 19, 2, 5, HP, ['g_bday', 'g_shop'], 'f_glass', [.02, .7, .2], '#ffffff'); pav('aveN', -15.2, -25, 2, 5, HP, ['g_awnG', 'g_flor'], 'f_bal', [.05, .4, .3], '#f4ecde');
  pav('aveM', 15.2, -2, 3, 4, -HP, ['g_flor', 'g_awnR', 'g_shop'], 'f_glass', [.02, .6, .3], '#ffffff'); pav('aveN', 15.2, -40, 2, 4, -HP, ['g_shop', 'g_awnG'], 'f_arch', [.1, .4, .3], '#f4ecde');
  // ---- walls along the two side streets, and the barrier folded up across each
  for (const [s, zN, zS, st] of [[-1, -5, 3, ['f_glass', 'f_bal']], [1, -32, -24, ['f_bal', 'f_arch']]]) { const o = { chunk: 'aveM', n: 3, w: 4, floors: lo ? 4 : 6, win: [.16, .16, .35], top: 'p_stone' };
    lot({ ...o, at: [s < 0 ? -30 : 18, zN], yaw: 0, style: st[0], ground: ['g_shut', 'g_door', 'g_shop'] }); lot({ ...o, at: [s < 0 ? -18 : 30, zS], yaw: PI, style: st[1], ground: ['g_shop', 'g_door', 'g_shut'] }); S.put(P.sidegate, mat4(s * 18.2, 0, (zN + zS) / 2, -s * HP), 'aveM'); }
  // ---- the tower over the lobby: five floors, then torn open
  { const cut = [4, 5, 3, 5, 4, 2]; lot({ chunk: 'aveS', at: [11, 27.7], yaw: PI, n: 6, w: 22 / 6, floors: 6, style: 'f_glass', y0: 5, win: [.14, .12, .6], heat: (b, f) => f >= cut[b] - 1 ? .9 : 0, torn: { '1,3': 1, '2,2': 0, '4,3': 2, '5,1': 1 }, skip: (b, f) => f > cut[b] }); }
  // ---- fronts with doors
  S.put(X.w_arcade, mat4(0, 0, -45.9), 'aveN', { win: [.12, .5, .6] }); S.put(X.w_lobby, mat4(0, 0, 27.7, PI), 'aveS', { win: [.06, .6, .7] }); S.put(X.w_arcback, mat4(0, 0, -98.3, PI), 'plazaS', { win: [.22, .5, .5] }); S.put(X.w_metro, mat4(0, 0, -145.9), 'plazaN', { win: [.02, 1, .5] });
  // ---- things on their collision boxes
  const near = (b, r) => L.lights.some(l => l.type === 'fire' && Math.hypot(l.p[0] - b.x, l.p[2] - b.z) < r), nth = {}, CAR = ['#e8ebea', '#8fa9a6', '#c9552f', '#d9d2c2', '#2f4a57', '#e2b04a', '#aeb7ba', '#5d6f5a'], ONE = { tram: 'tram', truck: 'truck' };
  for (const b of L.boxes) { const pl = b.z < -98 && b.z > -151; if (!(pl || (b.z > -51 && b.z < 28.5))) continue; const k = b.kind, i = nth[k] = (nth[k] ?? -1) + 1, c = pl ? (b.z > -122 ? 'plazaPropS' : 'plazaPropN') : b.z > 2 ? 'avePropS' : b.z > -24 ? 'avePropM' : 'avePropN', yaw = b.yaw || 0, put = (lib, y = 0, o = {}, kx = 1, kz = 1) => S.put(lib, mat4(b.x, y, b.z, y, kx, 1, kz), c, o), at0 = (lib, yw, o) => S.put(lib, mat4(b.x, 0, b.z, yw, 1, 1, 1), c, o);
    if (k === 'car') { const burnt = near(b, 9) && i % 2 === 0; at0(V[i % 3 === 1 ? 'car1' : 'car0'], yaw + (i % 4 === 3 ? PI : 0), burnt ? { as: { paint: 'char', cpaint: 'char' }, tint: { paint: '#9a8c80', cpaint: '#9a8c80', dglass: '#555555', fabric: '#3a3430', cglass: [1, 1, 1] }, skip: ['lamp', 'blink'] } : { tint: { [lo ? 'paint' : 'cpaint']: CAR[(i * 5 + 1) % 8], cglass: [[.0, .75, .45, .9, .2][i % 5], 1, 1] } }); }
    else if (k === 'bus') at0(V.bus, yaw, { win: [0, 0, .5], tint: i ? { paint: '#b8a898', cpaint: '#b8a898' } : {} }); else if (ONE[k]) at0(V[ONE[k]], yaw, { win: [0, 0, k === 'tram' && i ? .35 : 0] });
    else if (k === 'barrier') at0(P[i % 3 === 1 ? 'bar1' : 'bar0'], yaw); else if (k === 'planter') at0(P[b.hx > b.hz ? 'plant_w' : b.hz > 1.7 ? 'plant_l' : i === 1 ? 'plant_b' : 'plant_t'], yaw);
    else if (k === 'stall') at0(P['stall' + i % 2], b.hz > b.hx ? HP : i === 2 ? 0 : 0); else if (k === 'rubble') { const n = b.hx > 3.2 ? null : b.hx > 2.8 ? 'rub2' : b.hx > 2 ? 'rub3' : b.hx > 1.25 ? 'rub1' : 'rub0'; if (n) at0(P[n], yaw); }
    else if (k === 'fountain') { at0(X.fountain, 0); at0(X.hands, 0); } }
  S.put(X.t_top, mat4(0, 0, 0), 'aveTop');
  // ---- flat cards from the atlases: signs on walls, marks and litter on the ground
  const card = (sheet, mat, rect, m, w, h, chunk, col = [255, 255, 255, 255]) => { const g = new THREE.PlaneGeometry(w, h), r = at[sheet][rect], u = g.attributes.uv, n = g.attributes.normal, nn = new Int8Array(16), cc = new Uint8Array(16); for (let i = 0; i < 4; i++) { u.setXY(i, r[0] + (r[2] - r[0]) * u.getX(i), r[1] + (r[3] - r[1]) * u.getY(i)); nn.set([n.getX(i) * 127, n.getY(i) * 127, n.getZ(i) * 127, 0], i * 4); cc.set(col, i * 4); } g.setAttribute('normal', new THREE.BufferAttribute(nn, 4, true)); g.setAttribute('color', new THREE.BufferAttribute(cc, 4, true)); S.add(g, mat, m, chunk); };
  const flat = new THREE.Matrix4().makeRotationX(-HP), lay = (rect, x, z, w, h, yaw = 0, col) => card('decals', 'decal', rect, mat4(x, .012 + rand() * .012, z, yaw).multiply(flat), w, h, z < -60 ? 'plazaPropS' : z > 2 ? 'avePropS' : z > -24 ? 'avePropM' : 'avePropN', col);
  const wall = (rect, x, y, z, w, h, yaw, chunk, mat = 'sign', sheet = 'signs') => card(sheet, mat, rect, mat4(x, y, z, yaw), w, h, chunk);
  for (const l of L.lights) if (l.type === 'fire') { lay('scorch', l.p[0], l.p[2], 7, 7, rand() * 6); lay('scorch', l.p[0] + 1.5, l.p[2] - 2, 5, 5, rand() * 6); }
  for (const f of fires) wall('soot_up', f.p[0] + f.n[0] * .72, f.p[1] + 5.2, f.p[2] + f.n[1] * .72, 3.8, 6.5, f.yaw, f.p[2] > -60 ? 'aveM' : 'plazaN', 'decal', 'decals');
  const taken = (x, z, r) => L.boxes.some(b => b.y - b.hy < 1 && Math.abs(x - b.x) < Math.max(b.hx, b.yaw ? b.hz : 0) + r && Math.abs(z - b.z) < Math.max(b.hz, b.yaw ? b.hx : 0) + r), free = (x0, x1, z0, z1, r) => { for (let i = 0; i < 40; i++) { const x = x0 + (x1 - x0) * rand(), z = z0 + (z1 - z0) * rand(); if (!taken(x, z, r)) return [x, z]; } return [x0, z0]; };
  const AREAS = [[-14.5, 14.5, -44, 26, lo ? 46 : 90], [-20, 20, -144, -100, lo ? 40 : 75]], LIT = ['papers', 'papers', 'shards', 'crumbs', 'crumbs', 'leaves', 'papers', 'shards'];
  for (const [x0, x1, z0, z1, n] of AREAS) for (let i = 0; i < n; i++) { const [x, z] = free(x0, x1, z0, z1, .2), s = 1.3 + rand() * 1.7; lay(LIT[i % 8], x, z, s, s, rand() * 6.3); }
  for (const [x, z, y] of [[2.6, 7, .9], [-5, 0, .2], [6.5, -27, .4], [3, -34, .1]]) lay('skid', x, z, 6, 1, y + HP, [255, 255, 255, 200]);
  // ---- what people dropped where they ran
  const drop = (n, x, z, yaw, o, tip) => { const m = mat4(x, 0, z, yaw); if (tip) m.multiply(new THREE.Matrix4().makeRotationZ(tip[0]).setPosition(0, tip[1], 0)); S.put(P[n], m, z < -60 ? 'plazaPropS' : z > 2 ? 'avePropS' : z > -24 ? 'avePropM' : 'avePropN', o); }, COL = ['#8c3a30', '#3f6656', '#d8b070', '#5b6f86', '#e2ddd0', '#494440', '#c8643c'];
  drop('pram', 3.0, 19.2, .8, {}, [HP, .24]); drop('bear', 2.2, 18.3, 2.2, {}, [HP * .9, .06]); drop('phone', -2.1, 23.2, .5); drop('brolly', 7.4, 11.4, .4); drop('pram', -4.4, -109.4, 2.2); drop('bear', -3.2, -108.8, 1, {}); drop('brolly', 9.6, -115, 2.1);
  const THINGS = ['case', 'bag', 'pack', 'paperbag', 'shoe', 'case', 'bag', 'shoe', 'chunk0', 'chunk1', 'chunk2', 'phone'];
  for (const [a, b, c, d, n] of [[-9, 9, -42, 25, lo ? 26 : 66], [-17, 17, -143, -101, lo ? 34 : 54]]) for (let i = 0; i < n; i++) { const [x, z] = free(a, b, c, d, .5), t = THINGS[i % 12], q = COL[i * 3 % 7]; if (t.startsWith('chunk') && Math.abs(z + 11) > 9 && c > -60 && rand() < .5) continue; drop(t, x, z, rand() * 6.3, t === 'case' ? { tint: { paint: q } } : /bag|pack|shoe/.test(t) && t !== 'paperbag' ? { tint: { fabric: q } } : {}, t === 'case' && rand() < .6 ? [HP, .2] : null); }
  for (const [x, z, s] of [[-13.4, 7.2, 1], [-13, -23, 1], [13.2, -8.6, -1], [-18.6, -137, 1], [18.8, -119.4, -1]]) for (let i = 0; i < 3; i++) { const zz = z - i * 1.7, xx = x + s * (i % 2) * .5; if (taken(xx, zz, .5)) continue; drop('table', xx, zz, 0); drop('chair', xx + .1, zz + .75, PI + rand() * .5); drop('chair', xx + .7, zz - .2, rand() * 6, {}, rand() < .6 ? [HP, .22] : null); }
  // ---- lamp arms at the lighting module's anchors, screens, shop names
  for (const l of L.lights) if (l.type === 'flood' && (l.zone === 'avenue' || l.zone === 'plaza')) { const [x, y, z] = l.p, side = Math.abs(x) > 12; S.put(P.lampwall, mat4(x, y + .06, z, side ? -Math.sign(x) * HP : 0), l.zone === 'plaza' ? 'plazaN' : 'aveM'); }
  const scr = (n, x, y, z, yaw, chunk, s = 1) => S.put(P[n], mat4(x, y, z, yaw, s, s, s), chunk);
  scr('scr_tall', -16.3, 14.5, 3.4, 0, 'aveS'); scr('scr_tall', 16.3, 15, -6, 0, 'aveM', 1.05); scr('scr_tall', -16.4, 13.4, -21, 0, 'aveN'); scr('scr_wide', 0, 8.7, -45.55, 0, 'aveN', .66); scr('scr_wide', 0, 17, 27.2, PI, 'aveS', 1.2); scr('scr_band', -14.95, 5, 14, HP, 'aveS'); scr('scr_tall', 16.3, 14, -24, PI, 'aveM');
  scr('scr_wide', 0, 7.6, -98.4, PI, 'plazaS', .74); scr('scr_tall', -19.9, 13, -116, 0, 'plazaN', 1.1); scr('scr_tall', 19.9, 14, -128, 0, 'plazaN', 1.1); scr('scr_tall', -19.9, 13, -133, PI, 'plazaN', 1.1); scr('scr_band', 0, 11, -145.6, 0, 'plazaN', 1.2); scr('scr_tall', 19.9, 14, -112, PI, 'plazaS', 1.1);
  const NAMES = [['s_orchard', -17.97, 4.0, 17, HP, 'aveS', -15.17], ['s_nolimits', -17.97, 4.0, 5, HP, 'aveS'], ['s_lumen', -17.97, 4.0, -23, HP, 'aveN'], ['s_fern', -15.17, 4.0, -32.5, HP, 'aveN'], ['s_tessera', 15.17, 4.0, 2, -HP, 'aveM'], ['s_halcyon', 17.97, 4.0, -16, -HP, 'aveM'], ['s_mira', 17.97, 4.0, 17, -HP, 'aveS'], ['s_glass', 15.17, 4.0, -38, -HP, 'aveN'], ['s_solace', -21.87, 4.0, -118, HP, 'plazaN'], ['s_dynamic', -21.87, 4.0, -135, HP, 'plazaN'], ['s_common', 21.87, 4.0, -138, -HP, 'plazaN'], ['s_rejuven8', 21.87, 4.0, -105, -HP, 'plazaS']];
  for (const [n, x, y, z, yaw, c, x2] of NAMES) wall(n, x2 || x, y, z, { s_rejuven8: 2.5 }[n] || 3.0, { s_nolimits: .80, s_glass: .62, s_rejuven8: 1.01, s_dynamic: .61 }[n] || .6, yaw, c); for (const [n, x, y, z, yaw] of [['post_hill', -10.84, 1.7, 27.66, PI], ['post_robot', 10.84, 1.7, 27.66, PI], ['post_robot', -7, 1.8, -45.84, 0], ['post_hill', 6.9, 1.8, -45.84, 0]]) wall(n, x, y, z, .7, 1.3, yaw, z > 0 ? 'aveS' : 'aveN', 'decal', 'decals');
  const back = createBackdrop({ S, K, M, T, zones, fires, rand, lo });
  // ---- streets
  const floor = (x0, x1, z0, z1, mat, name, grp, solid = true) => { const nx = Math.max(1, Math.round((x1 - x0) / 11)), nz = Math.max(1, Math.round((z1 - z0) / 11)), g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, nx, nz).rotateX(-HP).translate((x0 + x1) / 2, 0, (z0 + z1) / 2), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / 2.4, -p.getZ(i) / 2.4); const o = finish(new THREE.Mesh(g, mat), name, 'ground', 'ground'); o.castShadow = false; grp.add(o); if (solid) ground.push(o); return o; };
  floor(-11.5, 11.5, -48.2, 28.3, M.road, 'ground_road', zones.avenue); floor(-22, -11.5, -51, 28.3, M.pave, 'ground_paveW', zones.avenue); floor(11.5, 22, -51, 28.3, M.pave, 'ground_paveE', zones.avenue); floor(-22, 22, -151, -97.8, M.pave, 'ground_plaza', zones.plaza);
  S.build(M, groupOf);
  return back;
}
