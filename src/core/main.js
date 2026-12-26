import * as THREE from 'three'; import { stamp } from '../fresh.js';
import { Events } from './events.js'; import { Physics } from './physics.js'; import { Input } from './input.js'; import { Strike } from './strike.js'; import { Player } from './player.js'; import { Combat } from './combat.js'; import { Story } from './story.js'; import { Axiom } from './axiom.js'; import { Emp } from './emp.js'; import { Hud } from './hud.js'; import { Touch, isTouch } from './touch.js'; import { Pad } from './gamepad.js'; import { Assist } from './assist.js'; import { People } from './people.js'; import { Hack } from './hack.js'; import { Power } from './power.js'; import { Craft } from './craft.js'; import { Posts } from './posts.js'; import { Hide } from './hide.js'; import { Builds } from './builds.js'; import { CHAPTERS, ORDER, rank, after, head, progress } from '../chapters.js'; import { Save, saved } from './save.js';
import { createLighting } from '../render/lighting.js'; import { createWeapons } from '../weapons/weapons.js'; import { createEnemies } from '../enemies/enemies.js'; import { createAudio } from '../audio/audio.js';
const Q = new URLSearchParams(location.search), TEST = window.__TEST || Q.has('test'), $ = s => document.querySelector(s), kept = TEST ? null : saved.get(), N = CHAPTERS[Q.get('chapter')] ? +Q.get('chapter') : TEST ? 1 : kept && CHAPTERS[kept.ch] ? kept.ch : progress.any() ? after(progress.get()) ?? ORDER.at(-1) : ORDER[0], CH = CHAPTERS[N];
const { layout, createLevel, Mission } = await CH.load();
const store = { get() { try { return JSON.parse(localStorage.axiom || '{}'); } catch { return {}; } }, set(v) { try { localStorage.axiom = JSON.stringify(v); } catch { } } };
document.documentElement.classList.toggle('day', N === 2 || N === 4);
const G = window.__G = { THREE, chapter: N, TEST, events: new Events(), layout, time: { t: 0, dt: 0, raw: 0, scale: 1 }, settings: { sens: 1, fov: 78, volume: .8, invertY: false, quality: 'auto', showFps: false, stick: 1, padDead: .13, help: 1, shake: 1, bob: 1, cap: 0, rumble: true, ...store.get() }, assetBase: new URL('../../assets/', import.meta.url).href };
THREE.DefaultLoadingManager.setURLModifier(stamp);
// Phones get half-size textures, 24 kHz sound, smaller shadow maps and start on the low tier.
if (G.mobile = isTouch()) { document.documentElement.classList.add('touch'); THREE.DefaultLoadingManager.setURLModifier(u => stamp(u.replace(/\/assets\/(textures|models)\/([^/]+\.(webp|jpg))$/, '/assets/mobile/$1/$2'))); try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch { } }
if (Q.get('q')) G.settings.quality = Q.get('q');
// Laptops and many PCs have two graphics chips, and Windows often gives the browser the small one. The page cannot choose, so it says what to do
function whichGpu(gl) {
  const x = gl.getExtension('WEBGL_debug_renderer_info'), name = String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER)), soft = /SwiftShader|Basic Render|llvmpipe|software/i.test(name), weak = soft || /Intel.*(HD|UHD|Iris)|Radeon(\(TM\)|™)? (Graphics|Vega \d+ Graphics)/i.test(name), p = $('#gpu');
  if (!TEST && p && weak && !G.mobile && /Windows/.test(navigator.userAgent)) { p.hidden = false; p.innerHTML = soft ? '<b>This browser is not using your graphics card.</b> In the browser\'s settings, search for "graphics acceleration", turn it on, then restart the browser.' : '<b>This browser is using the small graphics chip built into the computer.</b> If the computer also has a graphics card, open Windows Settings, System, Display, Graphics. Click this browser in the list (or add it), then set its GPU preference to High performance. Close the browser and start the game again.'; }
  return { name, soft, weak, strong: /RTX|GTX 1[06][678]0|RX (5[67]|6[6-9]|7\d|9\d)\d\d|Apple M\d+ (Pro|Max|Ultra)/i.test(name) };
}
async function boot() {
  const canvas = $('#view'), bar = $('#load i'), prog = (v, t) => { bar.style.width = v * 100 + '%'; $('#load span').textContent = t; };
  G.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: true }); G.renderer.setSize(innerWidth, innerHeight, false); G.gpu = whichGpu(G.renderer.getContext());
  G.scene = new THREE.Scene(); G.camera = new THREE.PerspectiveCamera(78, innerWidth / innerHeight, .05, 400); G.scene.add(G.camera);
  G.viewScene = new THREE.Scene(); G.viewCamera = new THREE.PerspectiveCamera(54, innerWidth / innerHeight, .01, 10);
  G.physics = new Physics(); G.physics.bounds = layout.bounds; G.physics.floorY = layout.floorY ?? 0; G.physics.decks = layout.decks || null; G.physics.land = layout.land || null; for (const b of layout.boxes) G.physics.add(b); G.physics.build();
  if (layout.grass) G.hide = new Hide(G); if (layout.builds) G.builds = new Builds(G); G.power = new Power(G); G.input = new Input(canvas); G.player = new Player(G); G.combat = new Combat(G);
  prog(.05, layout.name); G.level = await createLevel(G, f => prog(.05 + f * .2, CH.place));
  prog(.25, 'Lights'); G.lighting = await createLighting(G); prog(.32, 'Weapons'); G.weapons = await createWeapons(G); prog(.4, 'Machines'); G.enemies = await createEnemies(G); G.level.machines?.(); prog(.46, 'Sound'); G.audio = await createAudio(G);
  G.emp = new Emp(G); G.strike = new Strike(G); G.axiom = new Axiom(G); G.story = new Story(G); G.people = new People(G); G.hack = new Hack(G); G.craft = new Craft(G); G.posts = new Posts(G); G.folk = await layout.folk?.(G); G.mission = new Mission(G, layout); G.save = new Save(G); G.hud = new Hud(G); G.assist = new Assist(G); G.pad = new Pad(G); if (G.mobile) G.touch = new Touch(G); G.player.spawn(layout.start.p, layout.start.yaw);
  const t0 = performance.now(), say = () => performance.now() - t0 < 6000 ? 'Preparing the graphics' : 'Preparing the graphics. The first time on a computer this can take a few minutes. After that it is quick.'; prog(.5, say()); await G.lighting.warmup?.(f => prog(.5 + f * .5, say())); prog(1, 'Ready');
  addEventListener('resize', resize); resize(); ui();
  if (!TEST) requestAnimationFrame(loop); G.ready = true; document.body.classList.add('ready');
}
function resize() { const w = innerWidth, h = innerHeight; for (const c of [G.camera, G.viewCamera]) { c.aspect = w / h; c.updateProjectionMatrix(); } const k = G.mobile ? Math.min(devicePixelRatio || 1, 2) : 1; G.lighting.resize?.(Math.round(w * k), Math.round(h * k)); }
export function step(dt) { // one simulation tick. Order matters.
  const t = G.time; t.dt = dt; t.t += dt; G.touch?.update(); if (G.pad.on) G.assist.update(dt, 2.4 * (G.settings.help ?? 1)); else if (G.mobile) G.assist.update(dt); else G.assist.see = null; G.story.update(dt); G.player.update(dt); G.hide?.update(dt); G.builds?.update(dt); G.weapons.update(dt); G.emp.update(dt); G.strike.update(dt); G.hack.update(dt); if (G.hesT > 0) G.hesT -= dt; else { G.enemies.update(dt); if (G.people.list.length) G.people.update(dt); } G.axiom.update(dt); G.power.update(dt); G.craft.update(dt); G.mission.update(dt); G.save?.update(); G.level.update?.(dt); G.folk?.update(dt); G.audio.update?.(dt); G.hud.update(dt); G.input.endFrame();
}
// The Hesitation: half a second in which every machine could still choose not to. Kade built it in; a well-timed dodge finds it. scripted: the first one, given for free
G.hesT = 0; let hesNext = 0;
G.hesitate = (dur = .55, scripted = false) => { if (G.missing) return G.missing(); if (G.hesitationOff && !scripted) { G.events.emit('hesitate:none', {}); return false; } if (G.hesT > 0 || (G.time.t < hesNext && !scripted)) return false; G.hesT = dur; hesNext = G.time.t + 7; G.events.emit('hesitate', { dur, scripted }); return true; };
// The blow lands and the world catches on it for a few hundredths of a second. Real time only: the simulation never knows
let holdT = 0; G.hold = s => { if ((G.settings.shake ?? 1) > 0) holdT = Math.max(holdT, s); }; { let was = -9; G.events.on('enemy:hit', p => { if (!p.killed || p.melee || G.time.t - was < .35) return; was = G.time.t; G.hold(p.part === 'head' || p.part === 'core' ? .05 : .032); }); }
function render(dt = 1 / 60) { G.lighting.render(dt); }
let last = 0, playing = false, menuT = 0;
let due = 0; // a frame rate limit, when one is set
function loop(now) {
  requestAnimationFrame(loop); if (G.settings.cap > 0) { const f = 1000 / G.settings.cap; if (now < due - 1) return; due = Math.max(due + f, now); } const raw = (now - last) / 1000; last = now; if (raw > 1) return; G.time.raw = raw; const dt = Math.min(raw, 1 / 20) * G.time.scale * (holdT > 0 ? .08 : 1); holdT -= raw;
  G.pad?.update(dt); if (playing) step(dt); else { menuT += dt; if (!G.started) { const a = menuT * .06; const c = layout.menuCam; G.camera.position.set(c[0] + Math.sin(a) * 1.2, c[1], c[2] - Math.min(c[3], menuT * .12)); G.camera.rotation.set(.04, Math.sin(a * .7) * .12 - .03, 0, 'YXZ'); G.camera.updateMatrixWorld(); G.level.update?.(dt); } }
  render(playing || !G.started ? dt : 0);
}
G.setPlaying = v => { playing = v; document.body.classList.toggle('playing', v); };
function ui() {
  const S = G.settings, I = G.input, bind = (id, k, f = Number) => { const e = $('#' + id); e.type === 'checkbox' ? e.checked = S[k] : e.value = S[k]; const show = () => { const o = e.parentElement.querySelector('output'); if (o) o.textContent = e.value; }; show(); e.addEventListener('input', () => { S[k] = e.type === 'checkbox' ? e.checked : f(e.value); show(); store.set(S); G.events.emit('settings', { key: k }); }); };
  bind('s-sens', 'sens'); bind('s-fov', 'fov'); bind('s-vol', 'volume'); bind('s-inv', 'invertY'); bind('s-fps', 'showFps'); bind('s-stick', 'stick'); bind('s-dead', 'padDead'); bind('s-help', 'help'); bind('s-shake', 'shake'); bind('s-bob', 'bob'); bind('s-rum', 'rumble'); bind('s-q', 'quality', String);
  const go = () => { if (G.pad.on) return G.pad.play(); G.audio.resume?.(); I.lock(); };
  const fresh = () => { for (const k in G.combat.stats) G.combat.stats[k] = 0; G.mission.done = false; G.mission.deaths = 0; G.mission.respawnT = 0; G.weapons.refill?.(); G.story.end(); G.started = false; from = null; };
  let from = kept?.ch === N ? kept : null; if (from) { $('#start').textContent = 'Continue'; $('#anew').hidden = false; $('#anew').onclick = () => { if (G.ready) { from = null; go(); } }; }
  $('#start').onclick = () => { if (G.ready) go(); }; $('#resume').onclick = go; $('#restart').onclick = () => { fresh(); go(); };
  $('#again').onclick = () => { fresh(); document.body.classList.remove('ended'); go(); }; $('#full').onclick = () => document.documentElement.requestFullscreen?.().catch(() => { });
  const open = n => { const u = new URL(location.href); u.searchParams.set('chapter', n); location.href = u.href; };
  document.querySelector('#title .ch').textContent = `${head(N)}: ${CH.name}`; $('#chapters').innerHTML = (ORDER.includes(N) ? ORDER : [...ORDER, N]).map(k => `<button data-n="${k}" class="${k === N ? 'on' : ''}">${CHAPTERS[k].tab || k} ${CHAPTERS[k].name}</button>`).join(''); for (const b of $('#chapters').children) b.onclick = () => +b.dataset.n !== N && open(+b.dataset.n);
  { const C = $('#chapters'), ends = () => { C.style.setProperty('--l', Math.min(36, C.scrollLeft) + 'px'); C.style.setProperty('--r', Math.min(36, Math.max(0, C.scrollWidth - C.clientWidth - C.scrollLeft)) + 'px'); }, show = () => { const b = C.querySelector('.on'); if (b) C.scrollLeft = b.offsetLeft - C.offsetLeft - (C.clientWidth - b.offsetWidth) / 2; ends(); }; C.addEventListener('scroll', ends, { passive: true }); addEventListener('resize', show); show(); }
  const next = after(rank(N)); $('#next').hidden = next === undefined; if (next !== undefined) { $('#next').textContent = 'Next: ' + CHAPTERS[next].name; $('#next').onclick = () => open(next); }
  I.onlockfail = () => { $('#lockmsg').hidden = false; };
  I.onlock = v => { if (v) { $('#lockmsg').hidden = true; if (!G.started) { G.started = true; G.hud.fadeV = 1; G.hud.fadeTo = 0; if (from) G.save.load(from); else G.mission.start(0); from = null; } G.setPlaying(true); document.body.classList.remove('paused'); } else if (!G.mission.done) { G.setPlaying(false); if (G.started) document.body.classList.add('paused'); G.audio.pause?.(); } };
  G.events.on('mission:complete', r => { progress.done(N); $('#end h2').textContent = CH.head ? CH.name + ' is over' : `${head(N)} complete`; const m = Math.floor(r.time / 60), s = String(Math.floor(r.time % 60)).padStart(2, '0'); $('#stats').innerHTML = (G.mission.sums ? [['Time', `${m}:${s}`], ...G.mission.sums()] : N ? [['Time', `${m}:${s}`], ['Accuracy', Math.round(r.hits / Math.max(1, r.shots) * 100) + '%'], ['Kills', r.kills], ['Headshots', r.heads], ['Deaths', r.deaths]] : [['Time', `${m}:${s}`], ['Times you said wait', 5], ['Caught by a porter', G.mission.times || 0]]).map(([a, b]) => `<div><b>${b}</b><span>${a}</span></div>`).join(''); G.setPlaying(false); document.body.classList.add('ended'); document.exitPointerLock?.(); });
}
G.test = { step(sec, dt = 1 / 60) { for (let n = Math.round(sec / dt); n-- > 0;) step(dt); }, render(n = 1) { for (; n-- > 0;) render(1 / 60); }, start(i = 0) { G.started = true; G.hud.fadeV = G.hud.fadeTo = 0; G.mission.start(i); document.body.classList.add('playing'); }, pose(x, y, z, yaw, pitch = 0) { G.player.pos.set(x, y, z); G.player.vel.set(0, 0, 0); G.player.yaw = yaw; G.player.pitch = pitch; G.player.update(0); }, resize };
boot().catch(e => { console.error(e); $('#load span').textContent = 'Could not start: ' + e.message; });
