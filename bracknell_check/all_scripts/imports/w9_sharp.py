"""Texture places in full precision for my own laid pieces that are not Nanite: in half precision a place 650 m from the zero is only good to half a metre, and small faces show bars instead of tarmac (seen at the seams of Bagshot Road, 27 December 2026, 23:27).   Claude"""
import unreal, time, collections
E = unreal.EditorAssetLibrary; R = '/Game/Bracknell_v3/Town_v4_3'; S = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
def folders():
    C = collections.Counter(); reg = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in reg.get_assets_by_path(R, True):
        if str(a.asset_class_path.asset_name) == 'StaticMesh': C[str(a.package_path)[len(R) + 1:].split('/')[0]] += 1
    return C
def go(words, limit=800):
    """words: beginnings of folder names under Town_v4_3"""
    reg = unreal.AssetRegistryHelpers.get_asset_registry(); t = time.time(); n = same = nan = 0; left = 0
    for a in reg.get_assets_by_path(R, True):
        f = str(a.package_path)[len(R) + 1:].split('/')[0]
        if str(a.asset_class_path.asset_name) != 'StaticMesh' or not f.startswith(tuple(words)): continue
        if time.time() - t > limit: left += 1; continue
        sm = a.get_asset()
        if sm is None: continue
        if sm.get_editor_property('nanite_settings').get_editor_property('enabled'): nan += 1; continue
        b = S.get_lod_build_settings(sm, 0)
        if b.get_editor_property('use_full_precision_u_vs'): same += 1; continue
        b.set_editor_property('use_full_precision_u_vs', True); S.set_lod_build_settings(sm, 0, b); n += 1
    print('sharp:', n, 'meshes changed,', same, 'were right,', nan, 'Nanite ones left as they are, not reached', left, '| %.0f s' % (time.time() - t))
