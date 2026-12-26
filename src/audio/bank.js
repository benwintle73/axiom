// Sound bank: fetches the sprite sheets listed in manifest.json, decodes them and cuts them into AudioBuffers.
// Decoding uses an OfflineAudioContext, so it can run on the loading screen before any user gesture.
// mp3 encoder delay differs per browser, so every mp3 sheet carries a click at a known time and cuts are made relative to it.
// `lo` is a small 24 kHz copy for phones.
const ORDER = ['feedback', 'guns', 'opening', 'story', 'voices', 'handling', 'sentinel', 'impacts', 'moves', 'ui', 'beds', 'tails', 'ir', 'scout', 'hunter', 'pulse', 'm_grief', 'machines', 'stings', 'doors', 'city', 'reaper', 'm_pulse', 'm_drive', 'm_hunt', 'm_high', 'm_reap']; // what is needed first comes first
const FOLD = new Set(['city', 'beds', 'story', 'opening', 'stings']); // phones: far things are kept in mono to halve their memory
const nap = () => new Promise(r => setTimeout(r));
export class Bank {
  constructor(base, sr, dir = '') { this.sr = sr; this.base = base; this.dir = dir; this.snd = new Map(); this.failed = []; this.ready = null; this.onsheet = null; }
  load() { return this.ready ||= this._load().catch(e => { console.warn('audio bank unavailable:', e.message); }); }
  get(name) { return this.snd.get(name); }
  async _load() {
    const Off = window.OfflineAudioContext || window.webkitOfflineAudioContext; if (!Off) throw new Error('no Web Audio');
    const list = async d => { const r = await fetch(this.base + d + 'manifest.json'); if (!r.ok) throw new Error('manifest ' + r.status); const m = await r.json(); for (const k in m.sheets) m.sheets[k].dir = d; return m; }, man = this.man = await list(this.dir), dec = new Off(1, 1, this.sr || man.sr);
    if (man.share) { const m = await list(''); for (const k of man.share) man.sheets[k] = m.sheets[k]; } for (const d in man.also || {}) { const m = await list(d); for (const k of man.also[d]) man.sheets[k] = m.sheets[k]; } for (const d of ['learn/', 'life/']) try { const m = await list(d); Object.assign(man.sheets, m.sheets); } catch { } /* what the machines say about you, and the small lives round about: heard in every chapter */ const ORD = man.order || ORDER; this.fold = man.fold ? new Set(man.fold) : FOLD; // a later chapter has a folder of its own and borrows the rest from chapter 1
    const here = Object.keys(man.sheets), names = ORD.filter(n => here.includes(n)).concat(here.filter(n => !ORD.includes(n))), url = e => this.base + e.dir + (this.sr === 24000 && e.lo || e.file);
    const files = names.map(n => fetch(url(man.sheets[n])).then(q => q.ok ? q.arrayBuffer() : Promise.reject(new Error(String(q.status)))).catch(e => e));  // download in parallel, decode in priority order
    for (let i = 0; i < names.length; i++) {
      const n = names[i], sh = man.sheets[n]; try { const ab = await files[i]; if (ab instanceof Error) throw ab; this.cut(await dec.decodeAudioData(ab), sh, man); this.onsheet?.(n); } catch (e) { this.failed.push(n); console.warn('audio sheet failed:', n, e.message); }
      await nap();
    }
    return this;
  }
  cut(src, sh, man) {
    const sr = src.sampleRate, ch = Array.from({ length: src.numberOfChannels }, (_, c) => src.getChannelData(c)); let off = 0; const fold = this.sr === 24000 && ch.length === 2 && this.fold.has(sh.file.split('.')[0]);
    if (sh.file.endsWith('.mp3')) { const a = ch[0], end = Math.min(a.length, sr * .32 | 0); let m = 0, at = 0; for (let i = 0; i < end; i++) { const v = Math.abs(a[i]); if (v > m) { m = v; at = i; } } off = at - Math.round(man.mark * sr); sh.offset = off; }
    for (const name in sh.s) this.snd.set(name, sh.s[name].map(([s, d, g]) => {
      const s0 = Math.max(0, Math.round(s * sr) + off), len = Math.min(Math.round(d * sr), ch[0].length - s0), b = new AudioBuffer({ length: len, numberOfChannels: ch.length, sampleRate: sr });
      ch.forEach((x, c) => { const y = x.slice(s0, s0 + len); if (sh.loop) { const X = Math.round(man.xf * sr); for (let i = 0; i < X; i++) { const k = i / X; y[len - X + i] = y[len - X + i] * (1 - k) + x[s0 - X + i] * k; } } b.copyToChannel(y, c); }); if (fold) { const [l, r] = ch.map((x, c) => b.getChannelData(c)), m = new AudioBuffer({ length: len, numberOfChannels: 1, sampleRate: sr }), o = m.getChannelData(0); for (let i = 0; i < len; i++) o[i] = (l[i] + r[i]) * .707; return { b: m, g }; } // loops: last 20 ms slides into the rendered pre-roll
      return { b, g };
    }));
  }
}
