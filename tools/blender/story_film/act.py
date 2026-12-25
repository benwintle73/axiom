# what the two do. Everything in the world's own axes: they face +y (the river), +x is their right hand
GX, GY, GZ = 2.62, -91.3, 1.2; KS = .90; BX, BY = GX - .80, GY + .04
for o in RO:
    if o.type == 'MESH' and o.name.startswith('skin'): o.hide_render = o.name != 'skin'
    elif o.type == 'MESH': o.hide_render = True
sk = [o for o in RO if o.name == 'skin'][0]; gm = glow('eye', (.30, .72, 1), 9, 10.9)
for i, m in enumerate(sk.data.materials): sk.data.materials[i] = gm if m and m.name.startswith('glow') else rm_
rb.inputs['Coat Weight'].default_value = .35; rb.inputs['Coat Roughness'].default_value = .12
boy.matrix_world = Matrix.Translation((BX, BY, GZ)) @ Matrix.Scale(KS, 4); bo.matrix_world = boy.matrix_world.copy(); rob.matrix_world = Matrix.Translation((GX, GY, GZ)) @ rob.matrix_world; bpy.context.view_layer.update()
class Doll:
    def __init__(s, o):
        s.o = o; s.R = {b.name: b.matrix_local.copy() for b in o.data.bones}; s.ap = {b.name: b.parent.name if b.parent else None for b in o.data.bones}; s.p = {b: PAR.get(b, 'head' if b[:3] == 'eye' else None) if (PAR.get(b) or 'head') in s.R else None for b in s.R}; s.ord = []
        while len(s.ord) < len(s.R): s.ord += [b for b in s.R if b not in s.ord and (s.p[b] is None or s.p[b] in s.ord)]
        s.ap or 0; s.W = o.matrix_world.copy(); s.Q = {}; [setattr(p, 'rotation_mode', 'QUATERNION') for p in o.pose.bones]
    def rest(s, b): return (s.W @ s.R[b]).translation
    def solve(s, turn, off=V(), hide=()):  # turn[b](head, carried) -> world rotation put on top of what the parent brings
        M = {}; todo = list(s.ord); s.P = {}
        for b in todo:
            p = s.p[b]; C = (M[p] @ (s.W @ s.R[p]).inverted()) if p else Matrix.Translation(off); K = C @ s.W @ s.R[b]; h = K.translation.copy(); q = turn[b](h, C) if b in turn else None; D = K
            if q is not None: D = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ K
            if b in hide: D = D @ Matrix.Scale(.0001, 4)
            M[b] = D; s.P[b] = h; 
        for b in todo: a = s.ap[b]; s.o.pose.bones[b].matrix_basis = ((M[a] @ (s.W @ s.R[a]).inverted() @ s.W @ s.R[b]) if a else s.W @ s.R[b]).inverted() @ M[b]
        return s
def eul(x=0, y=0, z=0): return lambda h, C: Euler((math.radians(x), math.radians(y), math.radians(z))).to_quaternion()
def limb(D, a, b, c, goal, pole, end=None):  # two bones to a point, the elbow towards pole
    st = {}; la, lb = (D.rest(b) - D.rest(a)).length, (D.rest(c) - D.rest(b)).length
    def up(h, C): d = goal - h; L = min(d.length, (la + lb) * .999); u = d.normalized(); x = (la * la - lb * lb + L * L) / (2 * L); y = math.sqrt(max(0, la * la - x * x)); w = (pole - u * pole.dot(u)).normalized(); e = h + u * x + w * y; st['g'] = h + u * L; return (C.to_3x3().normalized() @ (D.rest(b) - D.rest(a))).rotation_difference(e - h)
    def lo(h, C): return (C.to_3x3().normalized() @ (D.rest(c) - D.rest(b))).rotation_difference(st['g'] - h)
    r = {a: up, b: lo}
    if end: r[c] = end
    return r
def ease(t, a, b): return ss((t - a) / (b - a))
B_, K_ = Doll(rob), Doll(boy); GONE = ('gun', 'long', 'mag', 'shield', 'plate', 'mast', 'drum', 'bib', 'padL', 'padR', 'cuisL', 'cuisR')
print('PARENTS', B_.ap)
def play(t):
    si = math.sin; br = si(t * 1.7); look = ease(t, 3.0, 4.4) * (1 - ease(t, 7.6, 9.0)); fear = ease(t, 10.6, 11.6); look2 = ease(t, 17.6, 19.4); rl = ease(t, 3.9, 5.4) * (1 - ease(t, 7.8, 9.2)) + ease(t, 15.4, 18.2); jolt = ease(t, 14.4, 14.55) * (1 - ease(t, 14.6, 15.6))
    H = V((GX - .375, GY + .05, GZ + .905 + .004 * si(t * .9)))  # where the hands meet
    r = {'hips': eul(0, 0, 0), 'chest': eul(-1 - jolt * 2, 0, 3 * rl), 'neck': eul(-4 * rl, -4 * rl, 12 * rl), 'head': eul(3 - 19 * rl + 3 * jolt, -7 * rl, 30 * rl + 1.2 * si(t * .5) * (1 - fear))}
    r |= limb(B_, 'uarmL', 'farmL', 'handL', H, V((-.35, -1, .1))); r |= limb(B_, 'uarmR', 'farmR', 'handR', B_.rest('uarmR') + V((.075, .035, -.505)), V((.3, -1, 0)))
    B_.solve(r, hide=GONE)
    sw = .012 * si(t * .62) - .02 * fear; off = V((sw, 0, -.006 * abs(si(t * .62)))); k = {'hips': eul(0, 0, 2 * si(t * .62)), 'chest': eul(1.2 * br * .4 - 3 * fear, 1.5 * si(t * .62), -5 * look - 5 * look2), 'neck': eul(5 * look + 6 * look2, 0, -10 * (look + look2)), 'head': eul(9 + 15 * (look + look2) - 3 * fear, 3 * (look + look2), -34 * look - 38 * look2 + 9 * fear * (1 - look2) * si(t * 1.1))}
    fing = lambda h, C: Quaternion()
    k |= limb(K_, 'uarmR', 'farmR', 'handR', H + V((-.045, -.005, -.035)), V((.2, -.5, -1))); k |= limb(K_, 'uarmL', 'farmL', 'handL', K_.rest('uarmL') + V((-.055, .03 + .05 * fear, -.325 + .05 * fear)), V((-.4, -1, 0)))
    for s_, x in (('L', -1), ('R', 1)): k |= limb(K_, 'thigh' + s_, 'shin' + s_, 'foot' + s_, V((BX + x * .075, BY + .02 * x, K_.rest('foot' + s_).z)), V((x * .12, 1, 0)))
    K_.solve(k, off)
