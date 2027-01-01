# Three people from Microsoft's Rocketbox library, beside ours (1 January 2027)

The owner asked for a trial: three of the library's 115 people next to our own eight. **They look better than ours, at every distance I tried** (`look/beside.jpg`): faces with pores, lines and real-looking eyes, cloth that reads as denim, tweed or knitting, hands that hang naturally. They also move better: they look round, shift their weight, put a hand on the hip, and they blink (`look/faces.jpg`). Ours don't. At ten metres the difference is small.

**So: use them for people who walk and wait.** Ours stay at the wheel, because they were made for the cars' seats and rims, and the player stays ours.

| | |
|---|---|
| `out/fbx/SK_Walker_rb_woman_40.fbx`, `..._rb_man_60.fbx`, `..._rb_man_35.fbx` | each with a skeleton of 80 bones and a root, and two movements: `walk` (one whole step, on the spot) and `stand` (47 seconds of waiting, begins again without a jump) |
| `out/fbx/walk.json` | `stride` and `seconds` of one whole step, as for our eight |
| `pictures/`, `materials.json` | three materials a person (clothes and hands; head; hair), in the same form as `../r2/materials.json` |
| `look/beside.jpg`, `look/moments.jpg`, `look/faces.jpg` | the comparison; the movements moment by moment; faces from half a metre |
| `make_rb.py`, `test_rb.py`, `look_rb.py` | how they were made, measured and pictured |

## Putting them in
The same way as `../r2/out/fbx`: centimetres, z up, looking along +x, `walk` moved on by `stride` metres in `seconds`. Body and head two-sided, hair masked (`clip` .40) and two-sided. `extra` holds the roughness in green; red and blue are empty, because their clothes aren't meant to be dyed.

**Take these files, not the library's own.** I changed what would have gone wrong:
- the library's relief pictures have green up, Unreal wants it down;
- its hair strips lie there twice, back to back, which flickers or turns black with a two-sided material;
- its own Unreal importer leaves the hair fully transparent (its author says so in the file) and was written for 4.24;
- a sign stitched on the back pockets of the jeans is painted over. I saw no other sign or lettering on these three.

**Cost:** about as many triangles as ours, but about twice the pictures: four or five of 2048 and two of 1024, where ours have two and two at most. For a crowd, limit them to 1024 in Unreal.

## Where they come from
Microsoft's Rocketbox library on GitHub (`microsoft/Microsoft-Rocketbox`, commit 0943055), **MIT licence**: free for any use, also in a game one sells, as long as the licence text stays with it. It is here as `LICENSE_rocketbox.txt`; keep it with the files.

The makers photographed real people in a studio and built skin and clothes from those pictures. Their paper (Frontiers in Virtual Reality, 2020, section 5) says they mixed and changed the material strongly, so that the figures show nobody who exists. It doesn't say whether the people photographed agreed.

## Not done
- **Never in Unreal.** Only read back with Blender.
- At the wheel: not tried.
- The other 35 everyday people of the library (those without uniform). Some wear prints or signs that would have to be painted over first. Each needs one line in `make_rb.py`. The library has 471 files of movements; these three use five of them. Among the others: talking on the phone, sitting, waving.

## Test: `python test_rb.py`
```
rb_woman_40: 8768 triangles, 1.74 m tall, 81 bones, at most 4 bones a corner (weights 1.000 to 1.000), walk 38 and stand 1426 pictures at 30 a second
   looks along +x: all right | at most four bones a corner, weights make one: all right | pictures there for ['person_rb_woman_40', 'person_rb_woman_40_head', 'person_rb_woman_40_hair'] all right
   read back against what was meant: at most 0.06 mm all right
   walk: 1.30 m/s, soles between -16 and 2 mm over the ground, the last picture is 0.0 mm from the first (one picture moves up to 92), a planted foot slides 53 and 42 mm in a second all right
   stand: 47.5 s, soles -7 to 1 mm, last from first 0.0 mm, no corner leaves a circle of 0.53 m all right
   hair: 264 triangles, 0 of them twice on the same spot all right
rb_man_60: 7097 triangles, 1.81 m tall, 81 bones, at most 4 bones a corner (weights 1.000 to 1.000), walk 37 and stand 1411 pictures at 30 a second
   looks along +x: all right | at most four bones a corner, weights make one: all right | pictures there for ['person_rb_man_60', 'person_rb_man_60_head', 'person_rb_man_60_hair'] all right
   read back against what was meant: at most 0.45 mm all right
   walk: 1.01 m/s, soles between -4 and 3 mm over the ground, the last picture is 0.0 mm from the first (one picture moves up to 102), a planted foot slides 36 and 46 mm in a second all right
   stand: 47.0 s, soles -2 to 4 mm, last from first 0.0 mm, no corner leaves a circle of 0.46 m all right
   hair: 103 triangles, 0 of them twice on the same spot all right
rb_man_35: 6722 triangles, 1.81 m tall, 81 bones, at most 4 bones a corner (weights 1.000 to 1.000), walk 33 and stand 1411 pictures at 30 a second
   looks along +x: all right | at most four bones a corner, weights make one: all right | pictures there for ['person_rb_man_35', 'person_rb_man_35_head'] all right
   read back against what was meant: at most 0.45 mm all right
   walk: 1.49 m/s, soles between -16 and 4 mm over the ground, the last picture is 0.0 mm from the first (one picture moves up to 94), a planted foot slides 37 and 54 mm in a second all right
   stand: 47.0 s, soles -2 to 4 mm, last from first 0.0 mm, no corner leaves a circle of 0.47 m all right
ALL RIGHT
```
"Soles 16 mm under the ground" is the tip of a shoe while it pushes off.

FINISHED
