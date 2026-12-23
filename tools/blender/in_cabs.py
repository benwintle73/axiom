# The three pairs of cabs. Origin at the cab centre on the floor; both ends carry the same door frame, so it makes no difference which twin the player stands in.
# Inside 3.2 x 3.6 x 3 (walls at x +-1.6, ends at z +-1.8); the moving leaf is 1.7 x 2.4 x .16 at z +-1.9. run: /opt/bl/v/bin/python tools/blender/in_cabs.py
from in_lib import *
X, Z, H = 1.6, 1.8, 3.0
def frame(M, col, trim, mat='coat'):  # both ends: jambs, lintel, reveal
    for e in (-1, 1):
        f = 's' if e < 0 else 'n'
        for s in (-1, 1): M.b2((s * .87, 0, e * 1.755), (s * 1.6, 2.98, e * 1.995), mat, col, .012); M.b2((s * .85, 0, e * 1.74), (s * .93, 2.46, e * 1.80), 'steel', trim, .008)
        M.b2((-.88, 2.42, e * 1.755), (.88, 2.98, e * 1.995), mat, col, .012); M.b2((-.93, 2.40, e * 1.74), (.93, 2.47, e * 1.80), 'steel', trim, .008)
def outer(M, col, mat='coat', trim='#c0c6c8'):  # the face seen from the hall, z = +1.995 .. 2.02
    for s in (-1, 1): M.b2((s * .87, 0, 1.99), (s * 1.9, 3.0, 2.03), mat, col, .01); M.b2((s * .85, 0, 1.98), (s * .97, 2.52, 2.09), 'steel', trim, .012)
    M.b2((-.87, 2.4, 1.99), (.87, 3.0, 2.03), mat, col, .01); M.b2((-.97, 2.40, 1.98), (.97, 2.54, 2.09), 'steel', trim, .012); M.b2((-.9, 0, 1.8), (.9, .012, 2.1), 'steel', '#8a9296', 0)
def leaf_sec(M):  # door leaf, centre at the origin of the opening, faces +-z
    M.b2((-.85, .01, -.06), (.85, 2.4, .06), 'coat', '#dfe4e4', .015)
    for e in (-1, 1):
        for s in (-1, 1): M.b2((s * .43 - .36, .16, e * .055), (s * .43 + .36, 1.02, e * .078), 'coat', '#c8d0d2', .012); M.b2((s * .43 - .36, 1.12, e * .055), (s * .43 + .36, 2.24, e * .078), 'coat', '#c8d0d2', .012); M.b2((s * .43 - .16, 1.35, e * .07), (s * .43 + .16, 2.05, e * .082), 'dark', '#0d1518', .01)
        M.b2((-.012, .02, e * .05), (.012, 2.38, e * .083), 'dark', INK, 0); M.b2((-.84, 1.045, e * .06), (.84, 1.095, e * .08), 'coat', '#2f6f86', .004)
def leaf_flood(M):
    M.b2((-.85, .01, -.065), (.85, 2.4, .065), 'steel', '#c9a23a', .02)
    for e in (-1, 1):
        [M.b2((-.8, y - .05, e * .06), (.8, y + .05, e * .08), 'steel', '#b08d30', .012) for y in (.5, .95, 1.75, 2.2)]; [M.b2((x - .05, .1, e * .06), (x + .05, 2.32, e * .078), 'steel', '#b08d30', .012) for x in (-.74, .74)]
        M.tube([(.24 * np.cos(a), 1.35 + .24 * np.sin(a), e * .078) for a in np.linspace(0, 2 * np.pi, 21)], .011 if 0 else .012, 6, 'coat', '#8e2a1e', caps=False); [M.strut((0, 1.35, e * .076), (.24 * np.cos(a), 1.35 + .24 * np.sin(a), e * .076), .02, .012, 'coat', '#8e2a1e') for a in np.arange(3) * 2.094 + .5]; dec(M, (0, .30, 0), 1.5, .19, 'hazard', 's' if e > 0 else 'n', 0, .083)
def leaf_lift(M):
    M.b2((-.85, .01, -.05), (.85, 2.4, .05), 'coat', '#b9c0c2', .008)
    for e in (-1, 1): M.b2((-.008, .02, e * .04), (.008, 2.38, e * .054), 'dark', INK, 0); [M.b2((s * .425 - .38, y, e * .045), (s * .425 + .38, y + .012, e * .056), 'coat', '#8a9296', 0) for s in (-1, 1) for y in (.3, .34, .38)]; dec(M, (.42, 1.5, 0), .34, .34, 'warn', 's' if e > 0 else 'n', 0, .053)
def sec():  # security airlock: white shells, a scanning arch, calm blue
    M = Mesh('cabSec'); frame(M, '#e2e7e7', '#c0c6c8'); M.b2((-1.6, 0, -1.76), (1.6, .012, 1.76), 'dark', '#2b3135', 0)
    for i in range(9): M.b2((-1.5, .012, -1.6 + i * .4 - .012), (1.5, .017, -1.6 + i * .4 + .012), 'steel', '#5c666a', 0)
    for s in (-1, 1):
        for z0, z1 in ((-1.75, -.50), (.50, 1.75)):
            M.b2((s * 1.6, .16, z0 + .01), (s * 1.54, .92, z1 - .01), 'coat', '#cfd7d9', .02); M.b2((s * 1.6, .98, z0 + .01), (s * 1.53, 2.36, z1 - .01), 'coat', '#e8ecec', .03); M.b2((s * 1.6, 2.42, z0 + .01), (s * 1.50, 2.98, z1 - .01), 'coat', '#cfd7d9', .03); M.sw((s * 1.555, .95, (z0 + z1) / 2), (.012, .018, z1 - z0 - .1), 'cyan')
        M.b2((s * 1.6, 0, -1.76), (s * 1.56, .15, 1.76), 'dark', '#22282b', .004)
        M.b2((s * 1.6, 0, -.48), (s * 1.38, 2.98, .48), 'coat', '#3b5866', .05); M.sw((s * 1.378, 1.45, -.30), (.012, 1.9, .03), 'cyan'); M.sw((s * 1.378, 1.45, .30), (.012, 1.9, .03), 'cyan'); [M.lathe([(.05, 0), (.05, .02), (.035, .03)], 14, 'dark', INK, (s * 1.38, y, 0), (0, 0, s * P2)) for y in (.6, 1.1, 1.6, 2.1)]
        M.cyl((s * 1.44, 1.02, -1.5), (s * 1.44, 1.02, -.6), .018, 8, 'steel', '#dfe4e4'); M.cyl((s * 1.44, 1.02, .6), (s * 1.44, 1.02, 1.5), .018, 8, 'steel', '#dfe4e4')
    [M.b2((-1.4, 2.70, e * .30), (1.4, 2.99, e * .48), 'coat', '#3b5866', .03) for e in (-1, 1)]; [scr(M, (0, 2.84, e * .48), 1.1, .21, 'scan', 's' if e > 0 else 'n', d=.02) for e in (-1, 1)]
    dec(M, (1.53, 1.75, 1.12), .92, .28, 'lock', 'w'); scr(M, (-1.53, 1.62, 1.12), .52, .32, 'press', 'e', d=.02); dec(M, (-1.53, 1.75, -1.12), .92, .28, 'lock', 'e'); scr(M, (1.53, 1.62, -1.12), .52, .32, 'press', 'w', d=.02); dec(M, (0, .018, 0), 1.0, 1.0, 'n2', 'u') if 0 else None
    M.b2((-1.6, 2.97, -1.76), (1.6, 3.0, 1.76), 'coat', '#b9c2c4', 0); [M.b2((-1.0, 2.93, e * 1.2 - .09), (1.0, 2.99, e * 1.2 + .09), 'steel', '#aab2b4', .01) for e in (-1, 1)]; [M.sw((0, 2.928, e * 1.2), (1.8, .008, .10), 'cool') for e in (-1, 1)]
    return M
def flood():  # flood gate: ribbed yellow steel, pipes, a gauge, wet marks
    M = Mesh('cabFlood'); frame(M, '#5a6266', '#c9a23a', 'concrete'); M.b2((-1.6, 0, -1.76), (1.6, .012, 1.76), 'steel', '#7d8386', 0)
    for i in range(16): M.b2((-1.55, .010, -1.65 + i * .22 - .03), (1.55, .022, -1.65 + i * .22 + .03), 'steel', '#8f9698', 0)
    for s in (-1, 1):
        M.b2((s * 1.6, 0, -1.76), (s * 1.57, 2.98, 1.76), 'coat', '#8a7836', 0)
        for i, z in enumerate(np.linspace(-1.7, 1.7, 6)): M.b2((s * 1.6, 0, z - .055), (s * 1.42, 2.98, z + .055), 'coat', '#c9a23a', .012)
        for y in (.9, 1.9): M.b2((s * 1.6, y - .05, -1.76), (s * 1.46, y + .05, 1.76), 'coat', '#c9a23a', .01)
        for k, (y, r, c) in enumerate(((2.45, .07, '#3f6f78'), (2.70, .045, '#8e2a1e'))): M.cyl((s * 1.40, y, -1.75), (s * 1.40, y, 1.75), r, 12, 'coat', c); [M.cyl((s * 1.40, y, z - .03), (s * 1.40, y, z + .03), r * 1.5, 14, 'coat', c) for z in (-.9, .3, 1.3)]
        M.b2((s * 1.44, .02, -1.7), (s * 1.38, .16, 1.7), 'dark', '#1d2022', .01); dec(M, (s * 1.415, .10, 0), 3.2, .13, 'hazard', 'w' if s > 0 else 'e', 0, .04)
    dec(M, (1.42, 1.42, .34), .95, .29, 'flood', 'w', 0, .02); M.b2((1.6, 1.25, -.05), (1.42, 1.60, .75), 'coat', '#c9a23a', .008); M.b2((-1.6, 1.25, -.75), (-1.42, 1.60, .05), 'coat', '#c9a23a', .008); dec(M, (-1.42, 1.42, -.34), .95, .29, 'flood', 'e', 0, .02)
    for s in (-1, 1): M.lathe([(.12, 0), (.12, .05), (.10, .06)], 20, 'steel', '#c0c6c8', (s * 1.46, 1.42, s * -1.05), (0, 0, s * P2)); scr(M, (s * 1.46, 1.42, s * 1.36 if 0 else s * -1.05), .01, .01, 'c_black', 'w' if s > 0 else 'e') if 0 else None; M.quad((s * 1.397, 1.42, s * -1.05), .15, .15, 'sign', 'press', (0, -s * P2, 0))
    [scr(M, (0, 2.72, e * 1.74), 1.3, .22, 'gate_w', 's' if e < 0 else 'n', d=.04) for e in (-1, 1)]
    M.b2((-1.6, 2.96, -1.76), (1.6, 3.0, 1.76), 'steel', '#6c7376', 0); [M.b2((-1.6, 2.84, z - .05), (1.6, 2.98, z + .05), 'coat', '#c9a23a', .01) for z in (-1.35, -.6, .6, 1.35)]; [M.sw((s * 1.05, 2.90, 0), (.12, .05, .9), 'amber') for s in (-1, 1)]
    dec(M, (.2, .024, .3), 2.4, 2.4, 'stain', 'u'); return M
def lift():  # service lift: scuffed steel, padded blankets, timber bumpers
    M = Mesh('cabLift'); frame(M, '#aab1b3', '#d0d4d4', 'coat'); M.b2((-1.6, 0, -1.76), (1.6, .012, 1.76), 'coat', '#6c7376', 0); [M.b2((x - .02, .01, -1.7), (x + .02, .02, 1.7), 'coat', '#8f9698', 0) for x in np.linspace(-1.4, 1.4, 11)]
    for s in (-1, 1):
        for i in range(4): z0 = -1.76 + i * .88; M.b2((s * 1.6, .02, z0 + .004), (s * 1.575, 2.97, z0 + .876), 'coat', '#b4bbbd', .006)
        for y in (.25, .98): M.b2((s * 1.575, y, -1.74), (s * 1.53, y + .16, 1.74), 'wood', '#a9805a', .012)
    for z0, z1, s in ((-1.7, .55, -1), (-.55, 1.7, 1)):  # quilted blankets on hooks
        n, m = 9, 7; V, F = [], []
        for i in range(n * 2 + 1):
            for j in range(m * 2 + 1): V.append((s * (1.525 - .035 * abs(np.sin(i * P2)) * abs(np.sin(j * P2)) - .01 * np.sin(i * .9)), 1.14 + (2.3 - 1.14) * j / (m * 2), z0 + (z1 - z0) * i / (n * 2)))
        W = m * 2 + 1; F = [[i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j] for i in range(n * 2) for j in range(m * 2)]; F = F if s < 0 else [f[::-1] for f in F]; M.add(V, F, 'cloth', '#355b86', ang=80); [M.cyl((s * 1.58, 2.33, z), (s * 1.50, 2.33, z), .012, 6, 'coat') for z in np.linspace(z0 + .1, z1 - .1, 5)]
    for s in (-1, 1):  # car panel beside each door, on the player's right when he faces it
        x, z, f = s * 1.24, s * 1.755, 'n' if s > 0 else 's'; e = -s; M.b2((x - .17, .95, z), (x + .17, 1.95, z + e * .025), 'coat', '#d8dcdc', .008); [(M.lathe([(.034, 0), (.034, .012), (.028, .016)], 14, 'dark', '#1c2124', (x, y, z + e * .025), (e * P2, 0, 0)), M.quad((x, y, z + e * .043), .04, .04, 'sign', c, FACE[f])) for y, c in ((1.62, 'btn_up'), (1.48, 'c_amber'), (1.26, 'c_red'))]; scr(M, (x, 1.80, z + e * .02), .22, .10, 'lift_g', f, d=.012)
        dec(M, (-x, 1.72, z), .6, .185, 'slift', f, 0, .008)
    M.b2((-1.6, 2.97, -1.76), (1.6, 3.0, 1.76), 'coat', '#8a9296', 0); [M.b2((s * 1.1 - .38, 2.90, -1.2), (s * 1.1 + .38, 2.96, 1.2), 'coat', '#cfd4d3', .01) for s in (-1, 1)]; [M.sw((s * 1.1, 2.897, 0), (.5, .008, 2.1), 'cool') for s in (-1, 1)]; M.sw((0, 2.95, 0), (.12, .012, .5), 'amber') if 0 else None
    dec(M, (0, .022, 0), 2.6, 2.8, 'stain', 'u'); return M
def outs():
    o = []
    M = Mesh('outSec'); outer(M, '#dfe4e4'); scr(M, (0, 2.76, 2.03), 1.5, .25, 'secu', 's', d=.05); M.b2((1.16, 1.0, 2.03), (1.42, 1.5, 2.08), 'dark', INK, .012); M.quad((1.29, 1.30, 2.083), .19, .19, 'sign', 'keys'); M.sw((1.29, 1.10, 2.083), (.16, .03, .006), 'green'); o.append(M)
    M = Mesh('outFlood'); outer(M, '#c9a23a', trim='#8a9296'); [dec(M, (s * 1.44, 1.5, 2.03), 2.6, .3, 'hazard', 's', P2) for s in (-1, 1)]; dec(M, (0, 2.78, 2.03), 1.3, .4, 'flood'); o.append(M)
    M = Mesh('outLift'); outer(M, '#b9c0c2', 'coat'); scr(M, (0, 2.76, 2.03), .95, .25, 'lift', 's', d=.05); o.append(M); return o
if __name__ == '__main__':
    S = [sec(), flood(), lift()]; [m.bake(22, 1.3, None) for m in S]; O = outs(); [m.bake(16, .8, 0.) for m in O]; D = []
    for n, f in (('leafSec', leaf_sec), ('leafFlood', leaf_flood), ('leafLift', leaf_lift)): M = Mesh(n); f(M); M.bake(12, .5, None); D.append(M)
    M = Mesh('leafShutter'); [M.b2((-2.0, y, -.05 - .0), (2.0, y + .115, .05), 'steel', '#a9b0b2', .02) for y in np.arange(.06, 3.0, .118)]; M.b2((-2.0, 0, -.07), (2.0, .07, .07), 'dark', INK, .01); [dec(M, (0, .55, 0), 3.4, .425, 'hazard', f, 0, .056) for f in 'sn']; [dec(M, (0, 1.75, 0), 2.6, .52, 'secname', f, 0, .056) for f in 'sn']; M.bake(12, .5, None); D.append(M)
    out('cabs', S + O + D)
