# helpers every look script uses; put in front of each by play.sh
def node(m, c, x, y, **p):
    e = ME.create_material_expression(m, c, x, y); [e.set_editor_property(k, v) for k, v in p.items()]; return e
def link(a, ao, b, bi):
    if ME.connect_material_expressions(a, ao, b, bi): return
    ins = [str(q) for q in ME.get_material_expression_input_names(b)]; c = [q for q in ins if bi and bi.lower() in q.lower()] or ins[:1]
    if any(ME.connect_material_expressions(a, o, b, q) for q in c for o in (ao, '')): return
    print('NOPIN', a.get_name(), ao, b.get_name(), bi, ins)
class Latest(dict):  # a material made in an earlier session: the newest version saved
    def __missing__(self, n):
        k = 0
        while EA.does_asset_exist(f'/Game/Street/Mat/{n}_v{k}'): k += 1
        if not k: raise KeyError(n)
        self[n] = EA.load_asset(f'/Game/Street/Mat/{n}_v{k - 1}'); return self[n]
CUR = globals().get('CUR', Latest())
def fresh(n):
    k = 0  # never delete a material that is in use: the engine then rebuilds everything that hung on it
    while EA.does_asset_exist(f'/Game/Street/Mat/{n}_v{k}'): k += 1
    a = AT.create_asset(f'{n}_v{k}', '/Game/Street/Mat', U.Material, U.MaterialFactoryNew()); CUR[n] = a; return a
def custom(m, code, ins, out=U.CustomMaterialOutputType.CMOT_FLOAT3, more=(), x=-300, y=0):
    e = node(m, U.MaterialExpressionCustom, x, y, code=code, output_type=out, description='c'); L = []
    for n in ins: i = U.CustomInput(); i.set_editor_property('input_name', n); L.append(i)
    e.set_editor_property('inputs', L)
    if more: O = []; [(lambda o: (o.set_editor_property('output_name', n), o.set_editor_property('output_type', t), O.append(o)))(U.CustomOutput()) for n, t in more]; e.set_editor_property('additional_outputs', O)
    for n, (a, ao) in ins.items(): link(a, ao, e, n)
    return e
MP = U.MaterialProperty; F1, F2, F3, F4 = (getattr(U.CustomMaterialOutputType, 'CMOT_FLOAT%d' % i) for i in (1, 2, 3, 4))
def scalar(m, n, v, y=0): return node(m, U.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=v)
def tobj(m, n, y=0, st=None): t = EA.load_asset('/Game/Street/Tex/' + n); e = node(m, U.MaterialExpressionTextureObject, -900, y, texture=t); return e
ST = U.MaterialSamplerType; BASE_W = '/Engine/EngineResources/WhiteSquareTexture'
def par(m, n, t, st, y):
    e = node(m, U.MaterialExpressionTextureSampleParameter2D, -1400, y, parameter_name=n, texture=EA.load_asset(t), sampler_type=st); uv = node(m, U.MaterialExpressionTextureCoordinate, -1900, y); f = flip(m, uv, y=y); link(f, '', e, 'UVs'); return e
def vec(m, n, v, y): return node(m, U.MaterialExpressionVectorParameter, -1400, y, parameter_name=n, default_value=U.LinearColor(*v))
def lc(a): return a.light_component if isinstance(a, U.DirectionalLight) else a.point_light_component if isinstance(a, U.PointLight) else a.spot_light_component
LT = {'L_' + l['id']: l for l in S['lights']}
def bring(t):  # a picture already in and unchanged is left alone: bringing it in twice can hang the editor
    f = '/work/proj/Content/' + str(t.destination_path)[6:] + '/' + str(t.destination_name) + '.uasset'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(str(t.filename)): AT.import_asset_tasks([t])
STATE1 = dict(time=(12.3, 0, 0, 0), gust=(.35, .8, .3, 0), outBox=(0, 0, 0, 0), outCut=(1000, 0, 0, 0)) # chapter 1; stills are taken in a light wind, with every tower alight
def numbers(**kw):  # the numbers of the game, one collection that the link writes every frame (C++: State). The hospital fills the same one from look/ch0.py
    p = '/Game/Street/Dyn/MPC_State'; c = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset('MPC_State', '/Game/Street/Dyn', U.MaterialParameterCollection, U.MaterialParameterCollectionFactoryNew()); L = list(c.get_editor_property('vector_parameters')); have = {str(q.get_editor_property('parameter_name')) for q in L}; new = [k for k in kw if k not in have]
    for k in new: q = U.CollectionVectorParameter(); q.set_editor_property('parameter_name', k); q.set_editor_property('default_value', U.LinearColor(*kw[k])); L.append(q)
    if new: c.set_editor_property('vector_parameters', L); EA.save_loaded_asset(c) # only what is missing: materials know a number by a hidden name, which must not change
    return c
def num(m, c, n, y=0): return node(m, U.MaterialExpressionCollectionParameter, -1400, y, collection=c, parameter_name=n)
def flip(m, uv, x=-1650, y=0):  # upside-down pictures, in the engine's own nodes: through a custom() Nanite cannot tell the exact slope, guesses it across an edge and reads the whole sheet averaged into one bright colour
    a = node(m, U.MaterialExpressionComponentMask, x - 180, y, r=True, g=False, b=False, a=False); b = node(m, U.MaterialExpressionComponentMask, x - 180, y + 60, r=False, g=True, b=False, a=False); o = node(m, U.MaterialExpressionOneMinus, x - 90, y + 60); f = node(m, U.MaterialExpressionAppendVector, x, y)
    link(uv, '', a, ''); link(uv, '', b, ''); link(b, '', o, ''); link(a, '', f, 'A'); link(o, '', f, 'B'); return f
