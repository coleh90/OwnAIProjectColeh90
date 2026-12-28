# 1_drive_r1.py

- **drive** — sure — If the car is stationary on a downhill with no throttle, the standing branch sets `v = 0`, `vy = 0`, and `r = 0` every frame, but never applies the hill component of gravity, so the car will not roll down the slope; apply `lift`/`side` or remove the stationary branch while gravity can still act.
- **drive / _move** — sure — The water surface check only rejects forward motion (`c['v'] > 0`), so reversing into a square marked as water is allowed; test water for any nonzero forward/reverse velocity.
- **tick** — sure — It permanently clamps frame time to at most 0.05 seconds but uses the same clamped `dt` for `S['t']` and physics, so frames slowed below 20 FPS make the gameplay clock advance slower than wall-clock time and the 1-second/12-frame caches run too late or never keep up; advance cached/unreal time from the real frame time while clamp only the physics substeps or pass long `dt` safely.
