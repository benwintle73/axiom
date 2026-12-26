# What stands along the street of chapter 13: one line a house. Shared by wh_street (what is always there) and wh_dress (the four mornings).
# local coordinates of a house: x along its front from left to right, seen from the street; y up; z out of the wall. ground floor: P pier, W shop window, D shop door in a recess, S door to the stairs, G big doors, B wall with a window
from wh_kit import *
def house(id, side, z0, z1, h, mat, tint, trim, floor, n, up=1, shop=None, sign=None, **k): W = abs(z0 - z1); return dict(id=id, side=side, z0=z0, z1=z1, h=h, W=W, mat=mat, tint=tint, trim=trim, floor=floor, n=n, up=up, shop=shop, sign=sign, **k)
E, V = FRONTS['e'], FRONTS['w']; H_ = [
    house('hard', 'e', *E[0], 'brick', '#f2e6dc', '#2c4a3a', 'PWDWPSP', 5, 1, 'hard', 'hardware', aw='#3c5a46', corn='brick'), house('flat1', 'e', *E[1], 'brickb', '#ffffff', '#4a3a30', 'PBSBP', 4, 2, None, None, esc=1, corn='metal', stoop=1), house('book', 'e', *E[2], 'clap', '#b8c4c0', '#e8e2d2', 'PWDP', 2, 1, 'book', 'books', aw='#33465e', corn='wood'),
    house('pharm', 'e', *E[3], 'brickp', '#f4ece0', '#d8ddd2', 'PWDWPSP', 5, 2, 'pharm', 'pharmacy', corn='stone', corner=1), house('laun', 'e', *E[4], 'clap', '#d8cfae', '#50707e', 'PWDWP', 4, 1, 'laun', 'laundry', aw='#5c86a0', corn='wood'), house('hotel', 'e', *E[5], 'brick', '#d8c4b8', '#5a2e28', 'PBPSPBP', 5, 2, None, None, arch=1, esc=1, corn='metal', stoop=1),
    house('barn', 'e', *E[6], 'brickb', '#f0d8cc', '#7a2c26', 'PGPGPSP', 5, 1, None, None, arch=1, corn='brick'), house('flat2', 'e', *E[7], 'brickp', '#e8d8c8', '#6a5a48', 'PBSBP', 4, 2, None, None, corn='brick', stoop=1),
    house('shoe', 'w', *V[0], 'brickb', '#f8e8dc', '#5a4030', 'PWDWPSP', 4, 2, 'shoe', 'shoe', aw='#7a4a34', corn='metal'), house('cafe', 'w', *V[1], 'clap', '#a8b49c', '#efe9d9', 'PWDWP', 4, 1, 'cafe', None, aw='#8c3a30', corn='wood'), house('nook', 'w', *V[2], 'brick', '#e8d0c4', '#38424e', 'PWDP', 3, 2, 'plain', None, corn='metal'),
    house('groc', 'w', *V[3], 'brickp', '#ead9c6', '#2f5a4a', 'PWDWP', 4, 1, 'groc', None, aw='#4c7a5a', corn='brick', corner=1), house('flat3', 'w', *V[4], 'brick', '#ffffff', '#ded6c4', 'PBSBPBSBP', 6, 2, None, None, esc=2, corn='stone', stoop=1), house('wood', 'w', *V[5], 'clap', '#8fa3a8', '#ece6d6', 'PWDWPSP', 5, 1, 'plain', None, corn='wood'),
    house('hall3', 'w', *V[6], 'brickb', '#e4c8ba', '#c9b88e', 'PBPWDWP', 4, 2, 'plain', None, arch=1, corn='stone'), house('low', 'w', *V[7], 'clap', '#c79a78', '#f0e6d4', 'PWDSP', 3, 1, 'plain', None, corn='wood')]
BAK = dict(id='bake', side='s', z0=0, z1=0, h=6.4, W=12., mat='brick', tint='#f6e4d6', trim='#e9dfc8', floor='PWDWP', n=4, up=1, shop='bake', sign='bakery', aw='#b4543c', corn='brick')
WID = dict(P=.55, D=1.5, S=1.5, G=3.3)
def parts(b):  # [(letter, x0, x1)]
    f = b['floor']; free = b['W'] - sum(WID.get(c, 0) for c in f); k = free / max(1, sum(c in 'WB' for c in f)); x, o = 0., []
    for c in f: w = WID.get(c, k); o.append((c, x, x + w)); x += w
    return o
TOP = 4.0  # shop front and sign end here
def windows(b):  # upper floors: (x0, x1, y0, y1)
    n, u, h = b['n'], b['up'], b['h']; st = (h - .95 - TOP) / u; w = min(1.15, b['W'] / n * .52); hh = min(1.95, st * .68); return [(b['W'] * (i + .5) / n - w / 2, b['W'] * (i + .5) / n + w / 2, TOP + st * j + st * .22, TOP + st * j + st * .22 + hh) for j in range(u) for i in range(n)]
def put(M, Q, b, bake=None):  # from the house to the street
    s = b['side']; at, yaw = {'e': ((SX + 12, 0, min(b['z0'], b['z1'])), -P2), 'w': ((SX - 12, 0, max(b['z0'], b['z1'])), P2), 's': ((SX + 6, 0, 0), np.pi)}[s]; M.merge(Q, at, yaw); return M
def chunk(b): return 's' if (b['z0'] + b['z1']) / 2 > -34 else 'm' if (b['z0'] + b['z1']) / 2 > -78 else 'n'
