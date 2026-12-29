# Job 3: car fuzz (HALF DONE)

`fuzz.py` written. On `drive_r1.py`, 2,000 drives: 45 end more than 3 cm inside a wall; no other fault.

`drive_fixed.py`: first two changes (the "wedged" shrunk box needs a real push, and only grows back while moving) give 14 of 2,000. A third change (no digging in after touching a wall) is **not yet checked**.

Next: check the third change, run `dt.py`, `crash.py`, `misc.py` on `drive_fixed.py`, write up before and after.
