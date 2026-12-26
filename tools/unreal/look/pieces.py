# street pieces that came again (send/mesh): brought in over the old ones, materials and Nanite as they were
SMS = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
for f in sorted(os.listdir('/work/send/mesh')):
    n = f[:-4]; act = [a for a in ACT.get_all_level_actors() if a.get_actor_label() == n and isinstance(a, U.StaticMeshActor)]
    if not act: print('no piece', n); continue
    sm = act[0].static_mesh_component.static_mesh; mt = sm.get_material(0); b0 = sm.get_num_triangles(0); path = str(sm.get_path_name()).split('/StaticMeshes')[0].rsplit('/', 1)[0]
    t = U.AssetImportTask(); t.filename = '/work/pack/mesh/' + f; t.destination_path = path; t.automated = True; t.save = False; t.replace_existing = True; AT.import_asset_tasks([t])
    sm = act[0].static_mesh_component.static_mesh; ns = sm.get_editor_property('nanite_settings'); ns.enabled = True; SMS.set_nanite_settings(sm, ns, True); sm.set_material(0, mt); print(n, b0, '->', sm.get_num_triangles(0), mt.get_name(), path)
print(LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'PIECES DONE')
