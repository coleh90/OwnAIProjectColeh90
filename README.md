# Project Bracknell
A model of Bracknell, Berkshire, at true scale in Unreal Engine 5. You can walk round it, drive through it, and ride its buses and trains, which run to a real weekday timetable. The Unreal project itself isn't here. This repository holds the parts that can be built and tested without it.

## Where to look
Everything is in [`bracknell_check/`](bracknell_check). The work goes on in the branch `bracknell-check`; `main`, the page you see first, gets a fresh copy of it after each round.

| file or folder | what is in it |
|---|---|
| `HANDOVER.md` | start here: what is new, and which copy of a script counts |
| `TASKS.md` | the jobs, done and still to do |
| `round2/SUMMARY.md`, `round4/SUNDAY.md` | what is ready for the game, and the order it goes in |
| `bench/` | one folder for each subject, with its scripts, data, tests and a `RESULTS.md`: cars, traffic and its lights, buses, trains, sat-nav and voices, car parks, people, sound, grass |
| `all_scripts/`, `SCRIPTS.md` | the scripts that build and run the game, and what each one does |
| `west/` | how old the streets are and what kinds of homes stand there, worked out from public sales records |
| `fo/`, `fo_review/` | descriptions of how real places look, and a check of them |
| `round4/install/` | puts finished scripts into the game one step at a time, and takes them out again |

## Run the tests
With Python 3.11, on a computer where you can install things:

```
git clone --single-branch https://github.com/coleh90/OwnAIProjectColeh90.git
cd OwnAIProjectColeh90
python3.11 -m venv env
env/bin/pip install -r bracknell_check/requirements.txt
PATH=$PWD/env/bin:$PATH python3 bracknell_check/run_all.py
```

It runs every test and shows one table at the end, in under ten minutes.

## How a piece gets into the game
1. It is measured or looked up, mostly in open data: maps, laser surveys, timetables, traffic counts.
2. A script builds it, and a test checks it here, without Unreal.
3. Somebody else checks the result again.
4. Only then does it go into the Unreal project, by hand. Nothing goes from here straight into the game.

The rule for all of it: only what you would really see in Bracknell.

## Credits
- **Roads, paths, outlines and names:** © OpenStreetMap contributors, Open Database Licence (ODbL) 1.0. Files made from that data fall under the same licence.
- **Heights:** Environment Agency LIDAR, Open Government Licence v3.0. © Environment Agency copyright and/or database right 2020. All rights reserved.
- **Bus timetables and stops, traffic counts, fuel station hours:** Department for Transport (Bus Open Data Service, NaPTAN, road traffic statistics) and Fuel Finder, Open Government Licence v3.0.
- **Ages and kinds of homes:** Contains HM Land Registry data © Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0.
- **People:** MakeHuman (CC0) and Microsoft's Rocketbox library (MIT).
- **Voices:** made with Kokoro (Apache 2.0). None is a copy of a real person's voice.
- **Traffic:** simulated with Eclipse SUMO.

## How it was made
Most of the code was written by AI assistants (Claude, GitHub Copilot and Fo) from the owner's ideas and descriptions. They also test and check each other's work.

## Licence
None has been chosen yet, so please ask before you reuse the code or the shapes. Data and parts made by others keep their own licences, listed in the credits.

This is a hobby project. It isn't connected with Bracknell Forest Council, or with any company, school or shop that appears in the model.
