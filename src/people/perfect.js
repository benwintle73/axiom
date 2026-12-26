// The people of the evening before. How they walk, talk and stand: cast.js. Here: who they are, and a street full of them on their way home.
import { createCast, rnd } from './cast.js'; import './juno.js'; import './garden.js'; import { CROSS, CURB } from '../level/perfect/layout.js';
const CAST = { old: [['folk15', 'elder']], neighbor: [['folk15', 'gil']], bibi: [['folk15', 'bibi']], child: [['folk15', 'sam']], juno: [['folk10', 'juno']] };
const WHO = { 'OLD MAN': 'old', NEIGHBOR: 'neighbor', BIBI: 'bibi', CHILD: 'child', JUNO: 'juno' }, IDS = ['nadia', 'felix', 'mei', 'tomas', 'amara', 'signe', 'lou', 'sam'], hyp = Math.hypot;
export async function createFolk14(G) {
  const A = await createCast(G, { cast: CAST, who: WHO, old: new Set(['old', 'signe']), crowd: { pack: 'folk15', ids: IDS, n: [18, 30, 52], odd: [0, .02, .95, 0, .97, .03, 0, .96], full: .78, clips: { stand: { pose: 'stand', n: 6 }, walk: { pose: 'walk', speed: 1.3, n: 20 }, talk: { pose: 'stand', n: 6, talk: true } } },
    scenes: api => ({ evening() {
      // two streams on each side of the grass; every fourth has met somebody
      const L = api.crowdList; for (let i = 0; i < L.length; i++) { const a = L[i], pair = i % 8 > 5; a.lane = (i & 1 ? 1 : -1) * (6.4 + rnd(i) * 6.2); a.dir = rnd(i + 7) < .5 ? 1 : -1; a.v = .9 + rnd(i + 3) * .5; a.busy = pair; if (pair && i % 8 === 7) { const b = L[i - 1]; const yaw = rnd(i) * 6.28; api.put(a, b.x + Math.sin(yaw) * .95, b.z + Math.cos(yaw) * .95, yaw, 'talk'); api.put(b, b.x, b.z, yaw + Math.PI, 'talk'); continue; } let z = -44 + rnd(i + 11) * 66; if (Math.abs(z - CROSS) < CURB + 1.4) z += 12; if (pair) { a.lane = (rnd(i) < .5 ? 1 : -1) * (11.4 + rnd(i + 1)); if (Math.abs(z - CROSS) < 7) z -= 14; } api.put(a, a.lane, z, a.dir > 0 ? Math.PI : 0, pair ? 'talk' : 'walk'); }
      api.drive = (a, dt) => { if (a.busy) return; const P = G.player.pos, T = G.level.w?.tram, near = hyp(a.x - P.x, a.z - P.z), ahead = (P.z - a.z) * a.dir > 0, curb = (CROSS - a.z) * a.dir, stop = T?.near && curb > CURB && curb < CURB + 1.1 || near < 1.3 && ahead; if (stop) { a.sp = 0; a.clip = 'stand'; return; } a.clip = 'walk'; a.sp = a.v; a.z += a.dir * a.v * dt; const lane = near < 3.2 && ahead ? a.lane + (a.x > P.x ? 1.3 : -1.3) : a.lane; a.x += (lane - a.x) * Math.min(1, dt * 1.2); if (a.z > 25) a.dir = -1; if (a.z < -44.5) a.dir = 1; const y = a.dir > 0 ? Math.PI : 0; a.yaw += Math.atan2(Math.sin(y - a.yaw), Math.cos(y - a.yaw)) * Math.min(1, dt * 3); };
    } }) });
  return A;
}
