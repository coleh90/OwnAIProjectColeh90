# Two files that were changed in two places

**Done since (31 December):** job 31 put both changes of `traffic_r1.py` together, with a test (`bench/traffic/pc/traffic_r3.py`), job 32 went on from there (`bench/traffic/full/traffic_r4.py`), and step 1 of `round4/install/install_r4.py` puts it in and makes the net from the PC's own file as described here. What follows is kept as the explanation.

The game's PC has seven fixes of 29 December waiting. Two of them change files that job 29 replaces. I don't have the PC's versions here, so this is how to get both changes, tried as far as it goes without them.

## `traffic_net.bin`: new heights (`evelevel`) and smooth lanes (job 29)
Don't copy `traffic_net_r2.bin` over it, and don't carry the heights over by hand. Run job 29's script once more, on the PC's own file, after `evelevel`:
```
python3 bench/traffic/odd/mend_net.py  <the game's traffic_net.bin>  <new file>        40 s, needs numpy and scipy, and the folders bench/traffic/odd and lights
python3 round2/t_merge_net.py  <the game's traffic_net.bin>  <new file>                must say 47853 lanes in both, the same length
```
Then the new file takes the old one's name, and the old one stays beside it with the date in its name.

Tried with `python3 round2/t_merge_net.py`, which pretends to be `evelevel` (fills the dips at Twin Bridges and lifts the road there by 7 cm):
```
traffic_net_r2.bin, and mend_net.py's net made from the one with new heights:
47853 lanes in both, the same length to 0.0 cm
where the road was lifted by 7 cm     30379 places:   7.0 cm higher in the middle, 98 in 100 from 5.9 to 8.7; to the side 99 in 100 under 0.3 cm, at most 1.2
where that fades out                   7391 places:   0.8 cm higher in the middle, 98 in 100 from -0.0 to 8.5; to the side 99 in 100 under 0.2 cm, at most 1.1
the rest of the town                1876350 places:   0.0 cm higher in the middle, 98 in 100 from 0.0 to 0.0; to the side 99 in 100 under 0.0 cm, at most 0.2
all right
```
So both changes are in it and the rest of the town is job 29's net to the centimetre. If the two files don't have the same number of lanes, stop: then the PC's net is another one, and none of the recordings here plays on it.

## `traffic_r1.py`: cars that stop for buses (`evegame`) and job 29's `traffic_r2.py`
`traffic_r2.py` drives the cars in another way, so the PC's file can't simply stay. Take what `evegame` added (the difference between the PC's `traffic_r1.py` and the copy it kept as `..._before_<date>.py`) and put it into `traffic_r2.py`. The place is the beginning of `_tick`: `O, pvx, pvy = _player(p)`. `O` is the list of discs (x, y, radius in cm) that every car stops for, and so far it holds only the player's. A bus is a few more discs along its length.

How much depends on it: in the three new recordings no car ever stands in a bus, as long as cars and buses run in step. It matters at the other seven times of day, and after the first hour, when the recording begins again and the buses drive on. **Not tried,** because the PC's file isn't here.
