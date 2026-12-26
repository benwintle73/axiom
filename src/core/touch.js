// Phone and tablet controls. Left stick moves. Right stick turns, and all the way over spins. Dragging anywhere else on the right looks directly, finger for finger; so does dragging on Fire, and dragging far from it keeps turning.
// Everything ends up in Input as the same keys the desktop uses, so the game code does not know the difference.
const svg = p => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`;
const BTN = {
  fire: ['Fire', '<circle cx="12" cy="12" r="7"/><path d="M12 2v5M12 17v5M2 12h5M17 12h5"/>'], aim: ['Aim', '<rect x="5" y="5" width="14" height="14" rx="3"/><circle cx="12" cy="12" r="1.5"/>'],
  dodge: ['Dodge', '<path d="M13 6l6 6-6 6M5 6l6 6-6 6"/>'], emp: ['Pulse grenade', '<circle cx="12" cy="14" r="6"/><path d="M12 8V4h4M12 11l-2 3h4l-2 3"/>'], hack: ['Clicker', '<rect x="8" y="9" width="8" height="12" rx="2"/><path d="M12 13v.01M8.5 6a5 5 0 0 1 7 0M6 3.5a8.500 8.500 0 0 1 12 0"/>'], reload: ['Reload', '<path d="M20 12a8 8 0 1 1-2.5-5.8M20 3v4h-4"/>'], swap: ['Switch weapon', '<path d="M4 8h14l-3-3M20 16H6l3 3"/>'], crouch: ['Crouch', '<path d="M6 7l6 6 6-6M6 13l6 6 6-6"/>'], jump: ['Jump', '<path d="M6 17l6-6 6 6M6 11l6-6 6 6"/>'], use: ['Use', '<path d="M9 11V5a1.5 1.5 0 0 1 3 0v6-1a1.5 1.5 0 0 1 3 0v2a1.5 1.5 0 0 1 3 0v3a6 6 0 0 1-6 6h-1c-3 0-4-2-6-6-1-2 1-3 2-2l2 2"/>'], pause: ['Pause', '<path d="M8 5v14M16 5v14"/>'],
};
export const isTouch = () => new URLSearchParams(location.search).has('touch') || (navigator.maxTouchPoints > 0 && matchMedia('(pointer: coarse)').matches);
export class Touch {
  constructor(G) {
    this.G = G; const I = this.I = G.input, root = this.root = document.createElement('div'); root.id = 'touch'; root.innerHTML = '<div class="stick"><i></i></div><div class="stick turn"><i></i></div>' + Object.entries(BTN).map(([k, [n, p]]) => `<button class="tb ${k}" data-k="${k}" aria-label="${n}">${svg(p)}</button>`).join(''); document.body.append(root); root.classList.toggle('unarmed', !!G.layout.unarmed); if (this.child = !!G.layout.body) { root.classList.add('child'); const b = root.querySelector('.hack'); b.setAttribute('aria-label', 'Light'); b.innerHTML = svg('<path d="M3 10h8l5-3v10l-5-3H3zM19 9l2-1M19.500 12H22M19 15l2 1M7 10v1"/>'); } // eight years old: a torch, and nothing else
    this.stick = root.firstChild; this.knob = this.stick.firstChild; this.turn = this.stick.nextSibling; this.tknob = this.turn.firstChild; this.hot = 0; this.home(); addEventListener('resize', () => this.home()); this.use = root.querySelector('.use'); this.aimB = root.querySelector('.aim'); this.pt = new Map();
    I.axis = { x: 0, y: 0 }; I.lock = async () => { I.locked = true; document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }).then(() => screen.orientation?.lock?.('landscape')).catch(() => { }); I.onlock(true); };
    const off = () => { this.reset(); if (!I.locked) return; I.locked = false; I.onlock(false); }; this.off = off;
    root.addEventListener('pointerdown', e => this.down(e)); root.addEventListener('pointermove', e => this.move(e)); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) root.addEventListener(n, e => this.up(e));
    for (const n of ['touchstart', 'touchmove', 'gesturestart']) root.addEventListener(n, e => e.preventDefault(), { passive: false });
    document.addEventListener('visibilitychange', () => document.hidden && off()); matchMedia('(orientation: portrait)').addEventListener('change', e => e.matches && off());
    G.events.on('player:death', () => this.setAim(false)); G.events.on('weapon:switch', () => this.setAim(false)); G.events.on('weapon:reload', e => e.step === 'start' && this.setAim(false)); G.events.on('mission:complete', () => { this.reset(); I.locked = false; });
  }
  // where the two sticks rest: k is the size of the whole right hand (style.css, --k)
  home() { const c = getComputedStyle(this.root), n = v => parseFloat(c.getPropertyValue(v)) || 0, k = n('--k') || 1, w = this.w = this.root.clientWidth || innerWidth, h = this.h = this.root.clientHeight || innerHeight; this.k = k; this.at = [[w - n('padding-right') - 100 * k, h - n('padding-bottom') - 92 * k], [n('padding-left') + 100 * k, h - n('padding-bottom') - 92 * k]]; for (const [e, a] of [[this.turn, this.at[0]], [this.stick, this.at[1]]]) if (!e.classList.contains('on')) { e.style.transform = `translate(${a[0]}px,${a[1]}px)`; e.firstChild.style.transform = ''; } }
  reset() { this.pt.clear(); this.I.keys.clear(); this.I.axis.x = this.I.axis.y = 0; this.setAim(false); this.stick.classList.remove('on', 'run'); this.turn.classList.remove('on', 'run'); this.hot = 0; this.home(); this.root.querySelectorAll('.dn').forEach(b => b.classList.remove('dn')); }
  setAim(v) { this.aim = v; v ? this.I.down('Mouse2') : this.I.up('Mouse2'); this.aimB.classList.toggle('lit', v); }
  down(e) {
    e.preventDefault(); try { this.root.setPointerCapture(e.pointerId); } catch { } const b = e.target.closest('.tb'), k = b?.dataset.k, p = { x: e.clientX, y: e.clientY, k, b }, I = this.I; b?.classList.add('dn');
    if (k === 'pause') return this.off(); if (k === 'aim') this.setAim(!this.aim); if (k === 'reload') I.down('KeyR'); if (k === 'swap') I.down('Swap'); if (k === 'dodge') I.down('KeyQ'); if (k === 'emp') I.down('KeyG'); if (k === 'crouch') I.down('KeyC'); if (k === 'jump') I.down('Space'); if (k === 'use') I.down('KeyE'); if (k === 'fire') I.down('Mouse0'); if (k === 'hack') I.down('KeyF');
    if (!k && e.clientX < innerWidth * .42) { for (const q of this.pt.values()) if (q.stick) return; p.stick = true; p.ox = p.x; p.oy = p.y; this.stick.style.transform = `translate(${p.x}px,${p.y}px)`; this.knob.style.transform = ''; this.stick.classList.add('on'); } else if (!k && !this.pad2() && Math.hypot(p.x - this.at[0][0], p.y - this.at[0][1]) < 78 * this.k) { p.turn = true; p.ox = p.x; p.oy = p.y; p.nx = p.ny = 0; this.turn.style.transform = `translate(${p.x}px,${p.y}px)`; this.turn.classList.add('on'); }
    else if (!k || k === 'fire' || k === 'aim' || k === 'hack') { p.look = true; p.ox = p.x; p.oy = p.y; }
    this.pt.set(e.pointerId, p);
  }
  pad2() { for (const q of this.pt.values()) if (q.turn) return q; return null; }
  move(e) {
    const p = this.pt.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; const I = this.I;
    if (p.stick) { let x = p.x - p.ox, y = p.y - p.oy, l = Math.hypot(x, y), R = 52; if (l > R * 1.5) { const o = l - R * 1.5; p.ox += x / l * o; p.oy += y / l * o; this.stick.style.transform = `translate(${p.ox}px,${p.oy}px)`; } const c = Math.min(1, l / R) / (l || 1), nx = x * c, ny = y * c; this.knob.style.transform = `translate(${nx * R}px,${ny * R}px)`; const dead = Math.hypot(nx, ny) < .16; I.axis.x = dead ? 0 : nx; I.axis.y = dead ? 0 : -ny; const run = l > R * 1.25 && -ny > .75; run ? I.down('ShiftLeft') : I.up('ShiftLeft'); this.stick.classList.toggle('run', run); }
    else if (p.turn) { let x = p.x - p.ox, y = p.y - p.oy, l = Math.hypot(x, y); const R = 52 * this.k; if (l > R * 1.35) { const o = l - R * 1.35; p.ox += x / l * o; p.oy += y / l * o; this.turn.style.transform = `translate(${p.ox}px,${p.oy}px)`; } const c = Math.min(1, l / R) / (l || 1); p.nx = x * c; p.ny = y * c; this.tknob.style.transform = `translate(${p.nx * R}px,${p.ny * R}px)`; }
    else if (p.look) { const s = 2.5 * (844 / Math.max(700, innerWidth)) * (this.G.assist.see ? .58 : 1), q = Math.min(1.6, 1 + Math.hypot(dx, dy) / 40); I.look(dx * s * q, dy * s * q * .85); }
  }
  up(e) {
    const p = this.pt.get(e.pointerId); if (!p) return; this.pt.delete(e.pointerId); p.b?.classList.remove('dn'); const I = this.I;
    if (p.stick) { I.axis.x = I.axis.y = 0; I.up('ShiftLeft'); this.stick.classList.remove('on', 'run'); } if (p.turn) { this.turn.classList.remove('on', 'run'); this.hot = 0; } if (p.stick || p.turn) this.home(); const K = { fire: 'Mouse0', reload: 'KeyR', swap: 'Swap', dodge: 'KeyQ', emp: 'KeyG', crouch: 'KeyC', jump: 'Space', use: 'KeyE', hack: 'KeyF' }[p.k]; if (K) I.up(K);
  }
  // a held stick keeps turning: same feel as the right stick of a controller
  spin(dt) {
    const G = this.G, I = this.I; if (!dt || !I.locked) return; const slow = G.assist.see ? .58 : 1, unit = (G.settings.stick ?? 1) * slow * dt / (.0021 * G.settings.sens), q = this.pad2();
    if (q) { const l = Math.hypot(q.nx, q.ny), m = Math.max(0, (l - .10) / .90), full = m > .93 && Math.abs(q.nx) > .7 && !this.aim; this.hot = full ? Math.min(1, this.hot + dt * 4) : 0; this.turn.classList.toggle('run', full); if (m) { const c = (m * m * .7 + m * .3) / l * unit; I.look(q.nx * c * 3.3 * (1 + this.hot * .9), q.ny * c * 1.9); } }
    for (const p of this.pt.values()) if (p.look && p.k === 'fire') { const x = p.x - p.ox, a = Math.min(1, Math.max(0, (Math.abs(x) - 34 * this.k) / (56 * this.k))); if (a) I.look(Math.sign(x) * a * a * 2.8 * unit, 0); }
  }
  // phones report the old size for a while after turning, so the real one is checked as we go
  update() { if (this.root.clientWidth && (this.root.clientWidth !== this.w || this.root.clientHeight !== this.h)) this.home(); this.spin(this.G.time.dt); const have = !!this.G.emp?.have; if (have !== this._e) { this._e = have; this.root.classList.toggle('noemp', !have); } const n = this.G.emp?.count ?? 0; if (n !== this._n) { this._n = n; this.root.querySelector('.emp').dataset.n = n; } const hk = this.child ? !!this.G.mission.have && this.G.mission.stage < 4 : !!this.G.hack?.have; if (hk !== this._h) { this._h = hk; this.root.classList.toggle('hashack', hk); } const can = /^(Hold|E: )/.test(this.G.mission.prompt || '') && !this.G.pad.on; if (can !== this._u) { this._u = can; this.use.classList.toggle('on', can); if (!can) this.I.up('KeyE'); } }
}
