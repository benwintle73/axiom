# Chapter 2: how the left hand holds the clicker (src/weapons/clicker.js, GRASP). Needs bpy. Prints palm place and finger poses for a 58 x 19 x 108 mm case.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weapons_grasp as GG
from weapons_grasp import *
reset()
box = lambda n, c, d, b: bevel(new(n, [(c[0]+sx*d[0]/2, c[1]+sy*d[1]/2, c[2]+sz*d[2]/2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], 'dark'), b, 3)
F = Field([box('b', (0, 0, 0), (58, 19, 108), 4), box('btn', (-8, -12, -34), (30, 7, 28), 1)], (0, 0, 0), (85, 80, 95)); l0 = GG.lims
GG.lims = lambda n: [(-28, 40), (-38, 30), (-14, 62), (-22, 74)] if n == 'thumb' else l0(n)
a = math.radians(54); M = basis((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-6, 9.5, -50), (2, 58, -15)); M = seat(F, M, (2, 3, 2, 1, 1, 1), 1.2, .1); M[2, 3] -= 22 # flat on the back, then held 22 mm further out
print(json.dumps(export(M, solve(F, M, {'thumb': (-11, -20, -34)}, 1.)[0])))
