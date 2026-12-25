// Joins AXIOM's mind (learn.js) to the game: feeds it what the player does, and turns what it learned into the machines it sends.
import { Mind } from './learn.js';
const KEY = 'axiom.mind';
export class Axiom {
  constructor(G) {
    this.G = G; this.mind = new Mind({ onAdapt: a => G.events.emit('axiom:adapt', a), onForget: a => G.events.emit('axiom:forget', a) }); this.mark = null; G.events.on('hack:kill', () => this.mind.kill({ by: 'hack' }));
    G.events.on('enemy:hit', p => { if (p.killed && (p.enemy.role0 || p.enemy.kind) !== 'scout') this.mind.kill({ dist: p.dist, part: p.part, by: p.enemy.stunT > 0 ? 'explosive' : 'gun' }); });
    G.events.on('player:dodge', e => { if (e.side) this.mind.lean(Math.sign(e.side)); });
    G.events.on('mission:checkpoint', () => { this.mark = this.mind.save(); }); G.events.on('mission:respawn', () => { if (this.mark) this.mind.load(this.mark); }); // dying teaches it nothing
    G.events.on('mission:stage', p => { if (G.chapter > 1) { this.mind.T.maxLevel = 3; if (p.stage === 0) { let s = null; try { s = JSON.parse(localStorage[KEY]); } catch { } this.mind.load(s); this.mark = this.mind.save(); } return; } /* it remembers you */ this.mind.T.maxLevel = p.stage < 2 ? 1 : 2; /* chapter 1: it is only beginning to learn */ if (p.stage === 0) { this.mind.reset(); this.mark = this.mind.save(); } });
  }
  level(id) { return this.mind.level(id); }
  // o: a spawn order. mods are read by the enemies module: shield/plate/spread/sweep/flush/keep, each 0..3
  shape(o) { const m = {}; if (this.G.chapter === 8 || this.G.chapter === 13) return { ...o, mods: m }; for (const k of ['shield', 'plate', 'spread', 'sweep', 'flush', 'keep', 'harden']) m[k] = this.mind.level(k); return { ...o, mods: m }; }
  update(dt) { if (this.G.chapter === 8 || this.G.chapter > 10) return; const G = this.G, P = G.player, lat = P.vel.x * Math.cos(P.yaw) - P.vel.z * Math.sin(P.yaw); if (Math.abs(lat) > 2 && G.enemies.dir.known) this.mind.lean(Math.sign(lat) * dt * .25); this.mind.update(dt, { fighting: G.enemies.list.some(e => e.alive && e.pos.distanceToSquared(P.pos) < 1600) && G.mission.stage > 0, indoors: !!G.zone?.indoor || !!G.layout.dry?.some(q => P.pos.x > q.x0 && P.pos.x < q.x1 && P.pos.z > q.z0 && P.pos.z < q.z1), speed: P.speed }); }
  save() { try { localStorage[KEY] = JSON.stringify(this.mind.save()); } catch { } }
}
