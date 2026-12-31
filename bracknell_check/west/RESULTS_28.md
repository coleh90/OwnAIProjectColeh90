# Job 28: how old the streets are (31 December 2026)

**Half done.** The script and its test are finished. The table itself is not there yet: this workspace may not open the Land Registry's site (its network settings refuse both addresses below), and the owner has been told which two to allow.

| file | what it is |
|---|---|
| `street_years.py` | `get FOLDER` fetches the yearly files and keeps the area's sales outside the repository; `make FILE` writes `street_years.csv` |
| `test_street_years.py` | the test: 40 made-up towns whose streets it knows |

## The test
```
40 made-up towns: every street, year, number and share as they were made up            ok 4668 streets, 261739 sales, 0 wrong 
no postcode, no price, no id, no street with fewer than 3 sales in what is written     ok 
the head has only the columns that were asked for                                      ok 
QUEENS PINE finds the map's name; Saint, dots and apostrophes don't matter             ok 
one road through two places gives two lines, though not every sale names the place     ok 
one sale with an odd place among ten does not move the street                          ok 
the raw rows may not be kept inside the repository                                     ok 

all right
```
To see whether the test notices anything, I broke the script in seven ways (last instead of first sale as new, 2 sales are enough, shops count as homes, the other middle year, Sandhurst let in, sales taken back counted, one named sale decides the place). It noticed six at once; for the seventh I added the line about the odd place.

## What comes next
1. `python3 street_years.py get FOLDER`, then `make FOLDER/area.csv.gz`, wherever `price-paid-data.publicdata.landregistry.gov.uk` can be opened. It needs nothing but Python, so the game's PC will do.
2. The open rows of `CHECKS.md` in `ANSWERS_2.csv`.
