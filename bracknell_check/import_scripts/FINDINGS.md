# Job 4: the import scripts

Read, not run: there is no Unreal here. `live_trains_r1` and the 29 December `drive_r1`/`nav_r1` are not in the repo, so calls into them are unchecked.
I found **no call that is certain to raise** in Unreal 5.8. The risks are below, the worst first.

## Would stop the run, or break something
- `all_scripts/imports/go_all.py:259` with `p1229_stage.py:2` | sure (code) | "windowless, Unreal may be closed" is wrong: `run()` calls `first()` and `save()` for every stage, so paints1228, sound2 and trains_s stop with "the editor does not answer" if it is closed | keep the editor open with the right map, or skip `first()`/`save()` for these stages.
- `w9_drive3.py:3,6,14` | not sure | `drive_r1` is taken from `new_1229` (not `drive_new`), and it looks for `drive_kinds.json` beside itself (`1_drive_r1.py:20`); if that file is not there, `ready()` raises FileNotFoundError | copy `drive_kinds.json` (and `drive_parts.json`) into `new_1229` before drive3.
- `w9_drive3.py:6,14` | sure (code, repo copy only) | `d.CABIN`, `d.NAV`, `d.SCREEN` are not in `1_drive_r1.py`; with that copy `check()` raises AttributeError | make sure the 29 December `drive_r1.py` is in `new_1229`.
- `w9_paints_1228.py:23,26` | sure (`unreal.EditorAssetLibrary.delete_asset`: force delete, references not checked) | running paints again after the signals or screen exist deletes the paints they wear | after any rerun of paints1228, rerun rail_signals and drive3 (`again=True`); for the screen see the next line.
- `w9_drive3.py:10,12` (`w9_signals.py:79`) | sure (code) | a second `screen()` makes `SM_Drive_screen_v2`; line 12 still passes on the old one, which keeps its old or empty paint | delete `SM_Drive_screen` before making it, or assert `sm.get_name() == 'SM_Drive_screen'`.

## Stops midway: does running again put it right?
- `2_sound_r2.py:34-43` via `w9_sound2.py:8` | sure (code) | the import saves each sound before `looping` and PCM are set; after a stop in between, a rerun skips it and reports DONE although it does not loop | for the rerun call `S.prepare(again=True)`.
- `p1229_stage.py:21-24` | sure (code) | a missing source file raises after earlier files are already copied, leaving old and new scripts mixed; rerunning after adding the file puts it right | first: `assert all(os.path.exists(os.path.join(N, os.path.basename(r))) for r in rels)`.
- `p1229_stage.py:23` | sure (code) | `satnav.bin`, `streets_r1.json` and `rail_signals.json` are overwritten with no backup | back up every existing file, not only `.py`.
- `p1229_stage.py:28` | sure (code) | `switch1229_back` restores only walk, aboard and drive; `nav_r1`, `rail_signals_r1` and the data stay new | restore everything that was backed up.
- `p1229_stage.py:25` (`go_all.py:257,259`) | sure (code) | after switching back, `switch1229` is still marked done, so asking for it again does nothing | use `run('switch1229', again=True)` (and `again=True` for a second switch back).
- `w9_drive3.py:14` | sure (code) | if `ready()` fails its check, the added actors stay in the map unsaved (the screen mesh is already saved); a rerun adds only what is missing | rerun.
- `w9_rail_signals.py:21-26` | sure (code) | a stop midway leaves some signals new and some old or missing, unsaved; a rerun replaces them by label and puts it right | rerun.
- `w9_rail_signals.py:19` | not sure | `stand()` without a finished `kit()` passes None to `load_asset` and leaves `sg.H` changed | wrap in `try/finally`; run `kit()` first.
- `w9_trains_s.py:10-12` (`train_look_r1.py:55-56`) | not sure | if `LT.make` leaves anything unsaved, `use('today')` raises: new sequences with the old train looks | save dirty packages between lines 10 and 12.

## Passes although something is wrong, or does other than it says
- `w9_paints_1228.py:20,24` | sure (code) | if `MPC_Town_Night` does not load, it only logs `False`, carries on and can end DONE with the night switch unconnected | `if not mpc: raise RuntimeError('no MPC_Town_Night')`.
- `w9_trains_s.py:12` (`p1229_stage.py:4`) | sure (code) | `want` r'look' also accepts "look 0", so no coach changed still passes | `assert n > 0` on a first run (0 is right on a rerun only if the sequences were kept).
- `drive3_stage.py:2` against `w9_drive3.py:3` | sure (code) | the note says the new `drive_r1.py` goes in `drive_new`; the code and `p1229_stage.py:22` take it from `new_1229` | put it in `new_1229`; `switch1229` copies it to `drive_new`.
- `p1229_stage.py:2` | not sure | names a stage `trains_old` that none of these files defines | check another `*_stage.py` has it before asking for it.

## Added by job 16: `python3 tools/check_names.py import_scripts`
Names no script in `all_scripts` has used; none is a proven fault (no Unreal here):
- `w9_paints_1228.py:38-42` | not sure | `MaterialPositionTransformSource`, `MaterialVectorCoordTransformSource`, `MaterialVectorCoordTransform` and their `TRANSFORM…` values | they match the engine's C++ names as I know them; try the three in Unreal's Python console first, a wrong one stops paints1228.
- `w9_sound2.py:8` | not sure, very likely right | `unreal.EditorAssetLibrary.does_asset_exist` | none.
- `w9_rail_signals.py:26` | not sure, very likely right | property `tags` | none.

No call has a number of arguments seen nowhere else.

FINISHED: job 4
