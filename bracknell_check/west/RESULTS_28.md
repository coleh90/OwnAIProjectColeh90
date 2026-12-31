# Job 28: how old the streets are (31 December 2026)

**Half done: `street_years.csv` is missing.** It needs the Land Registry's data, and this workspace may not open that site (its network settings refuse it). The script that makes it is finished and tested; see "What comes next". The second half, the open rows of the west side, is done, and until the data comes there is a table from documents instead.

| file | what it is |
|---|---|
| `street_years.py` | `get FOLDER` fetches the Land Registry's yearly files and keeps the area's sales outside the repository; `make FILE` writes `street_years.csv`: first, middle and last year of homes sold as new, how many, and the shares of detached, semi-detached, terraced and flats |
| `ages_from_documents.csv` | 114 building dates of streets, neighbourhoods and buildings from the council's, the parish's and other papers, with walls and roofs where they say so |
| `street_ages.py`, `street_ages.csv` | every street name of the map with its age, from both lists. Without the Land Registry 356 of 1,326 names have one |
| `ANSWERS_2.csv` | rows 13, 14 and 16 to 24 of `CHECKS.md` once more |
| `test_street_years.py`, `test_street_ages.py` | the tests |

## Why the documents are needed as well
The Land Registry's list begins in 1995. Most of Bracknell is older, and for those streets it can only say "before 1995". The decade has to come from somewhere else: mainly from the council's neighbourhood plan, which goes through the town street by street. `street_ages.py` takes the Land Registry first, then a document that names the street, then the neighbourhood.

## How sure the ages are
| mark | streets now | |
|---|---|---|
| A | 14 | a year or a short span in a document |
| B | 57 | a decade in a document |
| C | 285 | taken over from the neighbourhood, or Wikipedia alone |
| none | 970 | not found; the names of parks, ponds and roundabouts are among them |

- **I read the council's plan and the parish's study through a tool that sums up pages,** not line by line. Before a date decides something one sees, look at the page given.
- **Forest Park (Pyegrove Chase and its neighbours) rests on one line in Wikipedia: "late 1980s".** The Land Registry's list should help there: homes sold as new after 1994 would show.
- A neighbourhood is that of the nearest bus stop, so some streets are in the wrong one.
- Nothing found for Whitegrove, The Warren, most of Crowthorne and Binfield, and the streets that carry the names of golf courses by Blue Mountain.

## The rows of the west side
Better than before: 14 (which Co-op is open), 16 (storeys and roof tiles of Jennett's Park), 17 and 18 (finished, or still being built), 20 and 21 (first dates at all), 23 (houses in Popeswood), 24 (the changes of 2026, without Musica, which opened in 2025). Hardly better: 13 and 19. Still nothing: 22.
The mistakes that job 21 found are put right. No page gave the colour of walls and windows street by street, and no design code could be opened: the council's page with the plans of Jennett's Park only showed itself in the search engine.

## The tests
```
python3 test_street_years.py
40 made-up towns: every street, year, number and share as they were made up            ok 4668 streets, 261739 sales, 0 wrong 
no postcode, no price, no id, no street with fewer than 3 sales in what is written     ok 
the head has only the columns that were asked for                                      ok 
QUEENS PINE finds the map's name; Saint, dots and apostrophes don't matter             ok 
one road through two places gives two lines, though not every sale names the place     ok 
one sale with an odd place among ten does not move the street                          ok 
the raw rows may not be kept inside the repository                                     ok 

all right

python3 test_street_ages.py
every line of ages_from_documents.csv: years in order, a source, a known mark                ok 114 lines
the streets named there are streets of the map                                               ok not in the list of names: St Mark's Road, Stevenson Drive, Knox Green, Cressex Close, Chapel Lane
every neighbourhood there is one of the map                                                  ok 
no street stands there twice                                                                 ok []
nine streets by hand                                                                         ok {}
nine more with a made-up Land Registry table                                                 ok {}
1326 names in the map: A 14, B 57, C 285, not found 970 | Land Registry table: not there yet
street_ages.csv is the one these files make                                                  ok 1326 lines
ANSWERS_2.csv: the rows left open, 50 words at most, a mark and an address each              ok 
no postcode in it                                                                            ok 

all right
```
To see whether the first test notices anything, I broke the script in seven ways (last instead of first sale as new, 2 sales are enough, shops count as homes, the other middle year, Sandhurst let in, sales taken back counted, one named sale decides the place). It noticed six at once; for the seventh I added the line about the odd place.

## What I chose
- "Bracknell, Binfield, Warfield, Winkfield and Crowthorne" is the whole borough but Sandhurst, and the part of Crowthorne that belongs to Wokingham.
- A home counts as new once, the first time it was sold as new. Shops and land (type O) don't count.
- A road through two places, such as London Road, has a line for each.
- `built` says "since 1995" where at least 60 % of the homes sold were sold as new, "before 1995" where none was, else "older, with new homes".
- `street_years.csv` gets two columns more than asked for: how many homes and how many sales the numbers rest on.

## What comes next
1. Wherever `price-paid-data.publicdata.landregistry.gov.uk` can be opened (the game's PC will do, it needs nothing but Python; about 5 GB pass through, a few MB stay):
```
python3 street_years.py get FOLDER              a folder outside this repository: the rows still have addresses and prices
python3 street_years.py make FOLDER/area.csv.gz
python3 street_ages.py
```
2. Then look at a few streets one knows, write their lines here, and mark the job as finished at the end of this file, the way the other jobs do.

Licence: the table made by `street_years.py` must carry the line "Contains HM Land Registry data (c) Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0."
