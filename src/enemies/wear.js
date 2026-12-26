import * as THREE from 'three';
// Desktop: what thirty centimetres should show and an atlas shared by a whole machine cannot. Laid over the near model in its own drawn pose, so it stays put on the plate:
// handled grain, bare metal where the white glaze has chipped, soot run down by rain, and the road on its feet. One noise and one grain texture, no new draw.
const HEAD = /* glsl */`varying vec3 vMP, vMN; uniform sampler2D uGrain; uniform vec4 uWear; float wBump, wR, wM;
float wh( vec3 p ) { p = fract( p * .3183099 + vec3( .71, .113, .419 ) ); p *= 17.; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float wn( vec3 x ) { vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3. - 2. * f ); return mix( mix( mix( wh( i ), wh( i + vec3( 1, 0, 0 ) ), f.x ), mix( wh( i + vec3( 0, 1, 0 ) ), wh( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( wh( i + vec3( 0, 0, 1 ) ), wh( i + vec3( 1, 0, 1 ) ), f.x ), mix( wh( i + vec3( 0, 1, 1 ) ), wh( i + 1. ), f.x ), f.y ), f.z ); }
float wg( vec3 p, vec3 w ) { return texture2D( uGrain, p.zy ).b * w.x + texture2D( uGrain, p.xz ).b * w.y + texture2D( uGrain, p.xy ).b * w.z - .5; }`;
// uWear: size of the model, chips, soot, mud
const BODY = /* glsl */`{ vec3 p = vMP * uWear.x, w = pow( abs( normalize( vMN ) ), vec3( 6. ) ); w /= w.x + w.y + w.z; float dist = length( vViewPosition ), near = 1. - smoothstep( 5., 12., dist ), fine = 1. - smoothstep( 2., 5., dist );
  float lum = dot( diffuseColor.rgb, vec3( .333 ) ), white = smoothstep( .30, .50, lum ), ao = texture2D( aoMap, vAoMapUv ).r, up = normalize( vMN ).y;
  float g1 = wg( p * 1.7, w ), g2 = fine > 0. ? wg( p.yzx * 6.1 + .37, w.yzx ) : 0.;
  float a = wn( p * 9. ), b = wn( p * 31. ), c = wn( p * 97. ), chip = smoothstep( .735, .75, a * .42 + b * .36 + c * .22 + g1 * .20 + ( 1. - ao ) * .10 ) * white * uWear.y, rim = smoothstep( .70, .735, a * .42 + b * .36 + c * .22 + g1 * .20 + ( 1. - ao ) * .10 ) * white * uWear.y - chip;
  float run = wn( vec3( p.x * 34., p.y * 2.2, p.z * 34. ) ) * .6 + wn( vec3( p.x * 11., p.y * 1.1 + 3., p.z * 11. ) ) * .4, soot = smoothstep( .42, .85, run + ( 1. - ao ) * .55 - up * .10 ) * uWear.z, mud = ( 1. - smoothstep( .05, .52, p.y + ( a - .5 ) * .34 + ( b - .5 ) * .12 ) ) * uWear.w;
  diffuseColor.rgb *= 1. + near * ( g1 * .16 + g2 * .20 );
  diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( .46, .43, .40 ), soot * ( .35 + .45 * white ) );
  diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .30, .285, .26 ) * ( .8 + c * .4 ), rim * .75 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .070, .072, .078 ) * ( .7 + c * .6 ), chip );
  diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .052, .044, .036 ) * ( .6 + b * .8 ), mud * .78 );
  wR = near * ( g1 * .25 + g2 * .35 ) + soot * .22 * white + mud * .30 - chip * .05; wM = chip * .8; wBump = ( g1 * .0011 * near + g2 * .00055 * fine - ( chip + rim * .35 ) * .0010 * near ) / uWear.x; }`;
// a winter and a half outside: the white has gone the color of old teeth, rust runs from every seam and chip, and snow lies on what faces up
const OLD = BODY.replace('diffuseColor.rgb *= 1. +', `{ float ru = smoothstep( .40, .80, run * .75 + ( 1. - ao ) * .7 + ( b - .5 ) * .35 ), ed = max( rim, chip * smoothstep( .35, .7, b ) ); diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( .86, .80, .66 ), white * ( .7 + .3 * a ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .23, .095, .035 ) * ( .6 + c * .8 ), clamp( ru * .42 * white + ed * .8, 0., .85 ) ); }
  diffuseColor.rgb *= 1. +`).replace('wR = near', `float sn = smoothstep( .55, .78, up + ( b - .5 ) * .5 + ( c - .5 ) * .2 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .74, .78, .84 ), sn * .9 );
  wR = sn * .5 + near`);
let grain = null;
export function wear(G, mat, kind, size) {
  const old = G.chapter === 8, K = old ? [.95, 1.1, .7] : { sentinel: [.12, .28, .8], reaper: [.35, .4, 1], hunter: [.25, .35, .9], scout: [.2, .3, 0], stalker: [.35, .8, .8] }[kind] || [1, .8, 1];
  grain ||= new THREE.TextureLoader().loadAsync(G.assetBase + 'hd/textures/grain_metal.webp').then(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t; });
  return grain.then(t => {
    const u = { uGrain: { value: t }, uWear: { value: new THREE.Vector4(size, ...K) } }, at = (s, a, b) => { if (!s.includes(a)) console.warn('machine wear: missing', a); return s.replace(a, () => b); };
    mat.onBeforeCompile = sh => { Object.assign(sh.uniforms, u);
      sh.vertexShader = at(at(at(sh.vertexShader, '#include <common>', '#include <common>\nvarying vec3 vMP, vMN;'), '#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvMN = objectNormal;'), '#include <begin_vertex>', '#include <begin_vertex>\nvMP = position;');
      let f = at(sh.fragmentShader, '#include <common>', '#include <common>\n' + HEAD); f = at(f, '#include <map_fragment>', '#include <map_fragment>\n' + (old ? OLD : BODY)); f = at(f, '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp( roughnessFactor + wR, .08, 1. );'); f = at(f, '#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = max( metalnessFactor, wM );');
      sh.fragmentShader = at(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 sx = dFdx( - vViewPosition ), sy = dFdy( - vViewPosition ), r1 = cross( sy, normal ), r2 = cross( normal, sx ); float det = dot( sx, r1 ), hx = clamp( dFdx( wBump ), -.0012, .0012 ), hy = clamp( dFdy( wBump ), -.0012, .0012 ); normal = normalize( abs( det ) * normal - sign( det ) * ( hx * r1 + hy * r2 ) ); }`); };
    mat.customProgramCacheKey = () => old ? 'machine-wear-old' : 'machine-wear'; mat.userData.wear = true; return mat;
  });
}
