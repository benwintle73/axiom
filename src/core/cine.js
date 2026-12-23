// The opening picture: the city at peace across the river, then 03:17. Three renders from tools/blender/story_city.py are added together
// (moonlit base + warm windows, or the same windows in red), so the lights can die street by street and come back all at once.
const W = 1600, H = 900, ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, NAMES = ['base', 'warm', 'red'];
export class Cine {
  constructor(host) { this.c = document.createElement('canvas'); this.c.width = 1280; this.c.height = 720; this.c.className = 'cityshot'; host.append(this.c); this.x = this.c.getContext('2d'); this.shot = null; this.t = this.st = 0; this.img = null; }
  load() { return this.img ??= NAMES.map(n => { const i = new Image(); i.decoding = 'async'; i.src = new URL(`../../assets/textures/story_${n}.jpg`, import.meta.url).href; return i; }); }
  show(n) { this.shot = ['city', 'red', 'zero'].includes(n) ? n : null; this.c.classList.toggle('on', !!this.shot); if (this.shot) this.load(); this.st = 0; if (n === 'city') this.t = 0; }
  update(dt) {
    if (!this.shot) return; this.t += dt; this.st += dt; const { x, t, st: s, img } = this, calm = this.shot === 'city', ok = i => i.complete && i.naturalWidth;
    x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.fillStyle = '#000'; x.fillRect(0, 0, 1280, 720); if (!ok(img[0])) return;
    const z = .8 * (1.02 + t * .0042); x.setTransform(z, 0, 0, z, Math.max(1280 - W * z, 640 - W * z * (.5 + Math.min(.10, t * .0032))), 720 - H * z); // one slow push towards the two at the railing
    x.drawImage(img[0], 0, 0, W, H); x.globalCompositeOperation = 'lighter';
    const part = (i, a, b, al) => { if (b - a < 1 || !ok(img[i])) return; const k = img[i].naturalWidth / W; x.globalAlpha = al; x.drawImage(img[i], a * k, 0, (b - a) * k, img[i].naturalHeight, a, 0, b - a, H); };
    if (calm) part(1, 0, W, .96 + .04 * Math.sin(t * 1.3)); // asleep
    else if (this.shot === 'red' && s < 5.2) { // the dark runs outward from the middle, district after district, in two seconds
      if (s < 2.3 && ok(img[1])) { const o = this.o ??= Object.assign(document.createElement('canvas'), { width: W, height: H }), y = o.getContext('2d'), n = 24, g = y.createLinearGradient(0, 0, W, 0); for (let k = 0; k <= n; k++) { const off = .1 + Math.abs(k / n - .5) * 3.2 + ((k * 7) % 5) * .07; g.addColorStop(k / n, `rgba(0,0,0,${1 - ss((s - off) / .22)})`); } y.globalCompositeOperation = 'copy'; y.drawImage(img[1], 0, 0, W, H); y.globalCompositeOperation = 'destination-in'; y.fillStyle = g; y.fillRect(0, 0, W, H); x.drawImage(o, 0, 0); }
    } else part(2, 0, W, .86 + .14 * Math.sin(t * 2.4)); // every window at once
    x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
    const g = x.createLinearGradient(0, 560, 0, 720); g.addColorStop(0, '#0000'); g.addColorStop(1, '#000b'); x.fillStyle = g; x.fillRect(0, 560, 1280, 160);
    const dim = this.shot === 'zero' ? .5 * ss(s / .8) : calm ? 1 - ss(t / 1.8) : 0; if (dim) { x.fillStyle = `rgba(0,0,0,${dim})`; x.fillRect(0, 0, 1280, 720); }
  }
}
