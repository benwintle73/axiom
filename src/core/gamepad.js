// PS5, PS4 and Xbox controllers through the browser's Gamepad API, on computers, iPads and phones.
// Buttons become the same keys the desktop uses. Menus can be driven with the pad too.
import { LABELS, PAUSE, load, glyph, remap, reset } from './padmap.js';
const HELP = g => [['Left stick', 'Move'], ['Right stick', 'Look'], [g('fire'), 'Fire'], [g('aim'), 'Aim'], [g('dodge'), 'Dodge'], [g('grenade'), 'Pulse grenade'], [g('strike'), 'Strike, finish a failing machine'], [g('reload'), 'Reload, hold to use'], [g('swap'), 'Switch weapon'], [g('sprint'), 'Sprint'], [g('crouch'), 'Crouch. While sprinting: slide'], [g('jump'), 'Jump'], [g('clicker'), 'Clicker (chapter 2)'], [g('pause'), 'Pause']];
const DEAD = .13, TURN = 3.3, TILT = 2, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), has = c => document.body.classList.contains(c);
// Firefox can list PlayStation pads in their raw order (mapping is empty). Put those into the standard order.
function read(p) {
  const v = i => { const b = p.buttons[i]; return b ? Math.max(b.value, b.pressed ? 1 : 0) : 0; }, a = i => p.axes[i] || 0;
  if (p.mapping === 'standard' || !/054c|sony|dualsense|dualshock/i.test(p.id) || p.axes.length < 6) return { b: Array.from({ length: 16 }, (_, i) => v(i)), lx: a(0), ly: a(1), rx: a(2), ry: a(3) };
  const h = p.axes.length > 9 ? Math.round((a(9) + 1) * 3.5) : 8, up = h === 0 || h === 1 || h === 7, rt = h > 0 && h < 4, dn = h > 2 && h < 6, lf = h > 4 && h < 8;
  return { b: [v(1), v(2), v(0), v(3), v(4), v(5), v(6), v(7), v(8), v(9), v(10), v(11), +up, +dn, +lf, +rt], lx: a(0), ly: a(1), rx: a(2), ry: a(5) };
}
// radial dead zone; the travel starts from nothing just outside it
const stick = (x, y, d) => { const l = Math.hypot(x, y); if (l < d) return [0, 0, 0]; const m = Math.min(1, (l - d) / (.96 - d)); return [x / l * m, y / l * m, m]; };
export class Pad {
  constructor(G) {
    this.G = G; this.on = false; this.prev = []; this.wait = []; this.held = new Set(); this.hot = 0; this.nav = 0; this.sprint = false; this.ps = true; this.eat = []; this.cap = null; load(G); this.panel();
    addEventListener('gamepaddisconnected', () => { if (!this.pad()) { document.body.classList.remove('haspad'); if (has('binds')) this.binds(false); } if (this.on && !this.pad()) { const was = G.input.locked; this.leave(); if (was) this.pause(); } });
    for (const n of ['pointerdown', 'keydown']) addEventListener(n, e => { if (e.isTrusted && !e.target.closest?.('.keep,#binds')) this.leave(); this.wake(); }, true); // the new settings must not shift under the mouse
    addEventListener('mousemove', e => { if (this.on && !G.input.locked && Math.hypot(e.movementX, e.movementY) > 6) this.leave(); });
    const out = () => { if (this.on && G.input.locked && !document.pointerLockElement) this.pause(); }; addEventListener('blur', () => G.mobile || out()); document.addEventListener('visibilitychange', () => document.hidden && out());
    G.events.on('weapon:fire', () => { const big = /BREAKER/i.test(G.weapons.hud().name); big ? this.rumble(170, 1, .8) : this.rumble(45, .35, .55); });
    G.events.on('enemy:hit', e => { const far = 1 - clamp((e.dist || 0) / 90) * .5; if (e.killed) this.rumble(120, .55 * far, .9); else if (e.part === 'head' || e.enemy?.lastHit?.zone === 'core') this.rumble(55, .15, .85 * far); }); // a hit you can feel: a short tick for a weak spot, a thump for a kill
    G.events.on('slide:load', () => this.rumble(120, .6, .7)); G.events.on('ammo:get', () => this.rumble(50, .1, .4));
    G.events.on('hesitate', () => this.rumble(260, .2, .7)); G.events.on('emp:burst', () => this.rumble(220, .9, .5)); G.events.on('player:damage', e => this.rumble(140, clamp((e.amount || 10) / 26, .35, 1), .3)); G.events.on('player:land', () => this.rumble(60, .25, 0));
    // the machines are felt before they are seen: a Reaper's tread grows as it comes, and each of its moves has its own beat
    const by = (p, far) => { const q = G.player.pos, k = 1 - Math.hypot(p.x - q.x, p.z - q.z) / far; return k > 0 ? k * k * (3 - 2 * k) : 0; };
    G.events.on('enemy:step', e => { if (!e.heavy) return; const k = by(e.pos, 30); if (k > .03) this.rumble(110, .12 + .75 * k, .15 * k); });
    G.events.on('reaper:slam', e => { const k = by(e.pos, 20); if (k > 0) this.rumble(320, k, .5 * k); }); G.events.on('reaper:charge', e => { const k = by(e.enemy.pos, 60); if (k > 0) this.rumble((e.t || 1.2) * 1000, 0, .15 + .3 * k); }); G.events.on('reaper:fire', e => this.rumble(260, .5 + .5 * by(e.pos, 50), .6));
    G.events.on('hunter:land', e => { const k = by(e.pos, 9); if (k > .1) this.rumble(90, .5 * k, .2); }); G.events.on('player:slide', () => this.rumble(420, .12, .3)); G.events.on('strike:hit', p => this.rumble(p.kind === 'jab' ? 90 : 60, .5, .6)); G.events.on('strike:finish', () => this.rumble(210, 1, .8)); G.events.on('player:vault', () => { this.rumble(90, .3, .25); }); G.events.on('player:dodge', () => this.rumble(70, 0, .35)); G.events.on('sky:blast', e => setTimeout(() => this.rumble(420, .28 * (e.intensity ?? .5), .06), (e.delay || 0) * 1000)); G.events.on('player:death', () => { this.rumble(500, 1, .6); this.sprint = false; });
    G.events.on('mission:complete', () => { this.free(); if (this.on) { G.input.locked = false; setTimeout(() => this.focus(document.querySelector('#next:not([hidden])') || document.querySelector('#again')), 60); } });
  }
  pad() { let best = null; for (const p of navigator.getGamepads?.() || []) if (p?.connected && p.buttons.length > 9 && (!best || p.timestamp > best.timestamp)) best = p; return best; }
  rumble(duration, strongMagnitude, weakMagnitude) { // the pad plays one effect at a time and a new one cuts the old: things felt in the same instant (the shot, the hit, the kill) are joined, the stronger of each
    if (!this.on || !this.G.settings.rumble) return; const R = this.rum || (this.rum = { t: -1e4, d: 0, s: 0, w: 0 }), now = performance.now(); if (now - R.t < 40) { duration = Math.max(duration, R.d); strongMagnitude = Math.max(strongMagnitude, R.s); weakMagnitude = Math.max(weakMagnitude, R.w); } else R.t = now; R.d = duration; R.s = strongMagnitude; R.w = weakMagnitude; try { this.pad()?.vibrationActuator?.playEffect?.('dual-rumble', { duration, strongMagnitude, weakMagnitude, startDelay: 0 })?.catch?.(() => { }); } catch { } }
  enter(p) {
    this.on = true; this.ps = !/xbox|xinput|045e/i.test(p.id); document.body.classList.add('pad', 'haspad'); this.help();
  }
  // the name on the pad of the button that does this now
  glyph(a) { return glyph(a === 'pause' ? PAUSE : this.G.padMap[a], this.ps); }
  help() {
    const k = this.ps + JSON.stringify(this.G.padMap); if (this.shown === k) return; this.shown = k; this.paint();
    document.querySelectorAll('.padkeys').forEach(e => { e.innerHTML = HELP(a => this.glyph(a)).map(([k, t]) => `<div><dt>${k}</dt><dd>${t}</dd></div>`).join(''); });
  }
  // The controller buttons list, worked by pad, mouse or keys.
  panel() {
    const $ = s => document.querySelector(s), ui = $('#binds'); if (!ui) return; this.rows = ui.querySelector('.binds'); this.hint = ui.querySelector('.bhint');
    this.rows.innerHTML = Object.entries(LABELS).map(([a, t]) => `<button class="ghost" data-a="${a}"><span>${t}</span><b></b></button>`).join(''); for (const b of this.rows.children) b.onclick = () => this.ask(b.dataset.a);
    $('#s-binds').onclick = () => this.binds(true); $('#s-back').onclick = () => this.binds(false); $('#s-reset').onclick = () => { this.stop(); reset(this.G); this.changed(); };
    addEventListener('keydown', e => {
      if (!has('binds')) return; const all = [...ui.querySelectorAll('button')], c = document.activeElement, y = e.code === 'ArrowDown' ? 1 : e.code === 'ArrowUp' ? -1 : 0, x = e.code === 'ArrowRight' ? 1 : e.code === 'ArrowLeft' ? -1 : 0;
      if (e.code === 'Escape') this.cap ? this.done() : this.binds(false); else if (y) this.focus(all[clamp(all.indexOf(c) + y, 0, all.length - 1)]); else if (x) this.across(c, x); else return; e.preventDefault();
    });
  }
  binds(open) { if (!this.rows) return; this.stop(); document.body.classList.toggle('binds', open); this.paint(); if (has('paused')) this.focus(open ? this.rows.firstChild : document.querySelector('#s-binds')); }
  across(c, x) { if (c?.parentElement !== this.rows) return; const r = [...this.rows.children], e = r[r.indexOf(c) + x * Math.ceil(r.length / 2)]; if (e) this.focus(e); }
  ask(a) { this.stop(); this.cap = a; this.capT = setTimeout(() => this.done(), 6000); this.paint(); }
  stop() { clearTimeout(this.capT); this.cap = null; }
  done(i) { const a = this.cap; this.stop(); if (i === undefined || i === PAUSE || !remap(this.G, a, i)) return this.paint(); this.changed(); }
  changed() { this.help(); this.G.events.emit('settings', { key: 'padMap' }); }
  paint() {
    if (!this.rows) return; for (const b of this.rows.children) { const a = b.dataset.a; b.classList.toggle('cap', this.cap === a); b.lastChild.textContent = this.cap === a ? 'Press a button' : this.glyph(a); }
    this.hint.textContent = this.cap ? `${this.glyph('pause')} cancels` : '';
  }
  leave() { if (!this.on) return; this.on = false; this.free(); document.body.classList.remove('pad'); }
  free() { for (const k of this.held) this.G.input.up(k); this.held.clear(); this.sprint = false; this.hot = 0; const a = this.G.input.axis; if (a) a.x = a.y = 0; }
  // Controller play needs no mouse capture, so it never waits for a click.
  play() { const G = this.G, I = G.input; G.audio.resume?.(); if (!I.locked) { I.locked = true; I.onlock(true); } setTimeout(() => { document.body.classList.toggle('mute', I.locked && !!G.audio.ctx && G.audio.ctx.state !== 'running'); }, 700); }
  wake() { const G = this.G; if (!document.body.classList.contains('mute')) return; document.body.classList.remove('mute'); G.audio.resume?.(); }
  pause() { const I = this.G.input; this.free(); if (document.pointerLockElement) return document.exitPointerLock(); if (!I.locked) return; I.keys.clear(); I.locked = false; I.onlock(false); }
  key(k, v) { const I = this.G.input; if (v === this.held.has(k)) return; if (v) { this.held.add(k); I.down(k); } else { this.held.delete(k); I.up(k); } }
  update(dt) {
    const p = this.pad(); if (!p) return; const G = this.G, I = G.input, s = read(p), dn = s.b.map((v, i) => v > (i === 6 || i === 7 ? .3 : .5)), was = this.prev, hit = i => dn[i] && !was[i]; this.prev = dn;
    for (let i = 0; i < dn.length; i++) if (this.eat[i]) { if (dn[i]) dn[i] = false; else this.eat[i] = false; } // the button just assigned does nothing until it is let go
    if (I.locked && has('binds')) this.binds(false);
    if (this.cap) { const i = dn.findIndex((v, i) => hit(i)); if (i >= 0) { if (!this.on) this.enter(p); this.eat = dn.slice(); this.done(hit(PAUSE) ? PAUSE : i); } return; }
    const set = +G.settings.padDead, dead = set >= .02 && set <= .3 ? set : DEAD, [lx, ly, lm] = stick(s.lx, s.ly, dead), [rx, ry, rm] = stick(s.rx, s.ry, dead);
    if (!this.on) { if (!dn.some((v, i) => v && !was[i]) && lm < .5 && rm < .5) return; this.enter(p); }
    if (!I.locked) { this.wait = dn.slice(); return this.menu(dt, hit, dn, lx, ly); }
    for (let i = 0; i < dn.length; i++) if (this.wait[i]) { if (dn[i]) dn[i] = false; else this.wait[i] = false; } // a button that pressed a menu item does nothing in the game until it is let go
    if (hit(9)) return this.pause();
    I.axis ||= { x: 0, y: 0 }; I.axis.x = lx; I.axis.y = -ly;
    const M = G.padMap, down = a => dn[M[a]];
    if (hit(M.sprint)) this.sprint = !this.sprint; if (-ly < .5 || down('aim')) this.sprint = false; this.key('ShiftLeft', this.sprint);
    const use = /^(Hold|E: )/.test(G.mission.prompt || ''); this.key('Mouse0', down('fire')); this.key('Mouse2', down('aim')); this.key('KeyQ', down('dodge')); this.key('KeyG', down('grenade')); this.key('KeyE', down('reload') && use); if (!use && hit(M.reload)) this.key('KeyR', true); else if (!down('reload')) this.key('KeyR', false);
    this.key('Space', down('jump') || (!!G.story.busy && dn[0])); this.key('KeyC', down('crouch')); this.key('KeyF', down('clicker')); this.key('Swap', down('swap')); this.key('KeyV', down('strike')); // A / Cross always skips a story scene
    G.assist.pad(dt, rm > 0 || lm > 0);
    if (rm) { // fine control near the middle, and an extra push when the stick is held right over
      this.hot = rm > .94 && !down('aim') ? Math.min(1, this.hot + dt * 3) : 0; const c = rm * rm * .75 + rm * .25, k = c / rm * G.settings.stick * G.assist.slow * dt / (.0021 * G.settings.sens); I.look(rx * k * TURN * (1 + this.hot * .55), ry * k * TILT);
    } else this.hot = 0;
  }
  focus(e) { document.querySelectorAll('.pf').forEach(x => x.classList.remove('pf')); if (!e) return; e.classList.add('pf'); e.focus({ preventScroll: true }); e.scrollIntoView({ block: 'nearest' }); this.cur = e; }
  menu(dt, hit, dn, lx, ly) {
    const G = this.G, all = [...document.querySelectorAll('main button,section button,section input,section select')].filter(e => e.offsetParent !== null || e.getClientRects().length); if (!G.ready || !all.length) return;
    if (!all.includes(this.cur) || !this.cur.classList.contains('pf')) { this.focus(all.find(e => e.id === 'start') || all[0]); this.nav = .5; return; } // the press that woke the pad only shows where you are
    const c = this.cur, y = dn[13] || ly > .6 ? 1 : dn[12] || ly < -.6 ? -1 : 0, x = dn[15] || lx > .6 ? 1 : dn[14] || lx < -.6 ? -1 : 0;
    if (!x && !y) this.nav = 0; else if ((this.nav -= dt) <= 0) {
      this.nav = this.rep ? .09 : .32; this.rep = true;
      if (y) { this.focus(all[clamp(all.indexOf(c) + y, 0, all.length - 1)]); this.nav = Math.max(this.nav, .16); }
      else if (c.type === 'range') { x > 0 ? c.stepUp() : c.stepDown(); c.dispatchEvent(new Event('input')); }
      else if (c.dataset.a) this.across(c, x);
      else if (c.tagName === 'SELECT') { c.selectedIndex = clamp(c.selectedIndex + x, 0, c.options.length - 1); c.dispatchEvent(new Event('input')); this.nav = .32; }
    } if (!x && !y) this.rep = false;
    if (hit(0)) { if (c.tagName === 'BUTTON' || c.type === 'checkbox') c.click(); } else if (has('paused') && (hit(9) || hit(1))) { if (has('binds')) this.binds(false); else document.querySelector('#resume').click(); } else if (hit(9)) document.querySelector(document.body.classList.contains('ended') ? '#again' : '#start').click();
  }
}
