// THE CITY'S MATERIALS, shared by every zone through ctx.materials. Textures: tools/blender/city_textures.py and city_atlas.py.
//   tiled (uv = metres / tile size):  stone 2.4  paving 2.4  asphalt 2.4  concrete 2.4  metal 1.6  paint 1.6  char 1.6  wood 1.6 (grain along u)  fabric .8  tile 1.2 (glazed wall tile)
//   cars:    cpaint 1.6 (paint under a clear coat)
//   plain:   rubber  dglass (dark glass)  glass (clear)  chrome
//   atlases (rects in assets/textures/city_atlas.json, uv v up):  sign  lamp (brighter)  blink (pulses)  screen (glitches; use it for PROTOCOL ZERO)  decal (alpha)  leaf (alpha test, sways)
//   special: win    window with a parallax room behind it. uv in ROOMS (1 = one room wide / high, u to the right), colour = (fire, chance of lamps, broken 0..1, seed)
//            cglass clear pane that can be broken. uv 0..1 over the pane, colour.r = how broken, colour.a = 1
// Tiled, decal and leaf read VERTEX COLOURS: rgb = sqrt(linear tint), a = ambient occlusion (itemSize 4). For a geometry without a colour attribute use plain(materials, 'stone', {color}).
// In the tiled sets the red channel of the ORM map marks dirt, soot and chips, which ignore the tint.
import * as THREE from 'three';
export const TILE = { stone: 2.4, paving: 2.4, asphalt: 2.4, concrete: 2.4, metal: 1.6, paint: 1.6, char: 1.6, wood: 1.6, fabric: .8, tile: 1.2 };
export const gust = { value: new THREE.Vector4(.2, .8, .3, 0) }; // strength, direction x and z: level/alive.js. Awnings and cables read it
export const outage = { box: { value: new THREE.Vector4(0, 0, 0, 0) }, cut: { value: 1e3 } }; // a block that has lost its power above this height
export const clock = { value: 0 }; // seconds, moved by level.js: windows, screens, leaves and distant life read it

// Installs a shader patch that composes with whatever another module assigns later (or defines on the prototype).
// chain: keep the patch that is already there and run this one after it (without it the newer patch replaces the older).
export function hook(mat, key, patch, chain = false) {
  let own = null, ownKey = null; const proto = Object.getPrototypeOf(mat), prev = chain ? mat.onBeforeCompile : null, prevKey = chain && mat.customProgramCacheKey !== proto.customProgramCacheKey ? mat.customProgramCacheKey : null, run = function (sh, r) { if (prev) prev.call(this, sh, r); patch(sh); const next = own || (prev ? null : proto.onBeforeCompile); if (next) next.call(this, sh, r); };
  Object.defineProperty(mat, 'onBeforeCompile', { configurable: true, get: () => run, set: f => { own = f; } });
  Object.defineProperty(mat, 'customProgramCacheKey', { configurable: true, get: () => function () { const k = ownKey || proto.customProgramCacheKey; let s = ''; try { s = k ? k.call({ userData: mat.userData, onBeforeCompile: own || proto.onBeforeCompile || '' }) : ''; } catch { s = String(own); } return 'city:' + key + '|' + (prevKey ? prevKey() + '|' : '') + s; }, set: f => { ownKey = f; } });
  return mat;
}
const swap = (s, a, b) => { if (!s.includes(a)) console.warn('city material: missing', a); return s.replace(a, () => b); };
const TINT = (bare, mean) => /* glsl */`
#if defined( USE_COLOR_ALPHA )
  diffuseColor.rgb *= mix( vColor.rgb * vColor.rgb, mix( vec3( 1. ), vColor.rgb * vColor.rgb, .3 ), ${bare ? 'texture2D( roughnessMap, vRoughnessMapUv ).r' : '0.'} ) * ( .72 + .28 * vColor.a );
  ${mean ? `diffuseColor.rgb *= clamp( mix( 1., texture2D( map, vMapUv * .173 + .31 ).g / ${mean.toFixed(3)}, .55 ), .6, 1.4 );` : ''}
#endif`;
const AO = /* glsl */`#include <aomap_fragment>
#if defined( USE_COLOR_ALPHA )
  reflectedLight.indirectDiffuse *= vColor.a; reflectedLight.indirectSpecular *= vColor.a; reflectedLight.directDiffuse *= .62 + .38 * vColor.a; reflectedLight.directSpecular *= .45 + .55 * vColor.a;
#endif`;
// RELIEF, desktop only: the photo-scanned sets carry height in the blue of the ORM map. The view ray is walked down into it, so joints, cracks and stones have real depth. `deep` is in texture units.
const relief = (sh, deep) => { if (!deep) return; let f = sh.fragmentShader;
  f = swap(f, '#include <map_fragment>', /* glsl */`#define SW_RELIEF
vec2 cyUp = vMapUv; { float cyD = length( vViewPosition ), cyK = ${deep.toFixed(5)} * smoothstep( 16., 7., cyD ); if ( cyK > 1e-5 ) {
    vec2 gx = dFdx( vMapUv ), gy = dFdy( vMapUv ); mat3 tb = getTangentFrame( - vViewPosition, normalize( vNormal ) * ( gl_FrontFacing ? 1. : - 1. ), vMapUv ); vec3 v = vViewPosition / cyD, q = vec3( dot( tb[0], v ), dot( tb[1], v ), max( dot( tb[2], v ), .22 ) );
    float n = mix( 22., 9., q.z ), h = 0., h0 = 0., t = 0., t0 = 0.; vec2 w = - q.xy / q.z * cyK; for ( float i = 0.; i <= n; i ++ ) { t = i / n; h = 1. - textureGrad( roughnessMap, vMapUv + w * t, gx, gy ).b; if ( h <= t ) break; t0 = t; h0 = h; }
    float a = h0 - t0, b = t - h; cyUp += w * mix( t0, t, a / max( a + b, 1e-4 ) ); } }
#define vMapUv cyUp
#define vRoughnessMapUv cyUp
#include <map_fragment>`); // the tangent frame keeps the flat uv, everything read from a texture takes the moved one
  f = swap(f, '#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n#define vNormalMapUv cyUp'); sh.fragmentShader = f; };
const WORLDV = ['#include <common>\nvarying vec3 cyP, cyN;', '#include <project_vertex>\ncyP = ( modelMatrix * vec4( transformed, 1. ) ).xyz; cyN = normalize( mat3( modelMatrix ) * objectNormal );'];
const world = sh => { sh.vertexShader = swap(swap(sh.vertexShader, '#include <common>', WORLDV[0]), '#include <project_vertex>', WORLDV[1]); };
// Years of rain on the old fronts: blocks with joints, dark runs under every ledge, damp near the pavement. World space, so no two bays match.
const weather = (sh, noise) => { world(sh); sh.uniforms.cyWn = { value: noise }; let f = swap(sh.fragmentShader, '#include <common>', '#include <common>\nuniform sampler2D cyWn; varying vec3 cyP, cyN;');
  sh.fragmentShader = swap(f, '#include <roughnessmap_fragment>', /* glsl */`#include <roughnessmap_fragment>
{ float up = 1. - smoothstep( .35, .75, abs( cyN.y ) ); vec2 w = vec2( dot( cyP.xz, vec2( - cyN.z, cyN.x ) ), cyP.y ); float fl = cyP.y < 5. ? cyP.y / 5. : fract( ( cyP.y - 5. ) / 3.4 );
  float run = texture2D( cyWn, vec2( w.x * .83, w.y * .035 + .2 ) ).r * .6 + texture2D( cyWn, vec2( w.x * 2.9, w.y * .06 ) ).g * .4, big = texture2D( cyWn, w * vec2( .06, .045 ) + .4 ).r;
  float s = smoothstep( .40, .72, run ) * ( .30 + .70 * smoothstep( .15, .95, fl ) ), damp = smoothstep( 1.5, .0, cyP.y + ( big - .5 ) * 1.6 );
  float y = ( cyP.y - 5. ) / .85, fy = fwidth( y ), row = floor( y ), jy = 1. - smoothstep( .009, .009 + fy * 1.2, abs( fract( y ) - .5 ) ), x = w.x / 1.7 + mod( row + step( .5, fract( y ) ), 2. ) * .5, fx = fwidth( x ), jx = 1. - smoothstep( .0045, .0045 + fx * 1.2, abs( fract( x ) - .5 ) );
  float joint = max( jy * smoothstep( .16, .03, fy ), jx * smoothstep( .10, .02, fx ) ), tone = texture2D( cyWn, vec2( floor( x + .5 ) * .37, floor( y + .5 ) * .23 ) ).g;
  diffuseColor.rgb *= mix( vec3( 1. ), vec3( .36, .345, .31 ), up * clamp( s * .78 + damp * .55, 0., .88 ) ) * ( .86 + .24 * big ) * mix( 1., .84 + .32 * tone, up ) * ( 1. - up * joint * .62 );
  roughnessFactor = clamp( roughnessFactor + up * ( joint * .2 - s * .16 ), .2, 1. ); }`); };
export const tintHook = (m, bare = false, mean = 0, deep = 0, rain = null) => hook(m, `t${+bare}${mean}${deep}${rain ? 'w' : ''}`, sh => { relief(sh, deep); sh.fragmentShader = swap(swap(sh.fragmentShader, '#include <color_fragment>', TINT(bare, mean)), '#include <aomap_fragment>', AO); if (rain) weather(sh, rain); });


// ---- windows: every pane shows a room with depth, drawn by the pixel shader. Some burn, some still have their lamps on, most are dark.
const ROOM = /* glsl */`
uniform sampler2D cyRooms, cyShat, cyNoise; uniform float cyT; varying vec3 cyP, cyN; float cyHole, cyCrack; vec3 cyLight;
float cyH( vec2 p ){ p = fract( p * vec2( .1031, .1137 ) + .07 ); p += dot( p, p.yx + 33.33 ); return fract( ( p.x + p.y ) * p.x * 7.3 ); }
vec3 cyFire( float q ){ return vec3( 1.7, .42, .05 ) * smoothstep( .0, .5, q ) + vec3( 1.6, 1., .26 ) * smoothstep( .5, 1.1, q ) * q; }
uniform vec4 cyShop[ 2 ]; // x, z, reach, room
uniform vec4 cyOut; uniform float cyCut;
vec2 cyAt( vec2 corner, vec3 x ){ vec2 a = .5 + ( x.xy / vec2( 4.2, 3.2 ) - .5 ) * 4.6 / ( 4.6 + x.z ); return ( corner + clamp( a, .004, .996 ) ) * .25; }
#ifdef CY_DEEP
uniform sampler2D cyDepth;
#endif
void cyRoom( vec2 uv, vec4 k ){
  vec2 id = floor( uv ) + floor( k.a * 255. + .5 ) * 3.17, f = fract( uv ); float h1 = cyH( id + 1.7 ), h2 = cyH( id * 1.31 + 9.2 ), h3 = cyH( id * 1.73 + 4.4 ), h4 = cyH( id * 2.11 + 7.9 );
  vec3 N = normalize( cyN ), T = normalize( cross( vec3( 0., 1., 0. ), N ) ), V = cyP - cameraPosition; float dist = length( V ); V /= dist;
  vec3 R = vec3( 4.2, 3.2, 4.6 ), d = vec3( dot( V, T ), V.y, max( - dot( V, N ), .02 ) ), p = vec3( f * R.xy, 0. );
  vec3 t3 = ( mix( vec3( 0. ), R, step( 0., d ) ) - p ) / ( d + sign( d ) * 1e-4 + 1e-6 ); float t = min( t3.x, min( t3.y, t3.z ) ); vec3 q = clamp( p + d * t, vec3( 0. ), R );
  float fire = step( h1, k.r ), burnt = max( fire, step( h1, k.r * 1.8 ) ), lit = step( h2, k.g ), tile = cyP.y < 5.005 ? 6. + floor( h3 * 7. ) : floor( h3 * 6. ); if ( k.b * h4 * 2. > .75 ) tile = 13. + step( .5, h3 );
  for ( int i = 0; i < 2; i ++ ) if ( cyP.y < 5.005 && distance( cyP.xz, cyShop[ i ].xy ) < cyShop[ i ].z ) { tile = cyShop[ i ].w; lit = 1.; fire = burnt = 0.; }
  if ( cyP.y > cyCut && cyP.x > cyOut.x && cyP.x < cyOut.z && cyP.z > cyOut.y && cyP.z < cyOut.w ) lit *= cyP.y < cyCut + 1.7 ? step( .5, fract( cyT * 9. + h1 ) ) * .6 : 0.;
  tile = mix( tile, 15., burnt ); lit *= 1. - burnt; vec2 corner = vec2( mod( tile, 4. ), 3. - floor( tile * .25 ) ), gx = dFdx( uv ) * .25, gy = dFdy( uv ) * .25;
#ifdef CY_DEEP // the pictures carry their depth: walk the ray into them, so that a chair stands in front of a wall
  if ( dist < 34. ) { float a = 0., b = 0.; for ( int i = 1; i <= 14; i ++ ) { b = t * float( i ) / 14.; vec3 x = p + d * b; float z = x.z / R.z, s = textureLod( cyDepth, cyAt( corner, x ), 0. ).r; if ( s < z - .012 && s > z - .16 ) { for ( int j = 0; j < 5; j ++ ) { float m = ( a + b ) * .5; vec3 y = p + d * m; if ( textureLod( cyDepth, cyAt( corner, y ), 0. ).r < y.z / R.z - .004 ) b = m; else a = m; } q = p + d * b; break; } a = b; } }
#endif
  vec3 n = q / R, c = textureGrad( cyRooms, cyAt( corner, q ), gx, gy ).rgb;
  float deep = n.z, fl = .72 + .4 * texture2D( cyNoise, vec2( cyT * .37 + h2 * 7., h1 ) ).r + .18 * texture2D( cyNoise, vec2( cyT * 1.9, h3 ) ).g;
  vec3 warm = mix( vec3( 1.25, .93, .62 ), vec3( 1.05, 1.06, 1.08 ), step( .7, h4 ) ), o = c * vec3( .022, .026, .038 ) * ( 1. - .5 * deep );
  o += c * lit * warm * .50; float red = step( .93, h4 ) * ( 1. - lit ) * ( 1. - burnt ); o += c * red * vec3( .9, .05, .02 );
  if ( burnt > .5 ) { vec2 w = vec2( q.x * .22 + h2 * 5., q.y * .13 - cyT * .42 ); float a = texture2D( cyNoise, w ).r * .65 + texture2D( cyNoise, w * 2.7 - vec2( 0., cyT * .5 ) ).g * .5, tall = .35 + .75 * h3; float fm = smoothstep( .0, .55, a - n.y / tall * .75 + .08 ) * mix( .35, 1., deep );
    vec2 w2 = vec2( p.x * .3 + h4 * 3., p.y * .16 - cyT * .55 ); float nr = texture2D( cyNoise, w2 ).r * .6 + texture2D( cyNoise, w2 * 2.3 ).g * .5; fm = max( fm, smoothstep( .1, .7, nr - f.y * 1.5 + .12 ) * .9 );
    o += fire * ( ( c + .06 ) * vec3( 3.4, .86, .13 ) * fl * ( 1.25 - .85 * n.y ) + cyFire( fm ) * .85 ) + ( 1. - fire ) * ( c + .02 ) * vec3( 1.2, .24, .04 ) * smoothstep( .8, .1, n.y ) * fl; }
  float bl = step( h4, .30 ) * ( 1. - burnt ), edge = 1. - ( .25 + .6 * h2 ); if ( bl > .5 && f.y > edge ) o = vec3( .50, .47, .42 ) * ( .02 + lit * .34 ) * ( .8 + .2 * step( .5, fract( f.y * 26. ) ) );
  vec2 g = h2 > .5 ? f : vec2( 1. - f.x, f.y ); g = h3 > .5 ? g : g.yx; vec3 s = texture2D( cyShat, clamp( g, .004, .996 ) ).rgb; float br = k.b * ( .35 + h1 * 1.1 ) + burnt * .35; br *= step( h4 * .9, k.b * 1.6 + burnt );
  cyHole = br > .02 ? smoothstep( .015, - .015, s.g - br ) : 0.; cyCrack = br > .02 ? s.r * ( 1. - cyHole ) * smoothstep( br + .55, br, s.g ) : 0.; float dirt = smoothstep( .45, 1., s.b ) * .3 + burnt * .35 * ( 1. - cyHole );
  cyLight = o * mix( .82 - dirt, 1., cyHole ) + cyCrack * ( o * 1.4 + .015 );
}`;
const SHOPS = [new THREE.Vector4(-18, 5, 2.2, 11), new THREE.Vector4(21.9, -105, 2.2, 10)]; // two shopfronts that keep their own room
function windows(m, T, deep) {
  return hook(m, 'win', sh => {
    world(sh); Object.assign(sh.uniforms, { cyRooms: { value: T.rooms }, cyShat: { value: T.shatter }, cyNoise: { value: T.noise }, cyT: clock, cyShop: { value: SHOPS }, cyOut: outage.box, cyCut: outage.cut, cyDepth: { value: T.roomsz || null } });
    let f = sh.fragmentShader; f = swap(f, '#include <common>', '#include <common>\n#define USE_CYUV\n' + (deep ? '#define CY_DEEP\n' : '') + 'varying vec2 cyUv;\n' + ROOM); f = swap(f, '#include <color_fragment>', 'cyRoom( cyUv, vColor ); diffuseColor.rgb = mix( vec3( .20, .235, .25 ), vec3( .012 ), cyHole ) + cyCrack * .5;');
    f = swap(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = mix( .07, .95, cyHole ) + cyCrack * .5;'); f = swap(f, '#include <metalnessmap_fragment>', 'float metalnessFactor = .5 * ( 1. - cyHole ) * ( 1. - cyCrack );'); f = swap(f, '#include <emissivemap_fragment>', 'totalEmissiveRadiance = cyLight;'); sh.fragmentShader = f;
    sh.vertexShader = swap(swap(sh.vertexShader, '#include <common>', '#include <common>\nvarying vec2 cyUv;'), '#include <begin_vertex>', '#include <begin_vertex>\ncyUv = uv;');
  });
}
export async function createMaterials(G, M = {}, tick = () => {}, rain = false) { // rain: weathered stone, for the old city
  const L = new THREE.TextureLoader(), base = G.assetBase + 'textures/city_', an = Math.min(8, G.renderer.capabilities.getMaxAnisotropy());
  // desktop: photo-scanned sets where there is one (tools/hd_textures.py). depth of each in metres
  const HD = G.mobile || G.settings.quality === 'low' ? {} : { stone: .008, paving: .012, asphalt: .014, concrete: .022, wood: .010, tile: .005, fabric: 0 }, hd = n => n in HD, deep = n => (HD[n] || 0) / TILE[n];
  const tex = (n, srgb, o = {}) => L.loadAsync((o.hd ? G.assetBase + 'hd/textures/city_' : base) + n + '.webp').then(t => { t.wrapS = t.wrapT = o.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.anisotropy = o.an ?? an; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (o.flip === false) t.flipY = false; tick(); return t; });
  const jobs = { signs: tex('signs', true, { clamp: 1 }), decals: tex('decals', true, { clamp: 1 }), leaves: tex('leaves', true, { clamp: 1 }), rooms: tex('rooms', true, { clamp: 1, an: 4 }), ...('stone' in HD ? { roomsz: tex('roomsz', false, { clamp: 1, an: 1, hd: 1 }).then(t => { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return t; }) } : {}), shatter: tex('shatter', false, { clamp: 1 }), noise: tex('noise', false, { an: 1 }), ground: tex('ground', false, { clamp: 1, flip: false }), ao: tex('ao', false, { clamp: 1, flip: false, an: 1 }) };
  for (const n in TILE) { const o = { hd: hd(n), ...(hd(n) && { an: Math.min(16, G.renderer.capabilities.getMaxAnisotropy()) }) }; jobs[n + 'A'] = tex(n + '_a', true, o); jobs[n + 'N'] = tex(n + '_n', false, o); jobs[n + 'O'] = tex(n + '_o', false, o); }
  const T = Object.fromEntries(await Promise.all(Object.entries(jobs).map(async ([k, p]) => [k, await p]))), std = o => new THREE.MeshStandardMaterial(o);
  const mean = { stone: .53, paving: .118, asphalt: .012, concrete: .126, wood: .08, char: .026 }, gain = { stone: 1.05, paving: 1.35, asphalt: 1.5, concrete: 1.25, metal: 1.1, paint: 1.1, char: 1.2, wood: 1.35, fabric: 1.1, tile: 1.05 }, nrm = { stone: .8, metal: .5, paint: .4 };
  for (const n in TILE) { const metal = n === 'metal' || n === 'char' || n === 'paint' ? 1 : 0; M[n] = tintHook(std({ map: T[n + 'A'], normalMap: T[n + 'N'], roughnessMap: T[n + 'O'], metalnessMap: hd(n) ? null : T[n + 'O'], roughness: 1, metalness: metal, vertexColors: true }), true, mean[n] || 0, deep(n), rain && n === 'stone' && hd(n) ? T.noise : null); M[n].color.setScalar(gain[n]); M[n].normalScale.setScalar(nrm[n] ?? 1); }
  if (rain) hook(M.fabric, 'awning', sh => { sh.uniforms.cyT = clock; sh.uniforms.cyGust = gust; sh.vertexShader = swap(swap(sh.vertexShader, '#include <common>', '#include <common>\nuniform float cyT; uniform vec4 cyGust;'), '#include <begin_vertex>', `#include <begin_vertex>
{ float w = position.y > 2.55 ? smoothstep( 3.56, 2.85, position.y ) : 0., s = position.x * .7 + position.z * 1.3, g = cyGust.x; // awnings: tight at the wall, loose at the hem
  transformed.y += w * ( g * .07 * sin( cyT * 5.3 + s * 2. ) + g * g * ( .10 + .06 * sin( cyT * 13. + s * 5. ) ) ); if ( position.y < 2.92 ) transformed.xz += cyGust.yz * w * smoothstep( 2.92, 2.62, position.y ) * ( g * .16 * ( .6 + .4 * sin( cyT * 9. + s * 6. ) ) ); }`); }, true);
  M.rubber = tintHook(std({ color: 0x1b1b1d, roughness: .86, metalness: 0, vertexColors: true })); M.chrome = tintHook(std({ color: 0xb9bdc0, roughness: .16, metalness: 1, vertexColors: true }));
  M.cpaint = tintHook(new THREE.MeshPhysicalMaterial({ map: T.paintA, normalMap: T.paintN, roughnessMap: T.paintO, roughness: 1, metalness: .35, vertexColors: true, clearcoat: 1, clearcoatRoughness: .045 }), true); M.cpaint.color.setScalar(gain.paint); M.cpaint.normalScale.setScalar(.3); // car bodies: colour and dirt under a clear coat
  M.dglass = tintHook(std({ color: 0x1a2226, roughness: .06, metalness: .55, vertexColors: true })); M.glass = std({ color: 0x9fb8bb, roughness: .05, metalness: .1, transparent: true, opacity: .16, depthWrite: false, side: THREE.DoubleSide });
  const em = (i, o = {}) => std({ color: 0x050505, roughness: .35, metalness: 0, emissive: 0xffffff, emissiveMap: T.signs, emissiveIntensity: i, ...o }); M.sign = em(2.6); M.lamp = em(8); M.blink = em(9); M.screen = em(2.7, { roughness: .12 });
  hook(M.blink, 'blink', sh => { world(sh); sh.uniforms.cyT = clock; sh.fragmentShader = swap(swap(sh.fragmentShader, '#include <common>', '#include <common>\nuniform float cyT; varying vec3 cyP, cyN;'), '#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= .02 + smoothstep( .1, .35, sin( cyT * 7.4 + floor( cyP.x * .2 ) * 2.3 + floor( cyP.z * .2 ) * 1.7 ) );'); });
  hook(M.screen, 'screen', sh => { world(sh); sh.uniforms.cyT = clock; sh.fragmentShader = swap(swap(sh.fragmentShader, '#include <common>', '#include <common>\nuniform float cyT; varying vec3 cyP, cyN; float cyQ( vec2 p ){ return fract( sin( dot( p, vec2( 12.99, 78.23 ) ) ) * 43758.55 ); }'), '#include <emissivemap_fragment>', /* glsl */`
  { float s = floor( cyP.x * .13 ) + floor( cyP.z * .13 ) * 3., b = floor( cyP.y * 9. ), k = floor( cyT * 11. ), g = step( .972, cyQ( vec2( b + s, k ) ) ), storm = step( .9, cyQ( vec2( s, floor( cyT * .7 ) ) ) ); vec2 u = vEmissiveMapUv; u.x += ( cyQ( vec2( b, k + s ) ) - .5 ) * ( g * .012 + storm * step( .6, cyQ( vec2( b * .37, k ) ) ) * .02 );
    vec3 e = texture2D( emissiveMap, u ).rgb; float roll = smoothstep( .14, 0., abs( fract( cyP.y * .09 + cyT * .11 + s * .3 ) - .5 ) ); e *= .88 + .3 * roll + .08 * sin( cyT * 47. + s ); e *= 1. - .75 * step( .985, cyQ( vec2( s * 3., floor( cyT * 9. ) ) ) ); totalEmissiveRadiance *= e; }`); });
  M.decal = tintHook(std({ map: T.decals, transparent: true, roughness: .8, metalness: 0, vertexColors: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  M.leaf = std({ map: T.leaves, alphaTest: .42, roughness: .72, metalness: 0, vertexColors: true, side: THREE.DoubleSide }); hook(M.leaf, 'leaf', sh => { sh.uniforms.cyT = clock; sh.fragmentShader = swap(swap(sh.fragmentShader, '#include <color_fragment>', TINT(false, 0)), '#include <aomap_fragment>', AO); sh.vertexShader = swap(swap(sh.vertexShader, '#include <common>', '#include <common>\nuniform float cyT;'), '#include <begin_vertex>', '#include <begin_vertex>\n{ float w = sin( cyT * 1.7 + position.x * .9 + position.z * .7 ) + .5 * sin( cyT * 4.1 + position.y * 3. + position.x * 2. ); transformed.xz += w * .012 * uv.y * vec2( 1., .6 ) * step( .6, position.y ); }'); });
  M.win = windows(std({ color: 0xffffff, vertexColors: true, emissive: 0xffffff }), T, !!T.roomsz);
  M.cglass = hook(std({ color: 0xb8cccd, roughness: .05, metalness: .1, vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide }), 'cglass', sh => { sh.uniforms.cyShat = { value: T.shatter }; sh.vertexShader = swap(swap(sh.vertexShader, '#include <common>', '#include <common>\nvarying vec2 cyUv;'), '#include <begin_vertex>', '#include <begin_vertex>\ncyUv = uv;');
    sh.fragmentShader = swap(swap(sh.fragmentShader, '#include <common>', '#include <common>\nvarying vec2 cyUv; uniform sampler2D cyShat;'), '#include <color_fragment>', 'vec3 cyS = texture2D( cyShat, cyUv ).rgb; if ( cyS.g < vColor.r - .02 ) discard; float cyE = max( cyS.r * smoothstep( vColor.r + .5, vColor.r, cyS.g ) * step( .01, vColor.r ), smoothstep( .03, 0., cyS.g - vColor.r ) * step( .01, vColor.r ) ); diffuseColor.a = .13 + cyE * .6 + smoothstep( .6, 1., cyS.b ) * .10;'); });
  // streets: uv = (x, -z) metres / 2.4. city_ground.webp adds paint or inlay (R), soot (G) and dust (B)
  const street = (n, lane, mark) => { const m = std({ map: T[n + 'A'], normalMap: T[n + 'N'], roughnessMap: T[n + 'O'], roughness: 1, metalness: 0 }); m.color.setScalar(gain[n]); return hook(m, 'street' + n + deep(n), sh => { relief(sh, deep(n)); sh.uniforms.cyGround = { value: T.ground };
    sh.fragmentShader = swap(swap(sh.fragmentShader, '#include <common>', '#include <common>\nuniform sampler2D cyGround; float cySoot, cyDust;'), '#include <color_fragment>', /* glsl */`
  vec2 cyW = vec2( vMapUv.x, - vMapUv.y ) * 2.4; vec3 cyG = texture2D( cyGround, ( cyW + vec2( 22., 152. ) ) / vec2( 44., 182. ) ).rgb; float cyBig = texture2D( map, vMapUv * .137 + .4 ).g / ${mean[n].toFixed(3)}, cyMid = texture2D( map, vMapUv.yx * .43 ).g / ${mean[n].toFixed(3)};
  diffuseColor.rgb *= clamp( mix( 1., cyBig, .5 ), .7, 1.35 ); float cyM = smoothstep( .42, .56, cyG.r - ( cyMid - 1. ) * ${lane} ); cySoot = smoothstep( .1, .75, cyG.g + ( cyMid - 1. ) * .12 ); cyDust = smoothstep( .15, .8, cyG.b + ( cyMid - 1. ) * .15 );
  diffuseColor.rgb = mix( diffuseColor.rgb, ${mark}, cyM * .8 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .27, .245, .215 ) * ( .55 + .45 * cyMid ), cyDust * .6 ); diffuseColor.rgb *= mix( 1., .13, cySoot * .92 );`).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix( min( 1., roughnessFactor * 1.3 ), .95, max( cyDust * .7, cySoot * .8 ) );'); }); };
  M.road = street('asphalt', '.25', 'vec3( .62, .60, .55 ) * ( .7 + .3 * cyMid )'); M.pave = street('paving', '.02', 'diffuseColor.rgb * vec3( .36, .37, .40 )');
  for (const k in M) if (M[k].isMaterial) M[k].userData.noWet = true; // a dry night
  for (const k in M) if (M[k].isMaterial) M[k].name = 'city_' + k; T.mean = mean; return { M, T };
}
// a copy that needs no colour attribute
const plains = {};
export function plain(M, name, o = {}) { const k = name + JSON.stringify(o); if (plains[k]) return plains[k]; const s = M[name], m = new THREE.MeshStandardMaterial({ map: s.map, normalMap: s.normalMap, roughnessMap: s.roughnessMap, metalnessMap: s.metalnessMap, roughness: s.roughness, metalness: s.metalness, color: s.color.clone() }); m.normalScale.copy(s.normalScale); if (o.color !== undefined) m.color.multiply(new THREE.Color(o.color)); m.name = `city_${name}_plain`; return plains[k] = m; }
