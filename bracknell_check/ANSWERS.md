# 1_drive_r1.py

- **drive** — sure — If the car is stationary on a downhill with no throttle, the standing branch sets `v = 0`, `vy = 0`, and `r = 0` every frame, but never applies the hill component of gravity, so the car will not roll down the slope; apply `lift`/`side` or remove the stationary branch while gravity can still act.
- **drive / _move** — sure — The water surface check only rejects forward motion (`c['v'] > 0`), so reversing into a square marked as water is allowed; test water for any nonzero forward/reverse velocity.
- **tick** — sure — It permanently clamps frame time to at most 0.05 seconds but uses the same clamped `dt` for `S['t']` and physics, so frames slowed below 20 FPS make the gameplay clock advance slower than wall-clock time and the 1-second/12-frame caches run too late or never keep up; advance cached/unreal time from the real frame time while clamp only the physics substeps or pass long `dt` safely.

# 6_aboard_r1.py

- **wrap / _aboard** — sure — Boarding a `SM_Train165_M` or `SM_Train165_DM` reaches `_aboard`, then `ENDS[mesh]` raises a `KeyError` because `ENDS` contains only `SM_Train701_M` and `SM_Train701_DM`; catch is the train exception handler, sets `A['off']`, and permanently disables this script instead of holding the player or allowing walking/sitting.
- **_notice** — sure — `_under` recognises `SM_Train165_DM`, but `_notice` only boards `SM_Train165_M` (and the 701 end meshes); players walking into a double-ended 165 coach are never attached and can still be left by the departing train.
- **_notice** — sure — It decides the coach is stationary by comparing only actor position to 6 cm and the actor name, not by R1's actual train/still state; a coach creeping or moving under 6 cm between frames is treated as parked and can board, while a coach teleporting more than 6 cm is missed for a frame even though it may subsequently stop.
- **_notice** — sure — Boarding is sampled only once `A['t'] > .1`, and that timer accumulates frame `dt` rather than an independent real-time loop; if the player reaches a door during a stop and the train starts before the next 0.1-second sample, `_notice` is never called to hold the player.
- **wrap** — not sure — The post-`_aboard` check clears `A['at'] = None` whenever `pressed` is true and `(S['bell'] or S['still'] > .5)`, so a key or controller press other than E/V while the coach is moving or ringing can clear a seated player's onboard position and stop the coach logic from holding them.
- **_aboard** — sure — Pressing E/V is handled only when `mine` is true (`A['at'] is not None`) and movement is in the 701-style 701 coach; for 165 or for a player with `A['at']` cleared by the bell/motion check, the seat branch does not run and walking/board state can be lost, preventing sitting or making an on-board player leave.
- **_aboard** — sure — The sitting/floor logic is restricted to the 701 seat positions and 701 `ENDS`; a player in the seated 165 coach has no valid movement bounds or matching seat bounds, so 165 boarding can fail or raise the same `KeyError` described above.
- **_platform** — not sure — `_platform` treats a downward trace as a valid platform only when its hit component is not a train mesh and then uses `45 <= ground <= 135 cm`, but if the trace hits an unrelated prop or there is no static mesh component, it can call `None` or hide a valid exit edge and prevent the player leaving at a platform door.

# 8_traffic_r1.py

- **_tick** — sure — `_cells` rebuilds and `_tick` scans up to 4000 candidates on the first pass and up to 48 candidates every later frame, even though movement and visibility usually change only near the player; increase the scan batch and interval or cache a player-centred spatial neighbourhood.
- **_tick** — sure — Every shown vehicle calls `_place`, `_s_at`, trigonometry and two/three `_at`-style calculations every frame, with full body/glass/glow/driver/wheel transform work for nearby vehicles and a second frame for distant ones; keep more vehicles on a slower 5-10 Hz logic clock and carry their last transforms, refreshing only on the next visible frame.
- **_gap** — sure — For each nearby vehicle/player obstacle it walks forward in 1.5 cm samples until the stopping distance, repeatedly doing square roots and disc tests; use a stepped or analytic distance check and rebuild the expensive obstruction set only when it changes.
- **_tick** — sure — `_place` and all part updates are performed for a shown vehicle every frame before `batch_update_instances_transforms` can publish component changes; update only changed instance transforms and batch once, especially for distant or parked vehicles.
- **_tick** — sure — The candidate selection, `_in_sight`, `_well_in`, and the complete shown-distance sort run whenever the candidate scan empties, with up to `NEAR` replacements and a furthest-first scan; cache candidate state and update the near/far list on a 0.25-0.5 s interval.
- **_tick** — sure — Four wheel and steering transforms are recalculated for every vehicle below `WHEELS` every frame, including the two fronts and identical rear spin; for a vehicle more than a few metres away, cache wheel yaw/spin and update wheels at 10-20 Hz.
- **_tick** — sure — The real head-light loop is only changed every eighth frame, but `_glow` and glow-instance transforms are still evaluated for every nearby car every frame; update glow/driver/wheel instances at a 10-20 Hz cadence and reuse the previous transform.

# 5_trains_old_r1.py

- **_start_seconds** — sure — `start='08:34:30'` is parsed with `str(start).split(':')[:2]`, so seconds are discarded and the sequence starts at `08:34:00` instead of `08:34:30`; include the third component in the time calculation.
- **_jump** — not sure — `_jump` converts an hour passed as `24.0` to hour key `'24'`, but generated hour keys are two-digit clock hours and there is no 24 key; a midnight value can therefore return False and leave old trains at their previous time, so normalize 24.0 to `'00'` or validate the hour range.
- **patch_ride** — sure — `patch_ride` identifies an older 165 coach only as `SM_Train165B_M`, but the boarding scripts in `_under` recognize `SM_Train165_M`/`SM_Train165_DM`; the patched bodies are added to R1, yet the passenger/ride logic may never classify `SM_Train165B_M` as a train coach and may leave it or fail to attach.
- **_seconds** — not sure — `_seconds(P)` assumes `P.get_current_time()` is always a valid time object and only reads frame/rate fields; if a sequence player has not started or the sequence is missing, this call can raise and abort `use()`, so guard `P` and the frame/rate fields before switching.

# 2_sound_r2.py

- **_tick / _cars** — sure — `_cars` walks every shown traffic vehicle, computes distance/pitch/energy and sorts all candidates every 0.1 seconds; keep the last level/pitch/position for vehicles beyond 50-100 m and update only the nearest two plus aggregate at 2-10 Hz.
- **_tick / _trains** — sure — `_trains` walks every train in `S['trn']`, interpolates each of its three motion points and recalculates its closest point, velocity and acceleration every 0.1 seconds; cache train positions/velocity on the existing 0.5-second near lookup and update only distance bands.
- **_pa_play / _pa_follow** — sure — `_pa_follow` changes volume, low-pass filter and world position for every active platform announcement every frame, including API calls for unchanged values; move this to 10-20 Hz and skip calls unless values differ beyond the existing thresholds.
- **_follow** — sure — `_follow` updates every active ordinary voice every frame, with attenuation and 3D side calculations based on current position; reuse the 0.1-second sound-step values and refresh voice state only when the player moves or 0.1 seconds passes.
- **_rooms** — sure — `_rooms` is consulted every 0.1 seconds and can walk room/house lists and create indoor blends; cache indoor room membership and only recalculate on position/grid changes.
- **_water** — sure — `_water` processes all nearby water entries in `S['wat']` every 0.1 seconds and makes a weighted energy sum; cache entries by grid cell and only recompute when the player enters a neighboring grid or wet state changes.
- **_voices** — sure — `_voices` merges and sorts candidates and starts/stops Unreal audio components every sound step, and `_voice` setup is still done for the nearest top candidates; increase the 0.1-second step to 0.2-0.25 seconds for distant/background sources.

# 7_walk_r7.py

- **_tick** — sure — `_key` constructs a fresh Unreal `Key` object for every key check and `_tick` repeats these checks for the H/T/R/N/B/V/C/X/J/K/L/P/I and location-key sets every frame; cache keys once as in the other scripts.
- **_tick** — sure — `_tick` calls the major optional systems (grass, weather/sky, arrivals, sound, traffic, rides, cars, tours, winter and boards) every frame, even when the relevant module is disabled or its state is unchanged; call expensive systems only on their own cadence and keep the last state.
- **_tick** — sure — The walking branch performs a 3000 cm downward line trace every frame to place the eye on the ground; cache the ground height while the player is stationary or within a small XY band and trace only after movement crosses that band or at a lower 10-20 Hz cadence.
- **held** — sure — Once `S['n'] > 3`, `_tick` performs a second `line_trace_single` for railings/subway walls every frame even if the player is not moving; run it only after the pawn position changes and cache the slid position until the next moved band.
- **GRASS / ARRIVE / TRAFFIC** — sure — Grass, arrival streaming and traffic receive ticks every frame before the walking motion is finalized, and they can do scene/data work even when the player is barely moving or in a black/loading state; gate these with a movement/position change and a lower 0.1-0.5 s cadence.
- **_tick (fly)** — sure — In fly mode `_tick` adjusts Unreal movement speed/acceleration/deceleration every frame and repeatedly calls `add_actor_world_offset` for ascent; set those properties only on key changes and use a smoother but lower-cadence ascent update.

# 9_grass_r1.py

- **_plan** — sure — Every ring loops over its full `n x n` cell grid every frame and rebuilds/sorts `r['todo']` whenever its moving window changes; keep `_plan` only until the predicted eye moves more than half a cell and cache the sorted todo set.
- **tick** — sure — `_pictures` updates `_near`-derived texture state and calls `set_force_mip_levels_to_be_resident` every frame for nearby square textures; cache texture residency and update once per 0.25-0.5 s or when the square changes.
- **_pictures** — sure — At startup `_pictures` opens up to three square textures and calls `cells(k)` every frame until the queue is empty; keep only 1-2 sequential loads per frame and preload one-time decompressed cell tables outside the frame loop.
- **tick** — sure — `_around` reads multiple module state dictionaries and writes MPC parameters every quarter-second when `slow`, plus on car-pressure changes; sample these external modules at 1-4 Hz and reuse the last vector values.
- **_top** — sure — `_top` loops nine square samples only every 0.25 seconds, which is already a bounded cost; keep it at 1 Hz for walking and reuse the previous height while the camera is inside the same small grid.
- **tick / _lay** — sure — `_lay` can update an Unreal actor location, hidden state and dynamic material for up to `MOVES=24` cells every frame; batch from a position threshold and update no more than 4-8 distant ring cells per frame.

# 3_rail_signals_r1.py

- **tick / _begin** — sure — `_begin` stores `a[name] = c` even when `get_component_by_class(unreal.StaticMeshComponent)` returns `None`; `tick` then calls `c.set_material(...)` for that signal and increments the fault counter, so one malformed or wrong-class actor stops its lamp updates but leaves the other signals working.
- **_clock** — not sure — `_clock` prefers the current `sound_r2.S['clk']` whenever it is non-`None` and only falls back to `ride_r2._clock(w)`, even when the sound module is stale or from a previous/restarted world; this can feed signals an old or incrementing elapsed clock and leave lamps wrong after a map change or missing sound module.
- **tick** — sure — Missing or unloaded lamp paint assets are detected only by `S['paint'].get(k)`, but the code never removes or disables the current signal state, so an unloaded red/yellow/green asset causes repeated retry attempts every 0.4 seconds and no fallback colour is shown.

# 4_w9_rail_signals.py

No sure or not-sure findings found.

# 10_street_names.md

- **Pheonix Rise** — sure — It is misspelt: Crowthorne records and postcode data use **Phoenix Rise**.
- **Hougomont Gate** — sure — It is written two ways in the Crowthorne entries as `Hougomont Gate` and `Hougoumont Gate`; the latter is the established name, **Hougoumont Gate**.
- **Ferard Coner** — sure — It is misspelt; the Warfield street is **Ferard Corner**.
- **Littlewodd Place** — sure — It is misspelt; the property/postcode record uses **Littlewood Place**.
- **Deacon Groove** — sure — It is misspelt; the Warfield street is **Deacon Grove**.
- **Chesnut Chase** — sure — The Warfield Park street is also written as **Chestnut Chase**; the spelling with `Chest` is established as **Chestnut Chase**.

# 11_place_names.md

No sure or not-sure findings found.
