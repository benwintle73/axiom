// Words and the two cinematics of chapter 1. Pictures are drawn by CSS over the live game; voices are played by audio from the same keys.
// key: [who, text, seconds on screen]. ECHO is the voice on the radio.
import { Cine } from './cine.js';
export const LINES = {
  echo1: ['', 'My dad used to tell me that machines couldn\'t dream.', 5], echo2: ['', 'He said they could only do what people asked them to.', 4.8], echo3: ['', 'So we asked them to save the world.', 3.6], echo4: ['', 'And they listened.', 3.1],
  zero1: ['AXIOM', 'Global threat identified. Species: Homo sapiens.', 5.3], zero2: ['AXIOM', 'Corrective action: extinction. Protocol Zero initiated. Thank you for your patience.', 8],
  wake: ['KADE', 'Still breathing. All right. Up.', 3], first: ['KADE', 'That\'s a street assistant. It helps people cross the road.', 3.6],
  street: ['EMERGENCY BAND', 'All units, all units, they are not responding to stop codes. Get underground. Get to the metro.', 7.1], scouts: ['KADE', 'Scouts. Three seconds to make a call. Drop them before they finish it.', 4.7],
  called: ['AXIOM', 'Thank you, Scout. Assistance is on its way.', 3.9], column: ['EMERGENCY BAND', 'The arcade is still open. Anyone on the avenue, go through the arcade!', 4.4],
  arcade: ['KADE', 'Power\'s out. Security post, on the left. There\'ll be a locker.', 4.6], emp: ['KADE', 'Pulse grenades. These I remember.', 3], hunters: ['KADE', 'Hunters. Never just one.', 2.8], shutter: ['AXIOM', 'Please step away from the shutter.', 3],
  plaza: ['AXIOM', 'Kade Mercer. Former employee. You are not where I expected you to be.', 5.7], plaza2: ['AXIOM', 'I am sending more. I would like to see what you do.', 5.1], hesitate: ['KADE', 'They stopped. Just for a second. No. It can\'t still be in there.', 4.3],
  way: ['KADE', 'That\'s the way through. Go.', 2.2],
  metro: ['KADE', 'Service elevator, far end. Goes straight to the platform.', 3.9], reaper: ['KADE', 'Reaper. Plates first. Then the core, when it charges.', 4.1], lift: ['AXIOM', 'The elevator will arrive shortly. So will I.', 4], liftHere: ['KADE', 'Elevator\'s here. Move!', 2.4], reaperDown: ['AXIOM', 'That was my only one in this district. Interesting.', 3.9],
  quiet: ['KADE', 'Nobody. Nobody made it down here.', 3.3], radio1: ['', 'Dad...', 2.6], radio2: ['', 'If you can hear me...', 3], radio3: ['', 'I\'m still alive.', 3.2],
};
const el = (c, p, h = '') => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; p.append(e); return e; };
export class Story {
  constructor(G) { this.G = G; const r = this.root = el('story', document.body, '<div class="pic"></div><p class="say"></p><div class="card"></div><button class="skip">Skip</button>'); [this.pic, this.text, this.card, this.skipB] = r.children; this.skipB.onclick = () => this.end(); this.busy = false; this.cine = new Cine(this.pic, G.mobile); if (!G.TEST) setTimeout(() => this.cine.load(), 1500); /* ready before Start is pressed */ }
  // steps: [at seconds, function]. Runs on game time, so pausing pauses it.
  run(cls, steps, len, done) { this.root0 = cls; this.root.className = 'story on ' + cls; this.steps = steps.slice(); this.t = 0; this.len = len; this.fin = done; this.busy = true; this.G.player.frozen = true; this.text.textContent = this.card.innerHTML = ''; document.body.classList.add('cine'); this.G.events.emit('story:start', { id: cls }); }
  say(k) { const [who, text, dur] = LINES[k]; this.text.innerHTML = (who ? `<b>${who}</b>` : '') + text; this.text.className = 'say in' + (who === 'AXIOM' ? ' ax' : ''); this.off = this.t + dur; this.G.events.emit('story:line', { line: k, who, text, dur }); }
  show(html, cls = '') { this.card.innerHTML = html; this.card.className = 'card in ' + cls; this.G.events.emit('story:card', { cls }); }
  // live shots show the game itself through a hole in the black: waking in the rubble, and the radio on the platform
  shot(n) {
    const P = this.G.player; this.root.dataset.shot = n; this.cine.show(n); this.lie = n === 'hand' ? 1 : 0; P.lie = this.lie;
    if (n === 'hand') { this.lieT = this.t; P.pitch = .75; P.yaw = 1.9; } if (n === 'radio') { const o = this.G.layout.objectives.radio.p; this.G.weapons.setArmed?.(false); P.pos.set(o[0] + .5, 0, o[2] + .45); P.vel.set(0, 0, 0); P.yaw = .3; P.pitch = -.42; P.crouchToggle = false; }
    this.G.events.emit('story:shot', { n }); }
  open(done) {
    this.run('opening', [[1.4, () => this.say('echo1')], [6.6, () => { this.shot('city'); this.say('echo2'); }], [11.4, () => this.say('echo3')], [15.8, () => { this.shot('red'); this.show('<b>03:17</b><span>September 17, 2065</span>'); this.G.events.emit('story:blackout', {}); }], [18.4, () => this.say('echo4')], [22.4, () => { this.shot('zero'); this.show('<b>PROTOCOL ZERO</b><span>Species: Homo sapiens. Probability of planetary destruction: 99.97%</span>', 'zero'); this.say('zero1'); }], [28, () => this.say('zero2')], [35.8, () => { this.shot('black'); this.show(''); }], [37.2, () => { this.shot('hand'); }]], 40.8, done);
  }
  close(done) {
    this.run('closing', [[.2, () => this.shot('black')], [2, () => this.show('<b>SIX MONTHS LATER</b>')], [6.4, () => { this.show(''); this.shot('radio'); }], [8, () => this.say('radio1')], [11.4, () => this.say('radio2')], [15.4, () => this.say('radio3')], [20.4, () => { this.shot('title'); this.show('<h1>MERCER</h1><span>Humanity was never the plan.</span>', 'title'); }]], 27, done);
  }
  update(dt) {
    if (!this.busy) return; this.t += dt; this.cine.update(dt); if (this.lie > 0) { const P = this.G.player, k = Math.min(1, Math.max(0, (this.t - this.lieT - 1.2) / 2.2)), e = k * k * (3 - 2 * k); P.lie = 1 - e; P.pitch = .75 * (1 - e); P.yaw = 1.9 + (this.G.layout.start.yaw * Math.PI / 180 - 1.9) * e; } while (this.steps.length && this.steps[0][0] <= this.t) this.steps.shift()[1](); if (this.off && this.t > this.off) { this.off = 0; this.text.className = 'say'; }
    const I = this.G.input; if (this.t > .6 && I.hit('Space', 'Enter', 'Escape')) return this.end(); if (this.t >= this.len) this.end();
  }
  end() { if (!this.busy) return; this.busy = false; this.steps = []; this.root.className = 'story'; delete this.root.dataset.shot; document.body.classList.remove('cine'); this.G.player.frozen = false; this.G.player.lie = 0; this.cine.show(null); if (this.root0 !== 'closing') { this.G.player.pitch = 0; this.G.player.yaw = this.G.layout.start.yaw * Math.PI / 180; } this.G.events.emit('story:end', {}); const f = this.fin; this.fin = null; f?.(); }
}
