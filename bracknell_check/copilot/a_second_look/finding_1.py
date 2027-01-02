"""Reproduce an interrupted installer step followed by a retry."""
import contextlib
import importlib.util
import io
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "install_r4", ROOT / "round4/install/install_r4.py"
)
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class PowerLoss(BaseException):
    pass


with tempfile.TemporaryDirectory() as tmp:
    game = Path(tmp) / "game"
    traffic = Path(tmp) / "traffic"
    game.mkdir()
    traffic.mkdir()
    (game / "walk_r7.py").write_bytes(
        (ROOT / "round4/pc_now/walk_r7.py").read_bytes()
    )
    (game / "places_r1.py").write_text("", encoding="utf-8")
    (game / "boards_r1.py").write_text("", encoding="utf-8")
    (traffic / "traffic_r1.py").write_text("", encoding="utf-8")
    (traffic / "traffic_net.bin").write_bytes(b"fixture")
    g = installer.Game(str(game), str(traffic))
    write = installer.write

    def interrupt(path, data):
        if Path(path) == game / "next_times.json":
            raise PowerLoss()
        return write(path, data)

    installer.write = interrupt
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            installer.do(g, 4)
    except PowerLoss:
        pass
    finally:
        installer.write = write

    g = installer.Game(str(game), str(traffic))
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        installer.do(g, 4)
    missing = not (game / "next_times.json").exists()
    hooked = b"next_r1.wrap(PLACES)" in (game / "walk_r7.py").read_bytes()
    print("retry says already installed:", "is in already" in output.getvalue())
    print("timetable missing:", missing, "; walk hook installed:", hooked)
    sys.exit(1 if missing or not hooked else 0)
