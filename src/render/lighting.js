import * as THREE from 'three';
import { createUniforms, installHook } from './shader.js';
import { gridsOf, keyDir, keyOf, dawnOf, metroOf, dayOf, stormOf, snowOf, gardenOf } from './lightdefs.js';
import { createLightSet } from './lightset.js';
import { createEnvironments } from './environments.js';
import { createSky, makeNoise } from './sky.js';
import { createFixtures } from './fixtures.js';
import { createReflection } from './reflect.js';
import { createPost } from './post.js';
import { createZones } from './zones.js'; import { dress } from './looks.js';
import { hazeDawn, dawnUniforms, createDawnSky, createBeacons, createLamps, HOMES } from './dawn.js';
import { createWater, LOW_WATER } from './water.js';
import { Governor, TIERS } from './quality.js';
// Frame: zone looks -> dynamic shadow tiles -> floor mirror (polished floors indoors) -> world (HDR, MSAA) -> fog light + AO -> viewmodel -> bloom -> grade. See docs/ENGINE_RENDER.md.
export async function createLighting(G) { dress(G.chapter);
  const { renderer: R, scene, viewScene, layout } = G, grids = gridsOf(layout); R.toneMapping = THREE.NoToneMapping; R.shadowMap.enabled = false; R.info.autoReset = false; R.setPixelRatio(1); R.setClearColor(0x000000, 0);
  const U = createUniforms(); grids.soft = !G.mobile; const dawn = dawnOf(layout), haze = dawn && hazeDawn(keyDir(dawn.key)); if (dawn) dawnUniforms(U); const M = metroOf(layout) ? await import('./metro.js') : null; if (M) M.metroUniforms(U); const Y = dayOf(layout) ? await import('./day.js') : null; if (Y) Y.dayUniforms(U, layout); const X = stormOf(layout) ? await import('./storm.js') : null; if (X) X.stormUniforms(U); const W = snowOf(layout) ? await import('./snow.js') : null; if (W) W.snowUniforms(U); const V8 = gardenOf(layout) ? await import('./garden.js') : null; if (V8) V8.gardenUniforms(U); const E = W ? W.snowEdits(layout) : V8 ? V8.gardenEdits(layout) : M?.edits || Y?.edits || X?.edits; const adopt = haze ? installHook(U, grids, haze, layout) : installHook(U, grids, null, null, E); U.uNoise.value = makeNoise(); scene.fog = new THREE.FogExp2(0x4a4652, .006); scene.background = null; viewScene.background = null; { const k = keyDir(keyOf(layout)), h = Math.hypot(k[0], k[2]); U.uKeyD.value.fromArray(k); U.uHzK.value.x = k[0] / h; U.uHzK.value.y = k[2] / h; }
  // everything the level built is static world; the floor is the only thing that can mirror or hold water
  const lvl = G.level.group; lvl.traverse(o => { for (const m of [].concat(o.material || [])) m.userData.swStatic = true; });
  const grounds = []; for (const g of [].concat(G.level.ground || [])) g.traverse(o => { if (o.isMesh) grounds.push(o); }); // one mesh, several, or a group
  for (const g of grounds) g.material.userData.swKind = 'ground';
  const set = await createLightSet(G, U, grids, M), sky = dawn ? createDawnSky(G, U, haze) : Y ? await Y.createDaySky(G, U) : X ? await X.createStormSky(G, U) : W ? await W.createSnowSky(G, U) : V8 ? await V8.createGardenSky(G, U) : createSky(G, U), fix = createFixtures(G, U, set.L), refl = createReflection(G, U), post = createPost(G, U, grids, dawn, E), sun = Y ? Y.createSun(G, U) : X ? X.createFlashSun(G, U) : V8 ? V8.createGardenSun(G, U) : W && W.createSnowSun(G, U), metro = M && M.createMetro(G, U, set, grids, set.own, post);
  // chapter 2: the flood, the lights that are seen through the fog, and nothing drawn that the fog has swallowed
  const water = dawn && createWater(G, U, grids, haze), beacons = dawn && createBeacons(G, U, set.L.filter(l => l.id.startsWith('wn')).map(l => { const home = HOMES.findIndex(h => l.id.toLowerCase().includes(h)), h = layout.homes[HOMES[home]]; return { p: l.p, dir: l.dir, home, c: [h.x, h.z], k: l.id === 'wnBrandt' ? .8 : 1 }; }));
  if (dawn) createLamps(G, U, set.L); if (dawn) { G.camera.far = 66; G.camera.updateProjectionMatrix(); refl.far = 40; refl.track(lvl); refl.hide.push(water.top, water.low); }
  const rainy = layout.wet /* zone: height of its ground */, wet = (G.chapter === 1 || X || rainy) && !G.mobile; if (wet && !rainy) { refl.far = 75; if (X) { refl.y = layout.floorY; refl.track(lvl, G.level.verge.root); } else refl.track(lvl); } // desktop: wet streets
  refl.uMir = fix.uMir; adopt(scene); adopt(viewScene); refl.hide.push(...grounds); refl.slim(lvl); const zones = createZones(G, U, { set, sky, metro }); if (metro) { refl.hide.push(metro.motes); refl.far = 26; const small = /_(dark|dial|print|pane|outline|concrete|rust|rubber|cloth|wood|fan|bed|lume|leaf|gloss|steel|wash|washp|pglass)$|lever|^bore_(verd|globe|tile)/; lvl.traverse(m => { if (m.isMesh && small.test(m.name) && !refl.hide.includes(m)) refl.extra.push(m); }); refl.track(lvl); } // extra: left out of the floor only on a phone and on medium
  set.setWrap((g, fn) => { const undo = zones.showGroup(g); try { fn(); } finally { undo(); } }); G.camera.updateMatrixWorld(); metro?.before(0, true); zones.update(0, true); set.update(0, 0); fix.update();
  // reflections for metal: every place is captured once, prefiltered, and cross-faded at run time
  const env = createEnvironments(G, U, { metro, hide: dawn ? [fix.halo, fix.flame, beacons.mesh] : [fix.halo, fix.flame], zones, set, refresh() { G.level.view?.(null); metro?.before(0, true); sun?.render(0, true); set.update(0, 0); fix.update(); } });
  let Wd = innerWidth, Hd = innerHeight, tier = 'high', scale = 1, first = true, calls = 0, tris = 0, exp = 1.42;
  function apply(t, s) { tier = t; G.lean = G.mobile || t === 'low'; /* what grows is drawn with fewer triangles */ scale = s; const q = TIERS[t]; refl.full = !G.mobile && q.refl >= .5; if (metro) refl.far = refl.full ? 60 : 26; U.uTier.value.set(q.lights, q.sh, q.soft || 0, 0); if (post.tem) post.tem.on = !!q.taa; set.setDyn(q.dyn); U.uWetK.value = rainy || wet && q.refl > 0 ? 1 : 0; post.cfg.ao = q.ao; post.cfg.vol = q.vol; post.cfg.volRes = q.volRes; sized(); }
  function sized() { const q = TIERS[tier], cap = Math.min(1, Math.sqrt(q.maxPx / (Wd * Hd))), k = scale * q.scale * cap; post.resize(Wd, Hd, k, q.samples); const [w, h] = post.size; refl.resize(w, h, q.refl || .05); }
  const gov = new Governor(R.getContext(), apply, G.mobile, G.gpu), inv = new THREE.Matrix4(), v = new THREE.Vector3(); G.events.on('settings', e => { if (e.key === 'quality') gov.set(G.settings.quality); });
  // the Hesitation: in within a tenth of a second, held, and out over half a second
  const hes = { t: 99, dur: 0, k: 0 }; G.events.on('hesitate', e => { hes.t = 0; hes.dur = Math.max(.3, e.dur || .55); }); G.events.on('mission:respawn', () => { hes.t = 99; });
  G.events.on('mission:reaper', () => set.kill(2.2)); // the hall goes dark for a second when the Reaper arrives
  // hot air: the three nearest fires in front of the camera, in screen space. w: only what lies behind the fire is bent
  const heat = post.fin.uniforms.uHeat.value; function shimmer() {
    let n = 0; if (TIERS[tier].heat) { const C = G.camera, f = C.projectionMatrix.elements[5]; for (const l of fix.fires) { if (n > 2 || l.group !== set.group) continue; v.fromArray(l.at); v.y += l.size * .9; v.applyMatrix4(C.matrixWorldInverse); const d = -v.z; if (d < 1 || d > 38) continue; v.applyMatrix4(C.projectionMatrix); if (Math.abs(v.x) > 1.3 || Math.abs(v.y) > 2) continue; heat[n++].set(v.x * .5 + .5, v.y * .5 + .5, l.size * f * .5 / d, d - .8); } } for (; n < 3; n++) heat[n].z = 0;
  }
  function render(dt) {
    U.uTime.value = (U.uTime.value + dt) % 3600; if (dawn) U.lamps(dt); const t = U.uTime.value, C = G.camera, F = post.fin.uniforms; calls = tris = 0; R.info.reset(); gov.begin();
    C.updateMatrixWorld(); metro?.before(dt, first); set.update(dt, t); const cut = zones.update(dt, first); if (dawn) { beacons.update(zones.zone.id === 'roof' ? 'roof' : true); water.update(dt, zones.zone.id, beacons); refl.uMir2 = beacons.uMir; refl.y = zones.zone.id === 'suburb' ? layout.water : zones.zone.id === 'roof' ? LOW_WATER : 0; } if (rainy) { const y = rainy[zones.zone.id]; if (y !== undefined) refl.y = y; else refl.y = zones.zone.id === 'under' ? -7 : zones.zone.id === 'oba' ? .45 : 0; U.uWetK.value = y !== undefined ? 1 : 0; } set.work(); sky.update(dt); fix.update(); set.viewRig(dt || .016, first || cut, zones.eye); metro?.after(dt, first || cut, zones.eye); env.update(dt, first || cut);
    const wantE = zones.eye.exp * (X ? sky.eye() : sun ? sun.eye() : 1); exp += (wantE - exp) * (first || cut ? 1 : 1 - Math.exp(-(metro ? metro.adapt(zones.eye.exp > exp) : 2.5) * dt)); F.uExp.value = exp; hes.t += dt; hes.k = hes.t > hes.dur + .5 ? 0 : Math.min(1, hes.t / .09) * Math.min(1, Math.max(0, (hes.dur + .5 - hes.t) / .5)); F.uHes.value = hes.k * hes.k * (3 - 2 * hes.k);
    { const w = set.wash, k = w.t > 0 ? w.k * (w.t / w.d) ** 2 * .7 : 0; F.uWash.value.set(w.c.r * k, w.c.g * k, w.c.b * k); } shimmer();
    U.uVM.value = 0; set.dynamicShadows(dt || .016); if (sun) sun.render(dt || .016, first || cut); if (metro?.shadow) set.headShadow(metro.cam, dt || .016); if (first || cut) post.tem?.reset(); post.tem?.begin(); G.level.view?.(C); refl.render(TIERS[tier].refl > 0 && (zones.mirror || zones.lock));
    U.uToWorld.value.copy(C.matrixWorld); R.setRenderTarget(post.world); R.render(scene, C); post.tem?.end(); post.effects();
    // the viewmodel lives in its own space: place it in the world so fog, GI, flashes and lights agree
    U.uVM.value = 1; const V = G.viewCamera; V.updateMatrixWorld(); U.uToWorld.value.multiplyMatrices(C.matrixWorld, inv.copy(V.matrixWorldInverse)).multiply(V.matrixWorld); R.setRenderTarget(post.view); R.render(viewScene, V); U.uVM.value = 0;
    post.finish(dt || .016); gov.end(); gov.frame(G.time.raw); first = false; calls = R.info.render.calls; tris = R.info.render.triangles;
  }
  // Compiles every program the game can reach, one material at a time so the loading bar moves, then draws one tiny hidden frame.
  // Tiers only change uniforms and target sizes, so there are no per-tier variants to compile, now or later.
  async function warmup(progress = () => {}) {
    const T0 = performance.now(), tick = () => new Promise(r => setTimeout(r, 0)), log = {}; let t0 = T0; const mark = k => { const t = performance.now(); log[k] = Math.round(t - t0); t0 = t; };
    let spawned = false; try { if (!G.enemies.list.length) { G.enemies.spawn({ pos: [layout.start.p[0], 0, layout.start.p[2] - 2], yaw: 0, squad: 'warm', mode: 'guard' }); spawned = true; } } catch (e) { console.log('warmup: enemy spawn skipped', e.message); }
    if (metro && !set.actors.length) scene.traverse(m => { if (m.isMesh && !refl.hide.includes(m) && !refl.extra.includes(m) && (/^enemy_(beam|ghost)$|^air_motes$/.test(m.name) || !m.name && m.material.transparent)) refl.extra.push(m); });
    if (!set.actors.length) for (const e of G.enemies.pool || []) { const [a, b] = e.body?.lods || []; if (a && b) a.forEach((m, i) => { set.actors.push([m, m.geometry, b[i].geometry]); refl.lod.push([m, m.geometry, b[i].geometry]); }); }
    adopt(scene); adopt(viewScene); const undo = [], force = () => { for (const s of [scene, viewScene]) s.traverse(o => { const v = o.visible, f = o.frustumCulled; undo.push(() => { o.visible = v; o.frustumCulled = f; }); o.visible = true; o.frustumCulled = false; }); };
    const seen = new Set(), jobs = []; for (const [s, c] of [[scene, G.camera], [viewScene, G.viewCamera]]) s.traverse(o => { if (!o.material) return; const k = [].concat(o.material).map(m => m.uuid).join() + (o.isInstancedMesh ? 'i' : '') + (o.isSkinnedMesh ? 's' : '') + (o.instanceColor ? 'c' : ''); if (!seen.has(k)) { seen.add(k); jobs.push([o, c, s]); } });
    force(); R.setRenderTarget(post.world); let n = 0, done = 0, wait = [];
    try { for (const [o, c, s] of jobs) { const kids = o.children; o.children = []; try { wait.push(R.compileAsync(o, c, s).then(() => { done++; }, () => { done++; })); } finally { o.children = kids; } if (++n % 4 === 0) { progress(.2 * n / jobs.length); await tick(); } } for (const end = performance.now() + 24e4; done < wait.length && performance.now() < end;) { progress(.2 + .4 * done / wait.length); await new Promise(r => setTimeout(r, 120)); } /* Windows translates every shader the first time: minutes on some PCs. The bar has to be seen moving */ } catch (e) { console.log('warmup compile', e.message); }
    for (const u of undo.splice(0)) u(); mark('compile');
    // drivers finish linking on first use: do that here, a few at a time, instead of in one frozen frame
    const ps = R.info.programs.slice(); for (let i = 0; i < ps.length; i++) { ps[i].getUniforms(); if (i % 2) { progress(.6 + .1 * i / ps.length); await tick(); } } mark('link'); progress(.7); await tick();
    await env.capture(tick); mark('env'); progress(.85); await tick();
    // one tiny real frame with everything visible: uploads textures and buffers, links the depth variants
    force(); if (dawn || layout.id > 5) set.warm(); zones.lock = true; const w = Wd, h = Hd; Wd = 64; Hd = 36; sized(); set.flash({ pos: G.camera.position, intensity: .01, dur: .02 }); render(.016); for (const u of undo) u(); zones.lock = false; Wd = w; Hd = h; sized(); if (spawned) G.enemies.clear(); first = true; mark('frame'); progress(1);
    log.total = Math.round(performance.now() - T0); log.materials = jobs.length; log.programs = R.info.programs.length; api.warm = log;
  }
  gov.set(G.settings.quality); first = true;
  const api = { render, warmup, resize(w, h) { Wd = w; Hd = h; R.setSize(w, h, false); sized(); }, flash: set.flash, setQuality: q => gov.set(q), ambientAt: set.ambientAt, blast: sky.blast, sky, stats: () => `${post.size[0]}x${post.size[1]} ${Math.round(scale * TIERS[tier].scale * 100)}% ${gov.auto ? 'auto:' : ''}${tier}  ${calls} draws  ${(tris / 1e6).toFixed(2)}M tris${gov.gpu ? '  gpu ' + gov.gpu.toFixed(1) + ' ms' : ''}`, U, set, post, gov, refl, sky, zones, env, fix, water, beacons, sun, ...(metro ? { metro, lamp: metro.lamp, level: metro.level } : {}), async rebake() { set.rebake(); await env.capture(); } };
  return api;
}
