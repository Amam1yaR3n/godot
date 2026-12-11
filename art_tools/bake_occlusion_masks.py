"""Bake native-pixel silhouettes for vehicle frames and facade window regions.

Run after rebuilding their artwork. --check verifies every stored frame against the source.
"""
import argparse
import json
import struct
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "characters/occlusion_masks.zip"


def frames():
    for filename, columns in (("rolling.png", 12), ("body.png", 1), ("lenses.png", 1),
                              ("beacons.png", 2), ("trailer_rolling.png", 12)):
        for path in sorted((ROOT / "vehicles").rglob(filename)):
            if "art" in path.parts or not path.with_suffix(".png.import").exists():
                continue
            with Image.open(path) as sheet:
                if sheet.width % columns or sheet.height % 8:
                    continue
                w, h = sheet.width // columns, sheet.height // 8
                yield path, [(x*w, y*h, w, h) for y in range(8) for x in range(columns)]
    lighting = ROOT / "buildings/lighting"
    layouts = json.loads((lighting / "windows.json").read_text())
    regions = {tuple(layer[2:6]) for layout in layouts.values() for layer in layout["layers"].values()}
    yield lighting / "windows.png", sorted(regions)


def bake():
    output = BytesIO()
    index = {}
    with ZipFile(output, "w") as archive:
        def write(name, data):
            entry = ZipInfo(name)
            entry.compress_type = ZIP_DEFLATED
            archive.writestr(entry, data)

        for path, regions in frames():
            with Image.open(path) as texture:
                alpha = texture.convert("RGBA").getchannel("A")
            ids = {}
            cells = {}
            for x, y, w, h in regions:
                area = alpha.crop((x, y, x+w, y+h))
                masks = []
                for threshold in (3, 255):
                    mask = area.point(lambda v: 255 if v >= threshold else 0)
                    crop = mask.getbbox()
                    if crop:
                        left, top, right, bottom = crop
                        data = struct.pack("<4H", left, top, right-left, bottom-top) + mask.crop(crop).tobytes()
                    else:
                        data = bytes(8)
                    if data not in ids:
                        name = str(len(archive.filelist))
                        write(name, data)
                        ids[data] = name
                    masks.append(ids[data])
                cells[f"{x},{y},{w},{h}"] = masks[0] if masks[0] == masks[1] else masks
            index["res://" + path.relative_to(ROOT).as_posix()] = cells
        write("index.json", json.dumps(index, separators=(",", ":")).encode())
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = bake()
    if args.check:
        if not OUTPUT.exists() or result != OUTPUT.read_bytes():
            raise SystemExit("Occlusion masks differ from the source artwork")
    else:
        tmp = OUTPUT.with_suffix(".zip.tmp")
        tmp.write_bytes(result)
        tmp.replace(OUTPUT)
