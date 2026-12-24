// One saved game: the chapter you are in, the section you reached and what that chapter remembers. Written at every new section and checkpoint, thrown away when the chapter is finished.
const KEY = 'axiom.save';
export const saved = { get() { try { const s = JSON.parse(localStorage[KEY] || 'null'); return s && s.v === 1 && Number.isInteger(s.ch) && s.st > 0 ? s : null; } catch { return null; } }, set(s) { try { localStorage[KEY] = JSON.stringify(s); } catch { } }, clear() { try { delete localStorage[KEY]; } catch { } } };
export class Save {
  constructor(G) { this.G = G; this.due = false; for (const e of ['mission:stage', 'mission:checkpoint']) G.events.on(e, () => { this.due = true; }); G.events.on('mission:complete', () => { this.due = false; saved.clear(); }); }
  // after the mission has set the section up. The first section is not worth keeping: starting the chapter is the same thing
  update() { if (!this.due) return; const G = this.G, M = G.mission; this.due = false; if (M.done || !G.player.alive || M.respawnT > 0 || M.stage < 1) return; saved.set({ v: 1, ch: G.chapter, st: M.stage, time: M.time, deaths: M.deaths, tries: M.tries || 0, stats: { ...G.combat.stats }, mind: G.axiom.mind.save(), keep: M.keep() }); }
  // the same road as standing up again after dying, so every section finds its world as it should be
  load(s) { const G = this.G, M = G.mission; try { G.axiom.mind.load(s.mind); G.axiom.mark = G.axiom.mind.save(); } catch { } M.take(s.keep || {}); M.holdAt = 0; M.power = undefined; M.time = s.time || 0; M.deaths = s.deaths || 0; Object.assign(G.combat.stats, s.stats); M.seenIntro = true; M.tries = (s.tries || 0) - 1; M.respawning = true; M.enter(Math.min(s.st, M.CP.length - 1)); }
}
