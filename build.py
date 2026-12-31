"""Build the installable ZIP from the mod directory using only Python 3.10+."""
import hashlib
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
MOD = ROOT / "mod"
OUT = ROOT / "build" / "FS25_R3DTruck.zip"


def build():
    files = {}
    for path in sorted(MOD.rglob("*")):
        name = path.relative_to(MOD)
        if any(part.startswith(".") for part in name.parts):
            continue
        if path.is_symlink():
            raise ValueError(f"Unexpected link: {name}")
        if path.is_dir():
            continue
        if path.suffix not in {".xml", ".i3d", ".shapes", ".lua", ".dds", ".ogg"}:
            raise ValueError(f"Unexpected mod file: {name}")
        files[name.as_posix()] = path.read_bytes()
        if path.suffix in {".xml", ".i3d"}:
            ET.fromstring(files[name.as_posix()])
    desc = ET.fromstring(files["modDesc.xml"])
    brand, = desc.findall("brands/brand")
    if (desc.findtext("author") != "R3D42" or brand.get("name") != "TRIORD"
            or brand.get("title") != "TRIORD" or brand.get("image") != "brand_triord.dds"
            or not files[brand.get("image")].startswith(b"DDS ")):
        raise ValueError("Invalid TRIORD registration")
    for node in desc.findall("specializations/specialization"):
        if node.attrib["filename"] not in files:
            raise ValueError(node.attrib["filename"])
    for item in desc.findall("storeItems/storeItem"):
        truck = ET.fromstring(files[item.attrib["xmlFilename"]])
        if truck.findtext("storeData/brand") != "TRIORD":
            raise ValueError(item.attrib["xmlFilename"])
        scene = truck.findtext("base/filename")
        model = ET.fromstring(files[scene])
        if not files["triordEmaille_diffuse.dds"].startswith(b"DDS "):
            raise ValueError("Missing TRIORD enamel texture")
        for side in ("L", "R"):
            badge, = model.findall(f"Scene//Shape[@name='TRIORD_{side}']")
            if badge.get("collision") != "false":
                raise ValueError("TRIORD badges must not have collision")
        for entry in (scene, scene + ".shapes", truck.find("base/sounds").attrib["filename"]):
            if entry not in files:
                raise ValueError(entry)
    for name in ("sounds/Cummins855.xml", "sounds/MBV10.xml"):
        for element in ET.fromstring(files[name]).iter():
            clip = element.get("file", "")
            if clip.startswith("sounds/") and not files[clip].startswith(b"OggS"):
                raise ValueError(clip)

    OUT.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT.parent) as tmp:
        package = Path(tmp) / OUT.name
        with ZipFile(package, "w") as archive:
            for name, data in files.items():
                entry = ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(package) as archive:
            if archive.testzip() is not None or any(archive.read(k) != v for k, v in files.items()):
                raise ValueError("ZIP verification failed")
        package.replace(OUT)
    print(desc.findtext("version"), hashlib.sha256(OUT.read_bytes()).hexdigest(), OUT.name)


if __name__ == "__main__":
    build()
