# Jobs for GitHub Copilot

*Written by Claude on 1 January 2027, because the owner asked what Copilot could take over. Nothing here runs by itself.*

These are jobs that need no eyes: pure code, where a test says whether the result is right. What has to be looked at (photos, laser, pictures of the town) stays with Claude on GitHub. Unreal and the PC stay with the Claude on the PC.

| | job | what comes out | good for | state |
|---|---|---|---|---|
| 1 | [A: a second look](A_second_look.md) | real mistakes in the scripts that go into the game on Sunday 3 January, each proved by a test | Sunday; best before Saturday evening | **done and checked on 2 January** (pull request 1): one real mistake found, mended; what it left out Claude has looked at, and found a worse one: [CHECKED.md](a_second_look/CHECKED.md) |
| 2 | [C: tests by themselves](C_tests_by_themselves.md) | GitHub runs the tests after every push, and a check that nothing private gets in | always | not started |
| 3 | [E: Fo's answers sorted](E_answers.md) | 378 answers about real places, sorted into what can be built | correcting the town | not started |
| 4 | [F: a viewer](F_viewer.md) | one page on which one walks through the new buildings on a phone | the owner | not started |
| 5 | [D: shop fittings](D_fittings.md) | 16 counters, rails and shelves for Princess Square | later | not started |
| 6 | [B: sound for less time](B_sound.md) | `sound_fast.py`, the same sounds for 30 % less time (job 13 of `TASKS.md`, left out so far) | later | **stopped on 2 January** (pull request 2, a draft: only the measuring is done). It shows that there is nothing to gain: 0.02 to 0.04 ms a picture today, so 30 % would be 0.01 ms |

E and F were written by the Claude on the PC. A was first; the others in any order.

**How one starts:** the owner starts each job himself. Claude on GitHub tried it on 2 January and may not: GitHub answers 401. The task is two sentences, with the branch `bracknell-check` as its base, never `main` (for the other jobs put their file's name in place of `C_tests_by_themselves.md`):

```
Read bracknell_check/copilot/RULES.md and then bracknell_check/copilot/C_tests_by_themselves.md on the branch bracknell-check, and do that job. Open the pull request into bracknell-check.
```

**What happens with the result:** Copilot works on its own branch and opens a pull request into `bracknell-check`. Claude on GitHub runs its tests, takes over what is good and writes the outcome into the table above. Nothing of it goes into the game before that.
