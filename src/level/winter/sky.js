// The sky behind the city, for the two high rooms that only see it through glass or over a wall: night with stars, or a cold clear morning.
import * as THREE from 'three';
export function createSky(G, groups) {
  const U = { uDay: { value: 0 } }, m = new THREE.ShaderMaterial({ name: 'wn_sky', uniforms: U, side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 q = projectionMatrix * vec4(mat3(modelViewMatrix) * position, 1.); gl_Position = q.xyww; gl_Position.z = q.w * .99999; }',
    fragmentShader: `varying vec3 vD; uniform float uDay; float h(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
    void main(){ vec3 d = normalize(vD); float y = max(d.y, 0.), a = pow(1. - y, 5.), s = max(dot(d, normalize(vec3(.05, .10, 1.))), 0.); vec3 n = mix(vec3(.0030, .0044, .0095), vec3(.012, .015, .030), a);
      vec3 c = floor(d * 170.), f = fract(d * 170.) - .5; float k = h(c); n += step(.9972, k) * smoothstep(.34, .0, length(f)) * (.10 + .5 * fract(k * 7919.)) * smoothstep(.03, .3, y) * vec3(.86, .93, 1.);
      vec3 g = mix(vec3(.20, .36, .68), vec3(.92, .86, .80), pow(1. - y, 7.)) + vec3(1.2, .78, .42) * pow(s, 22.) * .7; gl_FragColor = vec4(mix(n, g, uDay), 1.); }` }), geo = new THREE.SphereGeometry(1, 40, 20);
  for (const g of groups) { const o = new THREE.Mesh(geo, m); o.name = 'sky10'; o.frustumCulled = false; o.castShadow = o.receiveShadow = false; o.renderOrder = -5; o.userData.noAO = true; g.add(o); }
  return { update() { U.uDay.value = G.power?.v?.morning ?? 0; } };
}
