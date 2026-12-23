// What moves far away: marching columns, flames and smoke, search beams, embers, aircraft. All of it runs in the vertex shaders on one clock; nothing is allocated per frame.
import * as THREE from 'three';
import { hook, clock } from './materials.js';
// ---- one machine soldier of ~250 triangles. aPart = (swing, pivot height, eye)
function soldier() {
  const P = [], N = [], C = [], A = [], I = [], box = (x, y, z, w, h, d, sw = 0, piv = 0, c = .5, eye = 0, top = 1) => { const g = new THREE.BoxGeometry(w, h, d), p = g.attributes.position, n = g.attributes.normal, o = P.length / 3; for (let i = 0; i < p.count; i++) { const k = p.getY(i) > 0 ? top : 1; P.push(x + p.getX(i) * k, y + p.getY(i), z + p.getZ(i) * k); N.push(n.getX(i), n.getY(i), n.getZ(i)); C.push(c, c * 1.03, c * 1.08); A.push(sw, piv, eye); } for (const i of g.index.array) I.push(o + i); };
  box(0, 1.46, 0, .52, .50, .30, 0, 0, .62, 0, .86); box(0, 1.12, 0, .26, .26, .20, 0, 0, .12); box(0, .97, 0, .38, .18, .24, 0, 0, .5); box(0, 1.86, .02, .20, .26, .24, 0, 0, .66, 0, .8); box(0, 1.88, .145, .13, .035, .02, 0, 0, 1, 1); box(0, 1.52, .16, .07, .07, .02, 0, 0, 1, 1);
  for (const s of [-1, 1]) { box(s * .12, .72, 0, .16, .44, .18, s, .95, .6); box(s * .12, .27, .02, .14, .46, .16, s, .95, .5, 0, .8); box(s * .12, .04, .06, .15, .08, .30, s, .95, .15); box(s * .35, 1.60, 0, .20, .20, .24, 0, 0, .66); box(s * .37, 1.30, 0, .11, .40, .13, -s * .45, 1.6, .2); box(s * .34, 1.12, .20, .11, .12, .40, -s * .3, 1.6, .55); }
  box(.10, 1.18, .42, .07, .12, .72, 0, 0, .1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aPart', new THREE.Float32BufferAttribute(A, 3)); g.setIndex(I); return g;
}
// columns: [{p: [x, y, z], yaw, len, rows, files, gap, speed, scale}]; they walk along local +z and start again after len metres
export function createColumns(columns, name) {
  let n = 0; for (const c of columns) n += c.rows * c.files; const mat = hook(new THREE.MeshStandardMaterial({ color: 0x5a5e66, vertexColors: true, roughness: .42, metalness: .55 }), 'march', sh => { sh.uniforms.cyT = clock; const V = sh.vertexShader, F = sh.fragmentShader;
    sh.vertexShader = V.replace('#include <common>', '#include <common>\nattribute vec3 aPart; attribute vec4 aWalk; uniform float cyT; varying float cyEye;').replace('#include <begin_vertex>', /* glsl */`vec3 transformed = position; cyEye = aPart.z;
      { float ph = cyT * aWalk.y * 3.1 + aWalk.w, a = aPart.x * sin( ph ) * .52, s = sin( a ), c = cos( a ); vec2 q = transformed.yz - vec2( aPart.y, 0. ); if ( aPart.x != 0. ) transformed.yz = vec2( q.x * c - q.y * s, q.x * s + q.y * c ) + vec2( aPart.y, 0. );
        transformed.y += abs( cos( ph ) ) * .045; transformed.z += mod( aWalk.x + cyT * aWalk.y, aWalk.z ) - aWalk.z * .5; }`);
    sh.fragmentShader = F.replace('#include <common>', '#include <common>\nvarying float cyEye;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += cyEye * vec3( 20., .7, .2 );'); }); mat.name = 'city_march'; mat.userData.noWet = true;
  const g = soldier(), w = new Float32Array(n * 4), o = new THREE.InstancedMesh(g, mat, n), m = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), s = new THREE.Vector3(); let i = 0;
  const bs = new THREE.Sphere(new THREE.Vector3(), 0), bb = new THREE.Box3();
  for (const c of columns) { q.setFromAxisAngle(Y, c.yaw); s.setScalar(c.scale || 1); const k = 1 / s.x; for (let r = 0; r < c.rows; r++) for (let f = 0; f < c.files; f++) { v.set((f - (c.files - 1) / 2) * c.gap * .8, 0, 0).applyQuaternion(q); v.x += c.p[0]; v.y += c.p[1]; v.z += c.p[2]; o.setMatrixAt(i, m.compose(v, q, s)); w.set([(r * c.gap + (f % 2) * .06) * k, (c.speed || 1.15) * k, c.len * k, f % 3 * .02], i * 4); i++; }
    for (const e of [-.5, .5]) { v.set(0, 1, e * c.len).applyQuaternion(q); v.x += c.p[0]; v.y += c.p[1]; v.z += c.p[2]; bb.expandByPoint(v); } }
  bb.expandByScalar(5).getBoundingSphere(bs); g.setAttribute('aWalk', new THREE.InstancedBufferAttribute(w, 4)); o.boundingSphere = bs; o.boundingBox = bb; o.name = name; o.castShadow = false; o.receiveShadow = false; o.updateMatrix(); o.matrixAutoUpdate = false; return o;
}
// ---- cards that turn to the eye. fires: [{p, w, h, k?}]  smoke: [{p, w, h, lean?, k?}]  beams: [{p, len, w, yaw, tilt, sweep, col?}]  embers: [{p, r, h, n}]
const VS = /* glsl */`attribute vec2 aC; attribute vec4 aA, aB; uniform float cyT; varying vec2 vU; varying vec4 vB; varying float vDist;
void main(){ vU = aC; vB = aB; vec3 p = position; vec3 e = p - cameraPosition; vec3 r = normalize( vec3( -e.z, 0., e.x ) + 1e-4 );
#if TYPE == 2
  float y = aB.x + sin( cyT * .23 + aB.z * 6. ) * aA.w, t = aB.y + sin( cyT * .17 + aB.z * 9. ) * aA.w * .3; vec3 d = vec3( cos( t ) * sin( y ), sin( t ), cos( t ) * cos( y ) ), q = p + d * aA.y * aC.y; vec3 s = normalize( cross( d, q - cameraPosition ) ); p = q + s * ( aC.x - .5 ) * aA.x * ( .06 + aC.y );
#elif TYPE == 3
  float k = fract( aB.z * 17. + cyT * aB.x ), a = aB.z * 91.; p += vec3( sin( a + cyT * .5 ) * aA.x + k * aA.w, k * aA.y, cos( a * 1.7 + cyT * .4 ) * aA.x ); vB.w = aB.w * smoothstep( 0., .1, k ) * smoothstep( 1., .5, k ) * ( .5 + .5 * sin( cyT * 9. + a ) ); p += ( r * ( aC.x - .5 ) + vec3( 0., aC.y - .5, 0. ) ) * aB.y;
#else
  p += r * ( aC.x - .5 ) * aA.x * mix( 1., aA.z, aC.y ) + vec3( aA.w * aC.y * aC.y, aC.y * aA.y, 0. );
#endif
  vDist = length( p - cameraPosition ); gl_Position = projectionMatrix * viewMatrix * vec4( p, 1. ); }`;
const FS = /* glsl */`uniform float cyT; uniform sampler2D cyNoise; uniform vec3 uSky; varying vec2 vU; varying vec4 vB; varying float vDist;
void main(){ float x = abs( vU.x * 2. - 1. ), hz = exp( - vDist * .0045 );
#if TYPE == 0
  vec2 u = vec2( vU.x * vB.x + vB.z * 7., vU.y * vB.y - cyT * .62 ); float n = texture2D( cyNoise, u ).r * .62 + texture2D( cyNoise, u * 2.3 - vec2( 0., cyT * .35 ) ).g * .5; float n3 = texture2D( cyNoise, vec2( vU.x * vB.x * .55 + vB.z * 3., cyT * .07 ) ).b; float f = n * 1.35 - vU.y * ( .75 + 1.1 * n3 ) - x * x * x * .8 + .04; f = f * smoothstep( 0., .06, vU.y ) ; if ( vB.y > .5 ) f = ( n * 1.5 - .30 - vU.y * ( .25 + 1.3 * n3 ) - x * x * .7 ) * smoothstep( .0, .32, vU.y + ( n3 - .5 ) * .5 + ( n - .5 ) * .3 );
  f *= smoothstep( 1., .6, x + ( n - .5 ) * .5 ) * smoothstep( 0., .16, vU.y + ( n - .5 ) * .3 ); float q = smoothstep( .0, .55, f ) * smoothstep( 1., .88, x ); if ( q < .004 ) discard; vec3 c = mix( vec3( 1.5, .20, .02 ), vec3( 2.6, 1.05, .20 ), smoothstep( .1, .6, q ) ); c = mix( c, vec3( 3.0, 2.0, .8 ), smoothstep( .65, 1., q ) ); gl_FragColor = vec4( c * q * vB.w * hz, 1. );
#elif TYPE == 1
  vec2 u = vec2( vU.x * vB.x + vB.z * 5., vU.y * vB.y - cyT * .035 ); u *= .42; float n = texture2D( cyNoise, u ).r, n2 = texture2D( cyNoise, u * 2.3 + n * .10 - vec2( 0., cyT * .012 ) ).g, d = n * .85 + n2 * .28 - .26 - x * x * .6; float a = smoothstep( .0, .62, d ) * smoothstep( 0., .05, vU.y ) * smoothstep( 1., .45, vU.y ) * vB.w; if ( a < .004 ) discard;
  float lit = pow( 1. - vU.y, 3. ) * ( .6 + .4 * texture2D( cyNoise, vec2( cyT * .3, vB.z ) ).r ); vec3 c = mix( vec3( .012, .013, .017 ), vec3( .05, .052, .062 ), n2 ) + vec3( .30, .075, .015 ) * lit * ( .5 + n2 ); gl_FragColor = vec4( mix( uSky, c, hz ), a );
#elif TYPE == 2
  float a = pow( max( 0., 1. - x ), 1.7 ) * pow( 1. - vU.y, 1.3 ) * smoothstep( 0., .02, vU.y ); gl_FragColor = vec4( ( vB.w > 1.5 ? vec3( .9, .10, .06 ) : vec3( .42, .52, .66 ) ) * a * .22 * hz, 1. );
#else
  float a = smoothstep( 1., 0., length( vU * 2. - 1. ) ); gl_FragColor = vec4( vec3( 5., 1.5, .25 ) * a * vB.w * hz, 1. );
#endif
}`;
function cards(type, list, T, name, order) { // list: [[pos], [4], [4]]
  const n = list.length, P = new Float32Array(n * 12), C = new Float32Array(n * 8), A = new Float32Array(n * 16), B = new Float32Array(n * 16), I = []; const bb = new THREE.Box3(), v = new THREE.Vector3();
  list.forEach(([p, a, b], i) => { bb.expandByPoint(v.set(...p)); for (let k = 0; k < 4; k++) { P.set(p, (i * 4 + k) * 3); C.set([k === 1 || k === 2 ? 1 : 0, k > 1 ? 1 : 0], (i * 4 + k) * 2); A.set(a, (i * 4 + k) * 4); B.set(b, (i * 4 + k) * 4); } I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aC', new THREE.BufferAttribute(C, 2)); g.setAttribute('aA', new THREE.BufferAttribute(A, 4)); g.setAttribute('aB', new THREE.BufferAttribute(B, 4)); g.setIndex(I); g.boundingBox = bb; g.boundingSphere = new THREE.Sphere(bb.getCenter(new THREE.Vector3()), 1e3);
  const m = new THREE.ShaderMaterial({ defines: { TYPE: type }, uniforms: { cyT: clock, cyNoise: { value: T.noise }, uSky: { value: new THREE.Color(.05, .035, .035) } }, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, blending: type === 1 ? THREE.NormalBlending : THREE.AdditiveBlending }); m.name = name;
  const o = new THREE.Mesh(g, m); o.name = name; o.renderOrder = order; o.frustumCulled = false; o.castShadow = o.receiveShadow = false; o.matrixAutoUpdate = false; return o;
}
export function createAir(T, { fires = [], smoke = [], beams = [], embers = [] }, name, rand) {
  const out = [], s = () => rand(); if (smoke.length) out.push(cards(1, smoke.map(e => [e.p, [e.w, e.h, 2.6, e.lean ?? e.h * .3], [e.w > 6 ? .8 : .5, (e.w > 6 ? .8 : .5) * .55 * e.h / e.w, s(), e.k ?? .85]]), T, name + '_smoke', 3));
  if (beams.length) out.push(cards(2, beams.map(e => [e.p, [e.w, e.len, 0, e.sweep ?? .3], [e.yaw, e.tilt, s(), e.red ? 2 : 1]]), T, name + '_beam', 4)); if (fires.length) out.push(cards(0, fires.map(e => [e.p, [e.w, e.h, .7, 0], [e.w > 6 ? .75 : .34, e.w > 6 ? .52 : .32, s(), e.k ?? 1]]), T, name + '_fire', 5));
  const em = []; for (const e of embers) for (let i = 0; i < e.n; i++) em.push([[e.p[0], e.p[1], e.p[2]], [e.r * (.3 + s()), e.h, 0, e.h * .35], [.04 + s() * .06, e.size || .09, s(), 1]]); if (em.length) out.push(cards(3, em, T, name + '_ember', 6)); return out;
}
