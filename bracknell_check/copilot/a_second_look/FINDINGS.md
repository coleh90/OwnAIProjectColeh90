# Second look

### 1. An interrupted install is reported as already installed on retry
- **Where:** `round4/install/install_r4.py`, lines 243-246 and 235.
- **What the player sees:** a step can be missing files and its game hook even though retrying it reports that it is installed. For step 4, skipping waits is unavailable.
- **Why:** the state is saved before the files are written; `do` treats any state entry as a completed step.
- **Shown by:** `python finding_1.py` -> `timetable missing: True ; walk hook installed: False` (exit 1).
- **How to mend it:** journal the step as pending before writing, and mark it complete only after all writes succeed. On a subsequent invocation, recover or undo a pending step before accepting a retry; retain recovery information until that is complete.
- **How bad:** 3 of 3: an interrupted installation can silently leave a partial installation.

## Review progress

- Installer and startup: interrupted `do` and retry reproduced above; further checks in progress.

## Not proven
