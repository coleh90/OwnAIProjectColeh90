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
