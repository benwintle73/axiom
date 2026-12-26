// A short list of things to say, worked by stick, d-pad, wheel, mouse, keys or thumb. Nothing waits for you: no clock, and you can look about while it is up.
// ask.open([{ k, text, used }], pick => {}, { hint })   ask.close()   events: ask:open ask:move ask:pick{k} ask:close
const el = (c, p, h = '') => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; p.append(e); return e; };
export class Ask {
  constructor(G) { this.G = G; this.root = document.querySelector('.ask') || el('ask', document.body); this.root.textContent = ''; this.list = el('askl', this.root); this.hint = el('askh', this.root); this.on = false; this.i = 0; this.rep = 0; this.wait = 0; this.close(true); }
  open(items, cb, o = {}) {
    this.items = items; this.cb = cb; this.on = true; this.wait = .3; this.i = Math.max(0, items.findIndex(q => !q.used)); this.rep = 0; this.list.textContent = ''; this.G.input.modal = true;
    items.forEach((q, n) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = q.text; if (q.used) b.className = 'used'; if (q.soft) b.classList.add('soft'); b.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); if (this.wait <= 0) { this.i = n; this.mark(); this.pick(); } }); this.list.append(b); });
    this.hintKey = null; this.mark(); document.body.classList.add('asking'); this.root.classList.add('on'); this.G.events.emit('ask:open', { n: items.length });
  }
  close(quiet) { this.on = false; this.root.classList.remove('on'); document.body.classList.remove('asking'); if (this.G.input) this.G.input.modal = false; if (!quiet) this.G.events.emit('ask:close', {}); }
  mark() { [...this.list.children].forEach((b, n) => b.classList.toggle('sel', n === this.i)); }
  move(d) { let n = this.i; do n += d; while (this.items[n]?.used); if (!this.items[n]) return; this.i = n; this.mark(); this.G.events.emit('ask:move', {}); }
  pick() { const q = this.items[this.i]; if (!q || q.used) return; const f = this.cb; this.close(true); this.G.events.emit('ask:pick', { k: q.k }); f(q.k); }
  update(dt) {
    if (!this.on) return; const G = this.G, I = G.input, p = G.pad.on, D = G.pad.prev || [], key = p ? 'p' + G.pad.ps : G.mobile ? 't' : 'k'; if (key !== this.hintKey) { this.hintKey = key; this.hint.innerHTML = this.items.length < 2 && !p && G.mobile ? '' : p ? `${this.items.length > 1 ? '<b>Left stick</b> choose ' : ''}<b>${G.pad.ps ? 'Cross' : 'A'}</b> say it` : G.mobile ? 'Tap one' : `${this.items.length > 1 ? '<b>W S</b> or <b>wheel</b> choose ' : ''}<b>E</b> say it`; }
    if ((this.wait -= dt) > 0) { this.held = true; return; }
    const y = p ? (D[13] || I.axis?.y < -.55 ? 1 : D[12] || I.axis?.y > .55 ? -1 : 0) : I.has('KeyS', 'ArrowDown') ? 1 : I.has('KeyW', 'ArrowUp') ? -1 : 0, w = I.wheel; if (w) this.move(Math.sign(w)); if (!y) this.rep = 0; else if ((this.rep -= dt) <= 0) { this.move(y); this.rep = this.again ? .16 : .34; } this.again = !!y;
    const n = ['Digit1', 'Digit2', 'Digit3', 'Digit4'].findIndex(k => I.hit(k)); if (n >= 0 && this.items[n] && !this.items[n].used) { this.i = n; this.mark(); return this.pick(); }
    const go = p ? !!D[0] : I.has('KeyE', 'Enter', 'Space') || I.has('Mouse0') && !G.mobile; if (go && !this.held) return this.pick(); this.held = go;
  }
}
