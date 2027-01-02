# Job F: walk round the new buildings in a browser

**Your folder:** `bracknell_check/copilot/f_viewer/`

Until they stand in the game, the owner sees the new buildings only in still pictures. Make one page on which he can walk through them on his phone.

## What it shows (paths from `bracknell_check/bench/`)

| building | shapes | start places and materials |
|---|---|---|
| High Street car park | `carparks/high_street/out/high_street_r2.json.gz` | `views.json`, `materials.json` in `carparks/high_street/` |
| round tower (the drum) | `carparks/drum/out/drum_r2.json.gz` | the same in `carparks/drum/` |
| The Avenue car park | `carparks/avenue/out/avenue_r2.json.gz` and `avenue_outside_r2.json.gz`, together | the same in `carparks/avenue/` |
| Princess Square | `princess_square/out/princess_square.json.gz` | the same in `princess_square/` |

The form: `{"origin": [E, N, 0], "pieces": {piece: {material: {"v": [[x, y, z], ...], "f": [[a, b, c], ...], "uv": [[u, v], ...]}}}}`. Metres from `origin`, x east, y north, z up; seen from outside the corners run counter-clockwise; v = 0 is a picture's lower edge. Each folder's `RESULTS.md` says which pieces show and which are hidden (at High Street `closed` and `arms_down` show, `arms_up` doesn't), and `carparks/kit.py` how the shapes are written. Some materials have pictures in `pictures/`, with the size of a tile in `materials.json`.

## What the page does
- One `index.html` in plain JavaScript, nothing to build. three.js in one fixed version from cdn.jsdelivr.net, with its integrity hash. Nothing else comes from outside: no fonts, no cookies, no counting of visitors.
- It reads the shapes by their relative paths (`../../bench/...`) and unpacks them with `DecompressionStream('gzip')`. While it loads, it says what and how much.
- **Phone:** the left thumb walks, the right thumb looks round. **Computer:** W A S D and the mouse. Eyes 1.65 m above the floor. The floor carries one, slopes and stairs too; walls stop one 0.3 m before them. A button `Fly` switches both off.
- Buttons for the building, the start place, and a list of pieces to show or hide. Large enough for a thumb, out of the way while walking.
- Light from the sky and a low sun. `lamp` glows, and a few lights under each floor keep the inside from being black.
- At most 80 draw calls in one picture: put the pieces of one material together.

## How to test it (you have no phone)
`test_viewer.py`: Playwright with Chromium and its software renderer, the page served by `python -m http.server` from the top of the repository.
- All four buildings load, the triangles on the screen are as many as in the files, and the console has no errors.
- In each one a walk of 20 s by keys from the first start place: never below the floor, never through a wall.
- The same at 390 x 844 points by touch.
- Two pictures of each building in `look/`, 100 KB each at most. Look at them if you can, and mend what is black, inside out or without its colour.

## Finished when
The test says `all right`, and `RESULTS.md` has its output, the eight pictures, and what the owner would have to switch on so that the page opens from GitHub Pages, with its address. Don't change any setting yourself.

If time runs short, finish in this order: one building that one can walk in on a phone, then the other three, then the list of pieces, then the pictures on the materials.
