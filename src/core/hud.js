import * as THREE from 'three';
const $ = s => document.querySelector(s), el = (c, p, h = '') => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; p.append(e); return e; };
const NAME = { sentinel: 'Sentinel', broken: 'Assistant', scout: 'Scout', hunter: 'Hunter', reaper: 'Reaper', stalker: 'Stalker', architect: 'Architect', stabilizer: 'Stabilizer' };
export class Hud {
  constructor(G) {
    this.G = G; const r = this.root = $('#hud'); this.v = new THREE.Vector3(); this.spread = 0;
    this.cross = el('cross', r, '<i></i><i></i><i></i><i></i><b></b>'); this.hit = el('hit', r, '<i></i><i></i><i></i><i></i>');
    this.dmg = el('dmgdirs', r); this.hurt = el('hurt', r);
    this.ammo = el('ammo', r, '<div class="wn"></div><div class="row"><span class="mag"></span><span class="res"></span></div><div class="pips"></div><div class="got"></div>');
    this.objv = el('obj', r, '<div class="ot"></div><div class="bar"><i></i></div>'); this.mark = el('mark', r, '<i></i><span></span>'); this.more = [0, 1].map(() => el('mark', r, '<i></i><span></span>')); this.clk = el('clk', r, '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="27"/><circle class="p" cx="32" cy="32" r="27"/></svg><span></span>'); this.pin = el('pin', r, '<b></b><div class="bar"><i></i></div>');
    this.radio = el('radio', r, '<b></b><span></span>'); this.tape = el('tape', r, '<canvas width="1040" height="88"></canvas>'); this.tc = this.tape.firstChild.getContext('2d'); this.vit = el('vit', r, '<div class="seg">' + '<i></i>'.repeat(10) + '</div>'); this.prompt = el('prompt', r, '<span></span><div class="bar"><i></i></div>'); this.feed = el('feed', r); this.fps = el('fps', r); this.log = el('log', r, '<b></b><strong></strong><span></span>'); this.emp = el('emps', r, '<i></i><i></i><i></i><i></i>'); this.slow = el('slow', r); this.fade = el('fade', r);
    const E = G.events;
    E.on('ammo:get', p => { const g = this.ammo.lastChild; g.textContent = [p.r && `+${p.r} rifle`, p.s && `+${p.s} shell${p.s > 1 ? 's' : ''}`].filter(Boolean).join('   '); g.classList.remove('on'); void g.offsetWidth; g.classList.add('on'); });
    E.on('enemy:hit', p => { this.hit.className = 'hit on' + (p.killed ? ' kill' : p.part === 'head' || p.enemy?.lastHit?.zone === 'core' ? ' head' : ''); this.hitT = p.killed ? .34 : .16; this.hit.style.animation = 'none'; void this.hit.offsetWidth; this.hit.style.animation = ''; if (p.killed) { const d = el('kill', this.feed, (NAME[p.enemy?.role0 || p.enemy?.kind] || 'Machine') + (p.part === 'head' ? ' down, head shot' : ' down')); while (this.feed.children.length > 3) this.feed.firstChild.remove(); setTimeout(() => d.remove(), 1900); } });
    E.on('player:damage', p => { if (!p.from) return; const d = el('dir', this.dmg); d.f = p.from; d.t = 1.3; (this.dirs ||= []).push(d); });
    let goal = ''; const say = () => { this.objv.firstChild.textContent = goal.replace('hold F', G.pad.on ? 'hold ' + G.pad.glyph('clicker') : G.mobile ? 'hold the clicker button' : 'hold F').replace('F: flashlight', G.pad.on ? G.pad.glyph('clicker') + ': flashlight' : G.mobile ? 'Light button:' : 'F: flashlight'); }; E.on('settings', p => { if (p.key === 'padMap') say(); });
    E.on('mission:objective', p => { goal = p.text; say(); this.objv.classList.remove('new'); void this.objv.offsetWidth; this.objv.classList.add('new'); });
    E.on('mission:radio', p => { this.radio.firstChild.textContent = p.who; this.radio.lastChild.textContent = p.text; this.radio.classList.add('on'); this.radioT = p.dur; });
    // AXIOM tells you what it has learned; the line under it is Kade's answer
    const log = (h, n, c, off) => { const [a, b, s] = this.log.children; a.textContent = h; b.textContent = n; s.textContent = c; this.log.className = 'log' + (off ? ' off' : ''); void this.log.offsetWidth; this.log.classList.add('on'); this.logT = 6; };
    E.on('axiom:adapt', a => log((a.level > 1 ? 'PATTERN CONFIRMED' : 'PATTERN LOGGED') + (a.saw ? ': ' + a.percent + a.saw : ''), a.name, a.counter)); E.on('axiom:forget', a => a.level || log('PATTERN LOST', a.name, 'It has stopped expecting that from you', true));
    E.on('hesitate', p => { this.slow.classList.remove('on'); void this.slow.offsetWidth; this.slow.classList.add('on'); });
    E.on('player:death', () => { this.fadeTo = 1; this.fadeK = .8; }); E.on('mission:respawn', () => { this.fadeTo = 0; this.fadeK = 1.6; this.dirs?.forEach(d => d.remove()); this.dirs = []; });
    E.on('enemy:fire', p => { if (p.enemy) p.enemy.pingT = G.time.t; });
    if (G.hide?.on) this.eye = el('eye', r, '<svg viewBox="0 0 64 40"><path class="o" d="M4 20Q32-8 60 20Q32 48 4 20Z"/><circle cx="32" cy="20" r="8"/><path class="x" d="M10 36L54 4"/></svg><b></b><div class="bar"><i></i></div>');
    if (G.craft?.on) this.base(G);
    this.fadeV = 1; this.fadeTo = 0; this.fadeK = .7;
  }
  blink(t = .15) { const g = el('blinkk', this.root); g.style.cssText = `position:absolute;inset:0;background:#000;opacity:0;transition:opacity ${t}s`; requestAnimationFrame(() => { g.style.opacity = .92; setTimeout(() => { g.style.opacity = 0; setTimeout(() => g.remove(), t * 1000 + 60); }, t * 1000); }); }
  update(dt) {
    const G = this.G, P = G.player, W = G.weapons.hud?.() || {}, M = G.mission; const S = (e, k, v) => { if (e['_' + k] !== v) { e['_' + k] = v; e.style[k] = v; } }, X = (e, v) => { if (e._t !== v) { e._t = v; e.textContent = v; } };
    // crosshair: gap is the real cone in pixels
    const px = Math.tan(W.spread || 0.01) / Math.tan(THREE.MathUtils.degToRad(G.camera.fov / 2)) * innerHeight / 2; this.spread += (px - this.spread) * Math.min(1, dt * 22);
    this.cross.style.setProperty('--g', this.spread.toFixed(1) + 'px'); S(this.cross, 'opacity', (P.alive ? Math.max(0, 1 - P.ads * 1.8) * (P.sprinting || W.reloading ? .25 : .9) : 0).toFixed(2));
    if (this.hitT > 0 && (this.hitT -= dt) <= 0) this.hit.className = 'hit';
    const [wn, row, pips] = this.ammo.children; X(wn, W.name || ''); X(row.children[0], String(W.mag ?? '')); X(row.children[1], String(W.reserve ?? '')); row.classList.toggle('low', W.mag <= (W.magSize || 30) * .25);
    if (pips._n !== W.magSize + '/' + W.mag) { pips._n = W.magSize + '/' + W.mag; pips.innerHTML = Array.from({ length: W.magSize || 0 }, (_, i) => `<i class="${i < W.mag ? 'f' : ''}"></i>`).join(''); }
    const h = P.health / (P.maxHealth || 100); S(this.hurt, 'opacity', Math.min(1, Math.max(0, (1 - h) * 1.25 + (h < .4 ? Math.sin(G.time.t * 7) * .07 : 0))).toFixed(2));
    if (this.squeeze || this.sqz) { if (!this.sqz) { this.sqz = el('sqz', this.root); this.sqz.style.cssText = 'position:absolute;inset:0;pointer-events:none'; } const q = this.squeeze || 0; S(this.sqz, 'background', q < .01 ? 'none' : `radial-gradient(ellipse at 50% 48%, rgba(4,0,2,${(q * .35).toFixed(3)}) ${(58 - q * 46).toFixed(1)}%, rgba(4,0,2,${Math.min(1, q * 1.5).toFixed(3)}) ${(104 - q * 48).toFixed(1)}%)`); }
    const segs = this.vit.firstChild.children; for (let i = 0; i < 10; i++) { const f = h * 10 - i, c = f <= 0 ? '' : h < .35 ? 'f lo' : 'f'; if (segs[i]._c !== c) segs[i]._c = segs[i].className = c; } S(this.vit, 'opacity', h < .999 ? '1' : '.45');
    this.drawTape();
    if (this.dirs) for (let i = this.dirs.length - 1; i >= 0; i--) { const d = this.dirs[i]; d.t -= dt; if (d.t <= 0) { d.remove(); this.dirs.splice(i, 1); continue; } const a = Math.atan2(d.f.x - P.pos.x, -(d.f.z - P.pos.z)) + P.yaw; d.style.transform = `rotate(${a}rad)`; d.style.opacity = Math.min(1, d.t); }
    if (this.radioT > 0 && (this.radioT -= dt) <= 0) this.radio.classList.remove('on');
    if (this.logT > 0 && (this.logT -= dt) <= 0) this.log.classList.remove('on'); const em = G.emp; S(this.emp, 'opacity', em?.have ? '1' : '0'); if (em && this.emp._n !== em.count) { this.emp._n = em.count; [...this.emp.children].forEach((e, i) => e.className = i < em.count ? 'f' : ''); } S(this.ammo, 'visibility', G.weapons.armed === false ? 'hidden' : 'visible'); if (G.weapons.armed === false) S(this.cross, 'opacity', '0');
    if (this.eye) this.eyeTick(S, X, P); if (this.ways) this.baseTick(S, X, M); this.extra(S, X, M, P); const pr = M?.prompt; this.prompt.classList.toggle('on', !!pr); if (pr) X(this.prompt.firstChild, G.pad.on ? pr.replace('Hold E', 'Hold ' + G.pad.glyph('reload')).replace('E: ', G.pad.glyph('reload') + ': ') : G.mobile ? pr.replace('Hold E', 'Hold the hand button').replace('E: ', 'Hand button: ') : pr); this.prompt.lastChild.firstChild.style.width = Math.min(100, (M?.useT || 0) / (M?.needT || 1.4) * 100) + '%';
    const hb = this.objv.lastChild; hb.classList.toggle('on', M?.holding); if (M?.holding) hb.firstChild.style.width = M.hold * 100 + '%';
    if ((M?.target?.r !== undefined || M?.marks?.length) && P.alive) { const T = M.target || M.marks[0], p = T.p, v = this.v.set(p[0], p[3] ?? 1.9, p[2]).project(G.camera), on = v.z < 1, x = on ? v.x : -v.x, y = on ? v.y : -1; const lim = T.label ? .82 : .88, cx = Math.max(-lim, Math.min(lim, x)), cy = Math.max(-.78, Math.min(.78, y)); const d = Math.hypot(p[0] - P.pos.x, p[2] - P.pos.z); S(this.mark, 'opacity', String((d < 2.5 || T.label && (!on || Math.abs(x) > 1) ? 0 : 1) * (1 - P.ads * .75))); const q = this.clear((cx + 1) / 2 * innerWidth, (1 - cy) / 2 * innerHeight); this.mark.style.transform = `translate(${q[0].toFixed(1)}px,${q[1].toFixed(1)}px)`; X(this.mark.lastChild, (T.label ? T.label + '  ' : '') + Math.round(d) + ' m'); } else S(this.mark, 'opacity', '0');
    this.fadeV += Math.sign(this.fadeTo - this.fadeV) * Math.min(Math.abs(this.fadeTo - this.fadeV), dt * this.fadeK); S(this.fade, 'opacity', this.fadeV.toFixed(3));
    if (G.settings.showFps) { this._f = (this._f || 0) + 1; this._ft = (this._ft || 0) + G.time.raw; if (this._ft > .5) { X(this.fps, `${Math.round(this._f / this._ft)} fps  ${G.lighting.stats?.() || ''}`); this._f = this._ft = 0; } } else X(this.fps, '');
  }
  // more than one place to go; the clicker's lock; somebody who needs you now
  extra(S, X, M, P) {
    const G = this.G, row = []; this.more.forEach((e, i) => { const m = !M?.target && M?.marks?.[i + 1]; if (!m || !P.alive) return S(e, 'opacity', '0'); const p = m.p, v = this.v.set(p[0], p[3] ?? 1.9, p[2]).project(G.camera), on = v.z < 1, x = on ? v.x : -v.x, y = on ? v.y : -1, cx = Math.max(-.82, Math.min(.82, x)), cy = Math.max(-.72, Math.min(.72, y)), d = Math.hypot(p[0] - P.pos.x, p[2] - P.pos.z); S(e, 'opacity', String((d < 2.5 || !on || Math.abs(x) > 1 ? 0 : 1) * (1 - P.ads * .75))); const sx = (cx + 1) / 2 * innerWidth, sy = (1 - cy) / 2 * innerHeight; row.push([sx, sy, e]); e.style.transform = `translate(${((cx + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - cy) / 2 * innerHeight).toFixed(1)}px)`; X(e.lastChild, m.label + '  ' + Math.round(d) + ' m'); });
    // far away the places stand close together: a name that would print over another drops a line
    if (row.length) { const m = /translate\(([-\d.]+)px, ?([-\d.]+)px/.exec(this.mark.style.transform); if (m) row.push([+m[1], +m[2], this.mark]); row.sort((a, b) => a[0] - b[0]); const put = []; for (const [x, y, e] of row) { const w = e.lastChild.textContent.length * (G.mobile ? 5 : 4) + 6; let k = 0; if (e.style.opacity !== '0') { while (k < 4 && put.some(q => q[3] === k && Math.abs(q[0] - x) < q[2] + w && Math.abs(q[1] - y) < 18)) k++; put.push([x, y, w, k]); } S(e.lastChild, 'top', 10 + k * 19 + 'px'); } } else S(this.mark.lastChild, 'top', '10px');
    const H = G.hack; if (!H) return; const c = this.clk, t = H.target, busy = H.have && P.alive && H.on; S(c, 'opacity', busy ? '1' : '0'); if (busy) { let x = 0, y = 0; if (t) { const v = this.v.set(t.pos.x, t.pos.y + (t.aimY || 1.2), t.pos.z).project(G.camera); x = v.x; y = v.y; } c.style.transform = `translate(${((x + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - y) / 2 * innerHeight).toFixed(1)}px)`; c.classList.toggle('lock', !!t); c.style.setProperty('--k', (t ? H.lock : H.charge).toFixed(3)); X(c.lastChild, t ? '' : H.charge < 1 ? 'Recharging' : 'No machine in reach'); }
    if (this.hackB === undefined) this.hackB = el('hackb', this.root, '<b>F</b><i></i>'); S(this.hackB, 'opacity', H.have ? '1' : '0'); this.hackB.classList.toggle('full', H.charge >= 1); S(this.hackB.lastChild, 'transform', `scaleX(${H.charge.toFixed(2)})`); if (G.touch) { const b = G.touch.root.querySelector('.hack'), k = H.charge.toFixed(2); if (b._k !== k) { b._k = k; b.style.setProperty('--k', k); b.classList.toggle('full', H.charge >= 1); } }
    const q = G.people; this.pin.classList.toggle('on', !!(q?.pinT > 0)); if (q?.pinT > 0) { X(this.pin.firstChild, q.pinned.name + ' is pinned'); S(this.pin.lastChild.firstChild, 'width', (100 - q.pinT * 100).toFixed(0) + '%'); }
  }
  // chapter 4: am I seen, and is the Titan listening
  eyeTick(S, X, P) {
    const H = this.G.hide, t = this.G.titan, low = P.alive && !P.frozen && !this.G.mission.done, near = low && t && !t.deaf && (t.mode === 'walk' || t.mode === 'listen' || t.mode === 'strike') && t.near() < 34, ear = near && t.mode !== 'walk', C = near ? t.mode === 'strike' ? 'on ti hot' : ear ? 'on ti' : 'on ti go' : !low ? '' : H.hidden ? 'on hid' : H.seen > .92 ? 'on hot' : H.seen > .06 ? 'on see' : P.crouch > .8 && H.deep > .2 ? 'on' : '';
    if (this.eye._c !== C) this.eye.className = 'eye ' + (this.eye._c = C); X(this.eye.children[1], near ? t.mode === 'strike' ? 'Move!' : ear ? 'It is listening. Stand still' : 'It is walking. Move' : H.hidden ? H.name || 'Hidden' : H.warn && H.seen > .3 ? H.warn : H.seen > .92 ? 'Seen' : ''); S(this.eye.lastChild.firstChild, 'transform', `scaleX(${(near ? t.heard : Math.min(1, H.seen)).toFixed(2)})`);
  }
  // chapter 3: scrap, the card for whatever you stand in front of, and how the three ways in are holding
  base(G) {
    const r = this.root, E = G.events; this.scrap = el('scrap', r, '<i></i><b>0</b><span></span>'); this.card = el('card3', r, '<small></small><strong></strong><p></p><div class="bar"><i></i></div><em></em><div class="dots"></div>'); this.ways = el('ways', r, Object.entries(G.layout.ways).map(([k, w]) => `<div data-w="${k}"><b>${w.name}</b><i></i></div>`).join(''));
    E.on('scrap:get', p => { const s = this.scrap.lastChild; s.textContent = '+' + p.n; s.classList.remove('on'); void s.offsetWidth; s.classList.add('on'); }); E.on('craft:poor', () => { this.scrap.classList.remove('no'); void this.scrap.offsetWidth; this.scrap.classList.add('no'); });
  }
  baseTick(S, X, M) {
    const G = this.G, B = G.posts, c = B.card, [at, ti, tx, bar, co, dots] = this.card.children; X(this.scrap.children[1], String(G.craft.scrap)); this.card.classList.toggle('on', !!c && G.player.alive); if (c) { X(at, c.at); X(ti, c.title); X(tx, c.text); S(bar, 'display', c.hp !== undefined ? 'block' : 'none'); if (c.hp !== undefined) S(bar.firstChild, 'width', (c.hp * 100).toFixed(0) + '%'); X(co, c.cost ? c.cost + ' scrap' : c.cost === 0 ? 'Free' : ''); co.classList.toggle('no', c.ok === false); const how = G.pad.on ? G.pad.glyph('swap') : G.mobile ? 'Swap button' : 'Wheel', d = c.n > 1 ? c.i + '/' + c.n : ''; if (dots._t !== d + how) { dots._t = d + how; dots.innerHTML = c.n > 1 ? Array.from({ length: c.n }, (_, i) => `<i class="${i === c.i ? 'f' : ''}"></i>`).join('') + `<span>${how} to change</span>` : ''; } }
    const on = B.open || B.fight; this.ways.classList.toggle('on', on); if (on) for (const e of this.ways.children) { const w = e.dataset.w, P = G.layout.ways[w].p; let hit = false, s = 0, m = 0; for (const p of B.list) if (p.way === w) { m++; if (p.what && !p.downT) s += p.hp / p.max; if (p.hitT > G.time.t - 1 || p.downT) hit = true; } S(e.lastChild, 'transform', `scaleX(${(s / m).toFixed(2)})`); let n = 0; for (const q of G.enemies.list) if (q.alive && !q.turned && Math.hypot(q.pos.x - P[0], q.pos.z - P[2]) < 20) n++; e.classList.toggle('hit', hit); e.classList.toggle('foe', n > 0 && B.fight); }
  }
  // a way marker held at the edge of the screen keeps off the objective text, and on a phone off the thumbs
  clear(x, y) {
    const now = this.G.time.t; if (!this.ob || now - this.obT > .4 || now < this.obT) { this.ob = this.objv.getBoundingClientRect(); this.rb = this.radio.classList.contains('on') ? this.radio.getBoundingClientRect() : null; this.obT = now; }
    const o = this.ob; if (o.width && x < o.right + 40 && y < o.bottom + 16) y = o.bottom + 16;
    const r = this.rb; if (r?.width && x < r.right + 30 && y < r.bottom + 16 && y > r.top - 40) y = r.bottom + 16;
    if (this.G.mobile && y > innerHeight * .42) x = Math.max(innerWidth * .27, Math.min(innerWidth * .6, x)); return [x, y];
  }
  // Heading tape: compass ticks, objective chevron, and pips for contractors who fired in the last 3 s.
  drawTape() {
    const c = this.tc, G = this.G, P = G.player, W = 1040, half = .95, H = -G.camera.rotation.y; c.clearRect(0, 0, W, 88); c.textAlign = 'center';
    const X = a => { let d = a - H; d = Math.atan2(Math.sin(d), Math.cos(d)); return Math.abs(d) < half ? [W / 2 + d / half * W / 2, 1 - (Math.abs(d) / half) ** 3] : null; };
    for (let i = 0; i < 72; i++) { const x = X(i * Math.PI / 36); if (!x) continue; const big = i % 9 === 0; c.globalAlpha = x[1] * (big ? .95 : .4); c.fillStyle = '#bdf3ff'; if (big) { c.font = '600 26px "Barlow Condensed",sans-serif'; c.fillText(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][i / 9], x[0], 30); } else c.fillRect(x[0] - 1, i % 3 ? 20 : 14, 2, i % 3 ? 8 : 14); }
    const b = (px, pz) => X(Math.atan2(px - P.pos.x, -(pz - P.pos.z)));
    for (const t of G.mission.target ? [G.mission.target] : G.mission.marks || []) { const x = b(t.p[0], t.p[2]); if (x) { c.globalAlpha = x[1]; c.fillStyle = '#ffab4d'; c.beginPath(); c.moveTo(x[0], 42); c.lineTo(x[0] + 10, 60); c.lineTo(x[0] - 10, 60); c.fill(); } }
    for (const e of G.enemies.list) { const a = 1 - (G.time.t - (e.pingT ?? -9)) / 3; if (!e.alive || a <= 0 && !e.turned) continue; const x = b(e.pos.x, e.pos.z); if (x) { c.globalAlpha = x[1] * (e.turned ? 1 : a); c.fillStyle = e.turned ? '#ffc24d' : '#ff4b33'; c.fillRect(x[0] - 4, 44, 8, 14); } }
    c.globalAlpha = 1;
  }
}
