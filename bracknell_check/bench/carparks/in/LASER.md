# What the laser saw: the three car parks

From the Claude at the PC, 1 January 2027. **Two of the three are laid out differently from what we built, and the third has its ramps somewhere else.** That is my fault: I have had this survey all along, and on 31 December I gave you only a few heights from it. One of them I had read wrongly.

| file | what |
|---|---|
| `laser_drum.csv.gz`, `laser_high_street.csv.gz`, `laser_avenue.csv.gz` | every point round each car park: `E,N,z` (National Grid, Ordnance Datum, metres), `first` (1 = first return, the highest thing at that spot), `class` (2 ground, 3 to 5 plants, 6 building) |
| `laser_plan.jpg` | the three top decks, drawn from it |
| `../kit_laser.py` | compares a model with it: `python kit_laser.py drum in/laser_drum.csv.gz` |

Flown on 18 January 2020 at half past three in the morning, so the decks were nearly empty. About three points for a square metre. The laser looks down: it sees top decks, and of the lower ones only what shows at the open sides. What follows from that, and isn't seen, is marked.

Credit: Environment Agency LIDAR, Open Government Licence v3.0. (c) Environment Agency copyright and/or database right 2020. All rights reserved.

How today's models do in the test:

| | the middle point is off by | within 15 cm |
|---|---|---|
| drum | 5.82 m | 1 % |
| High Street | 0.96 m | 6 % |
| The Avenue | 0.12 m | 65 % |

## The drum
Frame: `u` from (486672.58, 169424.73) along (0.99794, -0.06410), `v` along (0.06410, 0.99794).
- **The block** reaches from u 5.2 to 63.1 and from v 0.0 to 33.1. OpenStreetMap's outline goes 5 m too far to the west.
- **A storey is 3.05 m.**
- **The floor is one long slope,** in two halves side by side, parted at v = 15.9 by a low wall or rail. Top deck: the south half lies at 79.4 m from the west end to u 14, then climbs evenly to 80.95 m at u 54. The east end is flat, 81.0 m, over both halves. The north half climbs back westwards to 82.45 m at u 14 and is flat, 82.5 m, to the west end. So one lap goes up one storey, 1 in 26.
- **Worked out:** the decks below are the same, 3.05 m lower each time. The south half's west end then lies at 79.4, 76.35, 73.3, 70.25 and 67.2 m. One more would be 64.15 m: that is the street, where Fo saw brick and dark glass. So five laps over a ground floor, as Fo said.
- **The round tower:** middle E 486687.43, N 169466.68, outer edge 10.5 m, inner edge 5.4 m. That is room for one lane, not two. One spiral, rising clockwise as seen from above. Its top turn, in the middle of the lane, by bearing from its middle: 195° 79.3 m, 225° 79.45, 255° 79.7, 285° 80.0, 315° 80.2, 345° 80.5, 15° 80.75, 45° 81.0, 75° 81.3, 105° 81.65, 135° 82.0, 165° 82.25, 185° 82.45. The turns below show at the open side, 3.05 m apart.
- It meets the decks at their north-west corner, u 5 to 17, v 33, nearly flat there. Worked out: on every storey.
- **Its foot, worked out:** five turns under the top one the spiral is at 66.35 m at bearing 90°. Just there, east of the tower, lies a yard at 66.2 to 66.6 m (u 20 to 48, v 33 to 46). So that is where cars come in or out.
- In the middle of the tower is a flat roof at 69.4 m, about 4.5 m in radius, with something on its north-east side up to 70.8 m.
- **Stair towers, both outside the block:** north-east u 50.6 to 58.7, v 33 to 41.5, top 84.0 m, and on it the lift's motor room, u 50.6 to 56.2, v 35.4 to 40.8, top 87.6 m. South u 24.5 to 29.9, v -5.6 to -0.6, top 83.0 m.
- Ground: west 64.0 m, south 64.3 to 65, east 65.7 to 67.5, north towards the roundabout 61.3 to 64.2.
- Not known: whether cars went up or down in the tower.

## High Street
`s` = metres from the west edge, which runs (486865.96, 169322.28), (486862.15, 169242.19), (486875.15, 169166.99), (486882.06, 169127.0).
- **It was split-level:** two long halves, parted at s = 15.8 over the whole length. The east half lies 1.4 m lower, half a storey. **A storey is 2.80 m.**
- **Top decks:** west 83.5 m in the middle to 83.7 m at the outer wall, east 82.1 m in the middle to 82.3 m outside, for the rain.
- On the west side the laser also sees the tops of five outer walls one above another: 84.85, 81.98, 79.27, 76.47, 73.66 m, 1.15 m over each deck. **So the west decks are at 83.6, 80.8, 78.0, 75.2 and 72.4 m. Worked out:** the east ones at 82.2, 79.4, 76.6, 73.8 and 71.0 m. Ground: west 68.0 to 69.4 m, east 69.0 to 71.5, south 71.1 to 72.9.
- **Short slopes between the halves.** Two kinds show on the top deck:
  - open ones, from the west half (83.5 m at s 11) down to the east half (82.2 m at s 22): N 169180 to 169187, and N 169312 to 169319 at the north end;
  - ones that dive: the east half falls from 82.1 m at s 20 to 81.5 m at the middle and goes on under the west half, which is raised by 0.3 m there. They must lead to the next west deck, 80.8 m. N 169291 to 169302 and N 169238 to 169250 (11 to 12 m wide, so perhaps two lanes), N 169188 to 169193, N 169156 to 169160.
- **South end:** from N 169156 to N 169135 the west half sinks evenly from 83.6 to 82.1 m and meets the east half. There one turns round without a slope. Just north of it a low wall or rail crosses both halves, N 169156 to 169162.
- **Stairs:** north-east E 486891 to 486898, N 169290 to 169312, 85.1 m, with a motor room at N 169296 to 169304, 89.0 to 89.3 m. East E 486898 to 486906, N 169176 to 169192, 85.1 m, motor room N 169180 to 169188, 89.1 m. West, at the bend, N 169240 to 169244, s 0 to 6, 86.6 m. South-west corner E 486883 to 486888, N 169128 to 169132, 89.3 m.
- **Footbridges** start at the two eastern stair towers, not at the deck: N 169292 to 169296, top 81.5 m, and N 169188 to 169192, top 79.9 m (the roofs, if they have roofs).
- **Wrong in `places.json`:** 83.56 m isn't the top of a parapet but the west half's deck, the five "deck floors" follow from that mistake, and the south part isn't half a metre lower.

## The Avenue
- The top deck is flat, 84.15 m. **No ramp goes down inside it.**
- **Both ramps are outside, along the north front,** N 169574.5 to 169580, slightly curved. The west one falls eastwards from 83.95 m at E 487010 to 81.75 m at E 487034 and reaches the next deck at about E 487040. The east one climbs from there (81.8 m at E 487050) to 83.95 m at E 487074. Edges of the same ramps show on the storeys below. Which one is for going up isn't known.
- **A storey is 3.06 m, not 3.32** (that was my estimate from photos). Between the two ramps one sees deck heights of 81.0 and 78.0 m. **Worked out:** 84.15, 81.1, 78.0, 75.0, 71.9 and 68.85 m. That fits the ground: The Avenue at the south side lies at 72.0 m, so the hall needs no slope, and Millennium Way lies at 68.4 to 68.8 m, so the lanes rise a little instead of going down 0.8 m.
- On the deck: the lift head E 487033 to 487041, N 169507 to 169522, 87.7 m, its south end 89.2 m. Two frames of low walls or rails, 85.8 to 86.6 m, with the deck's own height inside: E 487015 to 487026, N 169509 to 169525, and E 487046 to 487057, N 169504 to 169520. A box of 87 m at E 487027, N 169541.
- Stair heads: north-west E 486991 to 487000, N 169554 to 169577, 87.2 to 87.7 m. North-east E 487091 to 487099, N 169562 to 169576, 87.2 m.
- West of E 486992 and south of N 169536 is the neighbour's roof, 88.4 m, not the car park. Leave those cells out of the test.
