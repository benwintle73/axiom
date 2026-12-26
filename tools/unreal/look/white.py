# 5.9 refuses a colour texture on a linear sampler: the empty ORM slot gets a white of its own
import struct, zlib
f = '/work/pack/T_white_linear.png'; row = b'\0' + b'\xff' * 48; k = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
open(f, 'wb').write(b'\x89PNG\r\n\x1a\n' + k(b'IHDR', struct.pack('>IIBBBBB', 16, 16, 8, 2, 0, 0, 0)) + k(b'IDAT', zlib.compress(row * 16)) + k(b'IEND', b''))
t = U.AssetImportTask(); t.filename = f; t.destination_path = '/Game/Street/Tex'; t.automated = True; t.save = True; t.replace_existing = True; AT.import_asset_tasks([t])
w = EA.load_asset('/Game/Street/Tex/T_white_linear'); w.set_editor_property('srgb', False); w.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_MASKS); EA.save_loaded_asset(w)
def feeders(e, seen):
    if e and e not in seen:
        seen.append(e)
        for q in ME.get_inputs_for_material_expression(m, e): feeders(q, seen)
    return seen
for p in sorted(EA.list_assets('/Game/Street/Mat', recursive=True)):
    m = EA.load_asset(p)
    if not isinstance(m, U.Material): continue
    seen = []; [feeders(ME.get_material_property_input_node(m, q), seen) for q in (MP.MP_BASE_COLOR, MP.MP_ROUGHNESS, MP.MP_METALLIC, MP.MP_AMBIENT_OCCLUSION, MP.MP_SPECULAR, MP.MP_NORMAL, MP.MP_EMISSIVE_COLOR, MP.MP_OPACITY)]
    bad = [e for e in seen if isinstance(e, U.MaterialExpressionTextureSampleParameter2D) and e.get_editor_property('sampler_type') == U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR and e.texture and e.texture.get_editor_property('srgb')]
    if bad: [(e.set_editor_property('texture', w), e.set_editor_property('sampler_type', U.MaterialSamplerType.SAMPLERTYPE_MASKS)) for e in bad]; ME.recompile_material(m); EA.save_loaded_asset(m); print('WHITE', m.get_name(), len(bad))
print('WHITE DONE')
