// Controller button remapping and stick dead zone, with a fake pad.  CH=3 picks the chapter, OUT=dir takes the screenshots there.
import { serve } from '../serve.mjs'; import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
const s = await serve(0), b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 640, height: 360 } }), errs = []; p.setDefaultTimeout(120000); p.on('pageerror', e => errs.push(e.stack));
await p.addInitScript(() => { const P = window.__P = { id: 'DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)', connected: true, mapping: 'standard', timestamp: 1, buttons: Array.from({ length: 18 }, () => ({ value: 0, pressed: false })), axes: [0, 0, 0, 0] }; navigator.getGamepads = () => [P, null, null, null]; window.__b = (i, v) => { P.buttons[i].value = v; P.buttons[i].pressed = v > .1; }; });
let bad = 0; const ok = (n, v) => { if (!v) bad++; console.log(v ? 'ok  ' : 'FAIL', n); }, ev = (f, a) => p.evaluate(f, a), wait = t => p.waitForTimeout(t), until = (f, t = 15000) => p.waitForFunction(f, null, { timeout: t }).then(() => true, () => false);
const frame = () => ev(() => new Promise(r => { let n = 3; const f = () => n-- ? requestAnimationFrame(f) : r(); f(); })), hold = async (i, v = 1) => { await ev(([i, v]) => __b(i, v), [i, v]); await frame(); }, press = async i => { await hold(i); await hold(i, 0); };
const held = () => ev(() => [...__G.pad.held].sort().join()), map = () => ev(() => ({ ...__G.padMap })), shown = q => ev(q => !!document.querySelector(q)?.getClientRects().length, q), focused = () => ev(() => __G.pad.cur?.dataset.a || __G.pad.cur?.id);
const out = process.env.OUT, shot = async (n, before) => { if (!out) return; for (const [w, h] of [[1280, 720], [844, 390]]) { await p.setViewportSize({ width: w, height: h }); await frame(); if (before) await before(); await p.screenshot({ path: `${out}/${n}_ch${process.env.CH || 1}_${w}x${h}.png` }); } await p.setViewportSize({ width: 640, height: 360 }); await frame(); };
const url = () => `http://127.0.0.1:${s.address().port}/?/?q=low&chapter=${process.env.CH || 1}`;
const boot = async () => { await p.goto(url()); await p.waitForFunction(() => window.__G?.ready); await p.evaluate(() => { const l = __G.lighting; if (l.sun) l.render = () => { }; }); /* open country is slow to draw without a graphics card, and its picture says nothing about controls */ };
const playing = async () => { await ev(() => { __G.test.start(3); __G.player.god = true; __G.enemies.clear(); __G.mission.queue = []; __G.story.end(); __G.pad.play(); }); await frame(); };
const toPanel = async () => { await press(9); await ev(() => __G.pad.focus(document.querySelector('#s-binds'))); await press(0); }, resume = async () => { await press(1); await press(1); };
// what each pad button holds down in the game
const does = async (i, stick) => { if (stick) await ev(() => { __P.axes[1] = -1; }); await hold(i); const k = await held(); await hold(i, 0); if (stick) { await ev(() => { __P.axes[1] = 0; }); await frame(); } return k; };
const table = async () => { const t = []; for (let i = 0; i < 16; i++) if (i !== 9) { const k = await does(i, i === 10); if (k) t.push(i + ':' + k); await ev(() => { __G.pad.sprint = false; }); } return t.join(' '); };
const DEF = '0:Space 1:KeyC 2:KeyR 3:Swap 4:KeyG 5:KeyQ 6:Mouse2 7:Mouse0 10:ShiftLeft 12:KeyF';

await boot(); ok('no new rows without a pad', !await shown('#s-binds') && !await shown('#s-dead')); await press(12); await playing();
const t = await table(); ok('default buttons as before: ' + t, t === DEF);
await ev(() => Object.defineProperty(__G.mission, 'prompt', { get: () => 'Hold E to test', set() { }, configurable: true })); await frame(); ok('Square holds use at a prompt', await does(2) === 'KeyE'); await ev(() => __G.test.step(.1)); ok('prompt says Square', await until(() => document.querySelector('.prompt span').textContent === 'Hold Square to test'));

// pad only: pause, open the list, assign
await press(9); await ev(() => __G.pad.focus(document.querySelector('#s-stick'))); await press(13); ok('d-pad reaches the dead zone slider', await focused() === 's-dead'); await press(15); ok('dead zone slider moves', await ev(() => __G.settings.padDead > .13)); await ev(() => __G.pad.focus(document.querySelector('#s-binds'))); await shot('pause');
await press(0); ok('A opens the list, first row lit', await shown('#binds') && !await shown('#pause') && await focused() === 'fire'); await press(13); ok('d-pad down', await focused() === 'aim'); await press(15); ok('d-pad right changes column', await focused() === 'dodge'); await press(14); await press(12); ok('left and up', await focused() === 'fire'); await shot('panel');
await press(0); ok('row asks for a button', await ev(() => __G.pad.cap === 'fire' && document.querySelector('[data-a=fire] b').textContent === 'Press a button')); await shot('asking', () => ev(() => __G.pad.ask('fire'))); await ev(() => { __G.pad.stop(); __G.pad.paint(); }); await press(0); /* asked afresh: screenshots are slow enough to run out the six seconds */
await press(9); ok('Options cancels and stays in the list', await ev(() => !__G.pad.cap && document.body.classList.contains('binds') && document.body.classList.contains('paused')) && (await map()).fire === 7);
await press(0); await hold(13); let m = await map(); ok('d-pad down assigned to fire', m.fire === 13); await wait(700); ok('the assigning press does not move the menu', await focused() === 'fire'); await hold(13, 0);
await press(0); await press(1); m = await map(); ok('Circle can be assigned, and swaps with crouch', m.fire === 1 && m.crouch === 13 && await shown('#binds'));
await press(0); await press(0); m = await map(); ok('A can be assigned, and swaps with jump', m.fire === 0 && m.jump === 1); ok('no action left without a button, none doubled', new Set(Object.values(m)).size === 10);
await ev(() => __G.pad.focus(document.querySelector('[data-a=fire]'))); await press(0); await hold(5); m = await map(); ok('R1 to fire swaps with dodge', m.fire === 5 && m.dodge === 0);
await resume(); ok('B goes back, then resumes', await ev(() => document.body.classList.contains('playing') && !document.body.classList.contains('binds'))); ok('button still held after assigning does nothing in the game', await held() === ''); await hold(5, 0); ok('pressed again it fires', await does(5) === 'Mouse0');
ok('A now dodges, dodge button swapped', await does(0) === 'KeyQ'); ok('Circle now jumps', await does(1) === 'Space'); ok('D-pad down now crouches', await does(13) === 'KeyC'); ok('old fire button does nothing', await does(7) === '');
await ev(() => { __G.story.busy = true; __G.story.steps = []; __G.story.len = 99; __G.story.t = 0; }); ok('A still skips a story scene', (await does(0)).includes('Space')); await ev(() => { __G.story.busy = false; });
ok('help list follows', await ev(() => [...document.querySelectorAll('#pause .padkeys div')].some(d => d.textContent === 'R1Fire')));
await ev(() => { __G.events.emit('mission:objective', { text: 'Now hold F' }); }); await toPanel(); await ev(() => __G.pad.focus(document.querySelector('[data-a=clicker]'))); await press(0); await press(11); ok('objective text follows a remap', await ev(() => document.querySelector('.obj .ot').textContent === 'Now hold R3'));
await ev(() => __G.pad.focus(document.querySelector('[data-a=reload]'))); await press(0); await press(8); await resume(); ok('prompt follows the map', await ev(() => __G.padMap.reload === 8) && await until(() => document.querySelector('.prompt span').textContent === 'Hold Create to test')); ok('new use button holds use', await does(8) === 'KeyE'); await ev(() => { delete __G.mission.prompt; __G.mission.prompt = ''; });

// six seconds with nothing pressed
await toPanel(); await press(0); await wait(6600); ok('asking times out, nothing changed', await ev(() => !__G.pad.cap && __G.padMap.fire === 5 && document.querySelector('[data-a=fire] b').textContent === 'R1'));

// survives a reload
const before = await map(); await ev(() => { const e = document.querySelector('#s-dead'); e.value = .3; e.dispatchEvent(new Event('input')); }); await boot(); ok('map and dead zone survive a reload', JSON.stringify(await map()) === JSON.stringify(before) && await ev(() => __G.settings.padDead === .3 && document.querySelector('#s-dead').value === '0.3'));

// dead zone: radial, and travel starts from nothing outside it
await press(12); await playing(); const axis = async (x, y) => { await ev(([x, y]) => { __P.axes[0] = x; __P.axes[1] = y; }, [x, y]); await frame(); return ev(() => ({ ...__G.input.axis })); };
let a = await axis(.29, 0); ok('inside the dead zone nothing moves', a.x === 0); a = await axis(.2, .2); ok('radial: diagonal inside', a.x === 0 && a.y === 0); a = await axis(.31, 0); ok('just outside starts near zero ' + a.x.toFixed(3), a.x > 0 && a.x < .03); a = await axis(.63, 0); ok('halfway ' + a.x.toFixed(3), Math.abs(a.x - .5) < .001); await axis(0, 0);
const yaw = await ev(() => __G.player.yaw); await ev(() => { __P.axes[2] = .29; }); await frame(); await frame(); ok('right stick dead zone too', Math.abs(await ev(() => __G.player.yaw) - yaw) < 1e-6); await ev(() => { __P.axes[2] = 0; });
await ev(() => { __G.settings.padDead = .13; }); a = await axis(.545, 0); ok('default .13 as before', Math.abs(a.x - .5) < .001); await axis(0, 0);

// mouse and keys
await press(9); await p.setViewportSize({ width: 1280, height: 720 }); await p.mouse.move(100, 100); await p.mouse.move(300, 200); await frame(); ok('rows stay for the mouse', await ev(() => !__G.pad.on) && await shown('#s-binds') && await shown('#s-dead'));
await p.click('#s-binds'); ok('click opens the list', await shown('#binds')); await p.click('[data-a=jump]'); ok('click asks', await ev(() => __G.pad.cap === 'jump')); await press(3); ok('then a pad button assigns', (await map()).jump === 3);
await p.keyboard.press('Enter'); ok('Enter asks', await ev(() => __G.pad.cap === 'jump')); await p.keyboard.press('Escape'); ok('Escape cancels', await ev(() => !__G.pad.cap && document.body.classList.contains('binds')));
await p.keyboard.press('ArrowDown'); await p.keyboard.press('ArrowRight'); ok('arrow keys move', await ev(() => document.activeElement.dataset.a === 'swap'));
await p.click('#s-reset'); ok('reset to default', JSON.stringify(await map()) === JSON.stringify(await ev(async () => (await import('/src/core/padmap.js')).DEFAULT)) && await ev(() => JSON.parse(localStorage.axiom).padMap.fire === 7));
await p.keyboard.press('Escape'); ok('Escape goes back', !await shown('#binds') && await shown('#pause'));
await p.click('#s-binds'); await p.click('#s-back'); ok('Back button', await shown('#pause')); await press(12); await ev(() => __G.pad.focus(document.querySelector('#s-binds'))); await press(0); await ev(() => __G.pad.focus(document.querySelector('#s-reset'))); await press(0); ok('reset by pad', (await map()).fire === 7); await press(9); ok('Options backs out of the list', await shown('#pause') && !await shown('#binds')); await press(1); ok('and B resumes', await ev(() => document.body.classList.contains('playing'))); await frame(); ok('defaults back in play', await does(7) === 'Mouse0');

// a broken or partial saved map
const L = await ev(async () => { const { load, glyph } = await import('/src/core/padmap.js'), f = v => load({ settings: { padMap: v } }); return [f('junk'), f(null), f({ fire: 9, aim: 'x', jump: 7, crouch: 99 }), f({ fire: 0 }), glyph(0, false) + glyph(2, true) + glyph(9, false)]; });
ok('junk falls back to defaults', L[0].fire === 7 && L[1].jump === 0); ok('partial map keeps the good entries, no doubles', L[2].jump === 7 && L[2].crouch === 1 && new Set(Object.values(L[2])).size === 10 && L[3].fire === 0 && new Set(Object.values(L[3])).size === 10); ok('glyphs', L[4] === 'ASquareMenu');
console.log('failed', bad, 'errors', errs); await b.close(); s.close(); process.exit(bad || errs.length ? 1 : 0);
