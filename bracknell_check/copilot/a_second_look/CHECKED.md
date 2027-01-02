# Job A, checked by Claude on GitHub (2 January 2027, 4:10 to 5:00)

`FINDINGS.md`, `RESULTS.md` and `finding_1.py` are Copilot's, unchanged, from pull request 1. This page says what is true of them, and what came out when I did the rest.

**Copilot's finding 1 is real.** I ran `finding_1.py` myself with Python 3.11: exit code 1. Mended the same hour in `round4/install/install_r4.py`, now 0. If `do N` is cut off half-way (the PC goes off, the window is closed), the next `do N` takes out what is there and puts the step in from the start; `list` and `check` say "cut off half-way". Before, it said "is in already" although files were missing. Tested with cuts at many places of each step, in the middle of a file, too, and in `undo` as well (`test_install.py`, part 8).

**Its "not proven" is right and harmless:** `next_r1.here` would fail at a stop without any bus. All 181 stops have buses and all 6 platforms have trains. Left as it is.

**It said itself what it had left out:** rows 6 to 9, and restarts, missing files and long pictures. I have done that:

| looked for | how | outcome |
|---|---|---|
| Play stopped and pressed again without closing Unreal | the real `walk_r7.py`, three games in one session, what belonged to an old game can't be touched any more (`start_game.py --again`) | **a fault of mine, worse than finding 1: the traffic lights stood still from the second Play on** (and with them the people of step 13). Mended, see the top of `HANDOVER.md` |
| pictures of 0 s to 5 s, any key at any moment, T through all times of day | `round4/install/rough.py`, new: 76 games, 23,400 pictures | nothing gives up, no new warning |
| files that are missing, empty or cut in half | 14 data files, each in three ways | the game goes on each time; only the part that needs the file stops, mostly with a warning |
| lists, sounds or actors that are never given back | 40 games one after the other, everything the scripts hold counted | nothing grows |
| more than 2 ms in one picture | the times of `rough.py` | one: **T reads the cars of another time of day in one go**, 0.2 to 0.3 s here instead of 0.1 s, because the files have six times as many cars. A short halt when T is pressed, nothing more. Not changed so shortly before Sunday |
| `next_r1`, `aboard_bus_r3`, `choose_r1`, `nav_r3`, both voices, the grass's part in the game | read line by line | nothing found |

**What this can't show:** the real Unreal. The stand-in has no moving buses or trains, no parked car to get into, and no grass. Those parts are tested one by one in their own folders, not together.
