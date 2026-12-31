`average_face.obj` is the canonical face model of Google's MediaPipe (468 points, an average, nobody's face), © Google, Apache License 2.0: https://www.apache.org/licenses/LICENSE-2.0. It came with the npm package `mind-ar` (MIT). Changed for use here: pulled into eight different faces by `face.py`.

The job asked for MakeHuman's base mesh. Fetching it was not allowed in this session, so skull, ears, hands, bodies and clothes are made here from simple round shapes (`kit.py`, `face.py`, `body.py`, `wear.py`, `hair.py`).
