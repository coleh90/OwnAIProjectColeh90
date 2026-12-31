# Sunday 3 January: putting it all in, about two hours

For the Claude at the PC. Each step goes in with one line, and comes out again with one line. **Nothing here has run in Unreal yet**, only with a stand-in, so start the game after every row and look before you go on.

**9:00, get ready (10 min).** Unreal closed, the seven fixes of 29 December in. Copy the two folders `unreal_scripts_r16` and `traffic_c1` whole. Pull this branch. Then, in `bracknell_check/round4/install` (G and T are those two folders):
```
python -m pip install numpy scipy          only steps 1 and 3 need them
python install_r4.py G T check             must end with "All right"
python start_game.py G T                   starts the real walk_r7.py without Unreal and says whether the picture would stay black
```
Then for every row: close Unreal, `python install_r4.py G T do N`, `python start_game.py G T`, open Unreal, do what the step prints, play, look, read the log.

| time | steps | in Unreal | look for |
|---|---|---|---|
| 9:10 | `do 1` cars drive smoothly and stop for buses (makes the net anew, 1 min) | nothing | Twin Bridges by day, 2 minutes: no car in another, none slides sideways at a merge, cars wait behind a bus at its stop |
| 9:20 | `do 2` lights that change, fuller roads | `prepare()` as printed, save the map | T until 17:30, Twin Bridges: cars stop at red and go at green. Is it still 60 pictures a second? If not: "If it is too slow" below |
| 9:40 | `do 4 5` Q at stops, walking about in buses | nothing | Q on a platform, twice: the train comes in. B at a stop, W: do his feet stand on the bus's floor, on the stairs, too? |
| 9:55 | `do 6` where to? | nothing | in a car, Tab, Coral Reef: the way on the screen in the dashboard |
| 10:05 | `do 7 8` voices | `prepare()` twice, as printed: 1,720 short sounds, 10 to 15 minutes | drive with the sat-nav, then ride a bus: does one hear both over the motor? |
| 10:30 | `do 9 10 11` grass, street names, a hitch less | nothing | run over a meadow: the grass stays round him. Y in Quelm Park: Cooke Rise |
| 10:40 | `do 3` the evenings and nights (30 min by itself, Unreal closed or not playing) | nothing | T until 20:20, Twin Bridges |
| when he says so | `do 12` shop lamps by the real hours: dark from 18:45 | nothing | The Lexicon at 17:30 and at 20:20 |

## If the screen stays black
1. Stop playing. In the Output Log look for the first `walk, fault`: it names the script.
2. Close Unreal, `python install_r4.py G T undo N` with the last step put in, `check`, `start_game.py`, open Unreal, play. It must be as before.
3. Still black? Then it isn't the last step: undo the others from the end, or put the two copied folders back.
4. Leave that step out, write the line of the log into `FOR_GITHUB_JOBS.md`, and go on with the next row: only 2 needs 1, 3 needs 1, and 7 needs 6.

If a script has been changed since 29 December, `do` stops and says in which line. If that change does no harm to the step, add `--anyway`; the place for the new line must still be found exactly once.

## If it is too slow
The cars cost most. `import traffic_r1 as T; print(T.status())` says how many milliseconds. Above 2 ms it leaves cars out by itself, evenly; `T.share(.6)` shows only six in ten, `T.share()` lets it choose again. If the graphics are the limit instead (more cars on the picture), the same line helps.
