# Job 27: what is open when

- `open_hours.json`: 94 entries for 102 names of `places.json`: every shop, pub, petrol station, surgery, library and leisure place in it, and the 12 small parades shop by shop. For each day opening and closing, the source with its address, and the day I read it (all on 30 December 2026).
- `open_r1.py`: `is_open(name, weekday, seconds)` and `lights(name, weekday, seconds)`. Standard library only.
- `test_open.py`: the test below.

It is the **usual week in term time**, like the game's Monday, 14 December 2026. Most pages showed the week of New Year; those hours are not in the list. Bank holidays, Christmas and New Year are missing altogether. In the week before Christmas many shops of The Lexicon open longer (M&S from 7 to 21).

## In the game
```python
import open_r1 as OPEN; OPEN.load()                                   # once, while loading (3 ms)
OPEN.lights('The Old Manor, the lounge', 0, hour * 3600)              # 0 is Monday; True, False, or None for a place that is not in the list
```
One question costs 0.3 microseconds; once a minute is enough. For the lamps in the shops of The Lexicon one line after `SKY.tick(...)` in `walk_r7.py` should do, because `sky_r1._shops` reads `SHOP_CD` anew every 3 s after dark:
```python
SKY.SHOP_CD = 4.8 * (OPEN.lights('The Avenue, The Lexicon', 0, ((CW.hour() if CW else None) or SKY.TIMES[SKY.S['i']][1] or 14.0) * 3600) is not False)
```
**I couldn't run that in Unreal.** It would also make the town centre dark after 18:45, which is what this job asks for but may not be what you like at night: real shop windows are often left on.

## The test
```
ok    every name is one of places.json, none twice: 102 names in 94 entries
ok    seven days with proper times, a source with its address and the day it was read
      shops, pubs and the like in places.json without an entry: ['Crown Wood shops, the bus stop', 'Forest by The Look Out', 'The Look Out, the boardwalk', 'The Look Out, start of the bike trails', 'The Look Out, the signpost in the wood', 'The Look Out, the old pines', 'The gates of Binfield Manor']
ok    every minute of the week, 1895040 questions: the same as the plain reading (6 s)
ok    30 cases by hand
ok    over midnight and back
      the first question with reading the list 3.1 ms, every other one 0.29 microseconds
OK
```
"By hand" are the awkward ones: The Old Manor on Friday night (open until 1:00 on Saturday, lit until 1:45), the end of the week (its Sunday goes on into Monday), stations that never close, lunch hours, places that aren't in the list.

I also opened each address again by script and looked for every time of the list in the text of the page. For the pages read directly they were all there, but for two that stand in the notes: Binfield library's lunch hour is on the council's page, not the parish's, and the town library's page shows the week of New Year (Monday, Thursday and Friday come from two other lists that agree).

## How sure
| source | entries | |
|---|---|---|
| the operator's own page | 39 | good |
| the own page as the search engine shows it | 10 | good, but I couldn't open the page here or it came without its hours |
| Fuel Finder, the government's list that petrol stations must fill in themselves | 8 | good |
| NHS, parish council, access guide, CAMRA (pub guide), newspaper | 7 | good to fair |
| OpenStreetMap | 12 | fair |
| directories | 6 | **weak**: Spar, the padel courts, Coppid Beech Hotel, Bullbrook shops (2), Londis in Crown Wood |

Where two sources disagree, the entry says so in its `note`. Nothing at all to be found: the hours of Buckler's Park's community hub itself (the list has its cafe) and of most of the small shops in the parades.

## Worth knowing
- **The Downshire Arms has been closed since July 2024** and is to become hotel rooms; its page still lists the old hours below. John Nike's ski slope has been closed since March 2020. Both are never open and never lit here.
- The old Red Lion is Blue's Smokehouse and the old White Horse is Don Beni: restaurants, dark at lunchtime from Monday to Thursday.
- On a Monday The Jack o'Newbury and the cafe in Mill Park are closed, The Plough and Harrow opens at 17:00, The Boot at 15:00. Coral Reef is closed on Tuesdays and Wednesdays in term time.
- In the libraries of Whitegrove and Binfield members let themselves in from 8 to 20 when no staff is there: open only with staff, but lit from morning to evening (`"lit"` in the list).
- The shop in Harmans Water Square is a Budgens now, no longer a Londis; the Co-op in Binfield is the one in Forest Road, the other is closed.
- A trap for whoever carries on: princessquare.co.uk is Princes Square in Glasgow. Bracknell's Princess Square is part of The Lexicon.

## The list, for somebody who knows the town
| place | hours | source |
|---|---|---|
| Tesco, Martins Heron | Mon–Fri 7–22, Sat 7:30–22, Sun 10–16 | own page |
| Tesco, Warfield | Mon–Sat 7–22, Sun 10–16 | own page |
| Sainsbury's | Mon–Sat 7–22, Sun 10–16 | own page (copy) |
| Waitrose | Mon–Fri 7–21, Sat 7–20, Sun 10–16 | own page (copy) |
| Morrisons | Mon–Sat 7–23, Sun 10–16 | own page |
| Lidl, Crowthorne | Mon–Sat 8–22, Sun 10–16 | OSM |
| Aldi, Birch Hill | Mon–Sat 8–22, Sun 10–16 | own page |
| M&S, The Lexicon | Mon–Sat 8:30–20, Sun 11–17 | own page |
| Spar, Binfield Road | every day 7–22 | directory |
| Co-op, Buckler's Park | every day 7–22 | OSM |
| Co-op, Crowthorne | Mon–Sat 7–22, Sun 10–16 | own page (copy) |
| Shell, Bagshot Road | always | Fuel Finder |
| BP, Bagshot Road | always | Fuel Finder |
| Sainsbury's petrol station | every day 6–22 | Fuel Finder |
| Esso, Binfield Road | every day 5–24 | Fuel Finder |
| Esso, Downshire Way | always | Fuel Finder |
| BP, Wokingham Road | always | Fuel Finder |
| Esso, London Road | always | Fuel Finder |
| BP, Crowthorne | every day 6–23 | Fuel Finder |
| Tesco petrol station, Warfield | Mon–Sat 6–22, Sun 7–21 | own page (copy) |
| The Golden Retriever | Mon–Fri 11:30–23, Sat 9–23, Sun 9–22:30 | own page |
| The Old Manor | Mon–Thu 8–24, Fri–Sat 8–1, Sun 8–24 | own page |
| The Bull | Mon–Thu 11–23, Fri 11–24, Sat 9–24, Sun 9–22:30 | own page |
| The Crown Wood | Mon–Thu 11:30–23, Fri–Sat 11:30–24, Sun 11:30–23 | own page |
| The Woodcutters, Forest Park | Mon–Tue 12–23, Wed 11–23, Thu–Sat 12–23, Sun 12–22:30 | CAMRA |
| The Market Inn | Mon–Thu 9–24, Fri–Sat 9–1, Sun 9–24 | own page |
| The old Red Lion, High Street | Mon–Thu 16–22:30, Fri–Sat 12–23, Sun 12–22 | own page |
| The Boot, Park Road | Mon–Tue 15–22, Wed 12–23, Thu 12–21, Fri–Sat 12–23, Sun 12–20 | CAMRA |
| The pub at Fosters Lane, Buckler's Park | Mon–Fri 10–23, Sat 9:30–23, Sun 9:30–22 | own page |
| The Plough and Harrow, Newell Green | Mon 17–23, Tue–Sun 12–23 | own page |
| The Stag and Hounds, Forest Road | Mon–Fri 12–23, Sat 9–23, Sun 9–22 | own page |
| The old White Horse, Winkfield Row | Mon–Thu 15–22:30, Fri 14–22:30, Sat 12–23, Sun 12–22 | own page |
| The Horse and Groom, Bagshot Road | Mon–Thu 11:30–22, Fri–Sat 9–23, Sun 9–22 | own page (copy) |
| The Green Man, Crowthorne Road | Mon–Thu 12–23, Fri–Sat 12–24, Sun 12–22:30 | own page |
| The Downshire Arms, Downshire Way | closed | news |
| The Victoria Arms | Mon–Thu 12–23, Fri–Sat 12–23:30, Sun 12–22:30 | own page |
| The Jack o'Newbury | Mon closed, Tue–Sat 7:30–23, Sun 12–19 | own page |
| The medical centre by Sainsbury's | Mon–Fri 8–18:30, Sat–Sun closed | NHS page |
| The library, Town Square | Mon 9:30–17, Tue 9:30–19, Wed closed, Thu–Fri 9:30–19, Sat 9:30–16, Sun closed | own page |
| Whitegrove, library and youth centre | Mon 9:30–13 and 14–17, Tue 9:30–17, Wed 9:30–18, Thu 9:30–17, Fri 9:30–13 and 14–17, Sat 9:30–13 and 14–16, Sun closed | own page |
| Binfield library and Memorial Hall | Mon 14–19, Tue 14–17, Wed closed, Thu 9:30–17, Fri 14–17, Sat 9:30–12 and 13–16, Sun closed | parish council |
| The Look Out | every day 9:30–16:30 | own page |
| The Look Out, the science hall | Mon 9:30–15:30, Tue–Thu 9:30–16:30, Fri 9:30–15:30, Sat–Sun 9:30–16:30 | own page |
| The Look Out, the cafe | every day 9–17 | own page |
| The Look Out, the car park | every day 7–18 | own page |
| South Hill Park | Mon 9:30–17, Tue 9:30–19, Wed–Thu 9:30–22, Fri–Sat 9:30–23, Sun 9:30–19 | own page |
| Leisure centre | Mon–Fri 6–22, Sat–Sun 7–20 | own page (copy) |
| Leisure centre, the padel courts | Mon–Fri 8–22, Sat–Sun 8–20 | directory |
| Coral Reef | Mon 9–20:45, Tue–Wed closed, Thu 10:30–20:45, Fri 9–20:45, Sat–Sun 8–20 | own page |
| Great Hollands Recreation Ground | Mon–Fri 9–16, Sat–Sun 8:15–16 | own page |
| Great Hollands, the splash pad | closed | own page |
| Mill Park, the pavilion | Mon closed, Tue–Fri 8–13:30, Sat 9–13:30, Sun closed | AccessAble guide |
| The health club, Nine Mile Ride | Mon–Fri 6–22, Sat–Sun 7–20 | own page (copy) |
| John Nike ski slope | closed | news |
| Coppid Beech Hotel | always | directory |
| Easthampstead Park | always | OSM |
| Buckler's Park, the community hub | Mon–Fri 8–16, Sat 9–17, Sun 9–16 | own page |
| The Lexicon | Mon–Sat 9–18, Sun 11–17 | own page |
| **Crown Wood shops** | open when one of these is | |
| … Morrisons Daily | Mon–Sat 6–21, Sun 7–21 | own page (copy) |
| … Londis | Mon–Sat 7–22, Sun 8–22 | directory |
| **Forest Park shops** | open when one of these is | |
| … Tesco Express | every day 6–23 | own page |
| … Tops Pizza | every day 11:30–24 | OSM |
| **Harmans Water Square** | open when one of these is | |
| … Budgens | every day 7–22 | own page |
| **Birch Hill Centre** | open when one of these is | |
| … Aldi | Mon–Sat 8–22, Sun 10–16 | own page |
| … Morrisons Daily | Mon–Sat 6–22, Sun 7–22 | own page |
| … Kamsons Pharmacy | Mon–Thu 9–18, Fri 9–18:30, Sat 9–13, Sun closed | OSM |
| … Ringmead Medical Practice | Mon–Fri 8–18:30, Sat–Sun closed | OSM |
| **Great Hollands Square** | open when one of these is | |
| … Londis | Mon–Thu 7–21, Fri–Sat 7–21:30, Sun 8–21 | own page |
| … Morrisons Daily | Mon–Sat 6–20, Sun 7–20 | own page |
| **Priestwood Square** | open when one of these is | |
| … Morrisons Daily | every day 7–22 | own page |
| **Wildridings Square** | open when one of these is | |
| … Costcutter | Mon–Thu 7:30–21:30, Fri–Sat 7–22, Sun 7:30–21 | OSM |
| … Age UK | Mon–Sat 9–17, Sun closed | OSM |
| … Service Washers | every day 12–19 | OSM |
| … Image | Mon–Tue 9–18, Wed–Thu 9–20, Fri 9–18, Sat 9–17, Sun 10–16 | OSM |
| **Bullbrook shops** | open when one of these is | |
| … Daily Food Store | Mon–Sat 6:30–18:30, Sun 7–14 | directory |
| … New Local | every day 12–22 | directory |
| **Rectory Row shops, Easthampstead** | open when one of these is | |
| … Co-op | every day 7–22 | own page (copy) |
| **Greenwood Road shops, Crowthorne** | open when one of these is | |
| … Tesco Express | every day 7–22 | own page |
| … Rogers | Mon–Sat 8–18, Sun 9–14 | OSM |
| … Ray's Kitchen | every day 17–22 | OSM |
| **Jennett's Park, the shop and school** | open when one of these is | |
| … Co-op | every day 7–22 | own page (copy) |
| **Binfield village, the shops** | open when one of these is | |
| … Co-op | every day 7–22 | own page |

"The Lexicon" stands for Union Square, The Avenue, Bond Square, Princess Square and "The Bull and The Lexicon". Not in the list, because they are none of the places asked for: schools, stations, churches, halls for hire, offices, parks and streets.

Opening times of petrol stations: contains public sector information licensed under the Open Government Licence v3.0. Entries from OpenStreetMap: © OpenStreetMap contributors, Open Database Licence.

FINISHED: job 27
