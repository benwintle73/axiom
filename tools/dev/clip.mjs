// Repeatable gameplay clip from the player's own camera: same seed, same bot, same frames, so two versions can be compared.
// STAGE=1 WARM=4 SEC=10 FPS=15 OUT=dir node tools/shot.mjs tools/dev/clip.mjs --chapter 1 --q high --w 960 --h 540   then ffmpeg
import fs from 'fs'; import play from '../playthrough.mjs';
const E = process.env, FPS = +(E.FPS || 15), SEC = +(E.SEC || 10), OUT = E.OUT || 'shots/clip';
export default async ({ page, ev }) => {
  await ev(() => { let s = 20890917; Math.random = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; });
  // the bot's own set-up, stopped before it starts playing
  process.env.SETUP = '1'; await play({ ev, shot() { } });
  await ev(n => __G.test.start(n), +(E.STAGE || 1)); await ev(s => __bot(s, .6), +(E.WARM || 0));
  fs.mkdirSync(OUT, { recursive: true }); const n = Math.round(SEC * FPS), info = [];
  for (let i = 0; i < n; i++) {
    const r = await ev(d => { const r = __bot(d, .6); __G.test.render(1); return [r.stage, r.hp, r.pos, __G.enemies.list.filter(e => e.alive).length, document.querySelector('#view').toDataURL('image/jpeg', .93)]; }, 1 / FPS);
    fs.writeFileSync(`${OUT}/${String(i).padStart(4, '0')}.jpg`, Buffer.from(r[4].split(',')[1], 'base64')); info.push(r.slice(0, 4)); if (i % 15 === 0) console.log(i, JSON.stringify(r.slice(0, 4)));
  }
  fs.writeFileSync(`${OUT}/run.json`, JSON.stringify(info));
};
