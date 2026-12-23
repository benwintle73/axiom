// how the attack goes: MODE=posts (nobody plays), alone (the bot, no posts), both (the bot, all pads built), few (the bot, the four that are there without a card), SKILL as in the playthrough
// MODE=posts node tools/shot.mjs tools/dev/enemies/balance.mjs --q low --w 320 --h 180 --chapter 3
import play from '../../playthrough.mjs';
export default async a => {
  const { ev } = a, mode = process.env.MODE || 'both'; process.env.FROM = '4';
  await ev(mode => { const G = __G, B = G.posts, N = window.__bal = [], b = B.build.bind(B); let lost = 0, dead = 0, low = 100; if (mode === 'alone') B.build = () => {};
    const H = window.__hits = {}; G.events.on('post:hit', d => { const k = (d.enemy?.pool || '?') + '>' + (d.pad.what || 'gone'); H[k] = (H[k] || 0) + d.n; }); const line = k => N.push(k + '@' + G.mission.time.toFixed(0) + ' home ' + B.home.toFixed(0) + ' pads ' + B.list.filter(p => p.what && p.hp > 0 && !p.downT).length + ' alive ' + G.enemies.list.filter(e => e.alive).length);
    G.events.on('defence:start', () => { if (mode === 'both' || mode === 'posts') { const c = [...B.crew]; for (const p of B.list) if (!p.what) { const n = p.kind === 'bar' ? 'bar' : p.id.endsWith('1') || p === B.by.w1 ? 'turret' : c.find(i => !B.list.some(q => q.who === i)) || 'turret'; b(p, n, true); } } });
    for (const k of ['defence:wave', 'defence:count', 'mission:lost', 'defence:hall', 'player:death', 'player:died', 'post:down', 'post:break']) G.events.on(k, () => line(k)); }, mode);
  if (mode !== 'posts') await play(a); else { await ev(() => { __G.test.start(4); __G.player.god = true; }); for (let i = 0; i < 30; i++) { const d = await ev(() => { const G = __G; for (let k = 0; k < 10; k++) { const M = G.mission; if (M.cutId && M.waveT > 14) { G.power.set(M.cutId, true); M.cutId = null; } G.test.pose(0, 0, -8, 0, 0); G.test.step(1); } return __bal.some(s => /count|lost/.test(s)); }); if (d) break; } }
  console.log('LOST ' + (await ev(() => __bal.filter(s => /lost/.test(s)).length)) + ' DIED ' + (await ev(() => __bal.filter(s => /player:death/.test(s)).length)) + ' BALANCE ' + mode + '\n' + (await ev(() => __bal.join('\n') + '\nhits ' + JSON.stringify(__hits))));
};
