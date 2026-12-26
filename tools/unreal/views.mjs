// The places of look/views<chapter>.json, in the browser: one picture of each (shots/), and in <folder>/pack/views.json what the Unreal side needs to stand in the same moment: the eye, the numbers, the lamps, and where everything that moves was.
//   CHAPTER=0 node tools/shot.mjs tools/unreal/views.mjs --chapter 0 --q high --w 1920 --h 1080        ONLY=bed,hall for some
import fs from 'fs'; import { CH, D } from './where.mjs';
const V = JSON.parse(fs.readFileSync(new URL(`./look/views${CH}.json`, import.meta.url))), F = D + 'pack/views.json', only = process.env.ONLY?.split(','), out = fs.existsSync(F) ? JSON.parse(fs.readFileSync(F)) : {};
export default async ({ ev, shot }) => {
  for (const [n, st, e, y, p] of V) {
    if (only && !only.includes(n)) continue;
    out[n] = await ev(async ([st, e, y, p, CH]) => {
      const G = __G, T = G.test, r = Math.PI / 180, at = () => T.pose(e[0], e[1] - 1.15, e[2], y * r, p * r); T.start(st); G.player.god = true; T.step(st ? 1.2 : 2.5); at(); T.step(.6); at(); T.step(1 / 60);
      const { catalog } = await import(new URL('src/unreal/catalog.js', document.baseURI)), C = window.__cat ||= catalog(G), up = o => { for (let q = o; q && !q.name?.startsWith?.('zone_') && q !== G.level.group; q = q.parent) if (!q.visible) return false; return true; };
      for (const c of document.body.children) if (!c.querySelector('canvas') && c.tagName !== 'CANVAS') c.style.visibility = 'hidden'; document.querySelectorAll('#hud, .hud, #ui').forEach(c => { c.style.visibility = 'hidden'; });
      T.render(4); G.scene.updateMatrixWorld(); const c = G.camera, q = c.getWorldDirection(c.position.clone());
      return { eye: c.position.toArray(), dir: q.toArray(), fov: c.fov, exp: G.lighting.zones.eye.exp, state: Object.fromEntries(C.state.map(s => [s[0], [...s[2]()]])), lamps: Object.fromEntries(G.lighting.set.L.map(l => [l.id, +l.k.toFixed(3)])), movers: C.movers.filter(m => (m.at === 'level' || CH === 3 && m.at === 'part' && !m.key.startsWith('w_rifle') && (!m.seen || m.seen())) && up(m.o)).map(m => [m.key, m.o.matrixWorld.elements.map(v => +v.toFixed(5))]) };
    }, [st, e, y, p, +CH]);
    console.log(n, JSON.stringify(out[n].eye.map(v => +v.toFixed(2))), 'exposure', out[n].exp.toFixed(2), 'things', out[n].movers.length, 'lamps', Object.values(out[n].lamps).filter(k => k > .01).length); await shot('ue_' + n); fs.writeFileSync(F, JSON.stringify(out));
  }
};
