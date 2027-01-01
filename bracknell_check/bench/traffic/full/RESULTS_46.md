# Job 46: the seven other times of day, with lights that change (1 January 2027)

**4:30, 5:40, 11:27, 20:20, 21:35, 22:10 and 23:45 have cars and lights of their own now,** made like the three of job 32 and tested with the same tests. From evening to early morning 94 to 99 % of the cars are there that should be, at 11:27 it is 75 %. No car and no bus passes at red.

**Into the game:** step 3 of `round4/install/`. It puts these seven recordings and their lights in, keeps a copy of the old ones, and `undo` brings them back. It needs steps 1 and 2. Not in Unreal yet.

| file | what |
|---|---|
| `traffic_<time>.bin`, `lights_<time>.bin` | an hour each, from that minute on, a Monday in December 2026; 73 MB together |
| `base_<time>.rou.xml.gz` | the journeys |
| `checks_<time>.json` | all that `check_full.py` found |
| `f0_demand.py`, `l1_lines.py`, `make_full.py`, `check_full.py`, `settings.json` | know ten times of day now instead of three. The three of job 32 come out the same as before |

## How many cars should there be?
From `../hours/flow_hours.json` (job 26), like the other three. **Only 11:27 was really counted.** Nobody counts between 19:00 and 7:00, so the six others are estimates: what was counted by day, spread over the night as in the country's table for a Monday (Department for Transport, TRA0308). That table is the country's, not the town's, so a shift ending at night at a works in Bracknell isn't in it.

## What the tests say
`check_full.py`, each recording alone. Two figures in one cell: on December's lanes and on the smooth ones of step 1, which the game uses.

| | 04:30 | 05:40 | 11:27 | 20:20 | 21:35 | 22:10 | 23:45 |
|---|---|---|---|---|---|---|---|
| cars in the hour | 2506 | 7326 | 12284 | 7425 | 5034 | 3905 | 1535 |
| **of the cars that should be there**: all places; A roads; other roads | 97 %; 97 %; 98 % | 94 %; 93 %; 97 % | 75 %; 74 %; 79 % | 95 %; 94 %; 97 % | 97 %; 98 %; 95 % | 98 %; 98 %; 96 % | 99 %; 98 %; 100 % |
| **cars** over a stop line; **at red** | 14948; 0 | 42105; 0 | 62162; 0 | 40330; 0 | 27513; 0 | 21373; 0 | 8503; 0 |
| **buses** over a stop line; **at red** | 51; 0 | 283; 0 | 362; 0 | 212; 0 | 100; 0 | 72; 0 | 19; 0 |
| two cars in one place, for every 1,000 cars: December's lanes; smooth lanes | 36; 16 | 95; 31 | 161; 31 | 107; 31 | 74; 28 | 69; 28 | 31; 16 |
| a car in a bus | 0; 0 | 0; 0 | 0; 0 | 0; 0 | 0; 0 | 0; 0 | 0; 0 |
| less than 1 m behind somebody at speed, for every 1,000 cars | 17; 17 | 21; 22 | 22; 20 | 24; 24 | 18; 17 | 14; 14 | 14; 13 |
| brakes harder than 4 m/s2, for every 1,000 cars | 119; 111 | 97; 89 | 77; 74 | 97; 88 | 104; 95 | 117; 108 | 125; 107 |
| jumps or slides to the side, for every 1,000 cars | 4; 0 | 4; 0 | 2; 0 | 2; 0 | 2; 0 | 1; 0 | 1; 0 |
| stands 40 s for no reason, for every 1,000 cars | 0; 0 | 2; 2 | 10; 10 | 3; 3 | 1; 1 | 0; 0 | 0; 0 |
| waiting at lights, s a car; stands of more than 90 s | 29; 7 | 38; 58 | 85; 268 | 34; 42 | 30; 14 | 29; 20 | 26; 5 |
| longest queue | 49 m | 116 m | 384 m | 123 m | 77 m | 49 m | 31 m |
| given up in the simulation | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| file, MB | 4.7 | 13.6 | 23.1 | 13.2 | 8.8 | 6.9 | 2.7 |

- **11:27** is a full hour by day. Twin Bridges can't pass more with its lanes, as at two o'clock (72 %). The queues there are as long as at two.
- **The other six** have room everywhere: every journey of the estimate drives, nothing is held back.
- **Brakes harder than 4 m/s2** is more frequent at night than by day (58 to 71 in job 32's hours): roads are free, so they come to the lights at full speed.
- Left out because they brushed against others most often: 1.1 % of the cars at 11:27, 0.8 % at 5:40, 0.3 % at 20:20, nobody at the other four. The yardstick is job 30's two o'clock, because job 30 has no file for these times.

**Leaving cars out** (`test_share.py <time> ranks`), if the PC ever can't keep up: as even as in job 32 at 11:27. At 20:20 and 21:35 one limit isn't quite kept. With one car in five left out, 1.3 and 1.1 % of the cars in queues have a hole before them instead of 1 % at most, because the queues are short there: 92 and 37 cars in an hour, in the whole town. It won't come to that: the script leaves cars out only when it needs more than 2 ms a picture, and these hours need a quarter of that.

## Time
The cars' own time in Python, ms a picture (`time_full.py`; three places, twice each). This machine was busy, so two o'clock was measured in the same run for comparison; alone it had 0.63 in job 32.

| | 14:00 (job 32) | 11:27 | 5:40 | 20:20 | 21:35 | 23:45 |
|---|---|---|---|---|---|---|
| on average | 1.01 | 1.01 | 0.48 | 0.51 | 0.33 | 0.10 |
| at Twin Bridges, after half an hour | 2.48 | 2.48 | 0.78 | 0.82 | 0.42 | 0.18 |

## Step 3 of the installer
It used to mend the seven old recordings; now it lays the new ones in their place. It is shorter, needs no numpy, and `undo 3` puts the old files back. The installer's tests (`round4/install/test_install.py`) ran once more, with step 3 in all of them, and two new things in them:
- each of the ten times of day plays for a minute at Twin Bridges out of the installed game: 28 to 165 cars cross a stop line, **0 at red**, no fault, nobody behind his clock;
- the older tests get the new files, too. Q (skip the wait) was tried at 202 trains and 300 bus stops: afterwards the cars are at the same second as the buses at all ten times of day.

## Good to know
- **Each recording lasts an hour and then begins again,** as before. The buses drive on.
- The key P (the bus at Crown Wood) plays 11:27:08, so its second 0 is 8 seconds after the minute.
- `mend.py` of job 29 isn't needed for these seven any more.

## Making them again
`python3 make_full.py 0430 0540 1127 2020 2135 2210 2345`, as for job 32. Tried for 23:45 in an empty folder: both files came out the same, byte for byte (7 minutes).

FINISHED: job 46
