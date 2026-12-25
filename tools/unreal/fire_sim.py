"""Real simulated fire and smoke -> flipbooks for Unreal. fire_sim.py flame|smoke OUTDIR [SCALE]. A small gas solver: air that carries heat, burning fuel and soot, kept free of divergence with an exact FFT solve, plus vorticity confinement.
flame.png 8x8 frames: rgb = light of the burning gas (stored as a square root), a = soot. smoke.png: r = cover, g = light from above that gets through, b = glow of the fire below, a = light from the left."""
import sys, math, time, numpy as np, torch, torch.nn.functional as F
from PIL import Image
KIND, OUT = sys.argv[1], sys.argv[2]; SC = float(sys.argv[3]) if len(sys.argv) > 3 else 1; FL = KIND == 'flame'; torch.set_num_threads(3); torch.manual_seed(5); torch.set_grad_enabled(False)
Wm, Dm, Hm, NX = (2.6, 1.8, 3.9, int(112 * SC)) if FL else (9.0, 6.0, 15.6, int(120 * SC)); dx = Wm / NX; NY, NZ = int(round(Dm / dx / 2)) * 2, int(round(Hm / dx / 2)) * 2; PAD = NZ // 6  # room above, so the wrap-around of the FFT is never seen
Z = NZ + PAD; START, N, FADE, SUB = (45, 64, 16, 3) if FL else (150, 64, 24, 2); dt = 1 / 30 / SUB
ax = lambda n: (torch.arange(n) + .5) * dx; z, y, x = torch.meshgrid(ax(Z), ax(NY) - Dm / 2, ax(NX) - Wm / 2, indexing='ij'); print(KIND, NX, NY, Z, 'cell', dx)
k = [2 * math.pi * torch.fft.fftfreq(n, dx) for n in (Z, NY)] + [2 * math.pi * torch.fft.rfftfreq(NX, dx)]; kz, ky, kx = torch.meshgrid(*k, indexing='ij'); K2 = kx ** 2 + ky ** 2 + kz ** 2; K2[0, 0, 0] = 1
base = torch.stack([(x + Wm / 2) / Wm * 2 - 1, (y + Dm / 2) / Dm * 2 - 1, z / (Z * dx) * 2 - 1], -1)[None]; scale = torch.tensor([2 / Wm, 2 / Dm, 2 / (Z * dx)])
def back(q, v, h): return F.grid_sample(q, base - (v.permute(1, 2, 3, 0) * scale * h)[None], mode='bilinear', padding_mode='border', align_corners=False)
def carry(q, v, h): # MacCormack: keeps the small curls, clamped so nothing overshoots
    a = back(q, v, h); e = back(a, v, -h); r = a + .5 * (q - e); g = base - (v.permute(1, 2, 3, 0) * scale * h)[None]; lo = -F.max_pool3d(-a, 3, 1, 1); hi = F.max_pool3d(a, 3, 1, 1); return torch.minimum(torch.maximum(r, lo), hi)
def free(v): f = torch.fft.rfftn(v, dim=(1, 2, 3)); d = (f[0] * kx + f[1] * ky + f[2] * kz) / K2; return torch.fft.irfftn(torch.stack([f[0] - d * kx, f[1] - d * ky, f[2] - d * kz]), s=(Z, NY, NX), dim=(1, 2, 3))
def grad(a): return [(torch.roll(a, -1, i) - torch.roll(a, 1, i)) / (2 * dx) for i in (2, 1, 0)]
def curl(v): X, Y, Q = (grad(v[i]) for i in range(3)); return torch.stack([Q[1] - Y[2], X[2] - Q[0], Y[0] - X[1]])
def noise(sh, seed): g = torch.Generator().manual_seed(seed); n = torch.randn(1, 3, *sh, generator=g); g0 = 0; n = n if FL else n - n.mean((3, 4), keepdim=True); return F.interpolate(n, size=(Z, NY, NX), mode='trilinear', align_corners=False)[0] - (0 if FL else g0)
edge = torch.clamp((1 - (2 * x / Wm).abs()) * 7, 0, 1) * torch.clamp((1 - (2 * y / Dm).abs()) * 7, 0, 1) * torch.clamp((Z * dx - z) / (PAD * dx), 0, 1)
beds = [(0, 0, .30), (-.42, .05, .22), (.40, -.08, .24), (-.16, .24, .20), (.20, .22, .18), (.68, .05, .13), (-.70, -.05, .14)] if FL else [(0, 0, .8), (-.95, .15, .55), (.95, -.15, .6)]; z0 = .16 if FL else .7
v = torch.zeros(3, Z, NY, NX); q = torch.zeros(1, 3, Z, NY, NX)  # fuel, heat, soot
gust = [noise((6, 3, 4) if FL else (13, 5, 7), 100 + i) for i in range(8)]; frames = []; t0 = time.time()
for f in range(START + N + FADE):
    for s in range(SUB):
        t = f / 30 + s * dt; src = torch.zeros(Z, NY, NX)
        for i, (bx, by, r) in enumerate(beds): p = .55 + .45 * math.sin(t * (3.1 + i * .83) + i * 2.1) * math.sin(t * 1.27 + i); a = torch.exp(-(((x - bx - .05 * math.sin(t * 2 + i)) / r) ** 2 + ((y - by) / r) ** 2 + ((z - z0) / (r * .45)) ** 2) * 1.5); src = torch.maximum(src, a * max(p, .42 if FL else .12))
        if FL: q[0, 0] = torch.maximum(q[0, 0], src * 1.25); q[0, 1] = torch.maximum(q[0, 1], src * .8)
        else: q[0, 1] = torch.maximum(q[0, 1], src * 1.1); q[0, 2] = torch.maximum(q[0, 2], torch.clamp(src * 1.6, 0, 1))
        fuel, heat, soot = q[0]
        if FL: burn = torch.clamp(fuel, 0, 1) * .85 * dt; q[0, 0] = fuel - burn * 1.0 - .36 * dt * (fuel > 0) * (1 + z * .3); q[0, 1] = heat + burn * 3.8 - heat * 1.1 * dt - .2 * dt; q[0, 2] = soot + burn * .9 - soot * .35 * dt
        else: q[0, 1] = heat - heat * .16 * dt; q[0, 2] = soot - soot * .05 * dt - .012 * dt
        q.clamp_(0); buoy = (12.5 if FL else 2.0) * q[0, 1] - (.0 if FL else .12) * q[0, 2]; v[2] += buoy * dt
        w = curl(v); m = w.norm(dim=0); g = torch.stack(grad(m)); g = g / (g.norm(dim=0) + 1e-4); v += dt * (.30 if FL else .34) * dx * torch.linalg.cross(g, w, dim=0) * (3.2 if FL else 3.2)
        a = t * (1.6 if FL else .9); i = int(a); u = a - i; u = u * u * (3 - 2 * u); G = gust[i % 8] * (1 - u) + gust[(i + 1) % 8] * u; v += dt * (1.5 if FL else 2.4) * G
        if not FL: far = 1 - torch.clamp((1 - (2 * x / Wm).abs()) * 4, 0, 1) * torch.clamp((1 - (2 * y / Dm).abs()) * 4, 0, 1) * torch.clamp((Z * dx - z) / (PAD * dx) - .15, 0, 1) * torch.clamp(z / .5, 0, 1); v += (torch.stack([torch.full_like(z, 0.), torch.zeros_like(z), torch.full_like(z, .9)]) - v) * (1 - torch.exp(-(far * 9 + .22) * dt))  # open air around the plume, always moving up a little, so nothing circles back down
        v = free(v) * (edge if FL else 1); FL or v[:2].sub_(v[:2].mean((2, 3), keepdim=True)); nv = carry(v[None], v, dt)[0]; q = carry(q, v, dt) * (edge ** .15 if FL else edge ** .3 * torch.clamp(z / .35, 0, 1)); v = nv
    if f >= START:
        fuel, heat, soot = (a[:NZ] for a in q[0])
        if FL: # burning gas shines by its heat; a little soot in front dims it. Looked at along y
            e = torch.clamp(fuel * 2.4, 0, 1) * torch.clamp(heat * 1.1, 0, 1.35); T = torch.clamp(heat * .55 + fuel * .75, 0, 1.6); c = torch.stack([e * T.pow(.7), e * T.pow(2.1) * .42, e * T.pow(4.2) * .13]); od = torch.cumsum(soot * .5 + e * .35, 1) * dx * 2.2; I = (c * torch.exp(-od)).sum(2) * dx * 5.5; A = 1 - torch.exp(-soot.sum(1) * dx * 1.1); frames.append(torch.cat([I, A[None]]).numpy())
        else:
            D = soot * 6.5; ex = torch.exp(-torch.cumsum(D, 1) * dx); wgt = ex * D * dx; cov = 1 - torch.exp(-D.sum(1) * dx); up = torch.exp(-(torch.flip(torch.cumsum(torch.flip(D, [0]), 0), [0]) - D * .5) * dx * .42); le = torch.exp(-(torch.cumsum(D, 2) - D * .5) * dx * .5); hot = torch.exp(-z[:NZ] / 1.9) * torch.exp(-torch.cumsum(D, 0) * dx * .12); n = wgt.sum(1) + 1e-4; frames.append(torch.stack([cov, (wgt * up).sum(1) / n, (wgt * hot).sum(1) / n, (wgt * le).sum(1) / n]).numpy())
    if f % 10 == 0: print(f, 'v', round(float(v.abs().max()), 2), 'fuel', round(float(q[0, 0].max()), 2), 'heat', round(float(q[0, 1].max()), 2), 'soot', round(float(q[0, 2].sum() * dx ** 3), 2), round(time.time() - t0), 's', flush=True)
X = np.stack(frames)
for i in range(FADE): a = (i + .5) / FADE; X[i] = X[i] * a + X[N + i] * (1 - a)  # the end runs into the beginning
X = X[:N, :, ::-1]; np.save(f'{OUT}/{KIND}.npy', X.astype('f4')); CW, CH = 256, int(round(256 * Hm / Wm / 2)) * 2; sheet = np.zeros((CH * 8, CW * 8, 4), 'u1'); u = torch.from_numpy(X.copy()); u = F.interpolate(u, size=(CH, CW), mode='bicubic', align_corners=False).clamp(0).numpy()
print('levels', [(round(float(np.percentile(u[:, c], 99)), 2), round(float(u[:, c].max()), 2)) for c in range(4)])
if FL: u[:, :3] = np.sqrt(u[:, :3] / 4)
ey = np.minimum(1, np.minimum(np.arange(CW), np.arange(CW)[::-1]) / 14)[None, :] * np.minimum(1, np.arange(CH) / 20)[:, None]
for i in range(N):
    a = u[i].copy(); a[:3 if FL else 1] *= ey; sheet[i // 8 * CH:(i // 8 + 1) * CH, i % 8 * CW:(i % 8 + 1) * CW] = (np.clip(a, 0, 1) * 255 + .5).astype('u1').transpose(1, 2, 0)
Image.fromarray(sheet, 'RGBA').save(f'{OUT}/{KIND}.png'); print('DONE', KIND, sheet.shape)
