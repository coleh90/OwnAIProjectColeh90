# Look-ups for Fo

For a walk-round model of the town of Bracknell. Fo looks things up on the web and writes down in words what is there. Nothing goes into the model before it has been checked.

## Where Fo writes
- Branch `bracknell-check`, folder `bracknell_check/fo/`, and only the answer files, which Fo makes itself: `ANSWERS_places.md`, and for every list `LOOKS_NN.csv` its own `ANSWERS_NN.csv`.
- No other files, branches or repositories. No pull requests, issues or settings.
- Commit after every ten looks. Others push to this branch too, so fetch the newest version first.

## What to do, from top to bottom
When one thing is done, go on with the next without asking. "Carry on" after a break means: start with the first one that has no answer yet.
1. Places 1 to 5 and `LOOKS_01.csv`: done on 31 December, thank you. Two small things to put right:
   - Place 2: take out the house numbers and the prices. How many homes of which kind is enough.
   - From look 0141 on, the month says "unknown". This town was rebuilt after 2013, so a picture without a date is worth little. The date stands on the Street View page itself, a still doesn't show it. Please add the months where the page has them.
2. Places 6 to 10 below.
3. `LOOKS_02.csv`: town centre, west and north half (72 looks).
4. `LOOKS_03.csv`: town centre, east half: The Ring, Church Road, east end of the High Street (55).
5. `LOOKS_04.csv`: Bagshot Road southwards, London Road, Bullbrook, Martins Heron (86).
6. `LOOKS_05.csv`: Forest Park, Harmans Water, Ralphs Ride (56).
7. `LOOKS_06.csv`: Twin Bridges, Berkshire Way, Doncastle Road, Mill Park, Western Road, Wokingham Road (75).

## Places (`ANSWERS_places.md`)
Short bullet points, each with where it was found and how old that is. "Not found" is a good answer. Films and visitors' photos may help here.

1 to 5: answered (Brants Bridge, Old Tollgate Close, High Street car park, The Avenue car park, play helicopter and ship).

6. **The car park with the round tower, "the drum".** Our mistake in place 4: it isn't The Avenue car park. It's the multi-storey on Skimped Hill Lane, by the roundabout next to the supermarket, about 51.41736, -0.75452. Which corner does the round part stand at, how wide is it, how high beside the decks? Its walls: material, colour, openings, roof. How many levels has the car park, what do the edges of the decks look like, where do cars go in and out? Is it in use?
7. **High Street car park while it was open** (until October 2023), inside: floor, columns, ceiling, lights; the ramps: where, straight or curved, one-way or both ways; bay lines, arrows, numbers and colours of the levels; stair towers and lifts; the green arch at the way in with its two lanes and barriers.
8. **High Street car park now**: what does one see in December 2026? Fences, boards, has the demolition begun, how far is it?
9. **The old Class 458 train inside**, as it ran for South West Trains before it was rebuilt from 2013 on: seats (how many abreast, their shape, colours and pattern in words), tables, poles and grab rails, glass screens by the doors, the doors and their buttons, floor, ceiling, lights, displays, racks, the way through to the next coach.
10. **The play helicopter and the play ship** (place 5) once more, from pictures: size, parts, colours.

## Looks (`LOOKS_NN.csv`, answers in `ANSWERS_NN.csv`)
One line for each: `order,seen,month,answer`.
- `order`: the number of the look. `month`: month and year of the picture.
- `seen`: `seen`, `partly` (say what hides it), `hidden`, `nopicture`, or `inside` (the picture lies inside a building or at a wrong spot).
- `answer`: first the bare answer in the form asked for, then two sentences at most.
- Most addresses open Street View at the right spot, already turned the right way. If the thing is just out of the picture, turn a little. If it can't be seen, try the second address where there is one, then go on. Three pages for one look at most.
- Stills are fine for a quick look. If one is unclear, too small or lands inside a building, open the page itself.

## How to describe
- Left and right as in the picture. Colours as a painter would say them (warm red-brown, sage green). Sizes as "about 2 m", measured against a door, a car or a row of bricks.
- What can't be seen isn't said. No guesses, no "probably" without the reason.
- Something striking beside the question: one line at the end of `ANSWERS_places.md`.

## Never
- Names of people, faces, number plates, house numbers, prices of homes, or anything seen through windows of homes. Company names and logos: write "plain red board" or the like.
- Saving or copying pictures, signing in, buying, writing to anyone, ringing anyone.
- Getting round a robot check, a sign-in or a refusal: leave that site, write down which one, and go on with what works elsewhere.
