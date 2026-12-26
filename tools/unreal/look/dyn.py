# the moving meshes and hands, and names on the lamps so the game can find them. After dynmat.py, in the same editor
import time as _t; t0 = _t.time(); ts = []
for d in DJ['list']:
    if d['key'] == 'hand' or d.get('joints'): continue
    f = f"/work/proj/Content/Street/Dyn/{d['key']}.uasset"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(f"/work/pack/dyn/{d['key']}.glb"): continue # already in, unchanged
    t = U.AssetImportTask(); t.filename = f"/work/pack/dyn/{d['key']}.glb"; t.destination_path = '/Game/Street/DynIn/' + d['key']; t.automated = True; t.save = False; t.replace_existing = True; ts.append((d, t))
AT.import_asset_tasks([t for _, t in ts]); SMS = U.get_editor_subsystem(U.StaticMeshEditorSubsystem); bad = 0; print('imported', round(_t.time() - t0))
for d, t in ts:
    a = next((a for a in (EA.load_asset(str(p)) for p in EA.list_assets('/Game/Street/DynIn/' + d['key'], True)) if isinstance(a, U.StaticMesh)), None)
    if not a: print('NOMESH', d['key']); bad += 1; continue
    b = a.get_bounding_box(); w = [d['min'][0], d['min'][2], d['min'][1]]; g = [b.min.x / 100, b.min.y / 100, b.min.z / 100]
    if max(abs(p - q) for p, q in zip(w, g)) > .02: print('AXES?', d['key'], [round(v, 3) for v in w], [round(v, 3) for v in g]); bad += 1
    a.set_material(0, inst(d['mat'], d['key'])); solid = not d['mat']['transparent']; nn = a.get_editor_property('nanite_settings'); nn.enabled = solid and d['tris'] > 400 and not d['key'].startswith(('i_small', 'i_alive', 'w_home')); SMS.set_nanite_settings(a, nn, True); p = f"{DP}/{d['key']}"
    if EA.does_asset_exist(p): EA.delete_asset(p)
    if not EA.rename_asset(a.get_path_name(), p): print('NORENAME', d['key']); bad += 1
def bend(h): # what has joints: the hand, and in other chapters people, cables, a sleeve. One file per level of detail
    k = h['key']; f = f"/work/proj/Content/Street/Dyn/{k}.uasset"
    if k != 'hand' and os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(f"/work/pack/dyn/{k}.glb"): return
    t = U.AssetImportTask(); t.filename = f'/work/pack/dyn/{k}.glb'; t.destination_path = '/Game/Street/DynIn/' + k; t.automated = True; t.save = False; t.replace_existing = True; AT.import_asset_tasks([t]); L = [EA.load_asset(str(p)) for p in EA.list_assets('/Game/Street/DynIn/' + k, True)]; print(k, [(type(a).__name__, a.get_name()) for a in L]); sk = next((a for a in L if isinstance(a, U.SkeletalMesh)), None)
    if not sk: print('NOSKIN', k); return
    mm = sk.get_editor_property('materials'); x = mm[0]; x.set_editor_property('material_interface', inst(h['mat'], k)); mm[0] = x; sk.set_editor_property('materials', mm); print(k, 'wears', [q.material_interface.get_name() for q in sk.get_editor_property('materials')])
    if EA.does_asset_exist(f'{DP}/{k}'): EA.delete_asset(f'{DP}/{k}')
    EA.rename_asset(sk.get_path_name(), f'{DP}/{k}')
[bend(d) for d in DJ['list'] if d['key'] == 'hand' or d.get('joints')]
for k in DJ.get('cards', {}): # steam, snow, dust: heaps of cards that their materials move (look/ch0.py). Texture coordinates carry their seeds, so they are kept exact
    t = U.AssetImportTask(); t.filename = f'/work/pack/dyn/card_{k}.glb'; t.destination_path = '/Game/Street/DynIn/card_' + k; t.automated = True; t.save = False; t.replace_existing = True; AT.import_asset_tasks([t]); a = next((a for a in (EA.load_asset(str(p)) for p in EA.list_assets('/Game/Street/DynIn/card_' + k, True)) if isinstance(a, U.StaticMesh)), None)
    if not a: print('NOMESH card', k); bad += 1; continue
    bs = SMS.get_lod_build_settings(a, 0); bs.set_editor_property('use_full_precision_u_vs', True); bs.set_editor_property('remove_degenerates', False); bs.set_editor_property('generate_lightmap_u_vs', False); SMS.set_lod_build_settings(a, 0, bs); print('card', k, 'uv sets', SMS.get_num_uv_channels(a, 0), 'corners', SMS.get_number_verts(a, 0)); p = f'{DP}/card_{k}'
    if EA.does_asset_exist(p): EA.delete_asset(p)
    EA.rename_asset(a.get_path_name(), p)
n = 0
for a in actors('L_'): a.set_editor_property('tags', ['lamp:' + a.get_actor_label()[2:]]); n += 1
[ACT.destroy_actor(a) for p in ('B_', 'bot_', 'FX_', 'SMK_', 'RAIN_', 'CAM_') for a in actors(p)]
print('lamps', n, 'bad', bad, LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'DYN DONE', round(_t.time() - t0))
