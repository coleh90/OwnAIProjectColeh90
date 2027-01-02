# Job 35: what the bus says (31 December 2026)

In the bus one hears, in voice C (job 34): the number and where it goes, the next stop, once more 200 m before it if the way is long, and at the end of the line that the bus terminates there. 64 buses of the recorded Monday, 8,706 sentences from 354 pieces.

| file | what it is |
|---|---|
| `bus_voice_r1.py` | for the game, beside `sound_r2.py` |
| `bus_voice.json` | for the game, beside it: what each bus says and at which second of the day |
| `voice_bus.zip`, `voice_bus.json` | the 354 pieces (FLAC, mono, 24 kHz, 16 bit, 6.3 minutes, 12.6 MB) and the list of them |
| `WORDS.md` | all the words, for the owner to look through |
| `test_bus_voice.py` | 200 rides in the game's real sound script |
| `make_bus_voice.py`, `words.py`, `pieces.txt` | how it was made |

## Putting it in
1. These three go beside `sound_r2.py`: `bus_voice_r1.py`, `bus_voice.json`, `voice_bus.zip` (the list `voice_bus.json` stays here).
2. Once in the editor, not while playing: `import bus_voice_r1; bus_voice_r1.prepare()`. It unpacks the pieces and imports them as `T5_bv_0000` to `T5_bv_0353` into the folder of the other sounds. If the editor doesn't take FLAC: `ffmpeg` them into WAV under the names it uses (`voice_bus_files/T5_bv_0000.wav` ...) and call it again; it prefers those.
3. Two lines in `sound_r2.py`:
   - line 9, under `import sound_r1 as R1`: `import bus_voice_r1 as BV`
   - in `_tick`, before line 494 (`if S['t'] < STEP: return`): `BV.tick(sys.modules[__name__], w, own, dt)`

I didn't put the call into `_in_bus`, as the job suggests: that runs only while he sits in the bus and only ten times a second. From `_tick` it also notices that he has got off, and the pieces of a sentence follow each other to the picture.

## What the test shows
`python3 test_bus_voice.py`, run on `sound_r2.py` with just these two lines put in, on a stand-in for Unreal:

```
200 rides on 13 routes {'108': 9, '150': 9, '156': 9, '157': 9, '158': 9, '171': 9, '172': 9, '194': 18, '4': 44, '53': 11, '701': 17, '703': 15, 'X94': 32}, 539 stops, 69 s
named again on a long way 129 times, 19 to 58 s before the stop; end of the line 53 times; number and destination 120 times, 11 of them at the stop where he got on; got off in the middle of a sentence 34 times
over before the doors open: at least 12.1 s, half of them 50 s; pause between two pieces 0.06 to 0.14 s; louder than motor and road together: at least 2.1 dB, half of them 5.3 dB
OK
```

- Two hundred other rides (`test_bus_voice.py 200 2`): no fault either.
- **The bus goes away while it speaks** (new on 2 January), because its journey is over or he presses T: it is quiet at once, and the next bus speaks. Until then three such moments in one session made the announcements silent for good: 1, 1, 1, 0, 0, 0, 0, 0 pieces heard on eight buses, now one on each. A new game also gives the voice another try.
- Made wrong on purpose it notices: every sentence 40 s later; every ninth with another stop; one in twelve left out.
- One call costs 0.002 ms on average, 99 of 100 stay under 0.01 ms.
- All 354 pieces read back by a speech recogniser behind "The next stop is": 37 were written otherwise. I went through them: 35 are other spellings of the same sound (Pewsey, Rackstraws, Iveagh ...). Two were real and are mended: "one fifty to Hanworth" was understood as "152", so the 150 is "one five oh" now, and Layby was "LAY-bee".

## What I chose
- **The times come from the recording, not from the timetable.** The recorded buses run up to some minutes before or behind `times_at_stops.csv.gz` in places. `make_bus_voice.py` looks for each stop where the bus really stands (6,061 of 6,609). 320 stops where the recorded bus drives through are not named; 228 lie beyond the recording and follow the timetable.
- **Next stop:** 3 s after leaving. Again 200 m before, if the stops are more than 500 m apart and 12 s have passed. Every sentence is over at least 5 s before the doors open.
- **Number and destination:** while the doors are open, at every third stop at most, and only where the bus stands long enough. On the round trips that begin and end at the bus station: "This is the 150 to Hanworth and back to Bracknell Bus Station", after the furthest point only "to Bracknell Bus Station". Otherwise the words on the front of the bus.
- **"Where this bus terminates"** only at the real end of the line. Where the bus merely leaves the drawn town (4, 53, 194, 701, 703, X94), the last stop is named like any other.
- **Loudspeakers:** three in the ceiling of each deck, placed from `bus_rooms.json`; the nearest is the loudest, above 5,200 Hz it is dull. Together 75 dB(A) at his ear, as `sound_r2` gives the old trains (68 + 7).

## What isn't good yet
- Against motor and road together that is 2 dB more at the loudest moments and 5 dB more in the middle. If it is hard to hear in the game: `LOUD` in `bus_voice_r1.py`, 80 instead of 75.
- Nobody has heard it in Unreal. Not tested there: the import of FLAC, `fade_out`, and whether `ride_r2._number` finds the number on every bus. Without a number the bus stays silent.
- Saturday, Sunday and the west: all their stops, numbers and destinations are recorded already, but the times have to be worked out once those buses move.
- 11 names here are guesses: Brakenhale, Calfridus, Ethyl, Fleur De Lis, Iveagh, Jeallotts, Nike, Oareborough, Plaistow, Qualitas, Swancote. They are in the owner's list of job 34.

FINISHED: job 35
