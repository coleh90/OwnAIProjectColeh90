# Job A: a second look at the scripts that go into the game on Sunday

**Your folder:** `bracknell_check/copilot/a_second_look/`

On Sunday 3 January at 9:00 `bracknell_check/round4/install/install_r4.py` puts the scripts below into the game on a Windows PC. Claude wrote them and tested them. You haven't seen them, so read them as somebody who wants to prove that they fail. Once they are in the game a mistake shows as a frozen picture, cars that vanish, or a feature that stops without a word, and nobody can look for it that morning.

## Read in this order (paths from `bracknell_check/`)

| | script | lines | tests and stand-in |
|---|---|---|---|
| 1 | `round4/install/install_r4.py`, `start_game.py` | 520 | `round4/install/test_install.py quick` |
| 2 | `bench/traffic/full/traffic_r4.py` | 820 | `bench/traffic/full/test_share.py`, `bench/traffic/unreal.py` |
| 3 | `bench/traffic/lights/lights_r1.py` | 228 | `test_lights.py` beside it |
| 4 | `bench/walkers/walkers_r1.py` | 481 | `test_walkers.py 2135`, `unreal.py` beside it |
| 5 | `bench/open/open_r1.py` | 84 | `test_open.py` beside it |
| 6 | `bench/next/next_r1.py`, `bench/aboard/aboard_bus_r3.py` | 327 | `test_next.py`, `bench/aboard/t_bus_r3.py` |
| 7 | `bench/nav/choose_r1.py`, `nav_r3.py`, `bench/nav/voice/nav_voice_r1.py`, `bench/buses/voice/bus_voice_r1.py` | 556 | `test_choose.py`, `test_nav_voice.py`, `test_bus_voice.py` |
| 8 | `bench/grass/grass_fast.py` | 253 | `bench/grass/compare.py` |
| 9 | only if time is left: `bench/satnav/route_r1.py`, `voice_r1.py`, `voice_r2.py` | 1,206 | `test_route.py 5`, `test_voice.py 100` |

How each is called stands in `round4/pc_now/walk_r7.py`, the game's main script, and in the step of `install_r4.py` that puts it in.

## What to look for
- What happens at midnight, when the clock jumps by hours (the player presses T), when a picture takes 0 s or 2 s, when the game is stopped and started again in the same session.
- Lists that are empty, files that are missing or cut short, an actor that Unreal has already destroyed.
- Things that grow: actors, sounds or lists that are never given back.
- More than 2 ms of work in one picture.
- Windows: paths, upper and lower case, files that are still open when they get replaced. (Text encodings have been checked already.)
- In the installer: every way in which `do`, a crash half-way, `undo` and `do` again could leave the scripts different from before.

Style, names and long lines are not findings. They are like that on purpose.

## What counts as a finding
Something you have made happen. For each one:
1. `finding_N.py`, which shows it with the real script and its stand-in: it ends with exit code 1 today, and would end with 0 once the script is mended.
2. An entry in `FINDINGS.md` like this:

<example>
### 2. Cars stand still for a minute after T is pressed at 23:59
- **Where:** `bench/traffic/full/traffic_r4.py`, line 312
- **What the player sees:** every car stops until 0:01.
- **Why:** the time of day is compared without the change of day.
- **Shown by:** `python finding_2.py` -> `cars that moved: 0 of 41`
- **How to mend it:** (three lines of code, as a proposal; don't change the script itself)
- **How bad:** 2 of 3
</example>

What you suspect but couldn't make happen goes into a short list "Not proven" at the end, one line each. If you find nothing in a script, say so, and say what you tried. Three proven findings are worth more than thirty guesses, and "nothing found" is a good result, too.

## Finished when
`FINDINGS.md` has a line for each of the first eight rows above, every `finding_N.py` has been run, and its output stands in `RESULTS.md`.
