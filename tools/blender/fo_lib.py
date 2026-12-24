# Small parts that the works and the street are made of.
from city_lib import *
import city_lib as K
TILE.update(brick=2.4, cheq=.8, copper=1.6, belt=1., hot=1.6); L = []; A = json.load(open(os.path.join(TEX, 'fo_atlas.json'))); sin, cos, pi = np.sin, np.cos, np.pi; HI = not LO
DK, IR, ST, G1, G2, OR, YE, RU, CO, GR, W = '#25282a', '#4a4d4e', '#7d8283', '#a9aca8', '#5d6264', '#c4561f', '#c9941c', '#6d3a22', '#a8a49a', '#4d5f55', '#dedcd2'
def new(n): m = Mesh(n); L.append(m); return m
def sign(m, c, w, n, rot=(0, 0, 0), h=None, tint='#ffffff'): r = A[n]; m.quad(c, w, h or w * (r[3] - r[1]) / (r[2] - r[0]), 'fsign', tuple(r), rot, tint)
def haz(m, a, b, h=.16, n=(0, 0, 1)):  # striped band from a to b (along x or z), looks along n
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); k = max(1, round(l / (h * 7.5))); r = A['haz']; f = np.arctan2(n[0], n[2]) if abs(n[1]) < .5 else 0; d = (b - a) / l
    for i in range(k):
        c = a + (b - a) * (i + .5) / k
        if abs(n[1]) > .5: yaw = np.arctan2(-d[2], d[0]); m.quad(c, l / k, h, 'fsign', tuple(r), (-pi / 2, yaw, 0))
        else: m.quad(c, l / k, h, 'fsign', tuple(r), (0, f, 0))
def bolts(m, a, b, n, nrm, r=.03, tint=ST):
    if HI: a, b, nrm = np.array(a, float), np.array(b, float), np.array(nrm, float); [m.cyl(a + (b - a) * (i + .5) / n, a + (b - a) * (i + .5) / n + nrm * r * .8, r, 6, 'metal', tint) for i in range(n)]
def ibeam(m, a, b, w, h, mat='metal', tint=IR, t=.03):  # w across, h high
    a, b = np.array(a, float), np.array(b, float); u = np.array([0, 1., 0]); d = (b - a) / np.linalg.norm(b - a); u = np.array([1., 0, 0]) if abs(d[1]) > .9 else u; y = u - d * (u @ d); y /= np.linalg.norm(y); [m.strut(a + y * s * (h - t) / 2, b + y * s * (h - t) / 2, w, t, mat, tint, up=tuple(y)) for s in (1, -1)]; m.strut(a, b, t * .8, h - t * 2, mat, tint, up=tuple(y), caps=False)
def ram(m, a, b, r, k=.55): a, b = np.array(a, float), np.array(b, float); c = a + (b - a) * k; m.cyl(a, c, r, 14, 'paint', G2, .01); m.cyl(c, b, r * .55, 12, 'chrome'); m.cyl(c - (b - a) / np.linalg.norm(b - a) * .06, c + (b - a) / np.linalg.norm(b - a) * .03, r * 1.12, 14, 'metal', DK)
def hose(m, a, b, sag=.3, r=.025): m.hang(a, b, sag, r, 8 if HI else 4, mat='rubber', tint='#2a2a2a')
def box5(m, w, h, d, mat, tint, t=.05, y=0):  # open box
    for s in (1, -1): m.box((s * (w / 2 - t / 2), y + h / 2, 0), (t, h, d), mat, tint); m.box((0, y + h / 2, s * (d / 2 - t / 2)), (w - 2 * t, h, t), mat, tint)
    m.box((0, y + t / 2, 0), (w, t, d), mat, tint)
def pipe(m, P, r, tint=G2, fl=1): m.tube(P, r, 12, 'metal', tint); [m.cyl(np.array(P[i], float) - n * .03, np.array(P[i], float) + n * .03, r * 1.35, 14, 'metal', IR) for i in range(1, len(P) - 1) if fl for n in [(np.array(P[i + 1], float) - np.array(P[i], float)) / np.linalg.norm(np.array(P[i + 1], float) - np.array(P[i], float))]]

