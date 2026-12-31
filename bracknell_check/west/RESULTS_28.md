# Job 28: how old the streets are (31 December 2026)

**1,364 streets of Bracknell, Binfield, Warfield, Winkfield and Crowthorne, from 67,925 sales since 1995:** 367 were built since then and have their years, 65 were still being sold as new when the list begins, 932 are older. For the older ones the decade comes from the council's and the parish's papers, where they give one. Both together are in `street_ages.csv`.

| file | what it is |
|---|---|
| `street_years.csv` | from the Land Registry, a line for each street: first, middle and last year of homes sold as new, how many, and the shares of detached, semi-detached, terraced and flats |
| `street_ages.csv` | **the one to build from:** 1,689 lines, every street of the map and of the Land Registry with from, to, how sure, why, and walls and roofs where a paper says so. 789 have both years, 604 only "older than", 296 nothing (most of those are parks, ponds, roundabouts and roads without houses) |
| `ages_from_documents.csv` | 113 building dates of streets, neighbourhoods and buildings from papers, with source and page |
| `ANSWERS_2.csv` | rows 13, 14 and 16 to 24 of `CHECKS.md` once more, now with the real years |
| `street_years.py`, `street_ages.py` | make the two tables |
| `test_street_years.py`, `test_street_ages.py` | the tests |

## What it says about the town
Streets by neighbourhood (that of the nearest bus stop), and the years in which most of the new homes were sold:

| | streets | older than 1995 | about 1995 | since 1995 | older, with new homes | new homes | mostly sold |
|---|---|---|---|---|---|---|---|
| Forest Park | 45 | 38 | 0 | 0 | 7 | 8 | - |
| Crown Wood | 25 | 19 | 0 | 1 | 5 | 73 | 2020 (the flats in Opladen Way) |
| The Warren | 19 | 16 | 0 | 0 | 3 | 3 | 1996, the last ones |
| Whitegrove | 87 | 36 | 21 | 17 | 13 | 684 | 1995 to 2002 |
| Temple Park | 16 | 10 | 4 | 0 | 2 | 99 | 1995 to 1996 |
| The Parks | 32 | 3 | 0 | 26 | 3 | 528 | 2004 to 2015 |
| Jennett's Park | 22 | 0 | 0 | 21 | 1 | 429 | 2008 to 2015 |
| Buckler's Park | 22 | 1 | 0 | 21 | 0 | 383 | 2020 to 2023 |
| Newell Green (with Woodhurst Park) | 16 | 3 | 0 | 13 | 0 | 214 | 2018 to 2025 |
| Blue Mountain | 12 | 0 | 0 | 12 | 0 | 206 | 2019 to 2022 |
| Crowthorne | 164 | 105 | 1 | 28 | 30 | 766 | 1997 to 2019 |

- **Forest Park was finished before 1995.** Pyegrove Chase, Warwick, Bowland Drive, Cabin Moss and Slaidburn Green have no home sold as new since; Tarnbrook Way has two (1996 and 1997), Hope Avenue one (2003). "Late 1980s" still rests on Wikipedia alone, but nothing here speaks against it.
- **Whitegrove** was still being built in 1995 and nearly done in 1997. When it was begun I couldn't find.
- **The streets with names of golf courses** by Blue Mountain are the new estate there: 2019 to 2022, the last ones 2024.
- Webster Close and Bryan Gardens are not of the 1980s like their neighbours but of 2019 to 2021.

## Names that are spelt in two ways
The map's list has the first, the Land Registry the second. If street signs take the map's spelling, look at a photo of the real one: Pheonix / Phoenix Rise, Beverly / Beverley Road, Cook / Cooke Rise, Deacon Groove / Grove, Ferard Coner / Corner, Littlewodd / Littlewood Place, Holyhook / Hollyhook Close, Lambourne / Lambourn Grove.

## How far to trust it
- **Two sources that know nothing of each other agree.** Of 60 streets that a paper dates, 58 fit what was sold as new; the two others are explained (Rowley Close has old houses and new flats, Rufford Gate is of 2012 to 2013 where the plan says 2000s). Of 258 streets that only inherit the age of a neighbourhood built at one go, 250 fit as well, as far as the list can tell: for the old ones that means no more than "older than 1995", so the decade itself rests on the papers.
- **"Older than 1995" is wrong for 3 to 9 streets in 100.** Homes built for rent or shared ownership aren't marked as new, and in estates that are certainly new the list calls so many streets older. So those lines have B, not A.
- **The years are those of the sale,** often some months after the house was finished.
- **A street's line speaks of the homes that have its address, not of the road.** Opladen Way is an old road with flats of 2020; London Road, Wokingham Road and High Street are the same.
- A street whose homes were never sold is missing. So are 148 names with fewer than 3 sales or 3 homes.
- The council's plan and the parish's study were read through a tool that sums up pages. Before one of their dates decides something one sees, look at the page given.
- No page gave the colour of walls and windows street by street, and no design code could be opened; what the answers say about Jennett's Park's roofs comes from a council paper as the search engine showed it.

## What I chose
- The five places are the whole borough but Sandhurst, and the part of Crowthorne that belongs to Wokingham. Ascot's part of the borough is "North Ascot", in Winkfield.
- The files have mistakes: sales in Bristol and Reading under Bracknell Forest, sales in Martins Heron under Wokingham. The postcode decides, not the district.
- A home counts as new once, the first time. Shops and land don't count.
- `built`: "since 1995" where at least 60 % of the homes sold were sold as new, "about 1995" where new homes were sold in 1995 and none after 1998, "before 1995" where none was, else "older, with new homes".
- Stricter than asked: no street with fewer than 3 homes sold either, because one or two homes are somebody's home and not a street.
- Three columns more than asked for: the parish, how many homes and how many sales the numbers rest on.

## The tests
```
python3 test_street_years.py area.csv.gz
40 made-up towns: every street, year, number and share as they were made up            ok 3706 streets, 269568 sales, 0 wrong 
no postcode, no price, no id, no street with fewer than 3 sales in what is written     ok 
the head has only the columns that were asked for                                      ok 
QUEENS PINE finds the map's name; Saint, dots and apostrophes don't matter             ok 
one road through two places gives two lines, though not every sale names the place     ok 
one sale with an odd place among ten does not move the street                          ok 
Bristol and Reading with the district Bracknell Forest stay out                        ok 
a street of the next borough stays out, though two sales say Bracknell Forest          ok 
a street of ours keeps the sales that name a wrong district                            ok 
a sale without a postcode goes with its street                                         ok 
the edge of the borough: Ascot is North Ascot in Winkfield, Wokingham is Bracknell, a hamlet has its parish ok 
"Land associated with" is no street; two homes sold six times are no street either     ok 
about 1995, since 1995, older with new homes                                           ok 
the raw rows may not be kept inside the repository                                     ok 
street_years.csv against the real rows, counted again by name                          ok 1337 streets, 8 not the same  (the rest of a road of the same name elsewhere)

all right

python3 test_street_ages.py
every line of ages_from_documents.csv: years in order, a source, a known mark                ok 113 lines
the streets named there are streets of the map or of the Land Registry                       ok not there: 
every neighbourhood there is one of the map                                                  ok 
no street stands there twice                                                                 ok []
nine streets by hand, without the Land Registry                                              ok {}
nine more with a made-up table of it                                                         ok {}
a road through two places has a line for each                                                ok 
streets that a document dates, against the Land Registry                                     ok 58 agree, 2 do not
      Rowley Close: 1979 to 1979, but since 1995, 10 of 11 new, 2003 to 2004
      Rufford Gate: 2000 to 2009, but since 1995, 14 of 18 new, 2012 to 2013
      Priestwood           1951 to 1959:  35 of  42 streets fit
      Bullbrook            1950 to 1959:  51 of  58 streets fit
      Easthampstead        1950 to 1979:  44 of  57 streets fit
      Harmans Water        1960 to 1969:  31 of  32 streets fit
      The Parks            2006 to 2017:  22 of  29 streets fit
      Wildridings          1965 to 1969:  19 of  20 streets fit
      Great Hollands       1967 to 1979:  44 of  44 streets fit
      Jennett's Park       2007 to 2016:  20 of  21 streets fit
      Hanworth             1970 to 1979:  23 of  23 streets fit
      Birch Hill           1970 to 1979:  12 of  14 streets fit
      Crown Wood           1975 to 1989:  20 of  21 streets fit
      Forest Park          1985 to 1989:  44 of  44 streets fit
      Martins Heron        1983 to 1989:  20 of  21 streets fit
      Quelm Park           1995 to 1999:   1 of   2 streets fit
      Temple Park          1991 to 2003:  16 of  16 streets fit
      Buckler's Park       2018 to 2026:  21 of  22 streets fit
names of the map: 1344 lines: {'not known': 296, 'both years known': 640, 'only "older than"': 408}; how sure: {'A': 289, 'B': 387, 'C': 372, 'none': 296}
streets beyond it: 345 lines: {'only "older than"': 196, 'both years known': 149}; how sure: {'A': 154, 'B': 191}
street_ages.csv is the one these files make                                                  ok 1689 lines
ANSWERS_2.csv: the rows left open, 50 words at most, a mark and an address each              ok 
no postcode in any of the lists                                                              ok 

all right
```
I broke `street_years.py` in seven ways to see whether its first test notices; it noticed six, and for the seventh I added the line about the odd place. The seven lines about quirks came after I had seen the real files.

## Make it again
```
python3 street_years.py get FOLDER              40 s here; FOLDER must lie outside this repository, because the rows still have addresses and prices
python3 street_years.py make FOLDER/area.csv.gz
python3 street_ages.py
```
The files read here are those of 30 December 2026: <https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads>.

Contains HM Land Registry data © Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0. (These are the words the Land Registry asks for; whoever uses the table must keep them.)

FINISHED: job 28
