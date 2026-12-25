// Red points on the roofs and posts of the city, seen from the motor-room roof. A few always burn; blink() runs over all of them, outwards from the tower.
import * as THREE from 'three';
export function createRed(G, group, places) {
  const n = places.length, p = new Float32Array(n * 3), k = new Float32Array(n * 2), t0 = places[0] || [0, 0, 0]; let far = 1; places.forEach((q, i) => { p.set(q, i * 3); k[i * 2] = Math.hypot(q[0] - t0[0], q[2] - t0[2]); far = Math.max(far, k[i * 2]); k[i * 2 + 1] = (Math.sin(i * 12.9898) * 43758.5453 % 1 + 1) % 1; }); for (let i = 0; i < n; i++) k[i * 2] /= far;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aK', new THREE.BufferAttribute(k, 2)); const U = { uT: { value: -1 }, uClock: { value: 0 }, uIdle: { value: 1 }, uH: { value: 540 } };
  const m = new THREE.ShaderMaterial({ name: 'wn_red', uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: `attribute vec2 aK; uniform float uT, uClock, uIdle, uH; varying float vA; float win(float t){ return step(0., t) * (1. - smoothstep(.36, .5, t)); }
    void main(){ float s = uT - aK.x * 2.6 - aK.y * .12, idle = step(.93, aK.y) * uIdle * (.55 + .45 * sin(uClock * .7 + aK.y * 90.)); vA = uT < 0. ? idle : s < 0. ? idle : 2.2 * (win(s) + win(s - .84)); vec4 q = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * q; gl_PointSize = clamp(uH * 2.4 / max(-q.z, 1.), 2.2, 26.) * (vA > 1. ? 1.5 : 1.); if (vA < .01) gl_Position = vec4(2., 2., 2., 1.); }`,
    fragmentShader: 'varying float vA; void main(){ float d = length(gl_PointCoord - .5) * 2.; float a = exp(-d * d * 7.) * 1.0 + exp(-d * d * 60.) * 3.; if (d > 1.) discard; gl_FragColor = vec4(vec3(3.4, .16, .07) * a * vA, 1.); }' });
  const o = new THREE.Points(g, m); o.name = 'red'; o.frustumCulled = false; o.castShadow = false; o.renderOrder = 6; o.userData.noAO = true; group.add(o);
  G.events.on('roof', () => { U.uT.value = -1; U.uIdle.value = 1; });
  return { blink() { U.uT.value = 0; U.uIdle.value = 0; }, update(dt) { U.uClock.value = (U.uClock.value + dt) % 900; if (U.uT.value >= 0) U.uT.value = Math.min(60, U.uT.value + dt); U.uH.value = G.renderer.domElement.height; } };
}
