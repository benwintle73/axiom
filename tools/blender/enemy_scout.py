"""The Scout: a walking-home lamp that used to follow people through the park at night. One ducted ring, a hanging eye, eight call lights that fill in turn.
python enemy_scout.py [preview]"""
import sys, math; from enemy_mech import *
SEG = [f'seg{i}' for i in range(8)]; J = dict(body=(0, 0, 0), rotor=(0, 0, .015), eye=(0, 0, -.105), shade=(0, 0, .06), legs=(0, 0, -.03), **{s: (0, 0, 0) for s in SEG}); PAR = {b: None if b == 'body' else 'body' for b in J}
K = Kit('scout', {b: (PAR[b], J[b]) for b in PAR}, dict(shade=(0, 0, .5), eye=(0, 0, -.4), rotor=(0, 0, -.15))); S, L, C, B = K.shell, K.loft, K.cyl, K.box; Z = (0, 0, 1)
K.tint['shell'] = ((.84, .85, .86), .15, 0, .35, (.10, .105, .11)); K.tint['dark'] = ((.012, .013, .015), .18, .1, .35, (.10, .10, .11)); K.clean = .38  # the same white and black lacquer as the Sentinel
# duct: a wing section swept round, dark inside, white outside, split by the call lights
def duct(p, m, **k): K.lathe(p, (0, 0, 0), Z, 'body', m, n=48, **k)
duct([(.222, -.040), (.236, -.048), (.262, -.034), (.271, -.013), (.262, -.013), (.250, -.020), (.232, -.030)], 'shell'); duct([(.262, .013), (.271, .013), (.264, .036), (.243, .052), (.222, .046), (.232, .034), (.250, .024)], 'shell'); duct([(.222, .046), (.214, .0), (.222, -.040), (.228, -.038), (.262, -.012), (.262, .012), (.228, .044)], 'dark')
for i, s in enumerate(SEG): a = 90 - i * 45; K.ring((0, 0, 0), Z, .262, .0105, s, 'heat', n=9, m=6, a0=a - 19.5, a1=a + 19.5)
for i in range(8): t = math.radians(90 - i * 45 - 22.5); B((.267 * math.cos(t), .267 * math.sin(t), 0), (.010, .007, .015), 'body', 'steel', bevel=.002, rot=Matrix.Rotation(t, 3, 'Z'), small=True)
# struts, hub, rotor
for i in range(3): t = math.radians(30 + i * 120); C((.05 * math.cos(t), .05 * math.sin(t), -.018), (.222 * math.cos(t), .222 * math.sin(t), -.018), .0085, 'body', 'steel', r2=.0065, n=8)
K.lathe([(.030, -.055), (.050, -.040), (.054, -.010), (.046, .004), (.0, .004)], (0, 0, 0), Z, 'body', 'dark', n=24); K.lathe([(.030, -.010), (.034, .008), (.022, .026), (0, .030)], (0, 0, .016), Z, 'rotor', 'steel', n=18)
for i in range(7):
    t = 2 * math.pi * i / 7; M = Matrix.Rotation(t, 4, 'Z'); v = []
    for r, w, tw, h in ((.028, .017, .55, 0), (.09, .028, .42, .003), (.15, .031, .32, .004), (.205, .022, .24, .002)):
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v.append((r, sx * w * math.cos(tw) - sz * .0014 * math.sin(tw), .018 + h + sx * w * math.sin(tw) + sz * .0014))
    K.add(v, [(0, 1, 2, 3), (12, 15, 14, 13)] + [(j * 4 + k, j * 4 + (k + 1) % 4, (j + 1) * 4 + (k + 1) % 4, (j + 1) * 4 + k) for j in range(3) for k in range(4)], 'rotor', 'grey', xf=M)
# a carrying handle arched fore and aft over the ring, like a hand lamp's, with a lit bead at its crown; a pale fin behind says which way it looks
K.loft([(0, .240, .030, .020, .009, 3), (0, .205, .100, .017, .008, 3), (0, .110, .158, .015, .0085, 3), (0, 0, .176, .015, .009, 3), (0, -.110, .158, .015, .0085, 3), (0, -.205, .100, .017, .008, 3), (0, -.240, .030, .020, .009, 3)], 'shade', 'shell', nu=12, nv=26, up=(0, 0, 1)); K.tube([(0, .075, .168), (0, 0, .1765), (0, -.075, .168)], .0118, 'shade', 'accent', n=10, nv=8)
K.cyl((0, 0, .02), (0, 0, .172), .0075, 'shade', 'steel', n=10); K.lathe([(.012, 0), (.022, .012), (.022, .026), (.012, .036)], (0, 0, .070), Z, 'shade', 'glow', n=16); K.lathe([(.026, -.006), (.030, 0), (.026, .006)], (0, 0, .066), Z, 'shade', 'dark', n=18)
K.prism([(-.222, .045), (-.262, .052), (-.345, .150), (-.300, .146), (-.236, .096)], -.0045, .0045, 'shade', 'shell', bevel=.002)
# the eye: a hooded globe on a fork
C((-.078, 0, -.105), (.078, 0, -.105), .012, 'body', 'steel', n=10); [K.prism([(-.016, -.03), (.016, -.03), (.011, -.118), (-.011, -.118)], x - .005, x + .005, 'body', 'shell', bevel=.002) for x in (-.080, .080)]
K.ball((0, 0, -.105), .066, 'eye', 'dark', n=26); S([(0, -.060, -.105, .024, .024, 2), (0, -.030, -.105, .063, .063, 2), (0, 0, -.105, .073, .073, 2), (0, .034, -.105, .067, .067, 2)], 'eye', 'shell', arc=(-120, 120), th=.005, nu=22, nv=9, up=(0, 0, 1)); K.lathe([(.052, 0), (.054, .012), (.046, .020), (.041, .010)], (0, .054, -.105), (0, 1, 0), 'eye', 'steel', n=24); K.lathe([(.041, 0), (.041, .010), (.029, .019), (0, .024)], (0, .054, -.105), (0, 1, 0), 'eye', 'glow', n=22)
# three long feet, trailing like the legs of a crane fly
for i in range(3): t = math.radians(90 + 60 + i * 120); c, s = math.cos(t), math.sin(t); K.tube([(.225 * c, .225 * s, -.03), (.262 * c, .262 * s, -.085), (.272 * c, .272 * s, -.145), (.262 * c, .262 * s, -.205)], .0055, 'legs', 'dark', n=6, nv=12); K.ball((.262 * c, .262 * s, -.208), .010, 'legs', 'glow' if i == 1 else 'rubber', n=8)
K.groove((0, 0, .043), (0, 0, 1), (0, 0, .043), .4)
for i in range(4): t = math.radians(22.5 + i * 45); K.groove((0, 0, 0), (math.cos(t), math.sin(t), 0), (0, 0, .03), .4, .0008)
if __name__ == '__main__':
    if 'preview' in sys.argv: preview(K, 'scout_clay', (0, 40, 90, 180), c=(0, 0, -.05), ortho=.75, res=(560, 560)); sys.exit()
    build(K, 1024, 6500, 1400, scale=.6, dust=-9.)
