# Painted clapboard, new: eight boards to 1.2 m, thin brush marks along them, a shadow under every lip. -> assets/textures/gd_clap_{a,n,o}.webp
import numpy as np, os; from PIL import Image; from scipy.ndimage import gaussian_filter as gf
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/textures/'); n = 1024; r = np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n] / n; w = lambda s: (lambda a: (a - a.mean()) / a.std())(gf(r.normal(size=(n, n)), s, mode='wrap'))
b = (y * 8) % 1; i = (y * 8).astype(int); J = np.array([.21, .74, .47, .93, .08, .60, .33, .82])[i]; dx = np.abs((x - J + .5) % 1 - .5) * n; gr = w((1.2, 40)) * .5 + w((.7, 14)) * .35; hb = np.where(b > .955, 0, .30 + .70 * b) # the board is thickest at its lower edge
H = hb * 9 + gr * .05 + w(6) * .12 - np.exp(-(dx / 1.6) ** 2) * 1.6; H = gf(H, .7, mode='wrap'); gy, gx = np.gradient(np.pad(H, 2, mode='wrap')); gy, gx = gy[2:-2, 2:-2], gx[2:-2, 2:-2]; N = np.stack([-gx * 1.1, gy * 1.1, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
sh = np.exp(-b / .05) * .50 + np.where(b > .955, .45, 0); tone = np.array([1, .985, 1.01, .99, 1.005, .98, 1., .995])[i]; A = (.80 * tone + gr * .010 + w(30) * .012) * (1 - sh) * (1 - .35 * np.exp(-(dx / 1.8) ** 2)); A = np.stack([A, A * .995, A * .975], -1); s = np.where(A <= .0031308, A * 12.92, 1.055 * np.clip(A, 1e-6, 1) ** (1 / 2.4) - .055)
R = np.clip(.52 + gr * .03 + w(20) * .04 + sh * .3, 0, 1)
for lo, q in ((0, 1), (1, 2)):
    for k, a in (('a', s), ('n', N * .5 + .5), ('o', np.repeat(R[..., None], 3, -1))): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).resize((n // q,) * 2, 3).save((O.replace('textures/', 'mobile/textures/') if lo else O) + f'gd_clap_{k}.webp', quality=90)
