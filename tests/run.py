"""Exercise the Lua specializations in the packaged mod without starting LS25."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
cases = [
    ("check_truck_sound", "Sound"),
    ("check_truck_hud", "Hud"),
    ("check_truck_drive", "Drive"),
    ("truck_wipe_check", "Wipe"),
    ("check_truck_pto", "Pto", "1.010", "0.615"),
]
with ZipFile(HERE.parent / "build" / "FS25_R3DTruck.zip") as archive, TemporaryDirectory() as tmp:
    for test, name, *args in cases:
        script = Path(tmp) / f"R3DTruck{name}.lua"
        script.write_bytes(archive.read(script.name))
        subprocess.run(["lua", HERE / f"{test}.lua", script, *args], check=True)
        print(name, "OK")
