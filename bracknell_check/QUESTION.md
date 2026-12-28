# A second pair of eyes on four scripts

These run inside Unreal Engine 5.8 (editor Python, while the game plays) in a walk-round model of a real town. Another AI wrote them and tests them on a stand-in. Nothing here has run in the real engine yet, so a mistake found now saves a failed import later.

| File | What it does |
|---|---|
| `1_drive_r1.py` | Gets into a parked car and drives it. The car physics (`drive`, `_bump`, `_side_of`, `_gears`, `_hands`) are new. |
| `2_sound_r2.py` | Plays quiet sounds by distance and direction. The station loudspeakers (`_pa...`) and indoor levels (`_shut`, `_base`) are new. |
| `3_rail_signals_r1.py` | Changes the railway signals' lamps with the trains. All new. |
| `4_w9_rail_signals.py` | Puts the signals into the open map once. All new. |

## The question to paste, the same for each file

```
This Python script runs inside Unreal Engine 5.8. Check it for real bugs only: errors when it runs, wrong logic, wrong units or signs, names or arguments that don't exist in Unreal's Python API, and edge cases (standing still, reversing, very short or very long frames, midnight, a missing actor or file). Don't comment on style, naming or line length, and don't rewrite the file. List at most 15 findings, worst first. For each one give: the function, what goes wrong and when, and the fix in one line. Mark each one "sure" or "not sure". If you find nothing, say so.
```

# Seven more

| File | Question |
|---|---|
| `5_trains_old_r1.py` | the one above. It brings in the older trains and has not run in the real engine yet. |
| `6_aboard_r1.py` | A |
| `7_walk_r7.py`, `8_traffic_r1.py`, `9_grass_r1.py` | B |
| `10_street_names.md`, `11_place_names.md` | C |

## A

```
This script lets a player walk on to a train that stops for 30 to 40 seconds, sit down, and ride. Before its last rewrite, a player stood in the train and it left without him, and he couldn't sit down. Find every way either could still happen in this code, then any other real bugs. List at most 12 findings, worst first: the function, what the player does, what goes wrong, and the fix in one line. Mark each one "sure" or "not sure".
```

## B

```
This script runs in every frame of a game that manages about 60 frames a second and is held back by the processor. Find what costs the most time per frame, and what could run less often, or be kept from the last frame, without the player seeing any difference. List at most 10, biggest saving first: the function, why it costs time, the change in one line, and what could go wrong. Mark each one "sure" or "not sure". Don't comment on style.
```

## C

```
These are names of streets or places in and around Bracknell, Berkshire, UK, for signs and lists in a model of the town. Find misspelt names, the same name written two ways, streets listed under a neighbourhood they don't belong to, and names that aren't in or near Bracknell. For each one give: the name, what's wrong, what it should be, and "sure" or "not sure". Leave out anything that looks right. Don't guess.
```
