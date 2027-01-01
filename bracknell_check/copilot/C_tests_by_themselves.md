# Job C: GitHub runs the tests by itself, and nothing private gets in

**Your folder:** `bracknell_check/copilot/c_checks/`, and the one file `.github/workflows/tests.yml`

## 1. The tests after every push
`bracknell_check/run_all.py` runs about fifty tests and prints one table. On two cores it takes 16 to 23 minutes. Today somebody has to start it by hand.

Write `.github/workflows/tests.yml`:
- It runs after a push to `bracknell-check` that changes something in `bracknell_check/`, and by hand (`workflow_dispatch`). When a newer push comes, the older run stops.
- Ubuntu, Python 3.11, what `bracknell_check/requirements.txt` lists, and the pip cache switched on.
- Split the rows into groups that run side by side (`python3 run_all.py <part of a name> ...` runs only those rows), so that all is done in 12 minutes at most.
- The table of each group goes into the run's summary (`$GITHUB_STEP_SUMMARY`). A row that fails makes the run fail.
- Read rights only: `permissions: contents: read`. No secrets, no other people's actions except `actions/checkout` and `actions/setup-python`, each pinned to a full commit.
- It doesn't commit anything. `run_all.py` rewrites `last.json`; leave that change out.

Some tests have a limit in milliseconds and may fail on a slow machine. Don't loosen them: list them in `RESULTS.md` with what they measured, and let them only warn.

## 2. The guard
Write `bracknell_check/copilot/c_checks/check_public.py`, standard library only, and `test_check_public.py`. The repository is public, and what has been pushed once stays readable.

`python check_public.py [--since COMMIT]` looks at all files, or at those changed since a commit, and prints file, line and reason for:
- UK postcodes, telephone numbers, e-mail addresses (but for `noreply@...`), house numbers before a street name, prices of 50,000 pounds and more;
- keys and passwords (the usual forms: AWS, GitHub, Google, OpenAI, Anthropic, private key blocks);
- pictures that carry a place, a date or a camera's name in them (EXIF in JPEG, text blocks in PNG: read the bytes yourself), and sounds with a name in them (WAV `LIST`, Ogg comments);
- files over 50 MB;
- changes outside `bracknell_check/` and `.github/`;
- scripts for the game that import more than the standard library, `unreal` and each other. Which ones those are: every `.py` in `STEPS` of `round4/install/install_r4.py`.

Bus times, route numbers, grid references, years of building and public place names are wanted and no findings. What is right but looks wrong goes into `allowed.json`, with a reason for each.

The test makes one file of each kind in a temporary folder, with made-up data, and checks that each is found and that ten harmless ones are not. Made-up data must not look real: use postcodes that can't exist, and the telephone numbers that Ofcom keeps for films.

Add the guard to the workflow as its own short job.

## Finished when
The workflow has run on your pull request's branch (or `RESULTS.md` says why it couldn't), the guard's test passes, and `RESULTS.md` lists what the guard finds in the repository today: file and kind only, never the private thing itself.
