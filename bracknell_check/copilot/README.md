# Jobs for GitHub Copilot

*Written by Claude on 1 January 2027, because the owner asked what Copilot could take over. Nothing here runs by itself: a job starts only when the owner says so.*

These are jobs that need no eyes: pure code, where a test says whether the result is right. What has to be looked at (photos, laser, pictures of the town) stays with Claude on GitHub. Unreal and the PC stay with the Claude on the PC.

| job | what comes out | good for | state |
|---|---|---|---|
| [A: a second look](A_second_look.md) | real mistakes in the scripts that go into the game on Sunday 3 January, each proved by a test | Sunday; best before Saturday evening | not started |
| [B: sound for less time](B_sound.md) | `sound_fast.py`, the same sounds for 30 % less time (job 13 of `TASKS.md`, left out so far) | later | not started |
| [C: tests by themselves](C_tests_by_themselves.md) | GitHub runs the tests after every push, and a check that nothing private gets in | always | not started |
| [D: shop fittings](D_fittings.md) | 16 counters, rails and shelves for Princess Square | later | not started |

**How one starts:** the task for Copilot is one sentence, with the branch `bracknell-check` as its base, never `main`:

```
Read bracknell_check/copilot/RULES.md and then bracknell_check/copilot/A_second_look.md on the branch bracknell-check, and do that job. Open the pull request into bracknell-check.
```

**What happens with the result:** Copilot works on its own branch and opens a pull request into `bracknell-check`. Claude on GitHub runs its tests, takes over what is good and writes the outcome into the table above. Nothing of it goes into the game before that.
