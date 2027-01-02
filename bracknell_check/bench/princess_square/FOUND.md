# Princess Square inside: what I found out before building it (job 51)

1 January 2027, measured again with the laser on 2 January. The owner asked how its inside is coming along; nobody had made one. Everything here is in words and numbers: no photo and no drawing lies in this folder, and none was traced. What is measured, what is read off a plan and what is guessed is marked.

## Where from
| | |
|---|---|
| press photos after the makeover of 2019 to 2020 | [Bracknell News](https://bracknellnews.co.uk/news/18843293.princess-square-refurbishment-complete-bracknell-town-centre), and the pages of the firms that built it: [Knight Harwood](https://knightharwood.com/our-work/princess-square-shopping-centre/), [On Facades](https://onfacades.co.uk/project/princess-square-bracknell); the lighting: [darc awards](https://darcawards.com/?p=97226) |
| which shop lies where | the centre's own [town map of 2024](https://www.thelexiconbracknell.com/about/centre-map) and the plan on page 16 of the council's [business case for The Deck](https://www.bracknell-forest.gov.uk/sites/default/files/2021-08/the-deck-business-case.pdf) (October 2020) |
| where it lies in the town, how large it is, its roofs | the laser's points in `in/` (Environment Agency LIDAR, Open Government Licence), flown on 18 January 2020, while the centre was being rebuilt |

## The hall, measured
Four photos show the same corners from four places. I read 110 points off by eye and worked out where the cameras stood and how large everything is, all at once; the points then fit to 4 pixels on average (pictures of 2,400 and 4,000 pixels). Photos alone don't give the scale. On 1 January I took the handrail as 1.10 m high for that; the laser shows that this was too much (below). **These are the true metres.** x runs east along the building, y north, from the south-west corner of the gallery's opening; heights are over the hall's floor.

| | metres |
|---|---|
| opening in the upper floor | **31.8 x 22.8**, corners cut off: south-west 1.8 x 3.5, north-west 2.6 x 3.0, south-east 3.4 x 3.0, **north-east at 45 degrees over 10.8 x 10.8, where the escalators arrive** |
| floor of the gallery | 5.05 over the hall |
| band of timber slats round the opening | from 5.15 down to 3.75, folded in shallow triangles, a slat every 0.10; below it a white edge down to 3.1 |
| upper floor round the opening | 3.7 deep in the south, 5.1 in the west, 5.6 in the north behind a row of seven white columns (0.75 square, 4.9 to 7.0 apart), 3.7 in the east |
| ceiling | 10.4 |
| a wide white beam from south to north | x 17.3 to 22.4, its underside at 9.6: it parts the ceiling in two |
| western lantern | a black slot 17.3 square round its foot, middle at x 5.9, y 10.05; sloping sheets with holes that show trees, up to 15.05, there 8.3 square; over them upright windows on all four sides, 3.2 high; over those a dark roof |
| hanging in it | **12 square frames,** the lowest 8.9 square at 9.75, each one 0.77 higher and 0.21 further in on every side. The firm that hung them says 12 rings, too |
| eastern lantern | slot from x 26.1 to about 37.0 and y -2.3 to 19.1; sheets in the west and north, a flat dark wall in the south; 6 frames, open to the east, round a white block with windows that juts into it at x 35.5 |
| escalators | a pair, side by side, each 1.44 wide, 30 degrees, from (20.3, 6.5) to the north-east |
| ground floor | fronts at y -2.15 in the south, 22.8 in the north, x 0 in the west, 33.9 in the east |
| ways out of the hall | east, to Braccan Walk: y 15.9 to 22.8. North, to The Deck: x 1.6 to 7.3. South-west, to Shopmobility: y -2.15 to 4.1. East, to the lifts: y -2.15 to 3.65 |
| floor tiles | 0.6 x 0.3, their long side north to south, every second row shifted by half a tile |

In the script every number still counts as the photos gave it: one unit there is 0.935 m (`scale` in `PLACE`).

## Measured again, with the laser
25,166 points from above, about 1.5 to the square metre. Both lanterns stand out on the roof, and I laid a pyramid through each.

| | |
|---|---|
| direction of the building | x points to **100.23 degrees**, all three roof surfaces say the same to 0.03 (the map's outline had said 101.6) |
| western lantern | middle at **E 486953.00, N 169206.10**, good to 0.05 m. Its roof is 10.3 m square, eaves at 94.65 m, top at 97.35 m; under the eaves the beams met nothing between 91.1 and 94.6 m: windows |
| eastern lantern | roof 15.7 x 14.8 m, middle at E 486985.10, N 169193.96, eaves at 97.1 m, top at 102.0 m. On its west side a strip of the lower roof let the beams through, and on the north side one window |
| what the beams met inside | a flat deck at **81.25 m** under the eastern lantern, where the opening is today: probably scaffolding at the height of the gallery's floor, while they were building |
| paving before the doors on Braccan Walk | 76.27 to 76.31 m. I take the hall's floor as **76.28 m** |
| front on Braccan Walk | the frame over the doors is 87.6 m high, 8.2 m wide, and stands 4 degrees askew. I put the doors 3.6 m behind it |
| west end | the building ends 25.5 m west of the western lantern's middle; there I put the doors to The Ring |

**The scale, found in three ways:** the distance between the two lanterns 0.93 to 0.96; the height of the western lantern's windows over the deck 0.93 to 0.96; the floor's tiles, if they are the usual 600 x 300 mm, 0.90 and 0.94 in two photos. I took **0.935**, and everything fits: 4,049 beams meet the model from above, and at none of them does it look out of the real roof by more than 0.15 m. The handrail is 1.03 m high, then.

**Still open:** the mall to The Deck. The laser shows it as a straight way under the end of the roof in the west, 6 m wide, with one-storey shops on its east side, as on the plans. But it leads out of the piece I have, so its doors are good to about 5 m along the mall: I put them 57 m north of the hall. The mall climbs by 0.84 m on the way there, from 76.28 to The Deck's 77.12.

## How it looks
- **Floor:** tiles of 0.6 x 0.3 m in rows, every second row shifted by half a tile. White, with light and middle grey ones strewn in, more of them in the middle of the hall than at its edges.
- **Hall:** white walls. Oak-coloured slats on the pilasters between the shops, each with a steel foot and a lamp that shines up. Frameless glass 1.18 m high round the opening, an oak handrail inside it on small steel brackets, a steel skirting.
- **Columns in the north,** and between them, under the ceiling, a white front with four long black slots in each bay. Behind them the ceiling is lower and has short strips of light, lying crosswise. The gym there has a long dark front of glass.
- **Ceiling:** fine white slats at right angles to the slots. The slot is black, 0.35 m wide, with small spotlights every 2.5 m.
- **The lanterns' sheets** are white metal with small holes. Where there are fewer holes one sees branches and leaves: whole trees that grow up from the lower edge. Strips of light wash them from below. Their colour follows the day: blue and green by day, amber later, pink and violet at dusk.
- **The frames** look like golden timber (they are aluminium), the lowest one is dark brown. Along their upper edges runs a row of round dots of light. Steel tubes hold them at the corners.
- **Escalators:** steel and glass, black handrails, a line of light along the foot of the glass. Their sides are timber slats down to the floor, with a blue screen for the buses on the north side.
- **Shops:** in the south below a discount shop over two bays, a post office, a newsagent; above small ones: picture framing, dry cleaning and keys, nails. In the west above beauty, a hairdresser, vapes, a charity bookshop. In the east below a kiosk for keys and phones.
- **The way in on Braccan Walk:** a frame of light blue-grey metal, over it a panel of upright boards with thin violet lines of light, the words PRINCESS SQUARE, a brown boarded ceiling with lamps, two sliding doors in a white frame with six dark panes above them.

## What I change
No names and no signs of real shops, only what they sell. My own trees on the sheets, not theirs. No people.
