# Look-ups for Fo

For a walk-round model of the town of Bracknell. Fo looks things up on the web and writes down in words what is there. Nothing goes into the model before it has been checked.

## Where Fo writes
- Branch `bracknell-check`, folder `bracknell_check/fo/`, and only two files, which Fo makes itself: `ANSWERS_places.md` and `ANSWERS_01.csv`.
- No other files, branches or repositories. No pull requests, issues or settings.
- Commit after every ten looks. Others push to this branch too, so fetch the newest version first.

## Part 1: places (`ANSWERS_places.md`)
Short bullet points, each with where it was found and how old that is. "Not found" is a good answer.
1. **Brants Bridge, the 69 flats of 2020.** The council's planning pages should have the approved plans and a design statement. How many blocks and storeys, their shape, brick and other wall materials, roof, windows, balconies, entrances, parking.
2. **Old Tollgate Close**, five detached homes and two semis of 2013 to 2014. The same questions, from the planning pages or what estate agents wrote. We only know the view from the mouth of the close.
3. **High Street car park** (four levels, by Market Street). a) levels, spaces, height limit; b) how cars go up and down: straight or curved ramps, where, one-way or both ways; c) floor, columns, ceiling, lights; d) the edges: walls or rails, how high; e) bay lines, arrows, colours and numbers of the levels; f) stairs and lifts; g) ways in and out, barriers; h) is it open now?
4. **The Avenue car park at The Lexicon.** The same questions, and above all its round ramp, "the drum": outside walls (material, colour, openings), how many turns, up or down or both, lanes, kerbs, lights, where it meets each level, how high it stands beside the decks.
5. **The play helicopter** at Great Hollands and **the play ship** at Mill Park: size, parts, colours, what stands round them.

## Part 2: looks (`LOOKS_01.csv`, answers in `ANSWERS_01.csv`)
47 looks round the station, the bus station, the High Street and the squares. One line for each: `order,seen,month,answer`.
- `order`: the number of the look. `month`: month and year of the picture, if shown.
- `seen`: `seen`, `partly` (say what hides it), `hidden`, `nopicture`, or `inside` (the picture lies inside a building or at a wrong spot).
- `answer`: first the bare answer in the form asked for, then two sentences at most.
- Most addresses open Street View at the right spot, already turned the right way. If the thing is just out of the picture, turn a little. If it can't be seen, try the second address where there is one, then go on. Three pages for one look at most.

## How to describe
- Left and right as in the picture. Colours as a painter would say them (warm red-brown, sage green). Sizes as "about 2 m", measured against a door, a car or a row of bricks.
- What can't be seen isn't said. No guesses, no "probably" without the reason.
- Something striking beside the question: one line at the end of `ANSWERS_places.md`.

## Never
- Names of people, faces, number plates, house numbers, or anything seen through windows of homes. Company names and logos: write "plain red board" or the like.
- Saving or copying pictures, signing in, buying, writing to anyone, ringing anyone.
- Getting round a robot check, a sign-in or a refusal: leave that site, write down which one, and go on with what works elsewhere.
