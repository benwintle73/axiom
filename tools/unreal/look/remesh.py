# pieces of the street that were remade after the pack was built: take the new shape, keep the material and the place in the level
import glob
for f in glob.glob('/work/send/mesh/*.glb'):
    n = os.path.basename(f)[:-4]; sm = next(U.AssetRegistryHelpers.get_asset(a) for a in U.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Street/Mesh', recursive=True) if str(a.asset_name) == n and str(a.asset_class_path.asset_name) == 'StaticMesh')
    m = sm.get_material(0); b = sm.get_bounding_box(); t = U.AssetImportTask(); t.filename = f; t.destination_path = '/Game/Street/Mesh'; t.automated = True; t.save = False; t.replace_existing = True; AT.import_asset_tasks([t])
    sm = next(U.AssetRegistryHelpers.get_asset(a) for a in U.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Street/Mesh', recursive=True) if str(a.asset_name) == n and str(a.asset_class_path.asset_name) == 'StaticMesh'); q = sm.get_editor_property('nanite_settings'); q.enabled = True; U.get_editor_subsystem(U.StaticMeshEditorSubsystem).set_nanite_settings(sm, q, True); sm.set_material(0, m); a = sm.get_bounding_box(); print('REMESH', n, m.get_name(), sm.get_num_triangles(0), b.min, a.min)
print(EA.save_directory('/Game/Street', only_if_is_dirty=True), 'REMESH DONE')
