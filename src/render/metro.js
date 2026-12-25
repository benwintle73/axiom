import * as THREE from 'three';
import { HEAD, lightHash, giFile, gridsOf } from './lightdefs.js';
import { LOOKS, LIT, mixLook } from './looks.js';
// Chapter 3 only: the headlamp, rooms with their own power, bounced light that follows it, dust in the beam. The night's shader is changed by text replacement at start-up, so chapters 1 and 2 keep theirs.
// G.torch = {on, pos, dir}.  lighting.lamp(id) = brightness of one lamp (1 = steady), lighting.level(region) = how lit a room looks right now.  Event for sound: `power:lamp {id, region, p, n, of}` each time a lamp catches, `torch:on`, `torch:off`.
const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), h1 = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
export function metroUniforms(U) {
  const v = () => ({ value: new THREE.Vector4() });
  Object.assign(U, { uHeadP: v(), uHeadD: v(), uHeadC: v(), uHeadB: v(), uHeadBC: v() }); // place + strength; direction + (shadow on: texel size, off: -1); colour + beam strength in the air; where the beam lands; light thrown back from there
}
// the shape of the beam by the cosine of the angle: tight core, a faint ring from the reflector, a wide soft skirt
const BEAM = /* glsl */`
uniform vec4 uHeadP, uHeadD, uHeadC, uHeadB, uHeadBC;
float swBeam(float c){ float a2 = max(2. * (1. - c), 0.), a = sqrt(a2), r = (a - .235) / .035; return .84 * exp(-a2 * 30.) + .05 * exp(-r * r) + .20 * smoothstep(.62, .975, c); }
float swFar(float d){ float w = clamp(1. - d / 46., 0., 1.); return w * w * (3. - 2. * w) * (.24 + .76 * smoothstep(.4, 4.6, d)) / (d * d * .72 + 10.); } // softer than real, so that it neither burns out up close nor dies at 15 m
`;
const cut = (s, a, b) => { if (!s.includes(a)) console.warn('render: metro hook missing', a.slice(0, 60)); return s.replace(a, () => b); };
export const edits = {
  pars: s => cut(s, 'ivec2 swCell(vec3 wp)', BEAM + 'ivec2 swCell(vec3 wp)'),
  // probes carry how much of the lit rooms a point sees (instead of sky) and how open it is (instead of the burning horizon)
  lights: s => cut(cut(s, 'float swLitS = .02', 'swAmb.rgb *= mix(.42, 1.28, clamp(swL1.w, 0., 1.)); swRoom.rgb += swSky.rgb * swA.w * .16; float swLitS = .02'), 'for (int i = 0; i < NF; i++) { if (uFC', /* glsl */`
if (uVM < .5 && uHeadP.w > .001) {
  vec3 tl = uHeadP.xyz - swP; float d = length(tl); tl /= max(d, .01); float c = -dot(tl, uHeadD.xyz), e = c > .6 ? swBeam(c) * swFar(d) * uHeadP.w : 0.;
  if (e * uHeadC.g > .003) { float nl = max(dot(swWN, tl), dot(swGN, tl)); if (nl > 0.) { float sh = uHeadD.w > 0. && uCheap < .5 ? swTile(${HEAD}, swP + swGN * (.014 + d * uHeadD.w * 1.8), .0007, int(uTier.y)) : 1.; if (sh > .004) { SW_ADD(tl, uHeadC.rgb * e * sh) } } }
  vec3 q = uHeadB.xyz - swP; float q2 = dot(q, q); irradiance += uHeadBC.rgb * (.45 + .55 * dot(swWN, q / sqrt(q2 + .01))) / (q2 * .5 + uHeadB.w); // what the lit spot throws back into the room
}
for (int i = 0; i < NF; i++) { if (uFC`),
  // fog light: the lamp in the dusty air
  vol: [['#define LP(i)', BEAM + '#define LP(i)'], [`for (int k = 0; k < 4; k++) if (uFC[k].w > 0.)`, /* glsl */`if (uHeadP.w > .001) { vec3 tl = uHeadP.xyz - p; float d = length(tl); tl /= d; float c = -dot(tl, uHeadD.xyz); if (c > .6) { float e = (swBeam(c) * .32 + .16 * smoothstep(.62, .98, c)) * uHeadP.w / (d * d * .6 + 7.) * smoothstep(.3, 1.6, d), sh = uHeadD.w > 0. ? tile(${HEAD}, p) : 1.;
          float m = textureLod(uNoise, p.xz * .11 + p.y * vec2(.13, -.09) + uTime * vec2(.011, .007), 0.).r * .6 + textureLod(uNoise, p.xy * .27 + p.z * vec2(.21, .17) - uTime * vec2(.004, .013), 0.).g * .4; L += uHeadC.rgb * e * sh * uHeadC.w * .013 * (.35 + 1.5 * smoothstep(.32, .68, m)); } }
        for (int k = 0; k < 4; k++) if (uFC[k].w > 0.)`]],
};
// ---- bounced light: one set of probes for what always burns and one per region, added together as the lamps come and go ----
const LMAX = 4, LPOW = 2.4, PL = 7; // planes per layer: brightness, red share, green share, direction x y z, share of what this probe sees that belongs to the region (first layer: openness)
export async function loadGI(G, U) {
  const L = G.layout, { GI, GRID } = gridsOf(L), N = GI.n[0] * GI.n[1] * GI.n[2], b = await (await fetch(G.assetBase + giFile(L))).arrayBuffer(), h = new Uint32Array(b, 0, 5); if (h[0] !== lightHash(L)) { console.log('render: GI bake is stale, run tools/dev/render/bake_gi.mjs with the chapter'); return null; }
  const raw = new Uint8Array(await new Response(new Blob([new Uint8Array(b, 20)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()), nl = h[1], M = h[2]; let o = 0; const at = new Uint32Array(M); { let m = 0; for (let q = 0; q < N; q++) if (raw[q >> 3] >> (q & 7) & 1) at[m++] = q; o = Math.ceil(N / 8); }
  const lum = new Float32Array(256); for (let i = 0; i < 256; i++) lum[i] = (i / 255) ** LPOW * LMAX;
  const half = THREE.DataUtils.toHalfFloat, tex = new Uint16Array(N * 8), acc = new Float32Array(M * 8), layers = [], P = k => raw.subarray(o + k * M, o + k * M + M);
  for (let l = 0; l < nl; l++) { const p = Array.from({ length: PL }, (_, k) => P(k)); o += PL * M; let n = 0; for (let m = 0; m < M; m++) if (p[0][m] || p[6][m]) n++; const id = new Uint32Array(n), d = new Float32Array(n * 7); let e = 0;
    for (let m = 0; m < M; m++) { if (!p[0][m] && !p[6][m]) continue; const Y = lum[p[0][m]] * 3, r = p[1][m] / 255, g = p[2][m] / 255; id[e] = m; d.set([Y * r, Y * g, Y * Math.max(0, 1 - r - g), p[6][m] / 255, (p[3][m] - 128) / 80 * Y / 3, (p[4][m] - 128) / 80 * Y / 3, (p[5][m] - 128) / 80 * Y / 3], e++ * 7); } layers.push({ id, d, v: 0 }); }
  const list = raw.slice(o, o + GRID.w * GRID.h * GRID.k * 4), dirty = new Uint8Array(M); let cur = 0, busy = false, wait = 0;
  const add = (l, dv) => { const { id, d } = l; for (let e = 0, i = 0; e < id.length; e++, i += 7) { const a = id[e] * 8; for (let k = 0; k < 7; k++) acc[a + k] += d[i + k] * dv; dirty[id[e]] = 1; } l.v += dv; };
  const write = (from, to) => { for (let m = from; m < to; m++) { if (!dirty[m]) continue; dirty[m] = 0; const a = m * 8, q = at[m] * 4, u = q + N * 4, y = (acc[a] + acc[a + 1] + acc[a + 2]) / 3 + 1e-4; for (let k = 0; k < 4; k++) tex[q + k] = half(Math.max(0, acc[a + k])); for (let k = 0; k < 3; k++) tex[u + k] = half(clamp(acc[a + 4 + k] / y, -1.6, 1.6)); tex[u + 3] = half(acc[a + 7]); } };
  // openness sits in the last plane of the first layer; the share plane of that layer is not a region
  { const l = layers[0], { id, d } = l; for (let e = 0; e < id.length; e++) { acc[id[e] * 8 + 7] = d[e * 7 + 3]; d[e * 7 + 3] = 0; } } add(layers[0], 1); write(0, M);
  // out of doors nothing is kept for the air more than a few metres up: it sees the sky
  if (L.probesUp) { const [X, Y, Z] = GI.n, open = half(.95), ok = q => raw[q >> 3] >> (q & 7) & 1; for (let k = 0; k < Z; k++) for (let i = 0; i < X; i++) { if (L.zones.find(z => z.id === L.zoneAt(GI.o[0] + i, GI.o[2] + k)).indoor) continue; for (let j = 1; j < Y; j++) { const q = i + X * (k + Z * j); if (!ok(q) && (ok(q - X * Z) || tex[(q - X * Z + N) * 4 + 3] === open)) tex[(q + N) * 4 + 3] = open; } } }
  const ids = L.regions.map(r => r.id);
  // now: at once. Otherwise a slice per frame, so that a switch never costs a phone a visible hitch
  function update(level, now, dt) {
    wait -= dt; if (now && busy) { write(0, M); busy = false; } if (!busy && (now || wait <= 0)) { for (let i = 0; i < ids.length; i++) { const l = layers[i + 1]; if (!l) continue; const v = level(ids[i]), d = v - l.v; if (Math.abs(d) > (v === 0 || v === 1 ? 1e-6 : .012)) { add(l, d); busy = true; cur = 0; } } wait = .05; }
    if (busy) { const step = now ? M : Math.ceil(M / (G.mobile ? 6 : 2)); write(cur, Math.min(M, cur + step)); cur += step; if (cur >= M) { busy = false; api.gi.needsUpdate = true; } }
  }
  const api = { tex, list, gi: null, update, probes: M }; return api;
}
// ---- the driver ----
export function createMetro(G, U, set, grids, gi, post) {
  const { layout, scene } = G, R = layout.regions, L = set.L, C = G.camera, V3 = () => new THREE.Vector3(), reg = {}, lampOf = {}; for (const l of L) { lampOf[l.id] = l; l.c0 = [...l.color]; }
  const from = { works: layout.objectives.desk?.p, hall: [0, 0, -26], line: [0, 0, 44], ...Object.fromEntries(Object.entries(layout.switches || {}).map(([k, s]) => [k, s.p])) };
  for (const r of R) { const own = L.filter(l => l.pw === r.id), red = L.filter(l => l.dk === r.id), f = from[r.id] || [0, 0, 0]; own.forEach((l, i) => { l.o = l.ord ?? Math.hypot(l.p[0] - f[0], l.p[2] - f[2]); }); own.sort((a, b) => a.o - b.o); const sum = own.reduce((s, l) => s + l.I, 0) || 1, far = own.at(-1)?.o || 1, near = own[0]?.o || 0;
    // a lamp catches when the relay in front of it has closed: nearest first, about three seconds to the last one
    const span = r.id === 'works' ? 2.6 : 1.9; own.forEach((l, i) => { l.at0 = .30 + span * (l.o - near) / Math.max(1, far - near) * .8 + span * .2 * i / own.length + .05 * h1(i * 7.3); l.seed = h1(i * 3.7 + r.id.length); l.big = l.I > 100; }); reg[r.id] = { id: r.id, own, red, sum, want: own.length ? 0 : 1, t: 99, lv: own.length ? 0 : 1, n: 0, pre: 0 }; }
  // 0..1.6 over the seconds since a lamp got its power. The large ones strike: a flash, dark, a stutter, then a long warm rise
  function strike(l, t) { t -= l.at0; if (t < 0) return 0; if (!l.big) return t < .05 ? 1.3 : t < .13 ? .25 : Math.min(1, .7 + t * .5); if (t < .06) return 1.5; if (t < .17) return .04; if (t < .23) return .9; if (t < .34) return .12; return (.38 + .62 * smooth(.3, 2.4, t)) * (t < .9 ? .9 + .1 * Math.sin(t * 90) : 1); }
  let far = 0; const was = V3(); // far: frames left in which everything jumps to where it belongs (respawn, a checkpoint)
  let spin = 0, spinT = 0, spinOn = false; const brk = { b1: 'brk1', b2: 'brk2', b3: 'brk3' }, closed = {}, E = G.events; let cap = null;
  E.on('works:start', e => { spinOn = true; spinT = e.t || 45; spin = 0; }); E.on('works:run', () => { spinOn = false; spin = 0; }); E.on('works:breaker', e => { closed[e.id] = .001; }); E.on('mission:stage', e => { spinOn = false; spin = 0; for (const k in closed) if (e.stage <= 1) delete closed[k]; if (e.stage >= 2) for (const k in brk) closed[k] = 1; });
  function power(dt, first) {
    const P = G.power; for (const id in reg) { const r = reg[id]; if (!r.own.length) continue; const want = P.to[id] ? 1 : 0;
      if (want !== r.want || first) { const jump = first || P.v[id] === want || !!cap; r.want = want; r.t = jump ? 99 : 0; if (jump) far = 9; r.n = jump && want ? r.own.length : 0; r.from = r.lv; } r.t += dt; const t = r.t; let s = 0;
      while (want && r.n < r.own.length && t >= r.own[r.n].at0) { const l = r.own[r.n++]; if (l.type !== 'cove') E.emit('power:lamp', { id: l.id, region: id, p: l.p, n: r.n, of: r.own.length, big: l.big }); }
      const pre = id === 'works' && spinOn && !want ? spin : 0, on = cap ? cap(id) : -1;
      for (const l of r.own) { let k, warm = 0;
        if (on >= 0) k = on; else if (want) { k = t > 9 ? 1 : strike(l, t); warm = t > 9 ? 0 : 1 - smooth(.4, 3.2, t - l.at0); }
        else if (pre > 0) { const n = Math.sin(U.uTime.value * (7 + l.seed * 5) + l.seed * 40) * Math.sin(U.uTime.value * 2.3 + l.seed * 9); k = l.big ? pre * pre * (.34 + .16 * n) + (h1(Math.floor(U.uTime.value * 13) + l.seed * 71) > .985 - pre * .02 ? .5 * pre : 0) : pre * .3; warm = 1; }
        else { k = t < .045 ? (r.from > .3 ? 1.7 : 0) : t < 1.2 ? .035 * (1 - t / 1.2) ** 2 : 0; warm = 1; } // cut: one surge, then only the wire still glows
        l.dim = k; const w = warm * .8; l.color[0] = l.c0[0]; l.color[1] = l.c0[1] * (1 - w * .38); l.color[2] = l.c0[2] * (1 - w * .72); s += l.I * k; }
      const lit = Math.min(1.15, s / r.sum); r.lv = first || r.t > 90 && r.t < 99.5 || on >= 0 ? lit : r.lv + (lit - r.lv) * (1 - Math.exp(-(lit < r.lv ? 40 : 11) * dt)); if (Math.abs(r.lv - lit) < .004) r.lv = lit;
      const red = on >= 0 ? 1 - on : want ? 1 - smooth(.2, 1.1, t) : smooth(.55, .7, t) * (t < 1 ? .5 + .5 * (Math.sin(t * 60) > 0) : 1); for (const l of r.red) l.dim = red; }
    if (spinOn) spin = Math.min(1, spin + dt / spinT);
    for (const k in brk) { const l = lampOf[brk[k]]; if (!l) continue; let c = closed[k] || 0; if (c && c < 1) closed[k] = c = Math.min(1, c + dt * 1.6); const w = c < 1 && c > 0 ? (h1(Math.floor(c * 14)) > .5 ? 1.6 : .1) : 1, a = smooth(.6, 1, c); l.dim = w; l.color[0] = l.c0[0] + (.62 - l.c0[0]) * a; l.color[1] = l.c0[1] + (1 - l.c0[1]) * a; l.color[2] = l.c0[2] + (.35 - l.c0[2]) * a; }
  }
  const level = id => Array.isArray(id) ? Math.min(1, id.reduce((n, [q, k]) => n + (reg[q]?.lv || 0) * k, 0)) : reg[id] ? reg[id].lv : 1, litAt = (x, z) => { const r = G.power.region(x, z); return r ? level(r.id) : G.power.lit(x, z); };
  // ---- how a place looks: between its dark and its lit look. What lies in the other room is left to the probes ----
  const LA = {}, eyeLit = { v: 0 }, look = (id, zone) => id === 'ward' && G.power.v.dawn > .5 ? LIT.dawn : mixLook(LOOKS[id], LIT[id] || LOOKS[id], id === 'terminus' ? eyeLit.v : clamp(level(layout.power?.[id] || id)), LA[id] ||= {});
  // ---- headlamp ----
  const T = G.torch = Object.assign(G.torch || {}, { on: 0, pos: V3(), dir: new THREE.Vector3(0, 0, -1) }), HAND = layout.id === 0, f = V3(), r3 = V3(), up = V3(), tmp = V3(), hit = {}, spot = V3(), cam = new THREE.PerspectiveCamera(104, 1, .12, 34), inCab = (x, z) => grids.cabs.some(c => Math.abs(x - c[0]) < 1.7 && Math.abs(z - c[1]) < 1.95);
  let want = 0, tOn = 9, reach = 6, bounce = 0; const pw = HAND ? 470 : 640;
  function head(dt, cutTo) {
    const e = C.matrixWorld.elements, p = C.position; r3.set(e[0], e[1], e[2]); up.set(e[4], e[5], e[6]); f.set(-e[8], -e[9], -e[10]); const near = cutTo || dt === 0, k = near ? 1 : 1 - Math.exp(-17 * dt);
    T.dir.lerp(f, k).normalize(); if (HAND) T.pos.copy(p).addScaledVector(up, -.15).addScaledVector(r3, .15).addScaledVector(f, .30); else T.pos.copy(p).addScaledVector(up, .17).addScaledVector(r3, -.19).addScaledVector(f, -.02);
    const eye = layout.eyes?.(p.x, p.z, G), lit = eye !== undefined ? eye : inCab(p.x, p.z) ? 1 : litAt(p.x, p.z) * .62 + litAt(p.x + f.x * 7, p.z + f.z * 7) * .38, w = HAND ? !!T.want : want ? lit < .58 : lit < .36; if (near) { want = w ? 1 : 0; tOn = 9; T.on = want; } else if (w !== !!want) { want = w ? 1 : 0; tOn = w ? HAND ? 0 : -.42 : 0; if (!w && !HAND) E.emit('torch:off', {}); }
    const o = tOn; tOn += dt; if (!HAND && want && o < 0 && tOn >= 0) E.emit('torch:on', {}); T.on = want ? tOn < 0 ? 0 : tOn < .05 ? .7 : tOn < .1 ? .1 : tOn < .5 ? .75 + tOn * .5 : 1 : near ? 0 : Math.max(0, T.on - dt * 2.6);
    // how far the core reaches: dimmed close to a wall, as an eye would do it
    const h = T.on > 0 ? G.physics.raycast(T.pos, T.dir, 30, hit) : null, d = h ? h.dist : 30; reach += (d - reach) * (near ? 1 : 1 - Math.exp(-(d < reach ? 16 : 7) * dt)); const g = .42 + .58 * smooth(.3, 7.5, reach), S = pw * T.on * g;
    const lens = G.craft?.has?.('lens'); U.uHeadP.value.set(T.pos.x, T.pos.y, T.pos.z, S > .5 ? S : 0); if (HAND) U.uHeadC.value.set(1.06, .90, .66, 1.2); else U.uHeadC.value.set(.95, .98, 1.04, lens ? 1.15 : 1); const sh = T.on > 0 && post.cfg.ao > 0; // shadows from the high tier up
    U.uHeadD.value.set(T.dir.x, T.dir.y, T.dir.z, sh ? 2 * Math.tan(52 * Math.PI / 180) / (G.mobile ? 512 : 1024) : -1); if (sh) { cam.position.copy(T.pos); cam.up.copy(Math.abs(T.dir.y) > .95 ? r3 : tmp.set(0, 1, 0)); cam.lookAt(tmp.copy(T.pos).add(T.dir)); cam.updateMatrixWorld(); }
    if (h) { tmp.copy(h.point).addScaledVector(h.normal, .5).addScaledVector(T.dir, -.35); spot.lerp(tmp, near ? 1 : 1 - Math.exp(-9 * dt)); bounce += ((h.dist < 24 ? 1 : 0) - bounce) * (near ? 1 : 1 - Math.exp(-8 * dt)); } else bounce *= near ? 0 : Math.exp(-8 * dt);
    const wid = clamp(reach * .22, .3, 2.4), bk = S * bounce * .0105 * reach * reach / (reach * reach * .72 + 10); U.uHeadB.value.set(spot.x, spot.y, spot.z, 1.2 + wid * wid); U.uHeadBC.value.set(bk * 1.0, bk * .97, bk * .92, 0); return sh;
  }
  // the lamp on the gun: from above and behind, a little to the left; and what comes back from the wall ahead
  function gun() { if (T.on < .01) return; const VD = U.uVD.value, VC = U.uVC.value, k = T.on, b = U.uHeadBC.value.x; tmp.copy(up).multiplyScalar(.62).addScaledVector(r3, -.46).addScaledVector(f, -.55).normalize(); const near = .45 + .55 * smooth(.3, 6.5, reach), g = 1.75 * near * k;
    for (let i = 0; i < 3; i++) VD[4 + i] += ((i ? i > 1 ? tmp.z : tmp.y : tmp.x) - VD[4 + i]) * k; VC[4] = VC[4] * (1 - k) + g * .95; VC[5] = VC[5] * (1 - k) + g * .98; VC[6] = VC[6] * (1 - k) + g * 1.04; const q = b * .5; VC[8] += q; VC[9] += q; VC[10] += q * .96; }
  // ---- dust: a box of slow motes that travels with the eye. They are seen where the beam or a lit room catches them ----
  const n = G.mobile ? 260 : 900, geo = new THREE.BufferGeometry(), sd = new Float32Array(n * 3), s4 = new Float32Array(n * 4); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) sd[i * 3 + k] = h1(i * 3.1 + k * 17.7 + .5); for (let k = 0; k < 4; k++) s4[i * 4 + k] = h1(i * 5.3 + k * 9.1 + 2.2); } geo.setAttribute('position', new THREE.BufferAttribute(sd, 3)); geo.setAttribute('sd', new THREE.BufferAttribute(s4, 4));
  const uPx = { value: 600 }, uGold = { value: 0 }, motes = new THREE.Points(geo, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { uTime: U.uTime, uHeadP: U.uHeadP, uHeadD: U.uHeadD, uHeadC: U.uHeadC, uHeadB: U.uHeadB, uHeadBC: U.uHeadBC, uPx, uGold },
    vertexShader: /* glsl */`${BEAM} uniform float uTime, uPx, uGold; attribute vec4 sd; varying vec3 vC; varying float vS; void main(){ const vec3 B = vec3(9., 5., 9.); vec3 cam = cameraPosition; float t = uTime, s = sd.x * 6.28;
      vec3 p = position * B + vec3(sin(t * .13 + s) * .5 + t * .021, -t * (.018 + .05 * sd.y) + sin(t * .31 + s * 2.) * .06, cos(t * .11 + s * 3.) * .5); p = mod(p - cam + B * .5, B) - B * .5 + cam; vec4 v = viewMatrix * vec4(p, 1.); float d = -v.z; vec3 r = p - uHeadP.xyz; float hd = length(r);
      float e = swBeam(dot(r / hd, uHeadD.xyz)) * uHeadP.w / (hd * hd + 5.), glint = .35 + .65 * pow(.5 + .5 * sin(t * (.7 + sd.z * 1.9) + s * 5.), 3.), edge = (1. - smoothstep(3.2, 4.5, max(abs(p.x - cam.x), abs(p.z - cam.z)))) * smoothstep(.28, .8, d);
      float w = (.0045 + .010 * sd.w * sd.w * sd.w), px = w * uPx / max(d, .1), blur = 1. + 2.2 * (1. - smoothstep(.3, 1.4, d)), size = max(px * blur, 1.5); vS = blur; vC = (uHeadC.rgb * e * .10 + vec3(1., .74, .42) * uGold) * glint * edge * min(1., px * px / (size * size) * 2.2); gl_Position = projectionMatrix * v; gl_PointSize = min(size, 22.); if (max(vC.r, vC.g) < .0008) gl_Position = vec4(2., 2., 2., 1.); }`,
    fragmentShader: `varying vec3 vC; varying float vS; void main(){ float r = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(vC * (1. - smoothstep(.25, 1., r)), 0.); }` })); motes.frustumCulled = false; motes.name = 'motes'; motes.renderOrder = 7; scene.add(motes);
  let seenLit = 0; const fog = scene.fog;
  const api = {
    level, lamp: id => lampOf[id]?.k ?? 0, motes, look, eyeLit, cam, shadow: false,
    // every lamp at one level (id -> 0..1), for the pictures taken while loading. null: back to the power
    hold(fn) { cap = fn; motes.visible = !fn; },
    before(dt, cutTo) { if (was.distanceToSquared(C.position) > 25) far = 2; was.copy(C.position); power(dt, cutTo); if (far > 0) { cutTo = true; far = Math.min(far, 2) - 1; } gi?.update(level, cutTo || !!cap, dt); const p = C.position, l = clamp(litAt(p.x, p.z)); eyeLit.v += (l - eyeLit.v) * (cutTo || cap ? 1 : 1 - Math.exp(-(l > eyeLit.v ? 2.2 : 9) * dt)); },
    // speed of the eye: slow to get used to the dark, a moment to get used to the light
    adapt: up => up ? .9 : 1.9,
    after(dt, cutTo, eye) { cutTo ||= far > 0; this.shadow = head(cap ? 0 : dt, cutTo); if (cap) { U.uHeadP.value.w = 0; U.uHeadBC.value.set(0, 0, 0, 0); this.shadow = false; } gun(); uPx.value = post.size[1] * C.projectionMatrix.elements[5] * .5; seenLit = eyeLit.v; uGold.value = .035 * seenLit; motes.visible = !cap; fog.color.setRGB(eye.room[0], eye.room[1], eye.room[2]); },
  };
  return api;
}
