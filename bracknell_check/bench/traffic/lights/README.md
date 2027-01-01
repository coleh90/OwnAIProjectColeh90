# What is here for job 30
- `town.net.xml.gz`: the SUMO net the recordings in `../now/` were driven on. x = E - 485000, y = N - 165000, in metres.
- `lanes.json.gz`: which lane has which number in `../now/traffic_net.bin`, its length on our streets and in SUMO (a position s in SUMO is s * length / SUMO length on our streets), and which lanes follow it.
- `0800_fit`, `0800_local`, and the same for 1400 and 1730: the trips (through and town traffic, residents), `vtypes.add.xml` the vehicles. The other seven times come later if these three work.
- `bus_tracks.npz` and `.json`: where every bus is, second by second, all day long. The game shows the buses exactly like this, and that can't be changed yet.
- `heads.json`: all 529 lights as they stand in the town: `site` (72 junctions and crossings), `approach` (the stop line they belong to), `where`, `state` (what they show now, always), `mesh`, `at` = x, y, z (Unreal cm: east = 488000 + x / 100, north = 168000 - y / 100) and yaw.
- `scripts/`: how the recordings were made: `t3_sim.py` (drives), `t4_export.py` (writes the game's files, the format is described at its top), `t5_filter.py` (takes out cars that would stand in a bus's way). They won't run here as they are, because of their paths and inputs. `../made_by/NOTES.md` says what is known to be weak.
