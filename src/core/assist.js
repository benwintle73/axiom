// Gentle aim help for thumbs (touch and controller). Looking slows near a visible enemy (.see is set),
// and the view drifts toward its chest while aiming or firing. Never used with a mouse.
// On a controller there is more: `slow` eases the stick by how close the aim is (never in one step), pressing aim swings onto a machine you were
// already nearly on, and part of its sideways movement is followed for you while a stick is in use. settings.help (0..1) scales all of it.
import * as THREE from 'three';
const mid = e => e.aimY ?? 1.2; // machines come in all heights: a Hunter's back, a Scout in the air
export class Assist {
  constructor(G) { this.G = G; this.see = null; this.n = 0; this.slow = 1; this.snap = 0; this.was = null; this.wasAds = false; this.v = new THREE.Vector3(); this.f = new THREE.Vector3(); }
  pad(dt, busy) { // controller, once a frame before update()
    const G = this.G, P = G.player, H = G.settings.help ?? 1, e = this.see; let want = 1;
    const ads = P.alive && G.input.has('Mouse2'); if (ads && !this.wasAds) this.snap = .2; this.wasAds = ads; this.snap = Math.max(0, this.snap - dt);
    if (e && e.alive && !e.turned && !(e.cloak > .6) && P.alive && H > 0) {
      const dx = e.pos.x - P.eyePos.x, dz = e.pos.z - P.eyePos.z, d = Math.hypot(dx, dz), ty = Math.atan2(-dx, -dz), w = v => Math.atan2(Math.sin(v), Math.cos(v)), a = w(ty - P.yaw - P.recoil.y), b = Math.atan2(e.pos.y + mid(e) - P.eyePos.y, d) - P.pitch - P.recoil.x, off = Math.hypot(a, b), size = .035 + .45 / Math.max(d, 2);
      const near = Math.min(1, Math.max(0, 1.6 - off / size)); want = 1 - .5 * near * H;
      if (this.was?.e === e && busy) P.yaw += Math.max(-.02, Math.min(.02, w(ty - this.was.ty))) * .45 * near * H; // follow
      if (this.snap > 0 && off < .13) { const k = (1 - Math.exp(-16 * dt)) * H; P.yaw += a * k; P.pitch += b * k; } this.was = { e, ty };
    } else this.was = null;
    this.slow += (want - this.slow) * (1 - Math.exp(-14 * dt));
  }
  update(dt, pull = 3.4) {
    const G = this.G, P = G.player; if (!P.alive) { this.see = null; return; }
    if (this.n++ % 6 === 0) {
      let best = null, ba = .1;
      for (const e of G.goliath?.mode === 'fight' && G.goliath.phase === 'stab' ? [...G.goliath.stabs, ...G.enemies.list] : G.enemies.list) { if (!e.alive || e.turned || e.cloak > .6) continue; const v = this.v.set(e.pos.x, e.pos.y + mid(e), e.pos.z).sub(P.eyePos), d = v.length(); if (d > 38) continue; const a = P.forward.angleTo(v); if (a < ba + .25 / d && G.physics.clear(P.eyePos, this.f.set(e.pos.x, e.pos.y + (e.aimY ?? 1.45), e.pos.z))) { best = e; ba = a; } }
      this.see = best;
    }
    const e = this.see; if (!e || !e.alive || e.turned || e.cloak > .6 || !(P.ads > .4 || G.input.has('Mouse0'))) return;
    const dx = e.pos.x - P.eyePos.x, dz = e.pos.z - P.eyePos.z, d = Math.hypot(dx, dz), ty = Math.atan2(-dx, -dz), tp = Math.atan2(e.pos.y + mid(e) - P.eyePos.y, d);
    let a = ty - (P.yaw + P.recoil.y); a = Math.atan2(Math.sin(a), Math.cos(a)); const b = tp - (P.pitch + P.recoil.x), k = Math.min(1, dt * pull);
    if (Math.abs(a) < .14) P.yaw += a * k; if (Math.abs(b) < .12) P.pitch += b * k * .8;
  }
}
