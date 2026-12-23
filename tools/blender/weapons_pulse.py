# Pulse grenade: two white ceramic domes clamped round a copper winding, with a ring of light that counts down. Sits in the palm like a stone.
from weapons_lib import *
import weapons_lib as W


def build():
    W.BURNS[:] = [(0, -44, 0, 26)]; Y = (0, 1, 0)
    for s in (-1, 1):
        lathe('dome', (0, 0, 0), (0, s, 0), [(9, 30.5), (13, 32.5), (20, 32), (28, 28.6), (35, 22), (39, 14)], 'ceramic', 36, 1, 2, ang=40); lathe('eye', (0, 38 * s, 0), (0, s, 0), [(0, 13), (3.4, 13), (4.4, 11), (2.8, 8), (2.8, 0.1)], 'gunmetal', 30, .5, 1)
        for k in range(3): a = 2 * math.pi * k / 3 + .5; box('clamp', (31.6 * math.cos(a), 0, 31.6 * math.sin(a)), (5, 30, 9), 'gunmetal', 1.6, 2, rot=(0, -math.degrees(a), 0)) if s > 0 else None
    for y in (-5.4, 5.4): lathe('coil', (0, y, 0), Y, [(-2, 28), (-1, 29.6), (1, 29.6), (2, 28)], 'copper', 36, .3, 1)
    lathe('waist', (0, -9, 0), Y, [(0, 27.4), (18, 27.4)], 'dark', 32, 0); lathe('light', (0, 0, 0), Y, [(-1.7, 27), (-1.7, 30.2), (1.7, 30.2), (1.7, 27)], 'black', 36, .3, 1, 'light')
    cyl('pin', (0, 41, 0), (0, 47, 0), 5, 'paint', 18, 1)
    L = Sheet(-60, 60, -60, 60, True); R = Sheet(-60, 60, -60, 60)
    for s in (L, R): s.text(14, 4, 'EMP', 6.4, s.PNT); s.text(14, -4, '6 m', 4.4, s.PNT); s.poly([(-30, 5), (-26, 5), (-30, -5), (-34, -5)], s.YEL); s.poly([(-24, 5), (-20, 5), (-24, -5), (-28, -5)], s.YEL)
    return {'L': L.save('pg_L'), 'R': R.save('pg_R')}
