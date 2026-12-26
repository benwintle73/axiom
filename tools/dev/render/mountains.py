# The mountains round the valley, drawn once: a height field, worn down by water, seen all the way round from the middle.
# -> assets/textures/peaks.webp (8192 x 2048) and the phone's (4096 x 1024). Top half: R normal along the horizon, G normal up, B what lies there (0 forest, .5 rock, 1 snow). Bottom half: 0 sky, else .3 + .7 nearness
import numpy as np, sys, os
from numba import njit, prange
from PIL import Image
N, SPAN = 4096, 64.0  # km
rng = np.random.default_rng(12)
def vnoise(X, Y, seed):
    r = np.random.default_rng(seed); G = r.random((256, 256)) * 2 * np.pi; xi = np.floor(X).astype(int); yi = np.floor(Y).astype(int); fx = X - xi; fy = Y - yi
    g = lambda a, b: (np.cos(G[(yi + b) & 255, (xi + a) & 255]) * (fx - a) + np.sin(G[(yi + b) & 255, (xi + a) & 255]) * (fy - b))
    u = fx ** 3 * (fx * (fx * 6 - 15) + 10); v = fy ** 3 * (fy * (fy * 6 - 15) + 10); return ((g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v) * 1.5
ax = (np.arange(N) / N - .5) * SPAN; X, Y = np.meshgrid(ax, ax); R = np.hypot(X, Y)
wx = vnoise(X / 9 + 31, Y / 9 + 17, 1) * 3.2; wy = vnoise(X / 9 + 71, Y / 9 + 47, 2) * 3.2; P, Q = X + wx, Y + wy
h = np.zeros_like(X); amp, f, w = 1.0, 1 / 6.6, np.ones_like(X)
for o in range(9):
    n = 1 - np.abs(vnoise(P * f + 100 + o * 13.1, Q * f + 100 - o * 7.7, 10 + o)) * 1.55; n = np.clip(n, 0, 1) ** 2 * w; h += n * amp; w = np.clip(n * 1.7, 0, 1); amp *= .52; f *= 2.05
h /= h.max(); broad = .62 + .55 * vnoise(X / 17 + 9, Y / 17 + 3, 40)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
H = (h ** 1.12 * 2.9 * np.clip(broad, .35, 1.3) + .12) * sm(4.6, 12.5, R + vnoise(X / 5 + 3, Y / 5 + 8, 41) * 2.4)
H += .10 * sm(3.2, 6.5, R) * (h ** .8)  # the foothills
@njit(fastmath=True)
def rain(H, n, seed, cell):
    np.random.seed(seed); M = H.shape[0]
    for _ in range(n):
        x = np.random.random() * (M - 4) + 1; y = np.random.random() * (M - 4) + 1; dx = dy = 0.0; v = 1.0; wat = 1.0; sed = 0.0
        for _ in range(70):
            i = int(x); j = int(y); u = x - i; t = y - j; a = H[j, i]; b = H[j, i + 1]; c = H[j + 1, i]; d = H[j + 1, i + 1]; gx = (b - a) * (1 - t) + (d - c) * t; gy = (c - a) * (1 - u) + (d - b) * u; h0 = a * (1 - u) * (1 - t) + b * u * (1 - t) + c * (1 - u) * t + d * u * t
            dx = dx * .08 - gx * .92; dy = dy * .08 - gy * .92; l = (dx * dx + dy * dy) ** .5
            if l < 1e-9: break
            dx /= l; dy /= l; x += dx; y += dy
            if x < 1 or y < 1 or x > M - 3 or y > M - 3: break
            i2 = int(x); j2 = int(y); u2 = x - i2; t2 = y - j2; h1 = H[j2, i2] * (1 - u2) * (1 - t2) + H[j2, i2 + 1] * u2 * (1 - t2) + H[j2 + 1, i2] * (1 - u2) * t2 + H[j2 + 1, i2 + 1] * u2 * t2; dh = h1 - h0; cap = max(-dh, cell * .02) * v * wat * 5
            if sed > cap or dh > 0: q = min(dh, sed) if dh > 0 else (sed - cap) * .25; sed -= q
            else: q = -min((cap - sed) * .28, -dh * .6); sed -= q
            H[j, i] += q * (1 - u) * (1 - t); H[j, i + 1] += q * u * (1 - t); H[j + 1, i] += q * (1 - u) * t; H[j + 1, i + 1] += q * u * t
            v = (max(0.01, v * v - dh * 9)) ** .5; v = min(v, 3.0); wat *= .975
rain(H, 4200000, 5, SPAN / N)
from scipy.ndimage import gaussian_filter as gf
H = np.maximum(gf(H, .4), 0); cell = SPAN / N; gy, gx = np.gradient(H, cell); ao = np.clip((H - gf(H, 9)) * 5, -1, 1); fine = vnoise(X * 5.3, Y * 5.3, 60) + .5 * vnoise(X * 12.7, Y * 12.7, 61)
slope = np.hypot(gx, gy); strata = vnoise(H * 24 + fine * .5, X * .4, 63)
snowy = sm(.34, .66, H + fine * .10 + ao * .10) * (1 - sm(1.0, 1.7, slope + fine * .22 + strata * .25 - ao * .25)); trees = (1 - sm(.22, .44, H + fine * .12 - ao * .12)) * (1 - sm(1.1, 1.6, slope))
mat = np.clip(.5 + .5 * snowy - .5 * trees * (1 - snowy) + fine * .05, 0, 1); near = np.clip(1 - R / 31, 0, 1)
@njit(parallel=True, fastmath=True)
def look(H, gx, gy, mat, W, V, lo, hi, cell, eye):
    M = H.shape[0]; out = np.zeros((V, W, 4), np.float32); c = M * .5
    for a in prange(W):
        th = (a + .5) / W * 2 * np.pi; sx = np.sin(th); sz = -np.cos(th); top = 0; r = 3.0
        while r < 31.5 and top < V:
            fx = r * sx / cell + c; fy = r * sz / cell + c; i = int(fx); j = int(fy); u = fx - i; t = fy - j; k0 = (1 - u) * (1 - t); k1 = u * (1 - t); k2 = (1 - u) * t; k3 = u * t
            h = H[j, i] * k0 + H[j, i + 1] * k1 + H[j + 1, i] * k2 + H[j + 1, i + 1] * k3; e = int((np.arctan((h - eye) / r) - lo) / (hi - lo) * V)
            if e > top:
                e = min(e, V); X = gx[j, i] * k0 + gx[j, i + 1] * k1 + gx[j + 1, i] * k2 + gx[j + 1, i + 1] * k3; Z = gy[j, i] * k0 + gy[j, i + 1] * k1 + gy[j + 1, i] * k2 + gy[j + 1, i + 1] * k3; m = mat[j, i] * k0 + mat[j, i + 1] * k1 + mat[j + 1, i] * k2 + mat[j + 1, i + 1] * k3
                l = (1 + X * X + Z * Z) ** -.5; nt = -(X * np.cos(th) + Z * np.sin(th)) * l  # to the right along the horizon
                for y in range(top, e): out[y, a, 0] = nt * .5 + .5; out[y, a, 1] = l; out[y, a, 2] = m; out[y, a, 3] = .3 + .7 * (1 - r / 31.5)
                top = e
            r += max(.004, r * .0011)
    return out
LO, HI = -.06, .34
W, V = 16384, 2048; out = look(H.astype(np.float32), gx.astype(np.float32), gy.astype(np.float32), mat.astype(np.float32), W, V, LO, HI, cell, .10)
out = out.reshape(V // 2, 2, W // 2, 2, 4).mean((1, 3))[::-1]; print('highest', (out[..., 3] > 0).any(1).argmax() / out.shape[0], 'mean skyline', ((out[..., 3] > .15).sum(0).mean() / out.shape[0]) * (HI - LO) + LO)
im = np.concatenate([out[..., :3], np.repeat(out[..., 3:], 3, 2)], 0); im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8))
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../assets/'); im.save(root + 'textures/peaks.webp', quality=88, method=6); im.resize((4096, 1024), Image.LANCZOS).save(root + 'mobile/textures/peaks.webp', quality=82, method=6); im.crop((0, 0, 3000, 1024)).save(sys.argv[1]) if len(sys.argv) > 1 else None
