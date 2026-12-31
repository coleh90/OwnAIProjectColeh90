# The older trains as a second choice (helper "trains_old", 27 December 2026)
Bracknell and Martins Heron: two coupled four-coach units, white with red doors, yellow and red cabs, as they ran there from about 2004 to 2015. Crowthorne: the three-coach diesel unit in dark blue with thin coloured lines, as until about 2015. Colours only: no names, no marks; the waves, cloths and floors are our own drawings. Unit numbers on the fronts (8019, 165119) are plain figures.
**Not run in Unreal.** Looked at in my own ray tracer beside licensed photos, from the photo's own camera (`look/final/`); the script is rehearsed on the stand-in only (`scripts/test_old.py`: import, both sets of sequences for hour 08, sleeping players, switch at the same second, T key, getting on).

## How to switch
**1. Files** to `Data\Incoming\Claude_2026-12-24\`
| copy | to |
|---|---|
| `out/ride_inside/train458`, `out/ride_inside/train165b` | `ride_inside\` (two new folders beside `train701`) |
| `out/ride_inside/common/materials.json` and the 9 files of `common/textures/` | `ride_inside\common\` (the table is today's, untouched, plus our entries; the pictures are new names) |
| `out/trains_old_458`, `out/trains_old_165` | beside `trains_live` |
| `out/scripts/trains_old_r1.py` | beside `ride_inside_import_r1.py` |

**2. Once, in the hidden editor** (map open, nothing playing, nothing unsaved)

    import trains_old_r1 as OLD
    OLD.bring()                                   # meshes, materials, hidden insides: ride_inside_import_r1 does it
    OLD.DRY_RUN = False; OLD.make_all('06-23')    # the SAME hours as today's trains
    OLD.put_all()                                 # two sleeping players; then save the map      (OLD.take_out() undoes it)

**3. In the game** (`walk_r7.py`, three lines)

    import trains_old_r1 as OLD; OLD.patch_ride(RIDE.R1, RIDE)     # after ride_r2 is imported as RIDE
    OLD.after_clock(w, hour)                                       # last line of clock(w, hour)
    OLD.toggle(w)                                                  # on a free key: returns 'trains of about 2010' or 'trains of today' to print

`toggle` stops today's players and starts the older ones at the same second, so a train that stands at the platform is changed on the spot; the timetable, the station boards and the T key stay as they are. Today's trains, sequences and meshes are not touched.

## What is what
- `out/ride_inside/<set>/parts.json + fbx/`: `SM_Train458_` and `SM_Train165B_` DM (with cab), M, DoorsA, DoorsB, Wheelset, Gangway, LampsW, LampsR; `SM_In_train458`, `SM_In_train165b` + `_glass` = the inside for him who rides in a middle coach. Same axes and origin as today's (x forward, half way between the bogies, top of the rails); light in the second UV channel as in `../ride_inside`; paint and road dirt in the corners' colours (slots `to_paint`, `to_matt`).
- **Own movement keys** for Bracknell, because the true lengths differ: 8 coaches, 21.16 and 19.94 m, wheels 2.60 m apart; made by a copy of `../railway/scripts/t3_keys.py` with the same timetable, stops and driving (`scripts/live_old.py`). Crowthorne: the keys of today, only the meshes' names are ours.
- Doors open on the platform side as today: leaves 6 cm out, 70 cm along; foot of the door 1.00 m, floor 1.15 m, step board 0.95 to 0.985 m, 1.44 m from the middle of the track (platform edge 1.45 m, 0.915 m high).
- Build again: `scripts/run.sh make_old.py train=458` (or 165), `run.sh export_old.py train=...`, `run.sh export_old.py mats=1`, `python -I live_old.py`, `python3 mk_unreal.py`, `python3 -I test_old.py`. Looks: `run.sh look_out.py`, `run.sh look_in.py`.
- Another paint = another table in `scripts/mats_old.py` (PAINT), then export again. The class 165 in today's green can be made in this way (not done).
- The front display and the one over the end doors name London Waterloo or Reading by the way the coach looks (as today); on the Crowthorne train Gatwick Airport or Reading (`tr_led5`). Over its doors hangs its own plain line map (`T_RO_line`).

## Weak
- Ceilings: the baked light was too low there (flat lamp panels throw none sideways), so it is raised by a rule at the export (`insides.tops`); compare once in Unreal at noon and at night (`ride_r2.levels()` is common to all trains).
- Bogies and boxes under the floor are plain and guessed; no wear, no people, no safety labels; no toilet. End coaches can be looked into, not ridden in. The roof of the 165 has guessed low boxes.
- Triangles: driving coaches 71,000 and 72,000 (today's 69,000), middle coaches 54,000 and 64,000, insides 140,000 and 226,000.
- Bracknell's own stop mark for eight coaches was not found: the train's front stops where today's ten-coach train's does.
- Until 2017 some trains here had other units (five-coach rebuilt ones in dark blue from 2014, ten coaches): not made.
