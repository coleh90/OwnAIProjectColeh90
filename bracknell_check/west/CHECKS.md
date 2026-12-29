# West Bracknell: 24 facts to check

## What this is for
I'm building a true-to-life 3D model of Bracknell (Berkshire, UK) as it looks in December 2026. The west side is being added now: Amen Corner, John Nike Way, Jennett's Park, Farley Wood and Binfield. Another Claude does the building. Your job is to look up facts it can't settle from maps, using web search.

## Rules
- Use web search for every row. Don't answer from memory.
- Good sources: Bracknell Forest Council and parish council pages, planning documents, local news, the business's own website, housebuilders, property listings (for how the houses look, in words).
- Newest source wins. Give its month and year.
- If you can't find it, write "couldn't find". That is a useful answer. Never fill a gap with a guess.
- If two sources disagree, say so and give both.
- Say nothing about who lives anywhere. Buildings and streets only.
- Put everything in your own words, 50 words at most per row.

## Already done (29 December 2026)
Rows 1 to 12 have their answers. **Do rows 13 to 24 only.** Write them to `west/ANSWERS.csv` in the format at the bottom and push after every four rows. If you have no web search, skip the whole job and say so in `west/RESULTS.md`.

## How to work
Go in the order below, because the first rows matter most. After every 6 rows, give the finished rows in the format at the bottom, so nothing is lost if the usage limit stops you. If I then say "carry on", continue with the next row.

## Part A: what stands there now
1. **Old John Nike ice rink site**, John Nike Way (51.41463, -0.78617). The rink was demolished in 2022, and a warehouse got permission in January 2024. Is the new building finished? How high is it, what colour are its walls, and who uses it?
2. **Dry ski slope** next to the Coppid Beech Hotel (51.41465, -0.78833). Is it still standing? Are the lift poles, floodlights and fences still there? What happened to the solar farm plan from April 2026?
3. **Coppid Beech Hotel**, John Nike Way. Is it open, and under what name? How many storeys, and what colour are the walls and roof?
4. **Data centre on Cain Road** (51.41387, -0.78202). How many buildings, how high, what colour, and is all of it finished?
5. **Building the map calls "Nike"**, John Nike Way (51.41533, -0.78537). Whose offices are they, and are they in use?
6. **Shell garage by the Coppid Beech roundabout.** Which shop is in it now? Is Laithwaites Wine still next to it?
7. **Dell building, Cain Road** (51.4131, -0.77961). Is it still Dell's? If not, who uses it?
8. **Footbridge at Amen Corner** over the railway and Berkshire Way (about 51.41171, -0.78165). When did it open? Does it have steps, ramps or both, and what colour is it?
9. **Easthampstead Park** mansion (51.39876, -0.78795). What is it called and used for now?
10. **Peacock Farm** pub, Jennett's Park. Open, and under what name?
11. **The Victoria Arms** and **The Jack o'Newbury**, Binfield. Open, closed or converted?
12. **Fines Bayliwick Hotel**, **White Gates Hotel** and the **Travelodge** on London Road, Binfield. Open, closed or converted?
13. **GolfPlex**, Binfield (51.4291, -0.78289). Is it open, and what is there (buildings, driving range, nets, floodlights)?
14. **Binfield village centre**, Terrace Road North. Which shops are there now? The map shows two Co-ops: which one is open?
15. **Binfield library** and **Memorial Hall**. Still in use, or closed or being replaced?

## Part B: when were these built, and how do the houses look?
For each: years built, housebuilder if known, storeys, wall colour (brick, render, cladding), roof colour, window colour.

16. **Jennett's Park:** Sparrowhawk Way, Merlin Way, Goldfinch Crescent, Kingfisher Chase
17. **Amen Corner North:** Bonsey Lane, Russell Chase, Chapman Drive
18. **Blue Mountain:** the new streets off Wood Lane, Binfield
19. **Farley Wood:** Webster Close, Bryan Gardens, Wiggett Grove, Milward Gardens
20. **By Turnpike Road:** Fletcher Gardens, Tippits Mead, Arkwright Drive, Butler Drive
21. **Binfield, around Stevenson Drive:** Red Rose, Stevenson Drive, Knox Green, Emmets Park
22. **Binfield, Roebuck Estate:** Roebuck Estate, Braeside, York Road, Alben Road
23. **Popeswood:** Popeswood Road, St Mark's Road, Benetfeld Road

## Part C: the whole town
24. Which shops, pubs, restaurants or public buildings in Bracknell **opened, closed or changed name during 2026**? List up to 15, each with its street and month.

## Format for the answers
One code block of CSV with exactly these columns:

```
row,answer,sure,source_date,source_link
2,"Still standing but unused; solar farm refused in ...",yes,2026-09,https://...
11,"Victoria Arms open; couldn't find anything on the Jack o'Newbury",part,2026-11,https://...
```

The two lines above only show the format. They are made up, so don't copy them.
`sure` is one of: yes, likely, part, couldn't find.
