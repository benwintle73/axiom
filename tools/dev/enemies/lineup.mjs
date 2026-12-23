// contact sheet: every machine in an empty studio
export default async ({ ev, shot, page }) => {
  await page.addScriptTag({ path: 'tools/dev/enemies/studio.js' });
  const url = await ev(() => {
    const G = __G; studio(); const T = G.THREE, E = [], put = (kind, x, z, yaw, o = {}) => { const e = G.enemies.spawn({ pos: [0, 0, 20], yaw, squad: 'x', mode: 'guard', kind, ...o }); e.pos.set(x, 0, z); e.yaw = yaw; e.inp.yaw = e.inp.aimYaw = yaw; e.anim.reset(e.pos, yaw); for (let i = 0; i < 40; i++) e.anim.update(e.inp, 1 / 60); e.body.commit(e.pos); e.body.boost(1, 0); e.body.show(0); for (const L of e.body.lods) for (const m of L) __S.add(m); E.push(e); return e; };
    G.enemies.clear(); const pi = Math.PI;
    const a = put('sentinel', 0, 0, pi), b = put('sentinel', 2, 0, pi, { kit: { shield: 1 } }), c = put('sentinel', 4, 0, pi, { kit: { plate: 1, thrower: 1 }, mods: { keep: 1, spread: 1, plate: 1, flush: 1 } }), d = put('broken', 6, 0, pi), h = put('hunter', 8.2, 0, pi), s = put('scout', 10, 0, pi), r = put('reaper', 14, 0, pi);
    s.inp.alt = 1.2; s.inp.lit = 5; s.body.heat = 9; a.inp.aim = 1; c.inp.aim = 1; b.inp.aim = 1; d.anim.arms2[1].w = 1; d.anim.arms2[1].p.set(-.1, -.1, -.92); for (const e of E) { for (let i = 0; i < 60; i++) { e.inp.aimPitch = 0; e.inp.look.yaw = pi; e.anim.update(e.inp, 1 / 60); } e.body.commit(e.pos); e.body.boost(1, 0); }
    const V = [[a, 1, 3.6], [b, 1, 3.6], [c, 1, 3.6], [d, 1, 3.6], [h, .5, 3.2], [s, 1.1, 2], [r, 2, 8]], cells = []; for (const an of [.45, 2.6]) for (const [e, y, D] of V) cells.push([e, an, y, D]); cells.push(); R = G.renderer;
    return sheet(7, 2, 380, 620, i => { const [e, an, y, D] = cells[i]; return { cam: [e.pos.x + Math.sin(an) * D, y + D * .1, e.pos.z + Math.cos(an) * D], at: [e.pos.x, y, e.pos.z], fov: 34 }; });
  }); (await import('fs')).writeFileSync('shots/enemies_lineup.png', Buffer.from(url.split(',')[1], 'base64'));
};
