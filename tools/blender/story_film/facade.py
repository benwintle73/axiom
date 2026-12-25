# a night facade: glass one can see into, room by room, written as arithmetic that turns itself into nodes
def facade(i):
    m, g, b = mat(f'facade{i}')
    class X:
        def __init__(s, v): s.v = v
        def o(s, op, *r): return X(g.m(op, s.v, *[q.v if isinstance(q, X) else float(q) for q in r]))
        def __add__(s, r): return s.o('ADD', r)
        __radd__ = __add__
        def __mul__(s, r): return s.o('MULTIPLY', r)
        __rmul__ = __mul__
        def __sub__(s, r): return s.o('SUBTRACT', r)
        def __rsub__(s, r): return X(g.m('SUBTRACT', float(r), s.v))
        def __truediv__(s, r): return s.o('DIVIDE', r)
        def __rtruediv__(s, r): return X(g.m('DIVIDE', float(r), s.v))
        def __gt__(s, r): return s.o('GREATER_THAN', r)
        def __lt__(s, r): return s.o('LESS_THAN', r)
        def __neg__(s): return s * -1.
    fl = lambda x: x.o('FLOOR'); mn = lambda a, b: a.o('MINIMUM', b); mx = lambda a, b: a.o('MAXIMUM', b); ab = lambda a: a.o('ABSOLUTE'); sel = lambda c, a, b: c * a + (1 - c) * b; ex = lambda a: a.o('EXPONENT'); md = lambda a, b: a.o('FLOORED_MODULO', b); sn = lambda a: a.o('SINE')
    val = lambda q: q.v if isinstance(q, X) else float(q)
    def h1(a, b, c): v = g.n('CombineXYZ', {0: val(a * 1.13 + .5 if isinstance(a, X) else a), 1: val(b * 1.07 + .5 if isinstance(b, X) else b), 2: val(c * 3.7 + .5)}); return X(g.n('TexWhiteNoise', {0: v.outputs[0]}, noise_dimensions='3D').outputs[0])
    def rgb(a, b, c): return [q if isinstance(q, X) else q for q in (a, b, c)]
    def cm(k, a, b): return [sel(k, p, q) for p, q in zip(a, b)]  # k ? a : b, or a mix
    def cs(a, k): return [p * k for p in a]
    at = lambda n, o='Fac': g.n('Attribute', attribute_name=n).outputs[o]; Seed, Style, Mid, Top = [X(at(k)) for k in ('seed', 'style', 'mid', 'top')]; uv = g.n('SeparateXYZ', {0: at('uvm', 'Vector')}); x, z = X(uv.outputs[0]), X(uv.outputs[1]); T = X(g.time())
    s0, s1 = Style < .5, (Style > .5) * (Style < 1.5); shop = z < 9.; ns = 1 - shop
    bay = sel(shop, 4.6, sel(s0, 1.55, sel(s1, 3.3, 2.4))); fh = sel(shop, 9., sel(s0, 3.9, 3.15)); cx, cz = fl(x / bay), fl(z / fh); fx, fz = x / bay - cx, z / fh - cz
    mxx = sel(shop, .05, sel(s0, .035, sel(s1, .13, .16))); z0 = sel(shop, .04, sel(s0, .10, sel(s1, .06, .24))); z1 = sel(shop, .62, sel(s0, .95, sel(s1, .86, .84)))
    geo = g.n('NewGeometry'); N = g.n('SeparateXYZ', {0: geo.outputs['Normal']}); nx, ny, nz = [X(q) for q in N.outputs]; I = g.n('SeparateXYZ', {0: geo.outputs['Incoming']}); ix, iy, iz = [-X(q) for q in I.outputs]
    win = (fx > mxx) * (fx < 1 - mxx) * (fz > z0) * (fz < z1) * (ab(nz) < .5) * (z < Top - .8); win = win * (1 - s1 * ns * mx(ab(fx - .5) < .02, ab(fz - .30) < .012))
    tone = h1(Seed, 1., 2.) * .30 + .06; warmw = h1(Seed, 4., 2.) < .5; brick = s1 * (h1(Seed, 9., 2.) < .3); wall = [tone * sel(brick, c2, sel(warmw, c0, c1)) for c0, c1, c2 in ((1., .86, 1.), (.93, .93, .62), (.84, 1., .44))]; wall = cm(s0, (.05, .055, .065), wall); P = g.n('TexNoise', {'Vector': geo.outputs['Position'], 'Scale': .35}); wall = cs(wall, X(P.outputs[0]) * .5 + .6)
    # who is up; what goes dark goes street by street, and after that all of it
    gate = 9.35 + Mid * 1.75 + h1(fl(cx * .5), fl(cz / 4), Seed + 2) * .55; dead = T > gate; red = T > 14.4 - h1(cx, cz, Seed) * .02
    zone = h1(fl(cx / 7), cz, Seed); own = h1(cx, cz, Seed + 5); lit = sel(shop, own < .62, sel(s0, mx((zone < .20) * (own < .86), own < .05), sel(s1, own < .30, own < .36))); lit = sel(red, own < .93, lit * (1 - dead))
    # look into the room: t along the wall = up x N = (-ny, nx)
    L = mx((nx * nx + ny * ny).o('SQRT'), .01); dx = (ix * -ny + iy * nx) / L; dy = iz; D = mx(-(ix * nx + iy * ny), .05); wide = bay * sel(s0 * ns, 4., 1.); dep = sel(shop, 7., 4.6); px = sel(s0 * ns, md(x + Seed, bay * 4), fx * bay); pz = fz * fh
    dxs = sel(ab(dx) < .001, .001, dx); dys = sel(ab(dy) < .001, .001, dy); tb = dep / D; ts = sel(dxs > 0, wide - px, -px) / dxs; tv = sel(dys > 0, fh - .25 - pz, .02 - pz) / dys; tv = mx(tv, 0.); th = mn(tb, mn(ts, tv)); qx, qy, qz = px + th * dx, pz + th * dy, th * D
    a, bb = h1(cx, cz, Seed + 11), h1(cx, cz, Seed + 12); lx, ly, lz = wide * (a * .4 + .3), fh * sel(s0, .92, bb * .3 + .55), dep * (bb * .3 + .35); isv = (tv < tb) * (tv < ts); isb = (tb < ts) * (tb < tv); up = dys > 0
    wc = [sel(isv, sel(up, u, d), w) for u, d, w in zip((.8, .78, .74), (.28, .20, .14), (a * .28 + .52, bb * .14 + .49, h1(cx, cz, Seed + 13) * .21 + .44))]
    dd2 = (lx - qx) * (lx - qx) + (ly - qy) * (ly - qy) + (lz - qz) * (lz - qz); lum = 1.4 / (dd2 * sel(s0, .12, .30) + .35); panel = s0 * isv * up * (md(qz, 1.8) < .35) * (md(qx, 3.) < 2.2); lum = sel(panel, 7., lum); lum = sel(shop, 2.2 / (dd2.o('SQRT') * .35 + .6), lum)
    hh = h1(fl(qx / .7), cz * 7 + cx, Seed + 21); wc = cs(wc, sel(isb * (qy < hh * hh * 1.5 + .5), .22, 1.)); pic = isb * (1 - s0) * (qy > 1.3) * (qy < 2.) * (ab(qx - wide * (a * .5 + .25)) < .45); wc = cm(pic, [(a + .2) * .7, .21, (bb + .2) * .7], wc)
    cool = sel(h1(cz, 3., Seed) < .55, .85, .2); tint = cm(s0, cm(cool, (.80, .92, 1.), (1., .80, .56)), cm(a, (1., .78, .52), (1., .56, .24))); tint = cm((1 - s0) * (bb < .07), (.28, .44, .8), tint); tint = cm(shop, cm(a, (1., .88, .74), (1., .70, .40)), tint)
    cur = h1(cx, cz, Seed + 31) * (1 - s0) * ns; e = mn(fx - mxx, 1 - mxx - fx) / (1 - mxx * 2); full = cur > .72; side = (cur > .30) * (1 - full) * (e < (cur + .3) * .16); bl = s0 * ns * (h1(cx, cz, Seed + 32) < .35) * (fz > 1 - a * .55)
    lum = sel(full, ex(e * -3.) * .35 + .55, sel(side, lum * .5, sel(bl, .42, lum))); wc = cm(full, cs((.8, .66, .5), sn(x * 38) * .25 + .75) if False else [ (sn(x * 38) * .25 + .75) * k for k in (.8, .66, .5)], cm(side, [(sn(x * 52) * .3 + .7) * k for k in (.7, .62, .52)], cm(bl, (.7, .7, .7), wc)))
    lev = sel(s0, .85, own * a * 5.75 + .45) * sel(shop, .8, 1.); tint = cm(red, (1., .030, .012), tint); lev = sel(red, (sn((T - 14.4) * 2.4) * .07 + .93) * 1.32, lev); lum = sel(red, mx(lum, .5), lum); wc = cm(red, (.75, .75, .75), wc)
    k = lum * lev * win * lit * .90; em = g.n('CombineColor', {n: val(p * q * k) for n, (p, q) in enumerate(zip(wc, tint))}); bc = g.n('CombineColor', {n: val(sel(win, d, w)) for n, (d, w) in enumerate(zip((.012, .015, .018), wall))})
    g.L.new(bc.outputs[0], b.inputs['Base Color']); g.put(b.inputs['Roughness'], val(sel(win, .04, .6))); g.L.new(em.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; return haze(m, g)
