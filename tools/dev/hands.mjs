// The gun and hands, close. OUT=dir node tools/shot.mjs tools/dev/hands.mjs --chapter 1 --q high --w 1600 --h 900
import fs from 'fs'; const OUT = process.env.OUT || 'shots/hands';
export default async ({ ev }) => { fs.mkdirSync(OUT, { recursive: true });
  const snap = async n => { const u = await ev(() => { __G.test.render(2); return document.querySelector('#view').toDataURL('image/jpeg', .94); }); fs.writeFileSync(`${OUT}/${n}.jpg`, Buffer.from(u.split(',')[1], 'base64')); console.log(n); }, step = s => ev(s => __G.test.step(s), s);
  await ev(() => { const G = __G; G.test.start(3); G.player.god = true; G.test.step(1); G.enemies.clear(); G.mission.queue.length = 0; G.mission.timers.length = 0; G.test.pose(4.4, 0, -106, .15, -.03); G.input.keys.clear(); }); await step(.6); await snap('idle');
  await ev(() => { __G.input.down('Mouse0'); }); await step(.5); await snap('fire'); await ev(() => __G.input.up('Mouse0')); await step(.3); await ev(() => __G.input.down('KeyR')); await step(.7); await snap('reload'); await step(3);
  await ev(() => { __G.input.keys.clear(); __G.weapons.give?.('shotgun'); __G.input.down('Digit2'); }); await step(1.5); await snap('breaker'); };
