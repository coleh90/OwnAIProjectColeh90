"""stage file for go_all.py.   Claude, 27 December 2026, for Project Bracknell.
seam     closes the hair-wide gaps along the outlines of r27route2 and r27centre and puts back the upright kerb faces that were cut away outside them (r27\\<name>_seam.json, made by w9_seam_pc.py)
sharp    texture places in full precision for every laid piece that is not Nanite (w9_sharp.py): run it again (again=True) after new pieces"""
def seam():
    for n, t, h, f in (('route2', 'Route2', 'Route2_20261227', 'Town v4/Bagshot Road to Market Street'), ('centre', 'Centre', 'Centre_20261227', 'Town v4/Town centre')): ue('seam ' + n, 'import w9_seam as s; s.go(%r, %r, %r, %r)' % (n, t, h, f), 600, want=r'seam laid', bad=r'NOT laid')
def sharp():
    ue('sharp', 'import w9_sharp as s; s.go(["Islands_","Centre_","Opladen_","Bus_link_","Signals_","Pitches_","Places_p27","Parades_","Junction_","Medical_centre_","Playgrounds_","Park_homes_","Bridge_flats_","Smokehouse_","St_Joseph_","Coral_Reef_","Martins_Heron_","Openings_","Mends_","Blocks_","Patches_","Holy_","Thatch_","Route2_","MH_road_","R27_"], 900)', 1000, want=r'not reached 0')
