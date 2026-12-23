// Poses are off the round numbers on purpose: a vertex exactly beside the camera breaks the software rasterizer.
// node tools/shot.mjs tools/dev/render/cabs.mjs [--q low]   do the two cabs of every ride look the same? Mean and worst-block difference of the picture (display values 0..1), four directions, before and after the hall lights fail
export default async ({ ev, shot }) => {
  console.log(await ev(() => {
    const G = __G, T = G.test, out = [], c = document.createElement('canvas'); c.width = 96; c.height = 54; const g = c.getContext('2d', { willReadFrequently: true }); T.start(1); T.step(.2); G.player.god = true; G.enemies.clear(); G.viewScene.visible = false;
    const grab = (x, z, a, ride) => { if (ride) G.events.emit('ride:move', {}); T.pose(x + .037, 0, z + .043, a); T.render(ride ? 8 : 14); g.drawImage(document.querySelector('#view'), 0, 0, 96, 54); const d = g.getImageData(0, 0, 96, 54).data, o = []; for (let i = 0; i < d.length; i += 4) o.push(d[i] / 255, d[i + 1] / 255, d[i + 2] / 255); return o; };
    for (const r in G.layout.rides) { const R = G.layout.rides[r]; for (const a of [0, 1.57, 3.14, -1.57, 'dark']) { if (a === 'dark') G.events.emit('mission:reaper', {}); const y = a === 'dark' ? 3.14 : a, A = grab(R.x, R.z, y), B = grab(R.x, R.z + R.dz, y, true); let s = 0, m = [0, 0, 0, 0, 0, 0]; for (let i = 0; i < A.length; i++) { s += Math.abs(A[i] - B[i]); m[i % 3] += A[i]; m[3 + i % 3] += B[i]; } out.push(`${r.padEnd(9)} yaw ${a}  difference ${(s / A.length).toFixed(3)}  from ${m.slice(0, 3).map(v => (v * 3 / A.length).toFixed(3))}  to ${m.slice(3).map(v => (v * 3 / A.length).toFixed(3))}`); } }
    return out.join('\n'); }));
};
