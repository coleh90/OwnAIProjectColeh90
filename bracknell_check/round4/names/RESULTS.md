# Job 36: eight street names (31 December 2026)

Put right in the newest file of every kind that has one of them. The new files lie here, under the names the game uses, and take the place of these:

| new, here | takes the place of | names put right |
|---|---|---|
| `route.bin` (car), `walk_r2.bin` (on foot), `roads.json.gz` | `bench/nav/west/` | Beverley Road, Cooke Rise, Hollyhook Close, Lambourn Grove |
| `sentences_r3.json` | `bench/nav/west/` | the same four |
| `voice_C.json`, `voice_A.json`, `voice_B.json` | `bench/nav/voice/`; the zips stay as they are | the same four |
| `street_ages.csv` | `west/` | all eight |

- **The other four** (Phoenix Rise, Deacon Grove, Ferard Corner, Littlewood Place) are right in the sat-nav's files since the first round; `ANSWERS.md` had them.
- **Nothing had to be recorded again.** The four new spellings have the same sounds as the old ones (`make_voice.py`, `sounds()`): bˈɛvəli, kˈʊk, hˈɒlɪhˌʊk, lˈambɔːn. The pieces of the other four were recorded with the right names.
- **The buses** name none of these streets, neither in `bus_voice.json` nor in the lists of stops. Nor do the lists of places and car stops.

## For the game's own two lists, on the PC
```
python fix_names.py <file or folder> ...            says what is wrong, changes nothing
python fix_names.py <file or folder> ... --here     puts it right; the old file stays beside it as name_before_names.ext
```
Any .json, .csv, .txt, .md, any .gz with one of these in it, and our route files. Only these words change. It leaves scripts alone, because a name in a script may be the label of something in the map: if the map has actors called "Cook Rise", say, that label has to stay in both places or change in both. A file that has the right name beside the wrong one as a key is left as it is, and it says so.

## `python3 test_names.py`
```
1. wrong names left
   route.bin          none
   walk_r2.bin        none
   roads.json.gz      none
   sentences_r3.json  none
   voice_A.json       none
   voice_B.json       none
   voice_C.json       none
   street_ages.csv    none
2. names put right; and the old file with only these words exchanged
   route.bin          Beverley Road 1, Cooke Rise 1, Hollyhook Close 1, Lambourn Grove 1: the same as the new one; right before already: Phoenix Rise, Deacon Grove, Ferard Corner, Littlewood Place
   walk_r2.bin        Beverley Road 2, Cooke Rise 1, Hollyhook Close 2, Lambourn Grove 2: the same as the new one; right before already: Phoenix Rise, Deacon Grove, Ferard Corner, Littlewood Place
   roads.json.gz      Beverley Road 1, Cooke Rise 3, Hollyhook Close 4, Lambourn Grove 1: the same as the new one; right before already: Phoenix Rise, Deacon Grove, Ferard Corner, Littlewood Place
   sentences_r3.json  Beverley Road 1, Cooke Rise 1, Hollyhook Close 1, Lambourn Grove 1: the same as the new one; right before already: Phoenix Rise, Deacon Grove, Ferard Corner, Littlewood Place
   voice_A.json       Beverley Road 1, Cooke Rise 1, Hollyhook Close 1, Lambourn Grove 1: the same as the new one; right before already: Phoenix Rise, Deacon Grove, Ferard Corner, Littlewood Place
   voice_B.json       Beverley Road 1, Cooke Rise 1, Hollyhook Close 1, Lambourn Grove 1: the same as the new one; right before already: Phoenix Rise, Deacon Grove, Ferard Corner, Littlewood Place
   voice_C.json       Beverley Road 1, Cooke Rise 1, Hollyhook Close 1, Lambourn Grove 1: the same as the new one; right before already: Phoenix Rise, Deacon Grove, Ferard Corner, Littlewood Place
   street_ages.csv    Phoenix Rise 1, Beverley Road 1, Cooke Rise 1, Deacon Grove 1, Ferard Corner 1, Littlewood Place 1, Hollyhook Close 1, Lambourn Grove 1: the same as the new one
3. ways with the old and the new files
   by car   408 of 408 the same; found 309; the last street named on the ways to the eight: Beverley Road; Cooke Rise; Deacon Grove; Ferard Corner; Hollyhook Close; Lambourn Grove; Littlewood Place; Phoenix Rise
   on foot  408 of 408 the same; found 362; the last street named on the ways to the eight: Beverley Road; Cooke Rise; Deacon Grove; -; Hollyhook Close; Lambourn Grove; -; Phoenix Rise
4. pieces and their sounds
   1366 pieces in the list; 310 different ones said on the ways, all in it: True
   voice C: 1366 pieces, every one with its file, Phoenix Rise 0.89 s, Beverley Road 0.88 s, Cooke Rise 0.74 s, Deacon Grove 0.86 s, Ferard Corner 0.98 s, Littlewood Place 1.10 s, Hollyhook Close 1.05 s, Lambourn Grove 0.99 s
   voice A: 1366 pieces, every one with its file, Phoenix Rise 0.87 s, Beverley Road 0.84 s, Cooke Rise 0.75 s, Deacon Grove 0.93 s, Ferard Corner 0.99 s, Littlewood Place 1.00 s, Hollyhook Close 0.99 s, Lambourn Grove 1.03 s
   voice B: 1366 pieces, every one with its file, Phoenix Rise 0.98 s, Beverley Road 0.99 s, Cooke Rise 0.80 s, Deacon Grove 1.03 s, Ferard Corner 1.19 s, Littlewood Place 1.17 s, Hollyhook Close 1.10 s, Lambourn Grove 1.12 s
5. fix_names.py on made-up files
   a file with both names as keys: LEFT ALONE  .../twice.json: it has the right name already beside the wrong one, as a key: 'Cooke Rise'
   a strange binary: LEFT ALONE  .../other.bin: not one of our route files
   300 made-up files right, and the second time nothing changed

all right
```
(The two ways on foot without the street's name end on a path in it. It was the same before.)

FINISHED: job 36
