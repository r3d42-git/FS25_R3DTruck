"""Exercise the Lua specializations in the packaged mod without starting LS25."""
from pathlib import Path
from xml.etree import ElementTree as ET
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
    assert ET.fromstring(archive.read("modDesc.xml")).findtext("author") == "R3D42"
    assert ET.fromstring(archive.read("modDesc.xml")).findtext("version") == "1.1.0.2"
    truck = ET.fromstring(archive.read("r3dTruck.xml"))
    model = ET.fromstring(archive.read("r3dTruck.i3d"))
    cab = truck.findall("baseColorConfigurations/baseColorConfiguration")
    frame = truck.findall("designColorConfigurations/designColorConfiguration")
    assert len(cab) == 12 and len(frame) == 13
    assert [c.get("color") for c in frame[1:]] == [c.get("color") for c in cab]
    assert frame[0].get("color") == "0.043 0.051 0.062"
    for group, slot, count in (("baseColor", "fw_cabPaint", 6), ("designColor", "fw_truckRahmenlack", 14)):
        options = truck.find(group + "Configurations")
        assert options.find("material").get("materialSlotName") == slot
        assert options.findall("*[@isDefault='true']") == [options[0]]
        mat = model.find(f"Materials/Material[@name='{slot}']")
        assert mat.find("CustomParameter[@name='colorScale']").get("value") == options[0].get("color")
        assert len(model.findall(f"Scene//Shape[@materialIds='{mat.get('materialId')}']")) == count
    rims = truck.findall("rimColorConfigurations/rimColorConfiguration")
    assert [r.get("materialTemplateName") for r in rims] == [
        "RIM_DEFAULT", "SHARED_RED1", "SHARED_REDCRIMSON", "RIM_CONFIGURATION_WHITE", "RIM_CONFIGURATION_BLACK"
    ]
    assert truck.find("wheels/rimMaterial").attrib == rims[0].attrib
    assert len(truck.findall("wheels/wheelConfigurations/wheelConfiguration")) == 4
    assert len(truck.findall(".//rimMaterial")) == 1
    print("Paint OK")
    for test, name, *args in cases:
        script = Path(tmp) / f"R3DTruck{name}.lua"
        script.write_bytes(archive.read(script.name))
        subprocess.run(["lua", HERE / f"{test}.lua", script, *args], check=True)
        print(name, "OK")
