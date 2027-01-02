# Second look

### 1. An interrupted install is reported as already installed on retry
- **Where:** `round4/install/install_r4.py`, lines 240 and 247-249.
- **What the player sees:** a step can be missing files and its game hook even though retrying it reports that it is installed. For step 4, skipping waits is unavailable.
- **Why:** the state is saved before the files are written; `do` treats any state entry as a completed step.
- **Shown by:** `python finding_1.py` -> `timetable missing: True ; walk hook installed: False` (exit 1).
- **How to mend it:** journal the step as pending before writing, and mark it complete only after all writes succeed. On a subsequent invocation, recover or undo a pending step before accepting a retry; retain recovery information until that is complete.
- **How bad:** 3 of 3: an interrupted installation can silently leave a partial installation.

## Review progress

- 1. Installer and startup: interrupted `do` and retry reproduced above; quick installer suite also run.
- 2. Traffic: read; ran the ranked/unranked playback comparison. No additional finding proven.
- 3. Lights: read; ran the 08:00 stand-in suite, including time jumps and recording rollover. No finding proven.
- 4. Walkers: read; ran the 21:35 stand-in suite, including rollover and cars switched off. No finding proven.
- 5. Opening times: read; ran the stand-in suite, including week and midnight boundaries. No finding proven.
- 6. Next transport and bus interiors: read; their suites were started but not completed. No finding proven.
- 7. Destination selection and voices: not reviewed or tested.
- 8. Grass: not reviewed or tested.
- 9. Optional sat-nav scripts: not reviewed or tested.

## Not proven

- `next_r1.here` indexes a result without checking for an empty timetable; all 181 stops and six platforms in the current data have entries, so no player failure was reproduced.

The review is incomplete: finish rows 6-8 and investigate the remaining restart, missing-file and long-picture cases before relying on it.
