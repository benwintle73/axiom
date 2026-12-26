import * as THREE from 'three';
import { NTAB, liftGLSL } from './lightdefs.js';
import { DAWN_PARS, DAWN_SURF, DAWN_PUDDLE, DAWN_FOG } from './dawn.js';
// Shared uniforms (live objects: every hooked material points at the same values) and the GLSL that replaces three's light loop.
export const NF = 4; // pooled flash lights
export function createUniforms() {
  const v = (...a) => new THREE.Vector4(...a), f = n => new Float32Array(n), two = () => ({ value: f(8) });
  return {
    uToWorld: { value: new THREE.Matrix4() }, uVM: { value: 0 }, uTime: { value: 0 }, uCheap: { value: 0 },
    uTab: { value: null }, uDynW: { value: new THREE.Vector3() }, // lights and shadow tiles, see TAB
    uShadow: { value: null }, uGI: { value: null }, uGrid: { value: null }, uNoise: { value: null },
    uFP: { value: f(NF * 4) }, uFC: { value: f(NF * 4) }, uVD: { value: f(12) }, uVC: { value: f(16) }, // viewmodel lights; the 4th colour is the shoulder fill
    uBlast: { value: v(.3, .1, -.9, 0) }, uSplit: { value: -1e4 },
    uSkyC: two(), uAmbC: two(), uMixC: two(), uRoomC: two(), uFogC: two(), // [side A, side B] of the doorway: rgb + (-, reflections, -, beam strength); uMixC = haze takes sky colour, floor mirror; uFogC = density, near floor, falloff, bounce light
    uKeyD: { value: new THREE.Vector3(0, 1, 0) }, uKeyC: { value: new THREE.Vector4() }, // soft light from the bright side of the sky; w = darkening of far bodies
    uHz: { value: f(12) }, uHzK: { value: v(0, -1, 3, 8) }, uRoll: { value: 0 }, uJit: { value: new THREE.Vector2() }, // the top tier moves its noise every frame and gathers it, see temporal.js
    uTier: { value: v(8, 4, 0, 1) }, // max lights per pixel, shadow taps, shadows that soften with distance, floor mirror on
    uRefl: { value: null }, uReflB: { value: null }, uReflM: { value: new THREE.Matrix4() }, uPool: { value: v(0, 0, 1, 0) }, uWetK: { value: 0 }, uEnvK: { value: 1 },
  };
}
// haze colour by direction; the sky, the fog and the fallback reflection all use this, so silhouettes dissolve into the same light
export const HAZE = /* glsl */`
uniform vec4 uBlast, uHzK; uniform vec3 uHz[4];
vec3 swHaze(vec3 d){
  float up = max(d.y, 0.), a = clamp(.5 + .5 * dot(normalize(d.xz + 1e-5), uHzK.xy), 1e-4, 1.), g = pow(a, uHzK.z), r = (up - .15) / .13;
  return mix(uHz[0], uHz[1], exp(-up * 3.4)) * (1. - .7 * g * exp(-up * 4.)) + uHz[2] * g * exp(-up * uHzK.w) + uHz[3] * sqrt(g) * a * exp(-r * r) + uBlast.w * vec3(1., .42, .13) * pow(max(dot(normalize(d.xz + 1e-5), normalize(uBlast.xz)), 0.), 12.) * exp(-up * 6.);
}`;
// light table: rows 0..3 position+range, direction+outer cone, colour+inner cone, (shadow tile, body tile, beam strength, texel size); rows 4..8 shadow tile matrix and its place in the atlas
export const TAB = /* glsl */`
uniform highp sampler2D uTab;
#define LP(i) texelFetch(uTab, ivec2(i, 0), 0)
#define LD(i) texelFetch(uTab, ivec2(i, 1), 0)
#define LC(i) texelFetch(uTab, ivec2(i, 2), 0)
#define LS(i) texelFetch(uTab, ivec2(i, 3), 0)
#define NL ${NTAB}
mat4 swTM(int t){ return mat4(texelFetch(uTab, ivec2(t, 4), 0), texelFetch(uTab, ivec2(t, 5), 0), texelFetch(uTab, ivec2(t, 6), 0), texelFetch(uTab, ivec2(t, 7), 0)); }
#define TR(t) texelFetch(uTab, ivec2(t, 8), 0)
`;
export const cellGLSL = ({ GRID: g }) => `clamp(ivec2(floor((wp.xz - vec2(${g.o[0]}.,${g.o[1]}.)) / ${g.cell}.)), ivec2(0), ivec2(${g.w - 1}, ${g.h - 1}))`;
// top tier: a shadow is sharp where it starts and softer the further it falls. How far away the thing in the way is, is felt out by asking again from points nearer to the lamp
const SOFT = /* glsl */`
float swSoft(int t, vec3 wp, vec3 gn, float d, float tx, int taps){
  float A = float(textureSize(uShadow, 0).x), ws = min(.24, .26 / max(d - 2., 1.)), ph = swIGN(gl_FragCoord.xy + 17.) * 6.2832; vec3 p0 = wp + gn * (.012 + tx * 1.7 + ws * .35); vec4 R = TR(t); vec2 lo = R.xy + .0006, hi = R.xy + R.z - .0006; vec4 o = vec4(0.);
  for (int k = 0; k < 4; k++) { float up = k == 0 ? .03 : k == 1 ? .22 : k == 2 ? .7 : 1.8; if (up > d * .8) break; vec4 c = swTM(t) * vec4(p0 + swTl * up, 1.); if (c.w <= 0.) return 1.; c.xyz /= c.w; if (any(greaterThan(abs(c.xyz - .5), vec3(.5)))) { if (k == 0) return 1.; break; }
    float rad = ws * d / max(d - up, .5) / (max(tx, 1e-5) * A), s = 0.; vec2 uv = R.xy + c.xy * R.z; for (int i = 0; i < 4; i++) { float a = (float(i) + float(k) * .37) * 1.5708 + ph, r = rad * (i > 1 ? .45 : 1.); s += texture(uShadow, vec3(clamp(uv + vec2(cos(a), sin(a)) * r, lo, hi), c.z - .00016)); } o[k] = 1. - s * .25; if (k == 0 && o.x <= 0.) return 1.; if (o[k] <= 0.) break; }
  float b = (.03 * o.x + .19 * o.y + .48 * o.z + 2.2 * o.w) / o.x, w = clamp(.13 * b / max(d - b, .5), tx * .9, ws); return swTile(t, wp + gn * (.012 + tx * 1.7 + w * .55), w / (max(tx, 1e-5) * A) / (R.z * 4.), taps);
}
`;
const PARS = (g, { GRID, GI, cabs, lift } = g) => /* glsl */`
${TAB}
#define NF ${NF}
uniform mat4 uToWorld; uniform float uVM, uTime, uCheap, uEnvK; uniform float uSplit; uniform vec4 uSkyC[2], uAmbC[2], uMixC[2], uRoomC[2], uFogC[2], uKeyC; uniform vec3 uDynW, uKeyD;
uniform highp sampler2DShadow uShadow; uniform highp sampler3D uGI; uniform sampler2D uGrid, uNoise; uniform vec4 uFP[NF], uFC[NF], uVD[3], uVC[4], uTier;
#ifdef SW_GROUND
uniform sampler2D uRefl, uReflB; uniform mat4 uReflM; uniform vec4 uPool; uniform float uWetK;
#endif
${HAZE}
uniform vec2 uJit; float swIGN(vec2 p){ return fract(52.9829189 * fract(dot(p + uJit, vec2(.06711056,.00583715)))); }
float swHash(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec4 swSky, swAmb, swMix, swRoom, swFog; // this pixel's side of the doorway
void swSide(vec3 p){ float z = p.z; float k = clamp(.5 - (z - uSplit) * 1.2, 0., 1.); swSky = mix(uSkyC[0], uSkyC[1], k); swAmb = mix(uAmbC[0], uAmbC[1], k); swMix = mix(uMixC[0], uMixC[1], k); swRoom = mix(uRoomC[0], uRoomC[1], k); swFog = mix(uFogC[0], uFogC[1], k); 
  // inside the cabs nothing of the place around them counts, so the two cabs of a ride look the same
  float cab = 0.; ${cabs.map(c => `if (abs(p.x - ${c[0].toFixed(2)}) < 1.68 && abs(z - ${c[1].toFixed(2)}) < 1.86 && p.y < 3.05) cab = 1.;`).join(' ')}
  if (cab > .5) { swSky.rgb = vec3(0.); swAmb.rgb = vec3(.12, .155, .18); swMix.xy = vec2(0.); swRoom.rgb = vec3(.05, .06, .075); } }
float swTile(int t, vec3 p, float rad, int taps){
  vec4 c = swTM(t) * vec4(p, 1.); if (c.w <= 0.) return 1.; c.xyz /= c.w; if (any(greaterThan(abs(c.xyz - .5), vec3(.5)))) return 1.;
  vec4 R = TR(t); vec2 lo = R.xy + .0006, hi = R.xy + R.z - .0006, uv = R.xy + c.xy * R.z; float z = c.z - .00012; rad *= R.z * 4.;
  if (taps <= 1) return texture(uShadow, vec3(clamp(uv, lo, hi), z));
  float ph = swIGN(gl_FragCoord.xy) * 6.2832, s = 0.;
  for (int i = 0; i < taps; i++) { float r = sqrt((float(i) + .5) / float(taps)) * rad, a = float(i) * 2.399963 + ph; s += texture(uShadow, vec3(clamp(uv + vec2(cos(a), sin(a)) * r, lo, hi), z)); }
  return s / float(taps);
}
// hard limits: one static tile + at most one dynamic tile per light
vec3 swTl = vec3(0., 1., 0.); // towards the lamp in question
${g.soft ? SOFT : ''}
float swStat = 1.; // static part of the last shadow lookup
float swShadow(vec4 s, vec3 wp, vec3 gn, float d){
  swStat = 1.; if (s.x < 0.) return 1.; int taps = uCheap > .5 ? 1 : int(uTier.y); float tx = d * s.w;
  vec3 p = wp + gn * (.012 + tx * 1.7); float r = .00028 * (1. + 9. / (d + 2.));
  ${g.soft ? 'float v = uTier.z > .5 && uCheap < .5 && d < 60. ? swSoft(int(s.x), wp, gn, d, tx, taps) : swTile(int(s.x), p, r, taps);' : 'float v = swTile(int(s.x), p, r, taps);'} swStat = v;
  if (s.y >= 0. && v > .01 && uCheap < .5) v = min(v, mix(1., swTile(int(s.y), wp + gn * (.01 + tx), r * 1.3, taps), uDynW[int(s.y)]));
  return v;
}
float swAtten(float R, vec4 D, float ci, vec3 toL, float d2, float d){
  if (d > R) return 0.;
  float c = -dot(toL, D.xyz), s = smoothstep(D.w, ci, c), w = d2 / (R * R); w = 1. - w * w; return s * w * w / (d2 + .3);
}
ivec2 swCell(vec3 wp){ return ${cellGLSL(g)}; }
${liftGLSL(lift)}vec4 swProbe(vec3 wp, vec3 n, out vec4 L1){
  vec3 g = (wp${lift ? ' - vec3(0., swLift(wp), 0.)' : ''} + n * .55 - vec3(${GI.o[0]}., ${GI.o[1]}, ${GI.o[2]}.)) / vec3(${GI.s[0]}., ${GI.s[1]}, ${GI.s[2]}.) + .5;
  float ny = ${GI.n[1]}., y = clamp(g.y, .5, ny - .5); vec2 uv = g.xz / vec2(${GI.n[0]}., ${GI.n[2]}.);
  L1 = texture(uGI, vec3(uv, (y + ny) / (2. * ny))); return max(texture(uGI, vec3(uv, y / (2. * ny))), 0.);
}
float swFogAmt(vec3 a, vec3 b){ vec3 v = b - a; float d = length(v), k = swFog.z, dy = v.y; float ea = exp(-k * max(a.y, -2.)), eb = exp(-k * max(b.y, -2.)); float g = abs(dy) > .05 ? (ea - eb) / (k * dy) : ea; return (1. - exp(-(swFog.x * d + swFog.y * d * abs(g)))); }
vec3 swF(vec3 f0, float vh){ return f0 + (1. - f0) * pow(1. - vh, 5.); }
`;
// surface: runs after normal maps, before the BRDF setup. Everything is dry, apart from one small pool under a broken pipe
const SURF = /* glsl */`
vec3 swP = (uToWorld * vec4(-vViewPosition, 1.)).xyz; mat3 swR = mat3(uToWorld); vec3 swGN = normalize(swR * nonPerturbedNormal), swWN = swR * normal; vec3 swEye = uToWorld[3].xyz; float swDist = length(vViewPosition); float swPud = 0.; swSide(swP);
#ifdef SW_GROUND
roughnessFactor *= 1. - .55 * swMix.y; // polished
float swDamp = 0.;
if (uWetK > 0. && swMix.x > .01 && swGN.y > .8) { // streets after burst mains and hoses: damp nearly everywhere, water standing in the low places
  float a = texture(uNoise, swP.xz * .031 + .37).r, b = texture(uNoise, swP.xz * .17).g, w = a * .82 + b * .18, k = uWetK * swMix.x;
#ifdef SW_RELIEF
  w += (.55 - texture(roughnessMap, vRoughnessMapUv).b) * .10; // joints and cracks fill first, stones stand clear
#endif
  swDamp = smoothstep(.26, .44, w) * k; float pud = smoothstep(.485, .535, w) * k; swPud = max(swPud, pud);
  diffuseColor.rgb *= mix(1., .72, swDamp); roughnessFactor = mix(mix(roughnessFactor, roughnessFactor * .26 + .05, swDamp), .035, pud);
  vec2 q = (texture(uNoise, swP.xz * .29 + uTime * .008).rg - .5) * .014; swWN = normalize(mix(swWN, vec3(q.x, 1., q.y), pud * .96)); normal = normalize(swWN * swR); }
if (uVM < .5 && uPool.w > 0.) { float d = length(swP.xz - uPool.xy) / uPool.z; if (d < 1.6) { d += (texture(uNoise, swP.xz * .11).r - .5) * .9; float damp = smoothstep(1.25, .8, d) * uPool.w; swPud = smoothstep(.86, .76, d) * uPool.w;
  diffuseColor.rgb *= mix(1., .42, damp); roughnessFactor = mix(mix(roughnessFactor, roughnessFactor * .5 + .08, damp), .04, swPud); vec2 q = swP.xz - uPool.xy; float r = length(q) + 1e-3, w = sin(r * 34. - uTime * 9.) * exp(-r * 2.6) * (.6 + .4 * sin(uTime * 2.3)); vec2 rp = q / r * w * .05 + (texture(uNoise, swP.xz * .5 + uTime * .02).rg - .5) * .012; swWN = normalize(mix(swWN, vec3(rp.x, 1., rp.y), swPud)); normal = normalize(swWN * swR); } }
#endif
`;
const LIGHTS = ({ GRID }) => /* glsl */`
vec3 swV = normalize(swEye - swP); vec4 swL1; vec4 swA = swProbe(swP, swGN, swL1); float swLitS = .02, swLitD = .02;
#define SW_ADD(DIRW, COL) directLight.color = (COL); directLight.direction = normalize((DIRW) * swR); directLight.visible = true; RE_Direct(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
if (uVM > .5) {
#ifdef USE_CLEARCOAT
material.clearcoat *= .55; // the gun rig is brighter than the street: keep the lacquer from turning into glitter
#endif
for (int i = 0; i < 3; i++) { SW_ADD(uVD[i].xyz, uVC[i].rgb) }
  // weak shoulder fill, tinted and scaled by the nearest lamp, so the flank turned to the eye in a reload is dark but not black
  directLight.color = uVC[3].rgb + uVC[0].rgb * .12; directLight.direction = normalize(vec3(-.55,.62,.80)); RE_Direct(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight); }
else {
  ivec2 cell = swCell(swP); int left = uCheap > .5 ? 3 : int(uTier.x);
  for (int k = 0; k < ${GRID.k}; k++) { vec4 g = texelFetch(uGrid, ivec2(cell.x * ${GRID.k} + k, cell.y), 0) * 255.;
    for (int j = 0; j < 4; j++) { int i = int(g[j] + .5); if (i >= NL || left <= 0) { k = 9; break; }
      vec4 lp = LP(i); vec3 tl = lp.xyz - swP; float d2 = dot(tl, tl), d = sqrt(d2); tl /= d; vec4 lc = LC(i); float at = swAtten(lp.w, LD(i), lc.w, tl, d2, d); if (at * (lc.x + lc.y + lc.z) < .004) continue; left--;
      float nl = max(dot(swWN, tl), dot(swGN, tl)); if (nl <= 0.) continue; swTl = tl; float sh = swShadow(LS(i), swP, swGN, d); { float e = at * dot(lc.rgb, vec3(.33)); swLitS += e * swStat; swLitD += e * sh; } if (sh < .004) continue; SW_ADD(tl, lc.rgb * at * sh) } }
}
if (uKeyC.x > 0. && swL1.w > .004) { // the bright side of the sky: a wide, soft light, so it wraps a little
  float kw = max(dot(swWN, uKeyD) * .8 + .2, 0.); irradiance += uKeyC.rgb * swL1.w * kw * (.5 - .3 * uVM); SW_ADD(uKeyD, uKeyC.rgb * swL1.w * (.5 - .15 * uVM)) }
for (int i = 0; i < NF; i++) { if (uFC[i].w <= 0.) continue; vec3 tl = uFP[i].xyz - swP; float d2 = dot(tl, tl), R = uFP[i].w; if (d2 > R * R) continue; float w = 1. - d2 / (R * R); tl /= sqrt(d2) + 1e-4; if (dot(swGN, tl) < -.2) continue; SW_ADD(tl, uFC[i].rgb * w * w / (d2 + .25)) }
if (uBlast.w > .001) { SW_ADD(normalize(uBlast.xyz), vec3(1.,.45,.16) * uBlast.w * 1.6 * swL1.w) }
`;
const INDIRECT = ({ GRID }) => /* glsl */`
{
  float lift = .55 + .45 * swGN.y; vec3 nn = swWN; vec3 E = swA.rgb * swFog.w * max(vec3(.12), vec3(1. + dot(swL1.xyz, nn))); vec3 S = swSky.rgb * swA.w * (.62 + .38 * nn.y);
  irradiance += E * .92 + S + swAmb.rgb * (.7 + .3 * nn.y);
  vec3 R = reflect(-swV, swWN); float ek = uEnvK * (1. + .15 * uVM);
  // the captured surroundings are stored at unit brightness: what lights this spot decides how bright they are here
  vec3 occ = max((E * .8 + S * .75 + swAmb.rgb + uKeyC.rgb * swL1.w * .25) * .3183, vec3(.02 * uVM)) * swAmb.w;
  #if defined(USE_ENVMAP)
  vec3 rr = normalize(mix(R, swWN, material.roughness * material.roughness * material.roughness * material.roughness));
  vec3 er = textureLod(envMap, envMapRotation * rr, roughnessToMip(material.roughness)).rgb;
  radiance += er * ek * occ;
  #ifdef USE_CLEARCOAT
  { vec3 cr = reflect(-swV, swR * geometryClearcoatNormal); clearcoatRadiance += textureLod(envMap, envMapRotation * cr, roughnessToMip(material.clearcoatRoughness)).rgb * uEnvK * occ; }
  #endif
  #endif
  #ifdef SW_GROUND
  float gl = max(max(swMix.y, swPud), swDamp * .85); // polished stone indoors, and the pool
  if (gl > .02 && uTier.w > .5 && uCheap < .5) { // sharp mirror in water, softened by how rough and how far the floor is
    vec4 c = uReflM * vec4(swP, 1.); vec2 uv = c.xy / c.w, dv = swWN.xz, side = normalize(vec2(-swV.z, swV.x) + 1e-5), fw = vec2(side.y, -side.x), sv = vec2(dot(dv, side), dot(dv, fw));
    vec3 soft = textureLod(uReflB, uv + sv * vec2(.10,.30), material.roughness * 2.2).rgb, sharp = min(textureLod(uRefl, uv + sv * vec2(.25,.6), material.roughness * 5.).rgb, vec3(12.)), pr = mix(sharp, soft, smoothstep(.06, .5, material.roughness) * .85);
    vec2 eg = smoothstep(vec2(0.), vec2(.03), uv) * smoothstep(vec2(0.), vec2(.03), 1. - uv); pr *= 1. + 1.6 * max(swPud, swDamp) * uWetK * swMix.x; /* a camera exposed for a dark street shows wet ground brighter than the sum says */ radiance = mix(radiance, pr, eg.x * eg.y * gl);
  } else if (gl > .02) { // no mirror on this tier: lamps still leave streaks on the polished floor
    ivec2 cell = swCell(swP); float a = max(material.roughness * .7, .12); a *= a;
    for (int k = 0; k < 6; k++) { int i = int(texelFetch(uGrid, ivec2(cell.x * ${GRID.k} + (k >> 2), cell.y), 0)[k & 3] * 255. + .5); if (i >= NL) break; vec4 lc = LC(i); if (lc.x + lc.y + lc.z < .01) continue; vec3 tl = LP(i).xyz - swP; float d2 = dot(tl, tl), d = sqrt(d2); tl /= d; vec3 h = normalize(tl + swV); float nh = max(dot(swWN, h), 0.), q2 = nh * nh * (a * a - 1.) + 1.; radiance += lc.rgb / (d2 + 20.) * min(a * a / (q2 * q2 * 3.14), 60.) * .02 * gl * smoothstep(-.3, .5, -dot(tl, LD(i).xyz)); } }
  #endif
  // a body between lamp and ground also blocks the glow around the lamp: long shadows stay visible
  if (uVM < .5) { float k = clamp(swLitD / swLitS, 0., 1.); k = mix(1., k, smoothstep(.03, .25, swLitS)); irradiance *= mix(.35, 1., k); radiance *= mix(.3, 1., k); }
}
`;
const DAWN_PUDDLE_BLOCK = `#ifdef SW_GROUND\n  ${DAWN_PUDDLE}\n  #endif\n`;
const FOG = /* glsl */`
gl_FragColor.rgb = min(gl_FragColor.rgb, vec3(40.));
#ifdef STANDARD
if (uVM > .5) { float e = 1. - abs(dot(normal, normalize(vViewPosition))); e *= e; gl_FragColor.rgb += (uVC[0].rgb * .09 + vec3(.02,.032,.038)) * e * e * e * smoothstep(.1, .8, normal.y) * metalnessFactor; } // narrow edge light on metal only, in the lamp's own colour
#endif
#ifdef USE_FOG
#ifdef SW_GLASS
// panes and their cracks catch a fire as a pale gleam; at full strength a cracked front looks like lava
gl_FragColor.rgb = mix(vec3(dot(gl_FragColor.rgb, vec3(.3, .5, .2))), gl_FragColor.rgb, SW_GLASS.x) * SW_GLASS.y;
#endif
if (uVM < .5) { float f = swFogAmt(swEye, swP);
#ifndef SW_STATIC
  // characters stay readable at 30 m: less haze than the set, and a rim. Outdoors they are dark against a bright sky; in a dark room (swMix.x = 0) nothing is darkened and the rim is backlight in the colour of the haze
  { float far = smoothstep(8., 24., length(vViewPosition)), e = 1. - abs(dot(normal, normalize(vViewPosition))); f *= 1. - .55 * far; vec3 rim = mix(swRoom.rgb * 1.3 + .015, vec3(.55, .72, .78) * .34 * uKeyC.w, swMix.x);
    gl_FragColor.rgb = gl_FragColor.rgb * mix(1. + .15 * far, 1. - .6 * far * uKeyC.w, swMix.x) + diffuseColor.rgb * swRoom.rgb * .6 * far * (1. - swMix.x) + rim * e * e * far; }
#endif
  gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(swRoom.rgb, mix(uHz[1] * .8, swHaze(-swV), .15 + .85 * smoothstep(10., 110., swDist)), swMix.x), f); }
#endif
if (any(isnan(gl_FragColor.rgb))) gl_FragColor.rgb = swRoom.rgb; // one bad pixel would spread through bloom and reflections
`;
// `haze` and `layout` are given for a dawn chapter: the same hook with other fog, wet surfaces and puddles. Without them every string stays as it is for the night
export function installHook(U, grids, haze, layout, metro) { // metro: chapter 3, see metro.js
  let pars = PARS(grids), indirect = INDIRECT(grids), surf = SURF, fog = FOG, lights = LIGHTS(grids); if (metro) { if (metro.haze) pars = pars.replace(HAZE, () => metro.haze); pars = metro.pars(pars); lights = metro.lights(lights); if (metro.indirect) indirect = metro.indirect(indirect); if (metro.fog) fog = metro.fog(fog); if (metro.surf) surf = metro.surf(surf); }
  if (haze) { const cut = (s, a, b) => { if (!s.includes(a)) console.warn('render: dawn hook missing', a.slice(0, 60)); return s.replace(a, () => b); }; pars = cut(cut(pars, HAZE, haze), pars.match(/float swFogAmt\(.*/)[0], DAWN_PARS(layout)); pars = cut(pars, 'clamp(.5 - (z - uSplit) * 1.2, 0., 1.)', 'max(clamp(.5 - (z - uSplit) * 1.2, 0., 1.), uSplit > 0. ? max(step(5., abs(p.x)), step(5.4, p.y)) : 0.)'); surf += DAWN_SURF;
    pars = cut(pars, 'float r = .00028 * (1. + 9. / (d + 2.));', 'bool sun = d > 90.; if (sun && taps > 2) taps = max(taps, 8); float r = sun ? .00095 : .00028 * (1. + 9. / (d + 2.));'); // the sun is a wide soft disc behind fog: no hard shadow line anywhere
    indirect = cut(indirect, 'vec3 E = swA.rgb * swFog.w', 'vec3 E = swA.rgb * swFog.w * swLamp(swP)'); // a home whose lamp is out loses its bounced light too
    indirect = cut(indirect, '  // a body between lamp', DAWN_PUDDLE_BLOCK + '  // a body between lamp'); fog = FOG.slice(0, FOG.indexOf('if (uVM < .5) { float f = swFogAmt')) + DAWN_FOG + FOG.slice(FOG.indexOf('#endif\nif (any(isnan')); }
  THREE.ShaderChunk.fog_fragment = `#ifdef USE_FOG\n float fogFactor = 1. - exp(-fogDensity * vFogDepth); gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, fogFactor);\n#endif`; // unlit sprites: plain exponential
  const clear = m => m.name === 'in_craze' ? 2 : m.transparent && /glass/i.test(m.name) ? 1 : 0; // 1 window panes, 2 crazed safety glass that glows with the fire outside
  // shade, roughness and metal come from one picture: read it through one slot, not three. Graphics cards promise only sixteen
  const same = (a, b) => a && b && a.source === b.source, one = m => (same(m.aoMap, m.roughnessMap) ? 1 : 0) + (same(m.metalnessMap, m.roughnessMap) ? 2 : 0);
  const patch = (sh, m) => {
    if (sh.fragmentShader.includes(' sampler2D uTab;')) return; // a level may chain two hooks, and each one ends here
    for (const k in U) sh.uniforms[k] = U[k]; const def = (m.userData.swKind === 'ground' ? '#define SW_GROUND\n' : m.userData.swKind === 'leaf' ? `#define SW_LEAF\n#define SW_THIN ${(m.userData.thin ?? 1).toFixed(2)}\n` : '') + (m.userData.swStatic ? '#define SW_STATIC\n' : '') + (clear(m) ? `#define SW_GLASS vec2(${clear(m) > 1 ? '.45, .62' : '.3, .45'})\n` : '');
    const rep = (a, b) => { if (!sh.fragmentShader.includes(a)) console.warn('render hook: missing', a, m.name); sh.fragmentShader = sh.fragmentShader.replace(a, () => b); };
    sh.fragmentShader = def + sh.fragmentShader; rep('#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + pars);
    { const n = one(m); if (n) rep('void main() {', (n & 1 ? '#define aoMap roughnessMap\n' : '') + (n & 2 ? '#define metalnessMap roughnessMap\n' : '') + 'void main() {'); }
    rep('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + surf); rep('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\n' + lights); rep('#include <lights_fragment_maps>', indirect); rep('#include <fog_fragment>', fog);
    // metalness is needed by the surface block, so it must be declared earlier than three does it: order is already roughness, metalness, normal
  };
  const key = m => 'sw' + (m.userData.swKind || '') + (m.userData.thin ?? '') + (m.userData.swStatic ? 's' : '') + (clear(m) ? 'g' + clear(m) : '') + (one(m) ? 'o' + one(m) : '');
  const P = THREE.MeshStandardMaterial.prototype; P.onBeforeCompile = function (sh) { patch(sh, this); }; P.customProgramCacheKey = function () { return key(this); };
  // materials that carry their own onBeforeCompile (level tint/AO): run theirs, then ours
  const done = new WeakSet();
  return function adopt(root) { root.traverse(o => { const ms = o.material; if (!ms) return; for (const m of Array.isArray(ms) ? ms : [ms]) {
    if (!m.isMeshStandardMaterial || done.has(m)) continue; done.add(m); const d = Object.getOwnPropertyDescriptor(m, 'onBeforeCompile'); if (!d) continue; const kd = Object.getOwnPropertyDescriptor(m, 'customProgramCacheKey');
    if (d.set) { m.onBeforeCompile = sh => patch(sh, m); m.customProgramCacheKey = () => key(m); }
    else { const f = d.value, k = kd?.value; m.onBeforeCompile = (sh, r) => { f.call(m, sh, r); patch(sh, m); }; m.customProgramCacheKey = () => key(m) + (k ? k.call(m) : f.toString()); } m.needsUpdate = true;
  } }); };
}
