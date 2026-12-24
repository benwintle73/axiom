import * as THREE from 'three';
import { HAZE } from './shader.js';
import { MOON } from './lightdefs.js';
// Tileable noise: R low fbm, G mid fbm, B ridged, A white
export function makeNoise(size = 256) {
  let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; const lat = n => Float32Array.from({ length: n * n }, rnd), L = {};
  const vn = (n, x, y, k) => { const a = L[n + '_' + k] ||= lat(n), i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const q = (p, r) => a[((p % n) + n) % n + (((r % n) + n) % n) * n]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v; };
  const d = new Uint8Array(size * size * 4), o = [new Float32Array(size * size), new Float32Array(size * size), new Float32Array(size * size)];
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const u = x / size, v = y / size, i = x + y * size; for (const [c, b, oc] of [[0, 4, 5], [1, 16, 4]]) { let a = .5, t = 0, w = 0; for (let k = 0, n = b; k < oc; k++, n *= 2) { t += a * vn(n, u * n, v * n, c); w += a; a *= .52; } o[c][i] = t / w; } let a = .5, t = 0, w = 0; for (let k = 0, n = 6; k < 5; k++, n *= 2) { t += a * (1 - Math.abs(vn(n, u * n, v * n, 2) * 2 - 1)); w += a; a *= .5; } o[2][i] = t / w; }
  for (const [c, a] of o.entries()) { let lo = 9, hi = -9; for (const v of a) { lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < a.length; i++) d[i * 4 + c] = (a[i] - lo) / (hi - lo) * 255; } for (let i = 0; i < size * size; i++) d[i * 4 + 3] = rnd() * 255;
  const t = new THREE.DataTexture(d, size, size); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
// The night over the burning city, drawn on the far plane after all opaque geometry: deep blue, a torn smoke deck lit amber from below and cold by the moon,
// columns of smoke rising from fires, a far skyline with its own fires, searchlights sweeping, and now and then an explosion beyond the horizon. Colours come from SKIES in looks.js.
// Smoke columns: azimuth from north (east positive), half width at the foot, lean per unit of height, height, brightness of the fire at the foot
const COLUMNS = [[-.115, .020, .10, 1.15, 1.0], [.085, .013, .16, .75, .8], [.27, .030, .13, 1.3, 1.1], [-.36, .034, .12, 1.4, .9], [.62, .024, .20, .9, .8], [-.80, .040, .10, 1.2, .7], [2.6, .030, .14, 1.0, .5], [-2.5, .036, .12, 1.1, .5]];
const BEAMS = [[-.24, .9, .22], [.16, .7, .17], [.48, 1.1, .26]]; // foot azimuth, swing, speed
// Chapter 6: open country at night. No city: stars, a line of firs, and smoke standing on the stacks of the works, red from below. The stacks are real (x, z, top in metres), so the smoke stays on them as you walk
const STACKS = [[-52, 44, 63], [-66, 8, 74], [-47, -26, 82], [-74, -60, 88], [-52, -100, 94], [50, 36, 66], [63, -4, 77], [48, -44, 85], [77, -70, 94], [56, -112, 99], [-90, 40, 72]], PLUME = /* glsl */`uniform vec4 uPl[11];
    void plume(inout vec3 c, float az, float el, vec4 p){ float y = el - p.y; if (y < 0. || y > 1.6) return; float a = texture2D(uNoise, vec2(p.w, y * .5 - uTime * .010)).r - .5, x = mod(az - p.x + 3.14159, 6.28318) - 3.14159 - y * y * .30 - y * .10 - a * y * .32, w = p.z * (1. + y * 5.5 / (1. + p.z * 6.)); if (abs(x) > w * 2.2) return; float u = x / w; vec2 q = vec2(u * .13 + p.w, log(1. + y * 5.) * .62 - uTime * .021); float n = texture2D(uNoise, q).r, b = texture2D(uNoise, q * 2.4 + .3).b, e = texture2D(uNoise, q * 5.3 + .4).g, s = n * .5 + b * .3 + e * .2, dens = smoothstep(1.2, .30, abs(u) + (s - .5) * -1.9) * smoothstep(1.6, .25, y) * smoothstep(0., .012, y); if (dens < .004) return;
      float k = clamp(.5 + (s - .5) * 2.6 + u * .25, 0., 1.); vec3 m = uDark * .9 + uLit * k * k * .7 + vec3(.52, .085, .024) * exp(-y * 9.) * (.06 + .94 * k * k) + vec3(.085, .024, .020) * k * k * exp(-y * 1.6); c = mix(c, m, dens * .93); }`;
export function createSky(G, U) {
  const land = G.layout.id === 6;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
  const own = { uDark: { value: new THREE.Vector3() }, uLit: { value: new THREE.Vector3() }, uMoon: { value: new THREE.Vector3(...MOON).normalize() } }, f = (v, n = 4) => v.toFixed(n);
  const m = new THREE.ShaderMaterial({ depthWrite: false, uniforms: { uNoise: U.uNoise, uTime: U.uTime, uBlast: U.uBlast, uHz: U.uHz, uHzK: U.uHzK, uRoll: U.uRoll, ...own, ...(land ? { uPl: { value: STACKS.map(() => new THREE.Vector4()) } } : {}) }, vertexShader: `varying vec3 vD; void main(){ vec3 v = vec3((position.x + projectionMatrix[2][0]) / projectionMatrix[0][0], (position.y + projectionMatrix[2][1]) / projectionMatrix[1][1], -1.); vD = transpose(mat3(viewMatrix)) * v; gl_Position = vec4(position.xy, 1., 1.); }`,
    fragmentShader: /* glsl */`uniform sampler2D uNoise; uniform float uTime, uRoll; uniform vec3 uDark, uLit, uMoon; varying vec3 vD; ${HAZE} ${land ? PLUME : ''}
    float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); }
    // skyline layer: returns coverage, writes lit windows and burning crowns
    float city(float az, float el, float n, float top, float seed, inout vec3 lit){
      float x = az * n, c = floor(x), f = x - c, r = h1(c + seed), grp = texture2D(uNoise, vec2(az * .23 + seed * .37, .31)).r, hh = top * (.15 + 1.25 * r * r) * smoothstep(.25, .75, grp) + top * .12, wd = .30 + .2 * h1(c * 3.1 + seed); hh += (texture2D(uNoise, vec2(az * 9., seed)).g - .5) * top * .22 * step(.55, h1(c * 5.3 + seed)); // some crowns are broken
      float cov = step(abs(f - .5), wd) * step(el, hh); vec2 w = vec2(f * 9., el * 900. / (1. + n * .01));
      float on = step(.93, h1(dot(floor(w), vec2(1., 57.)) + c * 13.)) * step(.3, fract(w.x)) * step(.35, fract(w.y)), fire = step(.72, h1(c * 7.7 + seed)) * smoothstep(.45, .8, texture2D(uNoise, vec2(az * 3., el * 9. - uTime * .02)).r) * (.6 + .4 * texture2D(uNoise, vec2(c * .31, uTime * .21)).r);
      lit += cov * (on * vec3(.75, .5, .28) + fire * vec3(3.4, .95, .14)); return cov; }
    // one column of smoke: turns and climbs, lit amber from below, cold on the moon's side
    void column(inout vec3 c, float az, float el, vec3 d, float a0, float w0, float lean, float top, float fire){
      float x = mod(az - a0 + 3.14159, 6.28318) - 3.14159 - lean * el * el; float w = w0 * (1. + el * 3.4); if (abs(x) > w * 1.9 || el > top) return;
      float u = x / w; vec2 q = vec2(u * .15 + a0 * 3.1, .044 / w0 * log(1. + el * 3.4) - uTime * .012); float n = texture2D(uNoise, q).r, b = texture2D(uNoise, q * 2.3 + vec2(.3, -uTime * .006)).b, e = texture2D(uNoise, q * 5.1 + .4).g, s = n * .5 + b * .3 + e * .2;
      float dens = smoothstep(1.15, .35, abs(u) + (s - .5) * -1.7) * smoothstep(top, top * .35, el); if (dens < .004) return;
      float under = exp(-el * 9.) * fire * (.8 + .35 * texture2D(uNoise, vec2(a0, uTime * .13)).r), relief = clamp(.5 + (s - .5) * 2.4 + u * .28, 0., 1.);
      vec3 k = uDark * .7 + uLit * relief * relief * .55 + vec3(2.6, .74, .11) * under * (.25 + 1.1 * relief * relief); c = mix(c, k, dens * .95); }
    void main(){ vec3 d = normalize(vD); float cr = cos(uRoll), sr = sin(uRoll); d.xy = mat2(cr, sr, -sr, cr) * d.xy; vec3 c = swHaze(d); float up = max(d.y, 0.), hl = length(d.xz) + 1e-4, toG = .5 + .5 * dot(d.xz / hl, uHzK.xy), az = atan(d.x, -d.z), el = d.y / hl, md = max(dot(d, uMoon), 0.);
      vec3 halo = vec3(.42, .60, .86) * (.10 * pow(md, 5.) + .5 * pow(md, 60.));
      if (d.y > -.02) {
        vec2 w = vec2(uTime * .004, uTime * .0018), p = d.xz / (up + .16); float a = texture2D(uNoise, p * .040 + w).r, b = texture2D(uNoise, p * .11 + w * 2.1 + a * .14).b, e = texture2D(uNoise, p * .36 + w * 3.).g, a2 = texture2D(uNoise, p * .040 + w + uMoon.xz * .04).r;
        float dens = smoothstep(.34, .64, a * .58 + b * .26 + e * .18), relief = clamp(.46 + (a - a2) * 4.2 + (e - .5) * .6 + (b - .5) * .35, 0., 1.), g = pow(toG, uHzK.z * .7), low = exp(-up * 3.8);
        c += halo * (1. - dens * .8) + vec3(5., 5.6, 6.2) * smoothstep(.99955, .9997, md) * (1. - dens * .9);
        vec3 under = (uHz[2] * low * .55 + uHz[3] * exp(-up * 1.5)) * g; vec3 cl = mix(uDark, uLit, relief * (.55 + .45 * (1. - dens))) + under * (.10 + 1.25 * relief * relief) + halo * relief * .5;
        cl += uBlast.w * vec3(1.6, .62, .18) * pow(max(dot(d, normalize(uBlast.xyz)), 0.), 7.) * (.3 + relief) * low;
        float cover = dens * smoothstep(.0, .17, up) * (1. - .3 * g * low); c = mix(c, cl, cover * .94);
        ${land ? `{ vec3 sd = d * 190., si = floor(sd); vec3 sf = fract(sd) - .5; float h = h1(dot(si, vec3(1., 57., 113.))); c += (1. - dens) * smoothstep(.02, .30, up) * step(.985, h) * smoothstep(.22, .02, length(sf)) * (.6 + 2.6 * fract(h * 91.)) * vec3(.75, .86, 1.) * (.75 + .25 * sin(uTime * (2. + 5. * fract(h * 37.)) + h * 900.)); } for (int i = 0; i < 11; i++) plume(c, az, el, uPl[i]);` : ''} if (${land ? 'false' : 'el < 1.45'}) { ${COLUMNS.map(q => `column(c, az, el, d, ${q.map(v => f(v)).join(', ')});`).join(' ')} }
        // searchlights: thin wedges of lit smoke that sweep and cross
        vec3 L = vec3(0.); ${land ? '' : BEAMS.map(([a, s, v], i) => `{ float t = sin(uTime * ${f(v)} + ${f(i * 2.1)}), lean = t * ${f(s)}; float y = max(el, 0.), x = mod(az - ${f(a)} + 3.14159, 6.28318) - 3.14159 - lean * y, w = .007 + y * .030; L += exp(-x * x / (w * w)) * exp(-y * 1.7) * smoothstep(0., .02, y) * (.5 + dens * .9); }`).join(' ')} c += L * vec3(.40, .60, .72) * .26; }
      ${land ? `if (el < .16) { vec3 hz = swHaze(normalize(vec3(d.x, .02, d.z))); for (float i = 0.; i < 3.; i++) { float n = 46. + i * 34., x = az * n + i * 7., f = fract(x), r = h1(floor(x) + i * 31.), ridge = (.095 - i * .026) * (.45 + 1.1 * texture2D(uNoise, vec2(az * .19 + i * .3, .2)).r), hh = ridge + (.012 + .022 * r) * (1.2 - i * .25) * (1. - abs(f - .5) * 2.) * (.75 + .5 * texture2D(uNoise, vec2(az * 40., el * 60.)).g); c = mix(c, hz * (.62 - i * .20), step(el, hh)); } }` : ''} if (${land ? 'false' : 'abs(el) < .17'}) { vec3 lit = vec3(0.), hz = swHaze(normalize(vec3(d.x, .02, d.z))); float c2 = city(az, el, 58., .085, 3., lit); c = mix(c, hz * .62, c2 * .7); c += lit * .5; lit = vec3(0.); float c1 = city(az, el, 27., .070, 9., lit); c = mix(c, hz * .34, c1 * .85); c += lit * .7; }
      gl_FragColor = vec4(c, 1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 1000; o.name = 'sky'; G.scene.add(o);
  // explosions beyond the horizon, every 12-30 s. Event `sky:blast {delay, intensity}`: the sound arrives with the distance
  let next = 9, t = 9, k = 0, seed = 1; const B = U.uBlast.value, rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const blast = (i = .5 + rnd() * .5) => { const a = (rnd() - .5) * 1.7; B.x = Math.sin(a); B.y = .12; B.z = -Math.cos(a); k = i; t = 0; G.events.emit('sky:blast', { delay: 1.2 + (1 - i) * 5 + rnd(), intensity: i }); };
  return { mesh: o, own, blast, update(dt) { if (land) { const p = G.camera.position; m.uniforms.uPl.value.forEach((v, i) => { const [x, z, h] = STACKS[i], dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz); v.set(Math.atan2(dx, -dz), (h - p.y) / d, 3.0 / d, i * .137); }); B.w = 0; return; } if ((next -= dt) < 0) { next = 12 + rnd() * 18; blast(); } t += dt; B.w = t < 2.5 ? k * (Math.min(1, t * 14) * Math.exp(-t * 2.4) + (t > .35 ? .6 * Math.exp(-(t - .35) * 4) : 0)) : 0; } };
}
