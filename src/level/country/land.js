// The ground of the valley and the hills around it: one height field, seven photographed layers in two texture arrays, mixed by a painted map and by slope.
import * as THREE from 'three'; import { hook } from '../materials.js'; import { height, cover } from './height.js';
const NL = 7, TILE = [2.6, 2.4, 2.2, 5.5, 2.6, 3, 2.6], ROUGH = [.92, .90, .82, .86, .66, .88, .94];
async function arrays(G) {
  const S = G.mobile ? 512 : 1024, dir = `${G.assetBase}${G.mobile ? 'mobile/' : 'hd/'}textures/mc4_g`, cv = document.createElement('canvas'); cv.width = cv.height = S; const c = cv.getContext('2d', { willReadFrequently: true }), load = async k => { const d = new Uint8Array(S * S * 4 * NL), im = await Promise.all(Array.from({ length: NL }, (_, i) => fetch(`${dir}${i}_${k}.webp`).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })))); im.forEach((b, i) => { c.drawImage(b, 0, 0, S, S); d.set(c.getImageData(0, 0, S, S).data, i * S * S * 4); b.close(); });
    const t = new THREE.DataArrayTexture(d, S, S, NL); t.format = THREE.RGBAFormat; if (k === 'a') t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = G.mobile ? 2 : 8; t.needsUpdate = true; return t; };
  const [a, n] = [await load('a'), await load('n')]; return { a, n };
}
export const MAP = { x0: -64, z0: -224, w: 128, h: 272 }; // the painted part, metres
function paint(G) {
  const q = G.mobile ? 2 : 4, W = MAP.w * q, H = MAP.h * q, A = new Uint8Array(W * H * 4), B = new Uint8Array(W * H * 4); for (let k = 0; k < H; k++) for (let i = 0; i < W; i++) { const w = cover(MAP.x0 + (i + .5) / q, MAP.z0 + (k + .5) / q), o = (k * W + i) * 4; for (let j = 0; j < 4; j++) { A[o + j] = w[j] * 255; B[o + j] = (w[j + 4] || 0) * 255; } }
  return [A, B].map(d => { const t = new THREE.DataTexture(d, W, H); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; });
}
export async function buildLand(G, zone) {
  const [{ a, n }, [s1, s2]] = [await arrays(G), paint(G)], m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9 }), u = { tLA: { value: a }, tLN: { value: n }, tS1: { value: s1 }, tS2: { value: s2 } }; m.name = 'land'; m.envMapIntensity = .6;
  hook(m, 'land', sh => {
    Object.assign(sh.uniforms, u); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLP, vLN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLP = position; vLN = normal;');
    let f = sh.fragmentShader; const rep = (x, y) => { if (!f.includes(x)) console.warn('land: missing', x); f = f.replace(x, () => y); };
    rep('#include <common>', /* glsl */`#include <common>
varying vec3 vLP, vLN; uniform mediump sampler2DArray tLA, tLN; uniform sampler2D tS1, tS2; float lnR = .9, lnH = 0.; vec3 lnN = vec3(0.);
const float LT[${NL}] = float[](${TILE.map(t => (1 / t).toFixed(4)).join(', ')}); const float LR[${NL}] = float[](${ROUGH.map(t => t.toFixed(2)).join(', ')});
float lh(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); } float lv(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(lh(i), lh(i + vec2(1., 0.)), f.x), mix(lh(i + vec2(0., 1.)), lh(i + 1.), f.x), f.y); }`);
    rep('#include <map_fragment>', /* glsl */`{ vec3 N = normalize(vLN); vec2 suv = (vLP.xz - vec2(${MAP.x0}., ${MAP.z0}.)) / vec2(${MAP.w}., ${MAP.h}.); vec4 A = texture2D(tS1, suv), B = texture2D(tS2, suv); float w[${NL}]; for (int i = 0; i < 4; i++) w[i] = A[i]; for (int i = 4; i < ${NL}; i++) w[i] = B[i - 4];
  float big = lv(vLP.xz * .045), mid = lv(vLP.xz * .31 + 7.), D = length(vViewPosition); float inside = step(0., suv.x) * step(suv.x, 1.) * step(0., suv.y) * step(suv.y, 1.); if (inside < .5) { for (int i = 0; i < ${NL}; i++) w[i] = 0.; w[0] = 1. - .7 * smoothstep(.45, .7, big); w[6] = 1. - w[0]; }
  float rk = smoothstep(.80, .66, N.y + (mid - .5) * .16) * step(-1.2, vLP.y); rk = max(rk, smoothstep(-.35, -1.1, vLP.y) * 0.); for (int i = 0; i < ${NL}; i++) w[i] *= 1. - rk; w[3] += rk; if (vLP.y < -.25) { float b = smoothstep(-.25, -.8, vLP.y); for (int i = 0; i < ${NL}; i++) w[i] *= 1. - b; w[4] += b; }
  vec3 col[${NL}]; vec3 bn[${NL}]; float hh[${NL}]; float top = 0.; float up = step(.7, N.y); vec2 pr = up > .5 ? vLP.xz : abs(N.x) > abs(N.z) ? vLP.zy : vLP.xy; vec2 px = dFdx(vLP.xz) + dFdx(vLP.y) * .7, py = dFdy(vLP.xz) + dFdy(vLP.y) * .7;
  for (int i = 0; i < ${NL}; i++) { hh[i] = 0.; if (w[i] < .02) continue; vec2 q = (i == 3 ? pr : vLP.xz) * LT[i]; vec2 gx = px * LT[i], gy = py * LT[i]; vec2 q2 = mat2(.8, .6, -.6, .8) * q * .83 + 3.7; float k = smoothstep(.38, .62, lv(vLP.xz * .55 + float(i) * 9.)); // two turned copies of each photograph, so it never repeats
    vec3 c1 = textureGrad(tLA, vec3(q, float(i)), gx, gy).rgb, c2 = textureGrad(tLA, vec3(q2, float(i)), gx, gy).rgb, n1 = textureGrad(tLN, vec3(q, float(i)), gx, gy).rgb, n2 = textureGrad(tLN, vec3(q2, float(i)), gx, gy).rgb; col[i] = mix(c1, c2, k); vec2 b2 = n2.xy * 2. - 1.; b2 = vec2(.8 * b2.x + .6 * b2.y, -.6 * b2.x + .8 * b2.y); bn[i] = vec3(mix(n1.xy * 2. - 1., b2, k), mix(n1.z, n2.z, k)); hh[i] = bn[i].z * .55 + w[i] * 1.25; top = max(top, hh[i]); }
  vec3 c = vec3(0.); float s = 1e-4; lnR = 0.; for (int i = 0; i < ${NL}; i++) { if (w[i] < .02) continue; float k = max(hh[i] - top + .22, 0.) * min(1., w[i] * 6.); c += col[i] * k; lnN += bn[i] * k; lnR += LR[i] * k; s += k; } c /= s; lnN /= s; lnR /= s; lnN.xy *= mix(1.25, .5, smoothstep(6., 60., D));
  c *= mix(.80, 1.18, big) * mix(.90, 1.10, mid); float wet = smoothstep(-.02, -.9, vLP.y); c *= mix(1., .5, wet); lnR *= mix(1., .45, wet); diffuseColor.rgb = c; }`);
    rep('#include <roughnessmap_fragment>', 'float roughnessFactor = lnR;');
    rep('#include <normal_fragment_maps>', /* glsl */`{ vec3 wn = normalize(vLN), t = normalize(cross(vec3(0., 0., 1.), wn)), b = cross(wn, t); normal = normalize((viewMatrix * vec4(normalize(wn + t * lnN.x - b * lnN.y), 0.)).xyz); }
#include <normal_fragment_maps>`); sh.fragmentShader = f;
  });
  const lg = new THREE.Group(); lg.name = 'land'; const grid = (x0, z0, x1, z1, st, skip) => { const nx = Math.round((x1 - x0) / st), nz = Math.round((z1 - z0) / st), P = new Float32Array((nx + 1) * (nz + 1) * 3), N = new Float32Array(P.length), I = []; for (let k = 0, o = 0; k <= nz; k++) for (let i = 0; i <= nx; i++, o += 3) { const x = x0 + i * st, z = z0 + k * st, e = Math.max(.25, st * .4), h = height(x, z); P[o] = x; P[o + 1] = h; P[o + 2] = z; const dx = height(x + e, z) - height(x - e, z), dz = height(x, z + e) - height(x, z - e), l = Math.hypot(dx, 2 * e, dz); N[o] = -dx / l; N[o + 1] = 2 * e / l; N[o + 2] = -dz / l; }
    for (let k = 0; k < nz; k++) for (let i = 0; i < nx; i++) { if (skip && skip(x0 + i * st, z0 + k * st, st)) continue; const a = k * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1; I.push(a, c, b, b, c, d); } if (!I.length) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setIndex(I); const o = new THREE.Mesh(g, m); o.name = 'land'; lg.add(o); return o; };
  const f = G.mobile ? 2 : 1; for (let z = -224; z < 48; z += 34) for (const [a, b, st] of [[-64, -40, f], [-40, 40, G.mobile ? 4 : 2], [40, 64, f]]) grid(a, z, b, z + 34, z < -90 && z > -130 || z > 10 || z < -190 ? Math.min(st, f) : st, (x, q, s) => x > -4.4 && x + s < 4.4 && q >= 33 && q + s <= 50);
  const inner = (x, z, s) => x >= -64 && x + s <= 64 && z >= -224 && z + s <= 48; for (const [a, b, c, d] of [[-320, -480, 0, -224], [0, -480, 320, -224], [-320, -224, -64, -88], [-320, -88, -64, 48], [64, -224, 320, -88], [64, -88, 320, 48], [-320, 48, 0, 304], [0, 48, 320, 304]]) grid(a, b, c, d, 8, inner);
  zone.add(lg); return { group: lg, material: m, tex: { a, n } };
}
