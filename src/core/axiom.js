// Joins AXIOM's mind (learn.js) to the game: feeds it what the player does, and turns what it learned into the machines it sends.
import { Mind } from './learn.js';
const KEY = 'axiom.mind';
export class Axiom {
  constructor(G) {
    this.G = G; this.mind = new Mind({ onAdapt: a => G.events.emit('axiom:adapt', a), onForget: a => G.events.emit('axiom:forget', a) }); this.mark = null; G.events.on('hack:kill', () => this.mind.kill({ by: 'hack' }));
    G.events.on('enemy:hit', p => { if (p.killed && (p.enemy.role0 || p.enemy.kind) !== 'scout') this.mind.kill({ dist: p.dist, part: p.part === 'limb' && this.low(p) ? 'leg' : p.part, by: p.enemy.stunT > 0 ? 'explosive' : 'gun', gun: this.choice(), sliding: G.time.t - (this.slidT ?? -9) < 1.5 }); });
    G.events.on('player:slide', () => this.slidT = G.time.t); G.events.on('weapon:reload', p => { if (p.step === 'start') this.load = G.enemies.dir.alertN > 0 ? { t: 0, open: 0 } : null; else if (p.step === 'end' && this.load) { const l = this.load; this.load = null; if (l.t > .3) this.mind.reloaded(l.open > l.t * .6); } });
    G.events.on('player:dodge', e => { if (e.side) this.mind.lean(Math.sign(e.side)); });
    G.events.on('mission:checkpoint', () => { this.mark = this.mind.save(); }); G.events.on('mission:respawn', () => { if (this.mark) this.mind.load(this.mark); }); // dying teaches it nothing
    G.events.on('mission:stage', p => { if (G.chapter > 1) { this.mind.T.maxLevel = 3; if (p.stage === 0) { let s = null; try { s = JSON.parse(localStorage[KEY]); } catch { } this.mind.load(s); this.mark = this.mind.save(); } return; } /* it remembers you */ this.mind.T.maxLevel = p.stage < 2 ? 1 : 2; /* chapter 1: it is only beginning to learn */ if (p.stage === 0) { this.mind.reset(); this.mark = this.mind.save(); } });
  }
  low(p) { return p.enemy.body?.rig.spec.plates?.cuisL && p.point.y - (p.enemy.pos?.y || 0) < .95; }
  gun() { const W = this.G.weapons; return W?.slots?.[W.state.slot]?.def.id || null; }
  choice() { const S = this.G.weapons?.slots; return S && S.filter(s => s.own && s.mag + s.reserve > 0).length > 1 ? this.gun() : null; } // using the only gun you have is not a habit
  level(id) { return this.mind.level(id); }
  // o: a spawn order. mods are read by the enemies module: shield/plate/spread/sweep/flush/keep, each 0..3
  shape(o) { const m = {}; if (this.G.chapter === 8 || this.G.chapter > 12) return { ...o, mods: m }; for (const k of ['shield', 'plate', 'spread', 'sweep', 'flush', 'keep', 'harden', 'greave', 'rush', 'trip', 'tune', 'cutoff']) m[k] = this.mind.level(k); if (m.tune) m.gun = this.mind.favourite(); return { ...o, mods: m }; }
  // falling back: moving away from the machines that are after you
  back() { const P = this.G.player; if (P.speed < 1.5) return false; let x = 0, z = 0, n = 0; for (const e of this.G.enemies.list) if (e.alive && e.alerted) { x += e.pos.x; z += e.pos.z; n++; } if (!n) return false; x = P.pos.x - x / n; z = P.pos.z - z / n; return (P.vel.x * x + P.vel.z * z) / (Math.hypot(x, z) || 1) > 1.4; }
  // in the open: standing, with a machine that is near and can see you
  bare() { const p = this.G.player; return p.crouch < .5 && this.G.enemies.list.some(e => e.alive && e.alerted && e.sees && !(e.stunT > 0) && Math.hypot(e.pos.x - p.pos.x, e.pos.z - p.pos.z) < 24); }
  update(dt) { if (this.load) { if (this.G.weapons.state.reload) { this.load.t += dt; if (this.bare()) this.load.open += dt; } else this.load = null; } if (this.G.chapter === 8 || this.G.chapter > 10) return; const G = this.G, P = G.player, lat = P.vel.x * Math.cos(P.yaw) - P.vel.z * Math.sin(P.yaw); if (Math.abs(lat) > 2 && G.enemies.dir.known) this.mind.lean(Math.sign(lat) * dt * .25); this.mind.update(dt, { fighting: G.enemies.list.some(e => e.alive && e.pos.distanceToSquared(P.pos) < 1600) && G.mission.stage > 0, indoors: !!G.zone?.indoor || !!G.layout.dry?.some(q => P.pos.x > q.x0 && P.pos.x < q.x1 && P.pos.z > q.z0 && P.pos.z < q.z1), speed: P.speed, back: this.back() }); }
  save() { try { localStorage[KEY] = JSON.stringify(this.mind.save()); } catch { } }
}
