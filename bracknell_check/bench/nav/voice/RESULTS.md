# Job 34: a voice for the sat-nav (31 December 2026)

Every piece of `../west/sentences_r3.json` is recorded, 1,366 of them, in three voices. **C is the default, as the owner chose.** He also liked A and B, so they are there as further choices.

| file | voice | long | big |
|---|---|---|---|
| `voice_C.zip`, `voice_C.json` | C, a woman's voice, a little deeper: **the default** | 21.7 minutes | 43.3 MB |
| `voice_A.zip`, `voice_A.json` | A, a woman's voice | 21.1 minutes | 43.1 MB |
| `voice_B.zip`, `voice_B.json` | B, a man's voice | 24.2 minutes | 43.0 MB |

Each zip holds one FLAC file a piece: mono, 24 kHz, 16 bit, all at -19 LUFS (at most 1.1 less where the loudest moment would clip), at most 32 ms of silence at either end. The list says which file is which piece, how long it is, and the sounds it was made from: `"Critcher Close": ["0330.flac", 0.886, "kɹˈɪʧə klˈQs."]`. The file numbers are the same in all three.

## How a voice is made
With Kokoro (Kokoro-82M by hexgrad, Apache 2.0, through `kokoro-onnx` 0.7.0), from its own invented voices. Nobody's real voice is copied.

- **C = 72 % `bf_emma` + 28 % `bm_lewis`**, speed 0.95
- A = `bf_emma`, speed 0.95
- B = half `bm_daniel`, half `bm_george`, speed 0.95

`python make_voice.py C ../west/sentences_r3.json voice_C` makes it again; what it needs is at the top of the file. If a name changes in `names.py`, the same command records only that piece again and keeps the others.

## What made A and B clearer
Three habits of Kokoro with single words. All three are mended by rule for every piece, and in C too:
- **It lets a word that ends in a consonant run out in a small vowel.** "Close" became "Closer": in voice A, 12 of 14 street names with Close were understood that way. `make_voice.py` now looks for the end of the last consonant and stops there.
- **It hums before F, S and K, and hisses before M, L and vowels.** Faircross became Vayacross, Mill Lane became Zmill Lane.
- **Names it doesn't know it reads as they are spelt.** `names.py` holds about 170 local names with their right sounds: Hanworth as "Hanwuth", Swancote as "Swoncoat", Goughs as "Goffs". Road numbers are read digit by digit.

In a test with 40 names the share right to the letter went from 14 to 22 in A and from 16 to 23 in B.

## What the test shows
`python test_voice.py C A B`: no piece missing, empty, cut off or doubled. Then 40 sentences from real ways through the town, put together from the pieces and read back by a speech recogniser (faster-whisper, small.en). What it got wrong is nearly always another spelling of the same sound:

```
voice C: 1366 pieces wanted, 1366 in the list, 1366 files; 43.3 MB, 21.7 minutes
   loudness -20.13 to -18.99 LUFS; silence at the ends 12 ms on average, 32 at most; seconds a sound: 0.072 (The Pavillions) to 0.163 (Highway)
voice C: 40 sentences read back, 32 without a fault, 97.8 % of the words right; the others:
   said: at the roundabout, take the second exit onto Opladen Way
     heard: At the roundabout, take the second exit, onto Oplardon Way.
   said: turn left onto Moordale Avenue
     heard: Turn left onto Mordell Avenue
   said: in 600 yards at the roundabout, take the first exit onto Vigar Way
     heard: In 600 yards, at the roundabout, take the first exit onto Vigor Way.
   said: at the roundabout, take the third exit onto Foresters Way
     heard: At the roundabout, take the third exit onto Forrester's Way.
   said: turn left onto Nettlecombe
     heard: Turn left onto netelkomm
   said: in 100 yards at the roundabout, take the second exit onto Downshire Way
     heard: In 100 yards, at the roundabout, take the second exit, onto, Douncher Way.
   said: in 100 yards turn left onto Birchetts Close then you will reach your destination
     heard: In 100 yards, turn left onto Burchits Close, then you will reach your destination.
   said: turn right onto Sparrowhawk Way
     heard: Turn right onto Sparrowhoek way
voice A: 1366 pieces wanted, 1366 in the list, 1366 files; 43.1 MB, 21.1 minutes
   loudness -20.14 to -18.89 LUFS; silence at the ends 10 ms on average, 32 at most; seconds a sound: 0.069 (Flintgrove) to 0.150 (bear right)
voice A: 40 sentences read back, 34 without a fault, 98.3 % of the words right; the others:
   said: turn left onto Moordale Avenue
     heard: Turn left onto Mordell Avenue
   said: in 600 yards at the roundabout, take the first exit onto Vigar Way
     heard: In 600 yards, at the roundabout take the first exit onto Vigor Way.
   said: turn left onto Nettlecombe
     heard: Turn left onto netelkomm
   said: in 100 yards at the roundabout, take the second exit onto Downshire Way
     heard: In 100 yards, at the roundabout take the second exit, onto, Douncher Way.
   said: in 100 yards turn left onto Birchetts Close then you will reach your destination
     heard: In 100 yards, turn left, onto, Burchits Close, then, you will reach your destination.
   said: turn right onto Sparrowhawk Way
     heard: Turn right onto Sparrowhook Way
voice B: 1366 pieces wanted, 1366 in the list, 1366 files; 43.0 MB, 24.2 minutes
   loudness -19.68 to -18.99 LUFS; silence at the ends 11 ms on average, 28 at most; seconds a sound: 0.076 (The Pavillions) to 0.187 (Highway)
voice B: 40 sentences read back, 31 without a fault, 97.0 % of the words right; the others:
   said: turn right onto Yorkshire Place
     heard: Turn right on to Yorkshire plays
   said: at the roundabout, take the second exit onto Opladen Way
     heard: At the roundabout, take the second exit onto Oplardon Way.
   said: in three quarters of a mile turn left onto Western Road
     heard: In three quarters of a mile, turn left onto Weston Road.
   said: turn left onto Moordale Avenue
     heard: Turn left onto Mordell Avenue
   said: in 600 yards at the roundabout, take the first exit onto Vigar Way
     heard: In 600 yards at the roundabout, take the first exit onto Vigor Way.
   said: at the roundabout, take the third exit onto Foresters Way
     heard: At the roundabout, take the third exit onto Forrester's Way.
   said: at the roundabout, take the second exit onto Ringmead
     heard: At the roundabout, take the second exit onto Ring Maid.
   said: turn left onto Nettlecombe
     heard: Turn left onto Nettlecum.
   said: in 100 yards turn left onto Birchetts Close then you will reach your destination
     heard: In 100 yards, turn left onto Burchit's Clothes, then you will reach your destination.
```

## Names for the owner to listen to
He has them as one sound file in the chat, in voice C, with these numbers. I had to guess, so some may be wrong:

1 Arenal Drive (arra-NAHL); 2 Atte Lane (ATT-uh); 3 Beaulieu Close (BYOO-lee, as in Hampshire); 4 Beswick Gardens (BEZZ-ick); 5 Blamire Drive (BLAM-ire; perhaps BLAY-mire); 6 Blount Crescent (BLUNT); 7 Brakenhale School (BRAY-ken-hale; perhaps BRACK-en-hale); 8 Calfridus Way (cal-FREE-dus); 9 Cheney Close (CHAY-nee; perhaps CHEE-nee); 10 Comsaye Walk (COM-say); 11 Coningsby (CON-ings-bee; perhaps CUN-ings-bee); 12 Ethyl Labs (ETH-ill; perhaps EE-thile); 13 Ferard Corner (FERR-ard); 14 Fleur De Lis (Fleur De Lis: fler duh LEE); 15 Horsneile Lane (HORSE-neel; perhaps HORSE-nile); 16 Hougoumont Gate (HOO-ga-mont); 17 Iveagh Court (EYE-va); 18 Jeallotts Hill (JELL-uts); 19 Llangar Grove (LANG-gar); 20 Lytham (LITH-em with a soft th); 21 Marcheria Close (mar-CHEER-ia); 22 Mareshall Avenue (MARSH-al); 23 Minoru Place (min-OR-oo); 24 John Nike Way (John Nike Way: NYKE, like bike); 25 Nugee Court (NEW-jee; the family says something like NOO-zhay); 26 Oareborough (OAR-burra); 27 Opladen Way (OP-lah-den, as in the German twin town); 28 Pakenham Road (PAY-ken-am; perhaps PACK-en-am); 29 Plaistow Green (PLAH-stoe); 30 Purcell Road (per-SELL); 31 Qualitas (KWOLL-i-tass); 32 Quintilis (kwin-TYE-lis); 33 Salwey Close (SAL-wee; perhaps SOL-wee); 34 Southwick Court (SOUTH-wick; perhaps SUTH-ick); 35 Statham Court (STAY-them); 36 Swancote Green (SWON-coat); 37 Totale Rise (TOE-tale); 38 Upshire Gardens (UP-shire); 39 Vigar Way (VIGG-er; perhaps VYE-gar); 40 Viola Croft (VYE-uh-la, as in Shakespeare); 41 Wondesford Dale (WUNDZ-ford).

A wrong one: put its right sounds into `SAY` in `names.py`, take it out of `DOUBT`, and make the three voices (and the buses' pieces of job 35) again.

## For the game
- The pieces come from `VO.say()` as before; `nav_r3.speak(pieces)` gets the list. Played one after the other with 0.06 s between them they sound as in the samples.
- **How long a sentence takes is known now.** `voice_r1.seconds_to_play` guesses 0.6 s and 0.4 s a word, which is half as long again as it really takes. With the lists it can be exact: the sum of the seconds of the pieces, and 0.06 s for each.
- If the editor doesn't take FLAC, `ffmpeg` turns the files into WAV.

## What isn't good yet
- A name sounds the same in the middle of a sentence as at its end: the voice goes down each time. One hears that in "onto Bagshot Road, then turn left".
- Nobody has heard it over the noise of the car.

FINISHED: job 34
