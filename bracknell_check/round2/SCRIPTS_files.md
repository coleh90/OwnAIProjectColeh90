# Files that scripts write, not read

`SCRIPTS.md` lists every file name in a script under "reads". Of the 462 names 217 are only read, 71 are read and written, **63 are only written** (logs, lists for the next step), and for 111 the code doesn't show it in one step (names put together elsewhere). Made by `python3 scripts_files.py` from the syntax trees.

| script | only writes | reads and writes |
|---|---|---|
| game/bodies_nanite | bodies_nanite.txt | - |
| game/bracknell_map_r1 | map_v4_0_log.txt | - |
| game/bracknell_map_r2 | map_%s_log.txt | - |
| game/calmer_paving | paving.txt | - |
| game/ground_grid | .bin, .json, .txt, _z.bin | - |
| game/ground_r1 | - | ground_before.json |
| game/import_new_places_into_unreal_2026-12-24_r2 | - | %s_%s.txt, _set.json |
| game/import_town_into_unreal_2026-12-25_r10 | - | %s_%s.txt |
| game/live_buses_c1 | - | made_in_unreal.json |
| game/live_buses_c2 | - | made_in_unreal.json |
| game/live_trains_c1 | - | made_in_unreal.json |
| game/pie_test | pie_test.json | pie_test.txt |
| game/relay_r1 | - | %s_%s_of_%s.txt |
| game/round_two | round_two.txt | stop_workers.txt |
| game/shots_play | _before.png, shots_play.txt | - |
| game/shots_r10 | - | DONE.txt |
| game/street_trees_r1 | street_trees.txt | - |
| game/walk_all | .json, .txt | - |
| game/workers_r1 | %s_pids.txt | %s_%d_of_%d.txt, %s_%s.txt |
| game/write_fbx | done_%d.json | - |
| imports/buses_worker_c3 | - | buses_c3.txt |
| imports/go_all | _before.txt, inside_spots.json | .txt, busgate_cut.json, forest_end_cut.json, go_all.txt, go_all_done.json, insides_cut.json, shots_play.txt, site_%s.json, spots.json |
| imports/live_buses_c3 | - | made_in_unreal.json |
| imports/old_shells | old_cut_%s.json | old_report.json |
| imports/rings_grass_import | - | w9rg.txt |
| imports/rings_stage | rings_job.json | - |
| imports/rings_write_fbx | done_%d.json | - |
| imports/w9_blocks | blocks_near.json | - |
| imports/w9_board_paints | - | w9bp.txt |
| imports/w9_buses3 | - | buses_c3_was.json, made_in_unreal.json |
| imports/w9_busgate_grass | - | w9bg.txt |
| imports/w9_cars3 | - | was.json |
| imports/w9_cars3_import | - | w9c3.txt |
| imports/w9_edge_import | - | w9ed.txt |
| imports/w9_edges | - | put.json |
| imports/w9_forest_end | forest_end_land.json | - |
| imports/w9_grass | T_Grass_D_%s_w6.png | - |
| imports/w9_grass10 | T_Grass_D_%s_w10.png | - |
| imports/w9_grass10_import | w9t.txt | - |
| imports/w9_grass11 | T_Grass_D_%s_w11.png | - |
| imports/w9_grass11_import | w9g11.txt | - |
| imports/w9_grass12_import | w9g12.txt | - |
| imports/w9_grass7 | w9c.txt | - |
| imports/w9_grass8 | T_Grass_D_%s_w8.png | - |
| imports/w9_grass8_import | w9d.txt | - |
| imports/w9_grass9 | T_Grass_D_%s_w9.png | - |
| imports/w9_grass9_import | w9e.txt | - |
| imports/w9_homes | homes_near.json | - |
| imports/w9_inside | insides_land.json | kit_slots.json |
| imports/w9_inside_paints | - | w9in.txt |
| imports/w9_lamp_paints | - | w9lp.txt |
| imports/w9_lamps3 | street_lamps_stations.json, street_lamps_v43.json | lamps3_lit.json |
| imports/w9_land | - | files.json, land_state.json |
| imports/w9_land_lakes | - | lakes_cut_done.json |
| imports/w9_land_paints | - | w9ld.txt |
| imports/w9_mem_light | - | light_before.json |
| imports/w9_mem_look | .json | .txt, BaseEngine.ini |
| imports/w9_mem_standins | - | standins.json |
| imports/w9_mem_standins_night | _before.txt | standins.json |
| imports/w9_mem_standins_run | - | standins_done.json, w9si.txt |
| imports/w9_mem_unload | - | let_go.json |
| imports/w9_move_poles | _undone.json | move_poles_was.json |
| imports/w9_near | near_%s_%s.json | - |
| imports/w9_open | open_near2.json | - |
| imports/w9_opladen_paints | - | w9op.txt |
| imports/w9_p27_paints | - | w9p27.txt |
| imports/w9_paints | w9.txt | - |
| imports/w9_paints2 | w9b.txt | - |
| imports/w9_paints3 | - | w9p3.txt |
| imports/w9_put | .json, felled_done.json | - |
| imports/w9_r27 | near_a_%s.json | put.json |
| imports/w9_r27_pc | centre_cut.json, centre_flat_now.json, courts_cut.json, grass_job.json, islands.json, route2_cut.json, route2_later_now.json, route2_now.json | _before_r27.json |
| imports/w9_redwood_import | - | w9f.txt |
| imports/w9_reef_line_paint | - | w9rl.txt |
| imports/w9_rooms_children | - | w9rc.txt |
| imports/w9_seam_pc | _seam.json | - |
| imports/w9_signals | - | signals_rows_now.json |
| imports/w9_signals_pc | signals_drop_cut.json, signals_now.json | - |
| imports/w9_smoke_paint | - | w9s.txt |
| imports/w9_smoke_paint2 | - | w9s2.txt |
| imports/w9_stop_glass | - | w9sg.txt |
| imports/w9_stop_paints | - | w9sp.txt |
| imports/w9_stops7 | street_lamps_stops.json | stops7_out.json, stops7_put.json |
| imports/w9_thatch | thatch_near.json | - |
| imports/w9_thatch_paint | - | w9g.txt |
| imports/w9_tree_import | - | w9tr.txt |
| imports/w9_trees | _back.json | put.json, was_%s.json |
| imports/w9_window_rooms | - | w9wr.txt |
