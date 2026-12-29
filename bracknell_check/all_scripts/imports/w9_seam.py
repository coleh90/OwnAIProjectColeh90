"""lays what w9_seam_pc.py worked out: the strip under the seam and the upright kerb faces that were missing (stages r27route2, r27centre).   Claude, 27 December 2026"""
import unreal, w9_r27 as r, cuts_r1 as cr
def go(name, title, home, fold):
    D = r.J(name + '_seam.json'); extra = {}
    for q in cr.actors().values():
        if any(w in q.get_actor_label() for w in ('SM_Streets_', 'SM_Verges_', 'SM_Gardens_')):
            c = q.static_mesh_component
            for i, k in enumerate(c.get_editor_property('static_mesh').get_editor_property('static_materials')): extra.setdefault(str(k.get_editor_property('material_slot_name')).split('.')[0], c.get_material(i))
    H = r.T3 + '/' + home; r.lay(title + '_under', {'g_road': D['under']}, H, fold, solid=False, shadow=False, spare=extra)
    R = {s: t for s, t in D['rest'].items() if s.startswith('g_') and s in extra}; r.lay(title + '_rest', R, H, fold, solid=False, shadow=True, both=True, spare=extra); print('seam laid', name, len(D['under']), sum(map(len, R.values())), 'left out', [s for s in D['rest'] if s not in R])
