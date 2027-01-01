# Look-ups for Fo

For a walk-round model of the town of Bracknell. Fo looks things up on the web and writes down in words what is there. Nothing goes into the model before it has been checked.

## Where Fo writes
- Branch `bracknell-check`, folder `bracknell_check/fo/`, and only the answer files, which Fo makes itself: `ANSWERS_places.md`, and for every list `LOOKS_NN.csv` its own `ANSWERS_NN.csv`.
- No other files, branches or repositories. No pull requests, issues or settings. `main` is only a copy for the front page.
- Commit after every ten looks. Others push to this branch too, so fetch the newest version first.

## What to do, from top to bottom
When one thing is done, go on with the next without asking. "Carry on" after a break means: start with the first one that has no answer yet.
1. Places 1 to 13, `LOOKS_01.csv` and looks 0460 to 0479: done, thank you. Somebody has checked them: `../fo_review/REVIEW.md`, worth reading once.
2. **New: place 14 below.** It comes first, because somebody is building that front right now.
3. These looks once more, on the live page and zoomed in: 0168, 0170, and the road signs 0178, 0468, 0471, 0474, 0476, 0478, 0479. "Council sign 2085" and the like are only numbers in our list, nobody will find them on the sign. (0142 to 0144 and 0177: done.)
4. These pairs say different things about the same spot. Look again, write which one is right, and always say which address left and right belong to: 0460 and 0461, 0163 and 0172. (The other three pairs: done.)
5. Go on with `LOOKS_02.csv` from 0480: town centre, west and north half.
6. `LOOKS_03.csv`: town centre, east half: The Ring, Church Road, east end of the High Street (55).
7. `LOOKS_04.csv`: Bagshot Road southwards, London Road, Bullbrook, Martins Heron (86).
8. `LOOKS_05.csv`: Forest Park, Harmans Water, Ralphs Ride (56).
9. `LOOKS_06.csv`: Twin Bridges, Berkshire Way, Doncastle Road, Mill Park, Western Road, Wokingham Road (75).

## Places (`ANSWERS_places.md`)
Short bullet points, each with where it was found and how old that is. "Not found" is a good answer. Films and visitors' photos may help here.

1 to 10: answered.

11. **The drum again, from outside** (the multi-storey on Skimped Hill Lane). Stand on the roundabout at 51.41787, -0.75474 and look south, then on the east side at 51.41733, -0.75386 and look west. Month of each picture. Is the round tower open between its piers, or covered? Which way do arrows or signs at its foot send the cars, up or down (the foot is at the yard, 51.41757, -0.75453)? Brick at the bottom of the east side: red-brown or grey? Boards, a gate, a barrier, cars on the decks?
12. **High Street car park, how one drove in it.** By laser it was split-level: two long halves, one half a storey higher, with short slopes between them. Any film, photo or story from inside that shows the slopes, the arrows, which ones went up and which down? And the newest picture or report: does it still stand?
13. **The Avenue car park's two ramps.** They curve along the north side, behind the timber slats, seen from Millennium Way at about 51.41867, -0.74967. Which one goes up, which down? Films of somebody driving in may show it.
14. **The Avenue car park from Millennium Way** (51.41875, -0.74959, looking south; if that is too close, 51.41867, -0.74967). Count the tiers of timber slats from the roof down to the pavement, with the thin black bands between them. What is under the lowest band: more slats down to the hedge, a wall (which colour), dark openings? Is the lowest tier taller than the others? Do the slats stand straight and even, or lean, with gaps? Month of each picture.

## Looks (`LOOKS_NN.csv`, answers in `ANSWERS_NN.csv`)
One line for each: `order,seen,month,answer`.
- `order`: the number of the look. `month`: month and year of the picture.
- `seen`: `seen`, `partly` (say what hides it), `hidden`, `nopicture`, or `inside` (the picture lies inside a building or at a wrong spot).
- `answer`: first the bare answer in the form asked for, then two sentences at most. 40 words at most.
- If it isn't to be seen, `seen` says `hidden`, never `seen` with "not visible" behind it.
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
