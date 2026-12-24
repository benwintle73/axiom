import * as THREE from 'three'; import { SUN, SUNSH, NC, createSun } from './day.js'; import { LOOKS, SKIES } from './looks.js';
// Chapter 5: a night of rain on a road that runs. Lightning is a real light: it stands somewhere in the sky, throws the shadow of every tree and trailer for as long as it burns, lights the cloud it stands in and the rain
// in front of it. In the morning the same light is the red edge of the sky. The sky, the curve of the road and the picture that is carried from frame to frame all know how far the road has moved.
const cut = (s, a, b) => { if (!s.includes(a)) console.warn('render: storm hook missing', a.slice(0, 60)); return s.replace(a, () => b); };
const HAZE_STORM = /* glsl */`
uniform vec4 uBlast, uHzK; uniform vec3 uHz[4], uSunD; uniform float uDawn;
vec3 swHaze(vec3 d){ float up = max(d.y, 0.), n = clamp(.5 - .5 * d.z / (length(d.xz) + 1e-4), 1e-4, 1.), b = clamp(.5 + .5 * dot(d, normalize(uBlast.xyz)), 1e-4, 1.);
  return mix(uHz[0], uHz[1], exp(-up * 3.4)) + uDawn * vec3(1.15, .20, .055) * pow(n, 5.) * exp(-up * 7.) + uBlast.w * vec3(.62, .74, 1.) * (.08 + .34 * pow(b, 6.)) * (.5 + .5 * exp(-up * 3.)); }
`;
export const edits = {
  pick: ['uSunS', 'uSunM', 'uSunT', 'uSunC', 'uSunD'], haze: HAZE_STORM,
  pars: s => cut(s, 'ivec2 swCell(vec3 wp)', `${SUN}\nuniform float uScr;\n${SUNSH}\nivec2 swCell(vec3 wp)`),
  lights: s => cut(s, 'for (int i = 0; i < NF; i++) { if (uFC', /* glsl */`if (uVM < .5 && uSunC.y > .004) { float nl = dot(swWN, uSunD), gl = dot(swGN, uSunD);
#ifdef SW_LEAF
  material.diffuseColor = mix(material.diffuseColor, vec3(dot(material.diffuseColor, vec3(.3, .55, .15))) * vec3(.86, 1., 1.06), .62 * (1. - uDawn * .6)); // no eye sees green by lightning
  float sh = swSunSh(swP, swGN, 1., 1., uCheap > .5 ? 1 : min(int(uTier.y), 6)), fr = max(nl * .75 + .25, 0.); SW_ADD(uSunD, uSunC * sh * fr / max(nl, .12) * step(.0, nl)) reflectedLight.directDiffuse += uSunC * sh * diffuseColor.rgb * SW_THIN * .35 * pow(max(dot(-swV, uSunD), 0.), 4.);
#else
  if (nl > 0. && gl > -.12) { float sh = swSunSh(swP, swGN, clamp(gl, 0., 1.), 1., uCheap > .5 ? 1 : int(uTier.y)) * smoothstep(-.12, .06, gl); if (sh > .003) { SW_ADD(uSunD, uSunC * sh) } }
#endif
}
for (int i = 0; i < NF; i++) { if (uFC`),
  indirect: s => cut(s, 'vec3 S = swSky.rgb * swA.w * (.62 + .38 * nn.y);', 'vec3 S = (swSky.rgb + uSunC * .085) * swA.w * (.62 + .38 * nn.y);'),
  // what lies on the road goes with the road
  surf: s => cut(cut(cut(s, 'float a = texture(uNoise, swP.xz * .031 + .37).r, b = texture(uNoise, swP.xz * .17).g', 'vec2 rz = vec2(swP.x, swP.z - uScr); float a = texture(uNoise, rz * vec2(.031, .009) + .37).r, b = texture(uNoise, rz * vec2(.17, .03)).g'), 'smoothstep(.485, .535, w)', 'smoothstep(.50, .60, w)'), 'texture(uNoise, swP.xz * .29 + uTime * .008).rg - .5) * .014', 'texture(uNoise, rz * vec2(.29, .05) + uTime * .02).rg - .5) * .020'),
  vol: [['uniform float uTime, uSteps; varying vec2 vUv;', `uniform float uTime, uSteps; varying vec2 vUv; ${SUN}\nuniform vec3 uSunD;`], ['for (int k = 0; k < 4; k++) if (uFC[k].w > 0.)', 'if (uSunC.y > .004) L += uSunC * swSun1(p) * (.022 + .05 * pow(max(dot(rd, uSunD), 0.), 6.));\n        for (int k = 0; k < 4; k++) if (uFC[k].w > 0.)']],
  // scroll: how far everything outside the train has moved since the last frame
  contact: { scroll: true, pars: `${SUN}\nuniform vec3 uSunD;`, code: '{ float e = max(dot(wn, uSunD), 0.) * dot(uSunC, vec3(.33)); if (e > .01) { e *= swSun1(wp + wn * .03); sum += e + .25; if (e > best) { best = e; L = uSunD; near = 9.; } } }' },
};
// a road is never quite straight: far from the train everything leans to one side. Goes into three's own chunk, so it is the same for every material that gets the uniform
function bends() {
  const C = THREE.ShaderChunk; if (C.project_vertex.includes('uBend')) return; C.project_vertex = C.project_vertex.replace('gl_Position = projectionMatrix * mvPosition;', `#ifdef SW_BEND
{ vec4 bw = vec4(transformed, 1.);
#ifdef USE_INSTANCING
  bw = instanceMatrix * bw;
#endif
  float bz = max(abs((modelMatrix * bw).z) - 50., 0.); mvPosition.xyz += viewMatrix[0].xyz * uBend * bz * bz; }
#endif
gl_Position = projectionMatrix * mvPosition;`); C.project_vertex.includes('uBend') || console.warn('render: storm bend missing'); C.uv_pars_vertex = '#define SW_BEND\nuniform float uBend;\n' + C.uv_pars_vertex;
}
export function stormUniforms(U) {
  bends(); Object.assign(U, { uSunD: { value: new THREE.Vector3(.3, .7, -.6).normalize() }, uSunC: { value: new THREE.Vector3() }, uSunS: { value: null }, uSunM: { value: Array.from({ length: NC }, () => new THREE.Matrix4()) }, uSunT: { value: Array.from({ length: NC }, () => new THREE.Vector4()) }, uDawn: { value: 0 }, uScr: { value: 0 }, uBend: { value: 0 } }); U.uBlast.value.set(0, .4, -1, 0);
}
const NIGHT = { z: [.012, .017, .027], h: [.036, .047, .062], g: [0, 0, 0], r: [0, 0, 0], dark: [.010, .014, .021], lit: [.050, .062, .083], k: [2.2, 3.2] }, DAWN = { z: [.085, .105, .150], h: [.21, .20, .215], g: [0, 0, 0], r: [0, 0, 0], dark: [.045, .050, .066], lit: [.17, .175, .205], k: [2.2, 3.2] };
const MORNING = { sky: [.44, .47, .56], amb: [.038, .042, .052], key: [.62, .17, .075], fog: [.0034, .0040, .14, 1.25], exp: 1.42, rim: [.95, .52, .40], fill: [.44, .46, .54], far: .8 };
export async function createStormSky(G, U) {
  SKIES.flat = SKIES.stock = SKIES.tank = SKIES.cars = SKIES.tail = JSON.parse(JSON.stringify(NIGHT)); const ids = ['flat', 'cars', 'tank', 'tail'], was = Object.fromEntries(ids.map(k => [k, JSON.parse(JSON.stringify(LOOKS[k]))])), stockWas = JSON.parse(JSON.stringify(LOOKS.stock)), mix = (a, b, k) => Array.isArray(a) ? a.map((v, i) => v + (b[i] - v) * k) : a + (b - a) * k;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const own = { uDark: { value: new THREE.Vector3() }, uLit: { value: new THREE.Vector3() }, uBolt: { value: new THREE.Vector4(0, .3, 0, .6) }, uWind: { value: new THREE.Vector2() }, uYaw: { value: 0 } };
  const m = new THREE.ShaderMaterial({ depthWrite: false, uniforms: { uNoise: U.uNoise, uTime: U.uTime, uBlast: U.uBlast, uHz: U.uHz, uHzK: U.uHzK, uSunD: U.uSunD, uDawn: U.uDawn, ...own }, vertexShader: 'varying vec3 vD; void main(){ vec3 v = vec3((position.x + projectionMatrix[2][0]) / projectionMatrix[0][0], (position.y + projectionMatrix[2][1]) / projectionMatrix[1][1], -1.); vD = transpose(mat3(viewMatrix)) * v; gl_Position = vec4(position.xy, 1., 1.); }',
    fragmentShader: /* glsl */`uniform sampler2D uNoise; uniform float uTime, uYaw; uniform vec3 uDark, uLit; uniform vec4 uBolt; uniform vec2 uWind; varying vec3 vD; ${HAZE_STORM}
    float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); } vec4 N(vec2 p){ return textureLod(uNoise, p, 0.); }
    float path(float e, float s){ return (N(vec2(s, e * .9)).r - .5) * .42 + (N(vec2(s + .31, e * 3.3)).g - .5) * .075 + (N(vec2(s + .57, e * 9.)).a - .5) * .006; }
    float wire(float x, float w){ x = abs(x); return smoothstep(w, w * .25, x) * 26. + exp(-x * 95.) * 1.5 + exp(-x * 16.) * .16; }
    void main(){ vec3 d = normalize(vD); vec3 c = swHaze(d); float up = max(d.y, 0.), hl = length(d.xz) + 1e-4, el = d.y / hl, az = atan(d.x, -d.z), n = .5 - .5 * d.z / hl;
      if (d.y > -.02) {
        // two decks: a heavy one that hardly moves, and rags under it that the wind drives
        vec2 p = d.xz / (up + .13); float a = N(p * .028 + uWind * .30).r, b = N(p * .085 + uWind * .55 + a * .16).b, e = N(p * .27 + uWind).g, a2 = N(p * .028 + uWind * .30 + normalize(uBlast.xz + 1e-3) * .03).r, f = N(p * vec2(.17, .12) + uWind * 1.9 + .4).r;
        float dens = smoothstep(.20, .58, a * .58 + b * .26 + e * .18), relief = clamp(.42 + (a - a2) * 3.6 + (e - .5) * .7 + (b - .5) * .55, 0., 1.), rag = smoothstep(.56, .80, f * .8 + e * .22) * smoothstep(.03, .22, up) * .75;
        vec3 cl = mix(uDark, uLit, relief * (.5 + .5 * (1. - dens)));
        float low = exp(-up * 3.0); cl += uDawn * vec3(1.9, .30, .075) * pow(n, 4.) * low * (.10 + 1.5 * relief * relief); cl += uDawn * vec3(.30, .16, .16) * relief * relief * .5;
        vec3 B = normalize(uBlast.xyz); float q = max(dot(d, B), 0.), inner = pow(q, 5.) * (.35 + 2.6 * pow(1. - dens, 1.5) + 1.7 * relief * relief) + pow(q, 60.) * 1.6 + .12 * (.3 + relief); cl += uBlast.w * vec3(.60, .72, 1.) * inner * .55;
        cl = mix(cl, uDark * .6 + uDawn * vec3(.16, .055, .05) * pow(n, 2.) + uBlast.w * vec3(.10, .125, .18) * (.4 + q), rag); c = mix(c, cl, mix(.86, .97, dens) * smoothstep(-.005, .16, up));
        // the strip the cloud leaves open in the morning
        c += uDawn * vec3(3.4, .78, .17) * pow(n, 9.) * exp(-pow((el - .052) * 26., 2.)) * (.55 + .9 * N(vec2(az * .9, el * 5.)).r); }
      if (uBolt.z > .003) { float x = mod(az - uBolt.x + 3.14159, 6.28318) - 3.14159, top = uBolt.w; if (abs(x) < .6 && el < top && el > -.02) { float s = uBolt.y, y = top - el, m0 = path(0., s), w = x - path(y, s) + m0, k = wire(w, .0032);
          for (int i = 0; i < 3; i++) { float fi = float(i), y0 = top * (.18 + .22 * fi), l = .10 + .12 * h1(s * 9. + fi), v = (y - y0) / l; if (v > 0. && v < 1.) { float sg = h1(s * 5. + fi * 3.) > .5 ? 1. : -1., z = x - (path(y0, s) - m0 + sg * (y - y0) * (.7 + .6 * h1(s + fi)) + path(y, s + .13 * fi + .2) - path(y0, s + .13 * fi + .2)); k += wire(z, .0015 * (1. - v)) * .35 * (1. - v); } }
          c += vec3(.74, .83, 1.) * k * uBolt.z * smoothstep(top, top * .72, el); } }
      // what stands under the red light. Seen for the first time at the end of the road
      if (uDawn > .01 && el < .12 && abs(az) < .5) { float x = (az + uYaw) * 60., i = floor(x), r = h1(i * 3.7 + 11.), wide = exp(-x * x * .012), hh = (.006 + .020 * floor(r * 4.) / 4.) * wide + .004, st = 0.; vec3 lit = vec3(0.);
        for (int k = 0; k < 5; k++) { float fk = float(k), sx = (h1(fk * 5.1 + 2.) - .5) * 20., t = .046 + .030 * h1(fk * 2.3), hw = .22 + .10 * (1. - el / t) ; st = max(st, step(abs(x - sx), hw) * step(el, t)); float bl = step(.5, fract(uTime * .42 + fk * .13)); lit += vec3(5., .22, .08) * bl * exp(-(pow((x - sx) * 2.6, 2.) + pow((el - t) * 260., 2.))) ; }
        float cov = max(step(el, hh), st) * uDawn; c = mix(c, uDark * .30 + vec3(.085, .016, .008) * exp(-el * 40.), cov * .96); c += lit * uDawn + cov * vec3(2.6, .50, .10) * step(.80, h1(i * 9.1 + floor(el * 420.) * 3.)) * step(el, hh) * .5; }
      gl_FragColor = vec4(c, 1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 1000; o.name = 'sky'; G.scene.add(o);
  // ---- lightning: a list of pulses, all from one place in the sky
  let pulses = [], T = 9, next = 5, dawn = 0, warm = 0, last = 0; const B = U.uBlast.value, D = U.uSunD.value, C = U.uSunC.value, red = new THREE.Vector3(.14, .165, -1).normalize(), rnd = (a = 0, b = 1) => a + (b - a) * Math.random();
  function strike(k = 1, az = rnd(-3.14, 3.14), far = rnd(0, 1), show = rnd() < .62) {
    const el = rnd(.55, .95); B.set(Math.sin(az) * Math.cos(el * .62), Math.sin(el * .62), -Math.cos(az) * Math.cos(el * .62), 0); D.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)).normalize(); T = 0; const K = k * (1 - far * .72); pulses = [[0, K * .55, 34]]; let t = rnd(.05, .09); for (let i = 0, n = 2 + (Math.random() * 3 | 0); i < n; i++) { pulses.push([t, K * rnd(.55, 1), rnd(9, 20)]); t += rnd(.05, .16); }
    own.uBolt.value.set(az, Math.random(), 0, rnd(.42, .85)); own.bolt = show ? 1 : 0; G.events.emit('sky:bolt', { delay: .25 + far * 4.6, intensity: K, az, near: far < .3 });
  }
  G.events.on('road:bolt', e => strike(e.k || 1, Math.atan2(e.x, -e.z), .05, true)); G.events.on('mission:respawn', () => { T = 9; });
  return { mesh: o, own, blast() { }, strike, calm() { T = 9; }, get power() { return U.uSunC.value.y; }, update(dt) {
    const R = G.road || {}, W = G.level.weather?.amount ?? 1, want = R.dawn || 0; dawn += Math.sign(want - dawn) * Math.min(Math.abs(want - dawn), dt * (want ? .035 : 5)); if (G.mission?.jump || G.TEST && R.snap) dawn = want; const e = dawn * dawn * (3 - 2 * dawn); U.uDawn.value = e; U.uScr.value = (R.s || 0) % 1000; U.uBend.value = R.bend || 0;
    own.uWind.value.x += dt * .0035; own.uWind.value.y -= dt * (.006 + (R.v || 0) * .00022); own.uYaw.value = 0; if (warm !== e) { warm = e; const S = SKIES.flat; for (const k of ['z', 'h', 'dark', 'lit']) S[k] = mix(NIGHT[k], DAWN[k], e); for (const id of ids) for (const k in MORNING) LOOKS[id][k] = mix(was[id][k], MORNING[k], e); LOOKS.stock.sky = mix(stockWas.sky, [.20, .19, .22], e); LOOKS.stock.exp = mix(stockWas.exp, 1.5, e); }
    if (W > .35 && !want && G.mission && !G.mission.done) { if ((next -= dt) < 0) { next = R.dark > .5 ? rnd(4.5, 9) : rnd(8, 19); strike(rnd(.6, 1)); } } T += dt; let k = 0, b = 0; for (const [t, i, q] of pulses) if (T >= t) { k = Math.max(k, i * Math.exp(-(T - t) * q * .5)); b = Math.max(b, i * Math.exp(-(T - t) * 13)); } if (k < .004) k = 0; B.w = k * .9; own.uBolt.value.z = own.bolt * b;
    if (k > 0 || e < .02) C.set(4.4, 5.5, 8.0).multiplyScalar(k * k * .35 + k * .65); else { D.copy(red); C.set(2.3, .60, .20).multiplyScalar(e); } last = k;
  }, eye: () => 1 / (1 + 1.15 * B.w) };
}
// the shadow maps are only drawn while there is something to cast
export function createFlashSun(G, U) {
  const sun = createSun(G, U, { rad: G.mobile ? [15, 46, 0] : [13, 42, 120], every: [1, 1, 2], free: true }); let lit = false; const T = U.uSunT.value; return { eye: () => 1, scan: sun.scan, rt: sun.rt, cams: sun.cams, render(dt, all) { const on = U.uSunC.value.y > .004; if (!on && !all) { lit = false; return; } sun.render(dt, all || on && !lit); lit = on; } };
}
