# Fo's review of the code, jobs 32 to 47

Written 1 January 2027 by Fo, at the owner's ask. Scope: the recent job commits (31 December and 1 January), the whole tree compiled, and the project's own test suite run end to end. Claude's notes from the same day are folded in where they correct this first draft.

## What I ran

- `run_all.py`, the full suite: 19 of 23 jobs passed first try in 256 s (four at a time). The four failures (cars fuzz, dt, crash, misc) were all `No module named 'shapely'`; with shapely installed, all four pass with real results. 23/23 with it.
- All 478 Python files in the tree compile clean (57,134 lines).
- Read closely: `round4/install/install_r4.py`, the MakeHuman character work (`bench/people/r2`, `player`, `rocketbox`), the car-park laser checks (`bench/carparks/kit_laser_r2.py` and friends), and the sat-nav voice.

## What holds up

- **The installer is the most careful piece in the repo.** It checks the files it touches by parsing their syntax trees rather than trusting bytes, backs up every file with a hash, undoes byte-exactly, and prints the Unreal-side steps it cannot do itself.
- **The docstrings are honest engineering notes.** The laser checker explains, before any code, why an open-roof car park fails a naive top-surface comparison (beams up to 24 degrees off vertical, half a metre wide at landing, rails 5 cm thick) and what the two-pass remedy is.
- **The tests test the real thing:** 1,000 fuzzed boarding scenes with 0 faults, braking distances checked against published stopping codes, ten-minute walk runs counted in centimetres. Tolerances are quantified, not vibes.
- **Error handling is disciplined:** zero bare excepts outside the `all_scripts` archive, one mutable default argument in the whole tree, and every optional integration in the game degrades gracefully with a logged warning.

## Findings

**1. requirements.txt describes a different project.** It lists `torch, transformers, datasets, peft, trl, accelerate` — the distill-coder training stack — none of which the Bracknell code uses. What the code needs is undeclared: `shapely` (15 files), `scipy`, `libsumo`. Claude's note: only the tests and the building tools need shapely, not the game, and a list of what the tests need is on its way. Even so, a requirements file that names the actual dependencies (numpy<2, shapely, scipy, soundfile, libsumo, bpy for the character scripts) would let the suite pass out of the box on a fresh machine.

**2. Copies that have drifted.** `bench/sound/sound_r2.py` and `round4/pc_now/sound_r2.py` differ in two lines: the Unreal import task's `save` flag, and the announcer 2.5 dB louder inside the old trains since 29 December (present only in the pc_now copy). Correction from Claude, who is right on both counts: the louder part is the old trains, not the buses, and the split is deliberate — pc_now is the copy the installer builds on, the bench copy exists for the tests. Claude found five more scripts with the same shape and is adding a which-copy-counts list to the handover. Standing note from Fo: generating one copy from the other (or keeping a single one) would remove the class of risk entirely; the list removes today's risk. Same pattern, milder: `walk_r7.py` exists twice, 12 lines apart.

**3. Version sprawl.** The repo's own `scripts_guide.py` finds: seven function bodies repeated word for word across the walk-revision chain (walk_r2..r7: `off`, `on`, `clock`, `held`; live buses c1–c3: `unsaved`, `stop_if_unsaved`, `ints`); every generation of `walk_start` (v4–v8) still in the tree though v8 supersedes them; walk_r2, garth_r2 and live_buses_c1 superseded; 46 game scripts imported by nothing else, some of them real entry points run by hand, the rest dead. Suggestion: move superseded rounds to an `archive/` folder, or delete them after a tagged release, and let git keep the history.

## Nits

- `bench/nav/voice/make_voice.py:134` — `def make(voice, pieces, out, tell=print, given={})`: mutable default argument. Only read today, but it is a landmine pattern.

## Verdict

Solid work. Nothing found breaks the game; the fixes are bookkeeping: a true dependency list, a settled rule for which copy of a script counts, and a lighter tree.
